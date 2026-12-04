# src/style_model.py (Kişi 1 - Cihan Kudret Malçok)
"""Sanat stili sınıflandırıcı: ImageNet ile önceden eğitilmiş, WikiArt'ın 14 stilinde
ince ayarlanmış ResNet50 (notebooks/02_train_style.ipynb).

Model dosyası: models/style_resnet50.pt (git'e girmez; ortak Drive'daki
artlens/models klasöründen indirip repodaki models/ klasörüne koyun).
Farklı bir yol için ARTLENS_STYLE_MODEL ortam değişkeni kullanılabilir.
"""

import os
from pathlib import Path

import numpy as np
from PIL import Image

# torch/torchvision burada değil, ilk tahminde (_load) içe aktarılır. Böylece torch kurulu
# olmayan bir bilgisayarda da uygulama ve testler açılır; sadece gerçek tahmin torch ister.

MODEL_PATH = Path(
    os.environ.get(
        "ARTLENS_STYLE_MODEL",
        Path(__file__).resolve().parent.parent / "models" / "style_resnet50.pt",
    )
)

# Güven eşiği: en yüksek olasılık bunun altındaysa tahmin "emin değilim" sayılır.
# Val setinde seçildi: eşik üstü tahminler %77 kapsam, %70 doğruluk;
# eşik altı tahminlerde doğruluk %34.
CONFIDENCE_THRESHOLD = 0.4
UNSURE_MESSAGE = "Emin değilim ama en yakın tahminler şunlar:"

_model = None
_class_names = None
_device = None
_transform = None


def _pick_device(torch):
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def _load():
    """Modeli ilk çağrıda bir kez yükler, sonraki çağrılarda hazır olanı kullanır."""
    global _model, _class_names, _device, _transform
    if _model is not None:
        return
    import torch
    from torchvision import models, transforms

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Stil modeli bulunamadı: {MODEL_PATH}. "
            "Drive'daki artlens/models/style_resnet50.pt dosyasını repodaki models/ klasörüne koyun."
        )
    ck = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
    _class_names = list(ck["class_names"])
    model = models.resnet50(weights=None)
    model.fc = torch.nn.Linear(model.fc.in_features, len(_class_names))
    model.load_state_dict(ck["model"])
    _device = _pick_device(torch)
    _model = model.to(_device).eval()
    # Eğitimdeki val/test dönüşümüyle aynı. Veri setindeki görseller 256x256 kare
    # (en-boy oranı sıkıştırılmış) olduğu için gelen görsel de 256x256'ya sıkıştırılır.
    _transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.CenterCrop(224),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])


def predict_style(img):
    """img: RGB, uint8, (H, W, 3) numpy dizisi (preprocess() çıktısı).
    Döner: ilk 3 (stil, olasılık) listesi, olasılığa göre azalan sırada."""
    _load()
    import torch
    pil = Image.fromarray(np.asarray(img, dtype=np.uint8)).convert("RGB")
    x = _transform(pil).unsqueeze(0).to(_device)
    with torch.no_grad():
        probs = torch.softmax(_model(x), dim=1)[0].cpu()
    top_p, top_i = probs.topk(3)
    return [(_class_names[i], float(p)) for p, i in zip(top_p.tolist(), top_i.tolist())]


def is_confident(styles):
    """En yüksek olasılık eşiğin üstündeyse True döner.
    styles: predict_style çıktısı [(stil, olasılık), ...] ya da pipeline'ın
    dönüştürdüğü biçim [{"name": ..., "confidence": ...}, ...]."""
    if not styles:
        return False
    top = styles[0]
    conf = top.get("confidence", 0.0) if isinstance(top, dict) else top[1]
    return float(conf) >= CONFIDENCE_THRESHOLD
