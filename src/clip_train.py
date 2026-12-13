"""ArtLens - CLIP stil modelinin eğitim ve ölçüm yardımcıları (Kişi 1).

notebooks/03_clip_style.ipynb bu fonksiyonları çağırır; mantık burada olduğu için
tests/test_clip_train.py ile Colab'a gitmeden test edilir.

Akış: extract_features (CLIP özellikleri, temiz / yapay foto bozulmalı / A4 / DIP'li)
-> train_head (doğrusal katman, 03 notebook'u) ya da train_mlp_head (MLP, ana model)
-> metrics / sweep_w / pick_best / choose_threshold -> save_head (style_model.py'nin okuduğu
format). notebooks/04_model_secimi_colab.ipynb ana modeli bu fonksiyonlarla seçer.
"""

import numpy as np
import torch
from PIL import Image
from torch.utils.data import DataLoader, Dataset

from src.photo_aug import A4_MODES, KINDS, photo_distort, simulate_a4
from src.preprocess import preprocess
from src.style_head import LINEAR_ARCH, MLP_ARCH, MLPHead
from src.style_model import preprocess_for_clip

DISTORT_MODES = (None, "random", "cycle", "a4")
W_GRID = (0.0, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5)   # R50 ağırlığı taraması
DIP_STEPS = ["white_balance", "clahe"]   # DIP'in renk/kontrast adımları
RESNET_MEAN, RESNET_STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]


def _rng_for(seed, i):
    # Her resim kendi rng'sini alır: sonuç worker sayısından ve sıradan bağımsızdır.
    return np.random.default_rng([seed, i])


def load_image(path, i, distort=None, seed=0, dip=False):
    """Resmi okur, istenirse bozulma ve DIP uygular. Döner: RGB uint8 (H, W, 3)."""
    if distort not in DISTORT_MODES:
        raise ValueError(f"distort {DISTORT_MODES} içinden olmalı, gelen: {distort!r}")
    img = np.asarray(Image.open(path).convert("RGB"), dtype=np.uint8)
    if distort == "a4":
        # A4 seti: resim i'nin seed'i taban + i; çift i low_light, tek i glare_angle
        # (fine-tune hücresinin eval_a4 düzeni: val tabanı 10000, test 20000).
        img = simulate_a4(img, seed=seed + i, mode=A4_MODES[i % 2])
    elif distort is not None:
        rng = _rng_for(seed, i)
        kind = KINDS[i % len(KINDS)] if distort == "cycle" else None
        img = photo_distort(img, rng, kind)
    if dip:
        img = preprocess(img, steps=DIP_STEPS)
    return img


class _ImageSet(Dataset):
    def __init__(self, paths, to_tensor, distort, seed, dip):
        self.paths, self.to_tensor = list(paths), to_tensor
        self.distort, self.seed, self.dip = distort, seed, dip

    def __len__(self):
        return len(self.paths)

    def __getitem__(self, i):
        img = load_image(self.paths[i], i, self.distort, self.seed, self.dip)
        return self.to_tensor(img)


def _clip_tensor(img):
    return preprocess_for_clip(img)[0]


def _resnet_tensor(img):
    """style_model._build_resnet ile aynı yol: 256x256'ya sıkıştır, ortadan 224 kırp."""
    pil = Image.fromarray(img).resize((256, 256), Image.BILINEAR).crop((16, 16, 240, 240))
    x = torch.from_numpy(np.asarray(pil, dtype=np.float32) / 255.0).permute(2, 0, 1)
    return (x - torch.tensor(RESNET_MEAN).view(3, 1, 1)) / torch.tensor(RESNET_STD).view(3, 1, 1)


def _loader(paths, to_tensor, distort, seed, dip, batch_size, num_workers):
    if distort not in DISTORT_MODES:
        raise ValueError(f"distort {DISTORT_MODES} içinden olmalı, gelen: {distort!r}")
    ds = _ImageSet(paths, to_tensor, distort, seed, dip)
    return DataLoader(ds, batch_size=batch_size, shuffle=False, num_workers=num_workers)


def extract_features(paths, encode, batch_size=128, distort=None, seed=0, dip=False,
                     flip=False, num_workers=2):
    """encode: (N, 3, 224, 224) -> (N, 768). Döner: {"feat": (N, 768) float16, L2 normalize}
    ve flip=True ise ayrıca "feat_flip" (yatay çevrilmiş görüntünün özellikleri)."""
    feats, feats_f = [], []
    for x in _loader(paths, _clip_tensor, distort, seed, dip, batch_size, num_workers):
        with torch.no_grad():
            feats.append(torch.nn.functional.normalize(encode(x).float().cpu(), dim=1))
            if flip:
                f = encode(torch.flip(x, dims=[3])).float().cpu()
                feats_f.append(torch.nn.functional.normalize(f, dim=1))
    out = {"feat": torch.cat(feats).numpy().astype(np.float16)}
    if flip:
        out["feat_flip"] = torch.cat(feats_f).numpy().astype(np.float16)
    return out


def resnet_probs(paths, model, batch_size=128, distort=None, seed=0, dip=False, flip=False,
                 num_workers=2, device="cuda"):
    """Eski ResNet50'nin aynı (aynı seed'le aynı bozulmuş) görüntülerdeki olasılıkları.
    Görüntü uygulamadaki gibi 256x256'ya sıkıştırılıp ortadan 224 kırpılır. Döner: {"probs": (N, 14)} (+ "probs_flip")."""
    model = model.to(device).eval()
    ps, pf = [], []
    for x in _loader(paths, _resnet_tensor, distort, seed, dip, batch_size, num_workers):
        x = x.to(device)
        with torch.no_grad():
            ps.append(torch.softmax(model(x).float(), 1).cpu())
            if flip:
                pf.append(torch.softmax(model(torch.flip(x, dims=[3])).float(), 1).cpu())
    out = {"probs": torch.cat(ps).numpy()}
    if flip:
        out["probs_flip"] = torch.cat(pf).numpy()
    return out


def train_head(Xtr, ytr, Xva, yva, lrs=(1e-3, 3e-3), weight_decays=(0.0, 1e-4, 1e-3, 1e-2),
               epochs=100, batch_size=4096, label_smoothing=0.1, eval_every=5, device="cuda",
               seed=42):
    """Doğrusal katmanı ayar ızgarasında eğitir; her ayarın en iyi epoch'unu val top-1 ile seçer.
    Döner: (en iyi nn.Linear (CPU'da), [{"lr", "wd", "epoch", "val_top1"}, ...])."""
    Xtr_t = torch.as_tensor(np.asarray(Xtr, np.float32), device=device)
    ytr_t = torch.tensor(np.array(ytr), dtype=torch.long, device=device)
    Xva_t = torch.as_tensor(np.asarray(Xva, np.float32), device=device)
    yva_t = torch.tensor(np.array(yva), dtype=torch.long, device=device)
    n_cls = int(max(ytr_t.max(), yva_t.max()).item()) + 1
    best_head, best_acc, grid = None, -1.0, []
    for lr in lrs:
        for wd in weight_decays:
            g = torch.Generator(device="cpu").manual_seed(seed)
            head = torch.nn.Linear(Xtr_t.shape[1], n_cls).to(device)
            opt = torch.optim.AdamW(head.parameters(), lr=lr, weight_decay=wd)
            run_best, run_nll, run_ep, run_state = -1.0, float("inf"), 0, None
            for ep in range(1, epochs + 1):
                head.train()
                perm = torch.randperm(len(ytr_t), generator=g).to(device)
                for s in range(0, len(perm), batch_size):
                    idx = perm[s:s + batch_size]
                    # Normalize özelliklerin boyu 1 olduğu için logit'ler başta çok küçük;
                    # 10 ile çarpmak öğrenmeyi hızlandırır. Aynı ölçek kaydedilen ağırlığa katılır.
                    loss = torch.nn.functional.cross_entropy(
                        head(10 * Xtr_t[idx]), ytr_t[idx], label_smoothing=label_smoothing)
                    opt.zero_grad()
                    loss.backward()
                    opt.step()
                if ep % eval_every == 0 or ep == epochs:
                    head.eval()
                    with torch.no_grad():
                        logits = head(10 * Xva_t)
                        acc = (logits.argmax(1) == yva_t).float().mean().item()
                        nll = torch.nn.functional.cross_entropy(logits, yva_t).item()
                    # Eşit doğrulukta düşük val kaybı kazanır: yoksa erken, az eğitilmiş ve
                    # güveni düşük bir katman seçilir; güven eşiği de anlamsızlaşır.
                    if acc > run_best or (acc == run_best and nll < run_nll):
                        run_best, run_nll, run_ep = acc, nll, ep
                        run_state = {k: v.detach().clone() for k, v in head.state_dict().items()}
            grid.append({"lr": lr, "wd": wd, "epoch": run_ep, "val_top1": run_best})
            if run_best > best_acc:
                best_acc, best_head = run_best, _fold_scale(run_state, Xtr_t.shape[1], n_cls)
    return best_head, grid


def _fold_scale(state, dim, n_cls):
    """Eğitimdeki x10 ölçeğini ağırlığa katar: style_model.py katmanı normalize özelliğe
    doğrudan uygular."""
    head = torch.nn.Linear(dim, n_cls)
    head.load_state_dict({"weight": state["weight"].cpu() * 10, "bias": state["bias"].cpu()})
    return head.eval()


def head_probs(head, X):
    """Döner: (N, C) softmax olasılıkları (numpy)."""
    head = head.cpu().eval()
    with torch.no_grad():
        return torch.softmax(head(torch.as_tensor(np.asarray(X, np.float32))), 1).numpy()


def metrics(probs, y):
    """Döner: {"top1", "top3", "f1"} (f1 = macro F1)."""
    from sklearn.metrics import f1_score

    probs, y = np.asarray(probs), np.asarray(y)
    pred = probs.argmax(1)
    top3 = np.argsort(-probs, axis=1)[:, :3]
    return {"top1": float((pred == y).mean()),
            "top3": float((top3 == y[:, None]).any(1).mean()),
            "f1": float(f1_score(y, pred, average="macro"))}


def choose_threshold(probs, y, candidates=(0.3, 0.4, 0.5, 0.6, 0.7), target=0.80):
    """Eminken (güven >= eşik) doğruluğu target'a ulaşan EN DÜŞÜK eşik.
    Hiçbiri ulaşmıyorsa en yüksek aday döner."""
    probs, y = np.asarray(probs), np.asarray(y)
    conf, pred = probs.max(1), probs.argmax(1)
    for t in sorted(candidates):
        k = conf >= t
        if k.any() and (pred[k] == y[k]).mean() >= target:
            return t
    return max(candidates)


def keep_addon(base_top1, new_top1, min_gain=0.005):
    """Eklenti (TTA, ensemble) ancak val top-1'i en az 0,5 puan artırıyorsa tutulur.
    (1e-9 payı: tam 0,5 puanlık kazanç ondalık hatası yüzünden elenmesin.)"""
    return new_top1 - base_top1 >= min_gain - 1e-9


def save_head(path, head, class_names, tta, w, threshold, val_top1, arch=LINEAR_ARCH,
              head_config=None, clip_subdir="clip_vitl14", extra=None):
    """style_model.py'nin okuduğu checkpoint formatında kaydeder.
    arch: "clip_vitl14_linear" ya da "mlp"; clip_subdir: models/ altındaki CLIP klasörü;
    extra: sonuç dosyasında da görünen ek metrikler (val/test top-1 vb.)."""
    ck = {"arch": arch, "head_config": dict(head_config or {}), "clip_subdir": clip_subdir,
          "class_names": list(class_names), "feature": "image_embeds",
          "state_dict": head.cpu().state_dict(), "tta_flip": bool(tta),
          "ensemble_resnet_weight": float(w), "threshold": float(threshold),
          "val_top1": float(val_top1)}
    ck.update(extra or {})
    torch.save(ck, path)


def combine_probs(clip_p, clip_pf, res_p, res_pf, tta, w):
    """style_model.predict_style ile aynı birleştirme: TTA ise flip ortalaması (iki modelde de),
    w > 0 ise (1 - w) * CLIP + w * ResNet50. res_p/res_pf w == 0 iken None olabilir."""
    clip = (clip_p + clip_pf) / 2 if tta else clip_p
    if w <= 0:
        return clip
    res = (res_p + res_pf) / 2 if tta else res_p
    return (1 - w) * clip + w * res


# --- MLP head (ana model) ---

def train_mlp_head(Xtr, ytr, Xsel, ysel, hidden=768, drop=0.4, lr=5e-4, wd=0.05, ls=0.1,
                   epochs=35, batch_size=512, seed=42, device="cuda"):
    """MLP head'i eğitir (03 notebook'unun 14. hücresindeki kazanan ayar). Her epoch sonunda
    seçim setinde (val bozuk) top-1 ölçülür, en iyi epoch'un ağırlıkları döner.
    Döner: (MLPHead (CPU, eval), en iyi seçim top-1)."""
    import copy

    from torch.utils.data import TensorDataset

    torch.manual_seed(seed)
    Xtr_t = torch.from_numpy(np.asarray(Xtr, np.float32))
    ytr_t = torch.from_numpy(np.asarray(ytr, np.int64))
    dl = DataLoader(TensorDataset(Xtr_t, ytr_t), batch_size=batch_size, shuffle=True)
    n_cls = int(max(ytr_t.max().item(), int(np.max(ysel)))) + 1
    model = MLPHead(Xtr_t.shape[1], hidden, n_cls, drop, True).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=wd)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
    crit = torch.nn.CrossEntropyLoss(label_smoothing=ls)
    ysel = np.asarray(ysel)
    best, best_state = -1.0, None
    for _ in range(epochs):
        model.train()
        for xb, yb in dl:
            xb, yb = xb.to(device), yb.to(device)
            opt.zero_grad()
            crit(model(xb), yb).backward()
            opt.step()
        sched.step()
        acc = float((mlp_probs(model, Xsel, device).argmax(1) == ysel).mean())
        if acc > best:
            best, best_state = acc, copy.deepcopy(model.state_dict())
    model.load_state_dict(best_state)
    return model.cpu().eval(), best


def mlp_probs(head, X, device=None, batch_size=2048):
    """Döner: (N, C) softmax olasılıkları (numpy). device verilmezse head'in cihazı."""
    head.eval()
    if device is None:
        device = next(head.parameters()).device
    X = np.asarray(X, np.float32)
    out = []
    with torch.no_grad():
        for i in range(0, len(X), batch_size):
            xb = torch.from_numpy(X[i:i + batch_size]).to(device)
            out.append(torch.softmax(head(xb), dim=-1).cpu().numpy())
    return np.concatenate(out)


def mlp_config(head):
    """Checkpoint'e yazılacak head_config (style_head.build_head ile aynı anahtarlar)."""
    return {"in_dim": head.net[0].normalized_shape[0], "hidden": head.net[1].out_features,
            "drop": float(head.net[3].p), "l2_norm": bool(head.l2_norm)}


def sweep_w(clip_p, res_p, y, ws=W_GRID):
    """clip_p / res_p: {"clean", "dist", "a4"} -> (N, C) olasılık (aynı val resimleri).
    res_p None ise sadece w=0. Döner: her w için {"w", "clean", "dist", "a4"} top-1."""
    y = np.asarray(y)
    rows = []
    for w in (ws if res_p is not None else (0.0,)):
        row = {"w": float(w)}
        for k in ("clean", "dist", "a4"):
            p = combine_probs(clip_p[k], None, None if res_p is None else res_p[k], None,
                              tta=False, w=w)
            row[k] = float((np.asarray(p).argmax(1) == y).mean())
        rows.append(row)
    return rows


def pick_best(cands, min_gain=0.005):
    """cands: {aday adı: sweep_w satırları}. Her adayda w > 0 ancak o adayın w=0 A4
    top-1'inden en az min_gain fazlaysa geçerli (projenin eklenti kuralı). Geçerli satırlar
    arasından en yüksek A4 top-1, eşitlikte en yüksek temiz top-1 seçilir.
    Döner: {"name", "w", "clean", "dist", "a4"}."""
    valid = []
    for name, rows in cands.items():
        base = next(r for r in rows if r["w"] == 0.0)
        for r in rows:
            if r["w"] == 0.0 or keep_addon(base["a4"], r["a4"], min_gain):
                valid.append({"name": name, **r})
    return max(valid, key=lambda r: (r["a4"], r["clean"]))


# --- Notebook yardımcıları (yarıda kalan çalıştırmadan sonra baştan çalıştırmak güvenli olsun) ---

CLIP_WEIGHT_FILES = ("model.safetensors", "pytorch_model.bin")


def cached_npz(path, fn):
    """path (.npz) varsa okur; yoksa fn()'in döndürdüğü diziler sözlüğünü önce geçici dosyaya
    yazar, sonra yerine taşır. Yazma yarıda kesilirse bozuk önbellek kalmaz."""
    import os

    path = str(path)
    if os.path.exists(path):
        return dict(np.load(path))
    out = fn()
    tmp = path[:-4] + ".tmp.npz"
    try:
        np.savez(tmp, **out)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return out


def _clip_dir_complete(d):
    import os

    return os.path.exists(os.path.join(d, "config.json")) and any(
        os.path.exists(os.path.join(d, f)) for f in CLIP_WEIGHT_FILES)


def copy_clip_dir(src, dst):
    """CLIP klasörünü (save_pretrained) kopyalar. Hedef tamsa (config + ağırlık) dokunmaz ve
    False döner; değilse önce <dst>.partial'a kopyalayıp sonra yerine koyar, True döner."""
    import os
    import shutil

    src, dst = str(src), str(dst)
    if _clip_dir_complete(dst):
        return False
    if not _clip_dir_complete(src):
        raise FileNotFoundError(f"Kaynak CLIP klasörü eksik: {src}")
    tmp = dst + ".partial"
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.copytree(src, tmp)
    shutil.rmtree(dst, ignore_errors=True)
    os.replace(tmp, dst)
    return True
