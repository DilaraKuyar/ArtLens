# src/style_model.py (Kişi 1 - Cihan Kudret Malçok)
"""Sanat stili sınıflandırıcı: CLIP ViT-L/14 görüntü kodlayıcısı + WikiArt'ın 14 stilinde
eğitilmiş karar katmanı (head) + isteğe bağlı eski ResNet50 ile ağırlıklı ortalama.
Ana model notebooks/04_model_secimi_colab.ipynb ile seçilir ve kaydedilir.

Model dosyaları (git'e girmez; ortak Drive'daki artlens/models klasöründen indirip
repodaki models/ klasörüne koyun):
    models/style_clip_head.pt    head + ayarlar (mimari, CLIP klasörü, eşik, TTA, ensemble)
    models/<clip_subdir>/        checkpoint'in gösterdiği CLIP klasörü (save_pretrained,
                                 ~1,2 GB): donuk model için clip_vitl14/, fine-tune
                                 kazandıysa clip_vitl14_ft/
    models/style_resnet50.pt     yalnızca ensemble açıksa (ensemble_resnet_weight > 0) gerekir
Head mimarileri src/style_head.py'de: "mlp" (ana model) ya da "clip_vitl14_linear" (ilk model).
Model internetten İNDİRİLMEZ (sunum günü internet olmasa da çalışsın diye).
Farklı bir klasör için ARTLENS_STYLE_MODEL_DIR ortam değişkeni kullanılabilir.
"""

import os
from pathlib import Path

import numpy as np
from PIL import Image

# torch/transformers burada değil, ilk tahminde (_load) içe aktarılır. Böylece torch kurulu
# olmayan bir bilgisayarda da uygulama ve testler açılır; sadece gerçek tahmin torch ister.

MODEL_DIR = Path(os.environ.get(
    "ARTLENS_STYLE_MODEL_DIR", Path(__file__).resolve().parent.parent / "models"))
CLIP_SUBDIR = "clip_vitl14"
HEAD_FILE = "style_clip_head.pt"
RESNET_FILE = "style_resnet50.pt"

# Güven eşiği: en yüksek olasılık bunun altındaysa tahmin "emin değilim" sayılır.
# Gerçek değer val setinde seçilir ve checkpoint'ten okunur; bu sadece varsayılan.
CONFIDENCE_THRESHOLD = 0.4
UNSURE_MESSAGE = "Emin değilim ama en yakın tahminler şunlar:"

CLIP_MEAN = [0.48145466, 0.4578275, 0.40821073]
CLIP_STD = [0.26862954, 0.26130258, 0.27577711]
CLIP_SIZE = 224

_state = None   # ilk tahminde dolar: encoder, head, class_names, tta, w, resnet


class ModelLoadError(FileNotFoundError):
    """Model dosyası var ama okunamıyor (bozuk, yarım ya da mimariyle uyuşmuyor).
    FileNotFoundError'dan türer: pipeline bunu da yakalar, uygulama çökmez, uyarı gösterir."""


def _missing(path, clip_subdir=CLIP_SUBDIR):
    return FileNotFoundError(
        f"Stil modeli dosyası bulunamadı: {path}. Drive'daki artlens/models klasöründeki "
        f"{HEAD_FILE}, {clip_subdir}/ (ve ensemble açıksa {RESNET_FILE}) dosyalarını repodaki "
        "models/ klasörüne koyun.")


def _pick_device(torch):
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def _build_encoder(clip_dir, backbone="clip"):
    """Görüntü kodlayıcısını (CLIP veya SigLIP) yerel klasörden yükler."""
    import torch

    device = _pick_device(torch)
    if backbone == "siglip":
        from transformers import SiglipVisionModel

        model = SiglipVisionModel.from_pretrained(clip_dir, local_files_only=True, use_kernels=False)
        model = model.to(device).eval()

        def encode(x):
            with torch.no_grad():
                return model(pixel_values=x.to(device)).pooler_output.float().cpu()
        return encode

    from transformers import CLIPVisionModelWithProjection

    model = CLIPVisionModelWithProjection.from_pretrained(clip_dir, local_files_only=True)
    model = model.to(device).eval()

    def encode(x):
        with torch.no_grad():
            return model(pixel_values=x.to(device)).image_embeds.float().cpu()
    return encode


def _build_resnet(path):
    """Eski ResNet50 stil modelini yükler. Döner: img -> (14,) olasılık tensörü."""
    import torch
    from torchvision import models, transforms

    ck = torch.load(path, map_location="cpu", weights_only=True)
    model = models.resnet50(weights=None)
    model.fc = torch.nn.Linear(model.fc.in_features, len(ck["class_names"]))
    model.load_state_dict(ck["model"])
    model.eval()
    tf = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])

    def probs(img):
        x = tf(Image.fromarray(img)).unsqueeze(0)
        with torch.no_grad():
            return torch.softmax(model(x), dim=1)[0]
    return probs


def _load():
    """Modeli ilk çağrıda bir kez yükler, sonraki çağrılarda hazır olanı kullanır."""
    global _state, CONFIDENCE_THRESHOLD
    if _state is not None:
        return _state
    import torch

    from src.style_head import build_head

    head_path = MODEL_DIR / HEAD_FILE
    if not head_path.exists():
        raise _missing(head_path)
    try:
        ck = torch.load(head_path, map_location="cpu", weights_only=True)
        head = build_head(ck.get("arch"), len(ck["class_names"]), ck.get("head_config"))
        head.load_state_dict(ck["state_dict"])
    except Exception as exc:
        raise ModelLoadError(
            f"Stil modeli dosyası bozuk ya da uyumsuz: {head_path} ({type(exc).__name__}: {exc}). "
            f"Drive'daki artlens/models/{HEAD_FILE} dosyasını yeniden indirin.") from exc
    head.eval()
    clip_subdir = ck.get("clip_subdir", CLIP_SUBDIR)
    clip_dir = MODEL_DIR / clip_subdir
    if not clip_dir.exists():
        raise _missing(clip_dir, clip_subdir)

    w = float(ck.get("ensemble_resnet_weight", 0.0))
    resnet = None
    if w > 0:
        resnet_path = MODEL_DIR / RESNET_FILE
        if not resnet_path.exists():
            raise _missing(resnet_path)
        resnet = _build_resnet(resnet_path)

    CONFIDENCE_THRESHOLD = float(ck.get("threshold", CONFIDENCE_THRESHOLD))
    backbone = ck.get("backbone", "clip")
    try:
        encoder = _build_encoder(clip_dir) if backbone == "clip" else _build_encoder(clip_dir, backbone=backbone)
    except OSError as exc:      # klasör var ama ağırlık dosyası eksik/bozuk (yarım kopya)
        raise ModelLoadError(
            f"CLIP klasörü eksik ya da bozuk: {clip_dir} ({exc}). Drive'daki artlens/models/"
            f"{clip_subdir}/ klasörünü yeniden indirin.") from exc
    _state = {"encoder": encoder, "head": head,
              "class_names": list(ck["class_names"]), "tta": bool(ck.get("tta_flip", False)),
              "w": w, "resnet": resnet,
              "image_size": int(ck.get("image_size", CLIP_SIZE)),
              "image_mean": list(ck.get("image_mean", CLIP_MEAN)),
              "image_std": list(ck.get("image_std", CLIP_STD))}
    return _state


def preprocess_for_clip(img, size=CLIP_SIZE, mean=CLIP_MEAN, std=CLIP_STD):
    """RGB uint8 (H, W, 3) -> (1, 3, size, size) float32 tensör.
    Veri setindeki görseller kareye sıkıştırılmış olduğu için gelen görsel de kareye
    sıkıştırılır (kırpılmaz); eğitimdeki özellik çıkarma ile birebir aynı."""
    import torch

    pil = Image.fromarray(np.asarray(img, dtype=np.uint8)).convert("RGB")
    pil = pil.resize((size, size), Image.BICUBIC)
    x = torch.from_numpy(np.asarray(pil, dtype=np.float32) / 255.0).permute(2, 0, 1)
    mean_t = torch.tensor(mean).view(3, 1, 1)
    std_t = torch.tensor(std).view(3, 1, 1)
    return ((x - mean_t) / std_t).unsqueeze(0)


def _clip_probs(state, img):
    import torch

    x = preprocess_for_clip(
        img,
        size=state.get("image_size", CLIP_SIZE),
        mean=state.get("image_mean", CLIP_MEAN),
        std=state.get("image_std", CLIP_STD),
    )
    if state["tta"]:
        x = torch.cat([x, torch.flip(x, dims=[3])])
    feats = torch.nn.functional.normalize(state["encoder"](x).float(), dim=1)
    with torch.no_grad():
        return torch.softmax(state["head"](feats), dim=1).mean(dim=0)


def predict_style(img):
    """img: RGB, uint8, (H, W, 3) numpy dizisi (preprocess() çıktısı).
    Döner: ilk 3 (stil, olasılık) listesi, olasılığa göre azalan sırada."""
    state = _load()
    img = np.ascontiguousarray(np.asarray(img, dtype=np.uint8))
    probs = _clip_probs(state, img)
    if state["resnet"] is not None:
        r = state["resnet"](img)
        if state["tta"]:
            r = (r + state["resnet"](np.ascontiguousarray(img[:, ::-1]))) / 2
        probs = (1 - state["w"]) * probs + state["w"] * r
    top_p, top_i = probs.topk(3)
    names = state["class_names"]
    return [(names[i], float(p)) for p, i in zip(top_p.tolist(), top_i.tolist())]


def is_confident(styles):
    """En yüksek olasılık eşiğin üstündeyse True döner.
    styles: predict_style çıktısı [(stil, olasılık), ...] ya da pipeline'ın
    dönüştürdüğü biçim [{"name": ..., "confidence": ...}, ...]."""
    if not styles:
        return False
    top = styles[0]
    conf = top.get("confidence", 0.0) if isinstance(top, dict) else top[1]
    return float(conf) >= CONFIDENCE_THRESHOLD
