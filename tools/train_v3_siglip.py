r"""ArtLens V3 — Detailed SigLIP-SO400M-384 + MLPHead training on RTX 5080.

Why SigLIP-SO400M-384:
- Next-gen Google vision encoder (~428M vision params, hidden_size=1152, 27 layers)
- 384x384 input -> 27x27 = 729 patches (2.85x higher spatial detail than CLIP 224)
- Much stronger fine-grained brushwork, texture, and composition representations

Recipe (upgraded from proven V2.1-FT6 winner):
- Uses C:\art_gallery\images (fast local SSD, zero OneDrive bottleneck)
- Smooth 3-way sampling weights (1/14 style balance, artist^0.50, era^0.35)
- On-the-fly camera/angle/glare/low_light/screen/A4 augmentations (src/photo_aug.py)
- Stage 1: 4 epochs MLPHead warmup (encoder frozen)
- Stage 2: 8 epochs Layer-wise LR Decay (last 4 of 27 blocks + post_ln + MAP head + MLPHead)
- Mixup (alpha=0.2, p=0.35) + Label Smoothing (0.10) + EMA (decay=0.996) + bf16 + grad_accum=2
- Saves in src/style_model.py compatible format (`backbone="siglip"`)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from PIL import Image
from sklearn.metrics import accuracy_score, f1_score
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler
from torchvision import transforms
from transformers import SiglipVisionModel

from src.photo_aug import photo_distort, simulate_a4
from src.style_head import MLP_ARCH, MLPHead

V2_DIR = Path(__file__).resolve().parent
SPLITS_CSV = V2_DIR / "splits_v2_ready.csv"
FAST_DATA_ROOT = Path(os.environ.get("ARTLENS_FAST_DATA_DIR", r"C:\art_gallery"))
IMG_DIR = (FAST_DATA_ROOT / "images") if (FAST_DATA_ROOT / "images").is_dir() else (V2_DIR / "images")
VAL_A4_CACHE_DIR = (
    (FAST_DATA_ROOT / "val_a4_cache") if FAST_DATA_ROOT.is_dir() else (V2_DIR / "val_a4_cache")
)

HF_MODEL_ID = "google/siglip-so400m-patch14-384"
BASE_SIGLIP_DIR = V2_DIR / "base_siglip_so400m_384"
OUT_ENC_SUBDIR = "siglip_so400m_384_ft"

SIGLIP_SIZE = 384
SIGLIP_MEAN = [0.5, 0.5, 0.5]
SIGLIP_STD = [0.5, 0.5, 0.5]

SEED = 42
ARTIST_ALPHA = 0.50
ERA_BETA = 0.35
SAMPLES_PER_EPOCH = 24000
BATCH_SIZE = 32       # effective batch = 32 * 2 = 64 (fits comfortably in 16GB RTX 5080)
GRAD_ACCUM = 2
EVAL_BATCH_SIZE = 64
NUM_WORKERS = 4
WARMUP_EPOCHS = 4
FINETUNE_EPOCHS = 8
HEAD_DROP = 0.45
LABEL_SMOOTHING = 0.10
MIXUP_PROB = 0.35
MIXUP_ALPHA = 0.20
EMA_DECAY = 0.996


def _set_seed(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def ensure_base_siglip() -> None:
    if (BASE_SIGLIP_DIR / "config.json").is_file() and (
        (BASE_SIGLIP_DIR / "model.safetensors").is_file()
        or (BASE_SIGLIP_DIR / "pytorch_model.bin").is_file()
    ):
        print(f"[SIGLIP] Base model cached at {BASE_SIGLIP_DIR}", flush=True)
        return
    t0 = time.time()
    print(f"[SIGLIP] Downloading {HF_MODEL_ID} vision encoder (~1.7 GB)...", flush=True)
    BASE_SIGLIP_DIR.mkdir(parents=True, exist_ok=True)
    enc = SiglipVisionModel.from_pretrained(HF_MODEL_ID, use_kernels=False)
    enc.save_pretrained(BASE_SIGLIP_DIR)
    print(f"[SIGLIP] Saved base vision model to {BASE_SIGLIP_DIR} ({time.time() - t0:.1f}s)", flush=True)


def compute_smooth_weights(df: pd.DataFrame) -> np.ndarray:
    df = df.copy()
    df["artist_clean"] = df["artist"].fillna("unknown").astype(str).str.strip().str.lower()
    weights = np.zeros(len(df), dtype=np.float64)
    for _, grp in df.groupby("style"):
        ac = grp["artist_clean"].value_counts().to_dict()
        ec = grp[grp["era_bin"] >= 0]["era_bin"].value_counts().to_dict()
        med_e = float(np.median(list(ec.values()))) if ec else 1.0
        wa = np.array([1.0 / (ac[a] ** ARTIST_ALPHA) for a in grp["artist_clean"]], dtype=np.float64)
        we = np.array(
            [1.0 / ((ec.get(int(eb), med_e) if int(eb) >= 0 else med_e) ** ERA_BETA) for eb in grp["era_bin"]],
            dtype=np.float64,
        )
        w = wa * we
        w = w / w.sum()
        pos = df.index.get_indexer(grp.index)
        weights[pos] = w
    return weights


class ArtSiglipDataset(Dataset):
    def __init__(self, idxs: list[int], labels: list[int], mode: str = "train", img_dir: Path = IMG_DIR):
        self.idxs = idxs
        self.labels = labels
        self.mode = mode
        self.img_dir = img_dir
        self.rrc = transforms.RandomResizedCrop(
            SIGLIP_SIZE,
            scale=(0.65, 1.0),
            ratio=(0.82, 1.22),
            interpolation=transforms.InterpolationMode.BICUBIC,
        )
        self.jitter = transforms.ColorJitter(brightness=0.10, contrast=0.10, saturation=0.10, hue=0.02)
        self.mean = torch.tensor(SIGLIP_MEAN, dtype=torch.float32).view(3, 1, 1)
        self.std = torch.tensor(SIGLIP_STD, dtype=torch.float32).view(3, 1, 1)

    def __len__(self) -> int:
        return len(self.idxs)

    def _to_tensor(self, pil_img: Image.Image) -> torch.Tensor:
        if pil_img.size != (SIGLIP_SIZE, SIGLIP_SIZE):
            pil_img = pil_img.resize((SIGLIP_SIZE, SIGLIP_SIZE), Image.BICUBIC)
        arr = np.asarray(pil_img, dtype=np.float32) / 255.0
        x = torch.from_numpy(arr).permute(2, 0, 1)
        return (x - self.mean) / self.std

    def __getitem__(self, i: int):
        idx = self.idxs[i]
        y = self.labels[i]
        with Image.open(self.img_dir / f"{idx}.jpg") as im:
            pil = im.convert("RGB")

        if self.mode != "train":
            return self._to_tensor(pil), y

        rng = np.random.default_rng()
        if rng.random() < 0.5:
            pil = pil.transpose(Image.FLIP_LEFT_RIGHT)

        p = float(rng.random())
        if p < 0.18:
            rgb = np.asarray(pil, dtype=np.uint8)
            pil = Image.fromarray(photo_distort(rgb, rng))
        elif p < 0.30:
            rgb = np.asarray(pil, dtype=np.uint8)
            pil = Image.fromarray(simulate_a4(rgb, seed=int(rng.integers(0, 1_000_000))))
        elif rng.random() < 0.50:
            pil = self.jitter(pil)

        if rng.random() < 0.55:
            pil = self.rrc(pil)

        return self._to_tensor(pil), y


class SiglipStyleNet(nn.Module):
    def __init__(self, enc_dir: Path, num_classes: int = 14, drop: float = HEAD_DROP):
        super().__init__()
        self.encoder = SiglipVisionModel.from_pretrained(
            enc_dir, local_files_only=True, use_kernels=False
        )
        self.embed_dim = int(self.encoder.config.hidden_size)
        self.head = MLPHead(
            in_dim=self.embed_dim,
            hidden=self.embed_dim,
            num_classes=num_classes,
            drop=drop,
            l2_norm=True,
        )

    def _vision_root(self):
        return getattr(self.encoder, "vision_model", self.encoder)

    def freeze_all_encoder(self) -> None:
        for p in self.encoder.parameters():
            p.requires_grad = False

    def unfreeze_llrd_groups(self) -> list[dict]:
        """Unfreeze last 4 of 27 transformer blocks + post_layernorm + MAP pooler head with LLRD."""
        self.freeze_all_encoder()
        vm = self._vision_root()
        layers = vm.encoder.layers
        n_layers = len(layers)
        lrs = [1.0e-6, 2.0e-6, 4.0e-6, 8.0e-6]
        groups = []
        for offset, lr in enumerate(lrs):
            block = layers[n_layers - 4 + offset]
            params = list(block.parameters())
            for p in params:
                p.requires_grad = True
            groups.append({"params": params, "lr": lr, "weight_decay": 0.08})

        pool_params = []
        if hasattr(vm, "post_layernorm") and vm.post_layernorm is not None:
            pool_params.extend(list(vm.post_layernorm.parameters()))
        if hasattr(vm, "head") and vm.head is not None:
            pool_params.extend(list(vm.head.parameters()))
        for p in pool_params:
            p.requires_grad = True
        if pool_params:
            groups.append({"params": pool_params, "lr": 1.5e-5, "weight_decay": 0.08})

        groups.append({"params": list(self.head.parameters()), "lr": 2.0e-4, "weight_decay": 0.03})
        return groups

    def forward(self, pixel_values: torch.Tensor) -> torch.Tensor:
        out = self.encoder(pixel_values=pixel_values)
        feats = out.pooler_output
        return self.head(feats)


class TrainableEMA:
    def __init__(self, model: nn.Module, decay: float = EMA_DECAY):
        self.decay = decay
        self.shadow: dict[str, torch.Tensor] = {}
        self.backup: dict[str, torch.Tensor] = {}
        for name, p in model.named_parameters():
            if p.requires_grad:
                self.shadow[name] = p.detach().clone().float()

    @torch.no_grad()
    def update(self, model: nn.Module) -> None:
        d = self.decay
        for name, p in model.named_parameters():
            if name in self.shadow:
                self.shadow[name].mul_(d).add_(p.detach().float(), alpha=1.0 - d)

    def apply_to(self, model: nn.Module) -> None:
        self.backup.clear()
        for name, p in model.named_parameters():
            if name in self.shadow:
                self.backup[name] = p.detach().clone()
                p.data.copy_(self.shadow[name].to(dtype=p.dtype, device=p.device))

    def restore(self, model: nn.Module) -> None:
        for name, p in model.named_parameters():
            if name in self.backup:
                p.data.copy_(self.backup[name])
        self.backup.clear()


def make_smooth_onehot(y: torch.Tensor, num_classes: int, smoothing: float) -> torch.Tensor:
    off = smoothing / float(num_classes)
    on = 1.0 - smoothing + off
    t = torch.full((len(y), num_classes), off, device=y.device, dtype=torch.float32)
    t.scatter_(1, y.unsqueeze(1), on)
    return t


def soft_ce_loss(logits: torch.Tensor, target_probs: torch.Tensor) -> torch.Tensor:
    return -(target_probs * F.log_softmax(logits, dim=-1)).sum(dim=-1).mean()


def train_epoch(model, loader, optimizer, device, num_classes: int, scheduler=None, use_mixup: bool = True, ema: TrainableEMA | None = None):
    model.train()
    total_loss = 0.0
    correct = 0
    total = 0
    optimizer.zero_grad(set_to_none=True)

    for step, (x, y) in enumerate(loader, 1):
        x = x.to(device, non_blocking=True)
        y = y.to(device, non_blocking=True)
        y_smooth = make_smooth_onehot(y, num_classes, LABEL_SMOOTHING)

        if use_mixup and np.random.random() < MIXUP_PROB:
            lam = float(np.random.beta(MIXUP_ALPHA, MIXUP_ALPHA))
            perm = torch.randperm(len(x), device=device)
            x = lam * x + (1.0 - lam) * x[perm]
            target = lam * y_smooth + (1.0 - lam) * y_smooth[perm]
        else:
            target = y_smooth

        with torch.amp.autocast("cuda", dtype=torch.bfloat16):
            logits = model(x)
            loss = soft_ce_loss(logits.float(), target)
            scaled_loss = loss / float(GRAD_ACCUM)

        scaled_loss.backward()

        if step % GRAD_ACCUM == 0 or step == len(loader):
            torch.nn.utils.clip_grad_norm_(
                [p for p in model.parameters() if p.requires_grad], max_norm=1.0
            )
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
            if scheduler is not None:
                scheduler.step()
            if ema is not None:
                ema.update(model)

        total_loss += float(loss.item()) * len(y)
        correct += int((logits.argmax(dim=1) == y).sum().item())
        total += len(y)

    return total_loss / max(1, total), correct / max(1, total)


@torch.inference_mode()
def evaluate(model: SiglipStyleNet, loader: DataLoader, device: torch.device, tta: bool = False):
    model.eval()
    all_probs, all_y = [], []
    for x, y in loader:
        x = x.to(device, non_blocking=True)
        with torch.amp.autocast("cuda", dtype=torch.bfloat16):
            probs = torch.softmax(model(x).float(), dim=1)
            if tta:
                probs = 0.5 * (probs + torch.softmax(model(torch.flip(x, dims=[3])).float(), dim=1))
        all_probs.append(probs.cpu().numpy())
        all_y.append(y.numpy())
    P = np.vstack(all_probs)
    Y = np.concatenate(all_y)
    p1 = P.argmax(axis=1)
    t3 = np.argsort(-P, axis=1)[:, :3]
    return {
        "top1": float(accuracy_score(Y, p1)),
        "top3": float(np.mean([Y[i] in t3[i] for i in range(len(Y))])),
        "f1": float(f1_score(Y, p1, average="macro")),
    }


def save_checkpoint(model: SiglipStyleNet, out_dir: Path, class_names: list[str], extra: dict) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    model.encoder.save_pretrained(out_dir / OUT_ENC_SUBDIR)
    ck = {
        "backbone": "siglip",
        "image_size": SIGLIP_SIZE,
        "image_mean": SIGLIP_MEAN,
        "image_std": SIGLIP_STD,
        "arch": MLP_ARCH,
        "head_config": {"in_dim": model.embed_dim, "hidden": model.embed_dim, "drop": HEAD_DROP, "l2_norm": True},
        "clip_subdir": OUT_ENC_SUBDIR,
        "class_names": list(class_names),
        "feature": "pooler_output",
        "state_dict": {k: v.detach().cpu() for k, v in model.head.state_dict().items()},
        "tta_flip": True,
        "ensemble_resnet_weight": 0.0,
        "threshold": 0.40,
        **extra,
    }
    torch.save(ck, out_dir / "style_clip_head.pt")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["phase1", "full"], default="full")
    parser.add_argument("--warmup-epochs", type=int, default=WARMUP_EPOCHS)
    parser.add_argument("--ft-epochs", type=int, default=FINETUNE_EPOCHS)
    parser.add_argument("--samples-per-epoch", type=int, default=SAMPLES_PER_EPOCH)
    parser.add_argument("--out-dir", default="")
    args = parser.parse_args()

    os.environ["USE_KERNELS"] = "0"
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    ensure_base_siglip()
    os.environ["HF_HUB_OFFLINE"] = "1"

    t_start = time.time()
    _set_seed(SEED)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.benchmark = True

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    assert device.type == "cuda", "CUDA GPU required!"
    print(
        f"[TRAIN V3 SigLIP-SO400M-384 | mode={args.mode}] GPU: {torch.cuda.get_device_name(0)} | "
        f"IMG_DIR={IMG_DIR} | eff_bs={BATCH_SIZE*GRAD_ACCUM} | workers={NUM_WORKERS}",
        flush=True,
    )

    df = pd.read_csv(SPLITS_CSV)
    class_names = sorted(df["style"].unique().tolist())
    s2i = {s: i for i, s in enumerate(class_names)}
    df["y"] = df["style"].map(s2i).astype(int)

    if args.mode == "phase1":
        tr_df = df[df["split"] == "train"].reset_index(drop=True)
        va_df = df[df["split"] == "val"].reset_index(drop=True)
        out_dir = V2_DIR / (args.out_dir or "models_v3_siglip_phase1")
    else:
        tr_df = df.reset_index(drop=True)
        va_df = None
        out_dir = V2_DIR / (args.out_dir or "models_v3_siglip_full")

    w_tr = compute_smooth_weights(tr_df)
    tr_ds = ArtSiglipDataset(tr_df["idx"].tolist(), tr_df["y"].tolist(), mode="train")
    sampler = WeightedRandomSampler(
        weights=torch.as_tensor(w_tr, dtype=torch.double),
        num_samples=args.samples_per_epoch,
        replacement=True,
    )
    tr_loader = DataLoader(
        tr_ds,
        batch_size=BATCH_SIZE,
        sampler=sampler,
        num_workers=NUM_WORKERS,
        pin_memory=True,
        persistent_workers=True,
        prefetch_factor=2,
        drop_last=True,
    )

    if va_df is not None:
        va_clean_loader = DataLoader(
            ArtSiglipDataset(va_df["idx"].tolist(), va_df["y"].tolist(), mode="eval", img_dir=IMG_DIR),
            batch_size=EVAL_BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS, pin_memory=True, persistent_workers=True,
        )
        va_a4_loader = DataLoader(
            ArtSiglipDataset(va_df["idx"].tolist(), va_df["y"].tolist(), mode="eval", img_dir=VAL_A4_CACHE_DIR),
            batch_size=EVAL_BATCH_SIZE, shuffle=False, num_workers=NUM_WORKERS, pin_memory=True, persistent_workers=True,
        )

    model = SiglipStyleNet(BASE_SIGLIP_DIR, num_classes=len(class_names), drop=HEAD_DROP).to(device)
    best_score = -1.0

    # --- STAGE 1: Head Warmup ---
    print(f"\n=== STAGE 1: Head Warmup ({args.warmup_epochs} epochs, {len(tr_df):,} pool) ===", flush=True)
    model.freeze_all_encoder()
    steps_per_ep = max(1, (len(tr_loader) + GRAD_ACCUM - 1) // GRAD_ACCUM)
    opt1 = torch.optim.AdamW(model.head.parameters(), lr=8e-4, weight_decay=0.05)
    sched1 = torch.optim.lr_scheduler.CosineAnnealingLR(opt1, T_max=args.warmup_epochs * steps_per_ep)

    for ep in range(1, args.warmup_epochs + 1):
        t0 = time.time()
        loss, tr_acc = train_epoch(model, tr_loader, opt1, device, len(class_names), sched1, use_mixup=True)
        if va_df is not None:
            vc = evaluate(model, va_clean_loader, device)
            va = evaluate(model, va_a4_loader, device)
            sc = 0.5 * vc["top1"] + 0.5 * va["top1"]
            mark = ""
            if sc > best_score:
                best_score = sc
                save_checkpoint(model, out_dir, class_names, {"val_top1": vc["top1"], "model_name": "v3_siglip_p1"})
                mark = " *BEST*"
            print(
                f"  [W{ep}] loss={loss:.4f} tr_acc={tr_acc:.3f} | "
                f"val_clean={vc['top1']:.4f} (t3={vc['top3']:.4f}) | "
                f"val_a4={va['top1']:.4f} | {time.time()-t0:.1f}s{mark}",
                flush=True,
            )
        else:
            print(f"  [W{ep}] loss={loss:.4f} tr_acc={tr_acc:.3f} | {time.time()-t0:.1f}s", flush=True)

    # --- STAGE 2: Detailed LLRD Fine-Tuning (last 4 of 27 blocks + MAP pooler + Head) + EMA ---
    print(f"\n=== STAGE 2: LLRD Fine-Tune Last 4/27 Blocks + MAP Pooler + EMA ({args.ft_epochs} epochs) ===", flush=True)
    groups = model.unfreeze_llrd_groups()
    ema = TrainableEMA(model, decay=EMA_DECAY)
    opt2 = torch.optim.AdamW(groups)
    total_steps2 = max(1, args.ft_epochs * steps_per_ep)
    wu_steps = int(0.10 * total_steps2)

    def lr_fn(step: int) -> float:
        if step < wu_steps:
            return float(step + 1) / float(max(1, wu_steps))
        prog = float(step - wu_steps) / float(max(1, total_steps2 - wu_steps))
        return 0.5 * (1.0 + np.cos(np.pi * prog))

    sched2 = torch.optim.lr_scheduler.LambdaLR(opt2, lr_fn)

    for ep in range(1, args.ft_epochs + 1):
        t0 = time.time()
        loss, tr_acc = train_epoch(model, tr_loader, opt2, device, len(class_names), sched2, use_mixup=True, ema=ema)
        if va_df is not None:
            ema.apply_to(model)
            vc = evaluate(model, va_clean_loader, device)
            va = evaluate(model, va_a4_loader, device)
            sc = 0.5 * vc["top1"] + 0.5 * va["top1"]
            mark = ""
            if sc > best_score:
                best_score = sc
                save_checkpoint(model, out_dir, class_names, {"val_top1": vc["top1"], "model_name": f"v3_siglip_FT{ep}"})
                mark = " *BEST*"
            ema.restore(model)
            print(
                f"  [FT{ep:2d}] loss={loss:.4f} tr_acc={tr_acc:.3f} | "
                f"val_clean={vc['top1']:.4f} (t3={vc['top3']:.4f}, f1={vc['f1']:.4f}) | "
                f"val_a4={va['top1']:.4f} (t3={va['top3']:.4f}) | {time.time()-t0:.1f}s{mark}",
                flush=True,
            )
        else:
            print(f"  [FT{ep:2d}] loss={loss:.4f} tr_acc={tr_acc:.3f} | {time.time()-t0:.1f}s", flush=True)

    if args.mode == "full":
        ema.apply_to(model)
        save_checkpoint(
            model,
            out_dir,
            class_names,
            {
                "model_name": "v3_siglip_so400m_384_full",
                "model_label": f"V3 SigLIP-SO400M-384 Full-71k (W{args.warmup_epochs}+FT{args.ft_epochs})",
            },
        )
        print(f"\n[V3 FULL DONE] Saved EMA SigLIP-SO400M-384 model to {out_dir} ({(time.time()-t_start)/60:.1f} min)", flush=True)
    else:
        print(f"\n[V3 PHASE1 DONE] Best val combined={best_score:.4f} saved to {out_dir} ({(time.time()-t_start)/60:.1f} min)", flush=True)


if __name__ == "__main__":
    main()
