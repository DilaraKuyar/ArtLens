"""ArtLens - Tablo eşleştirme ve ResNet50 özellik indeksi (Kişi 3).

Fonksiyonlar arasında görüntü her zaman RGB, uint8, (H, W, 3) olarak dolaşır.

Tablo eşleştirme (ResNet50 özellik indeksi):
    - Fine-tune edilmemiş, ImageNet ağırlıklı ResNet50'nin 2048 boyutlu avgpool çıktısı.
    - L2-normalize edilip float16 olarak models/features.npy dosyasına kaydedilir.
    - models/feature_ids.npy her satırın metadata.csv'deki idx değerini tutar (zorunlu:
      indeks 28.5k'lık alt kümeden oluştuğu için satır numarası idx ile aynı değildir).
    - Arama saf NumPy cosine benzerliği (parçalı float32 çarpım) ile yapılır.

Klasik özellik çıkarımı (HSV + LBP + GLCM) ve SVM taban modeli src/classical.py
modülüne ayrılmıştır; böylece arayüz yalnızca find_match için scikit-image veya
scikit-learn yüklemek zorunda kalmaz.
"""

import os
from pathlib import Path

import numpy as np
from PIL import Image

# ResNet50 özellik indeksi varsayılan yolları (models/ git'e girmez; ortak Drive'dan indirilir)
_MODELS_DIR = Path(__file__).resolve().parent.parent / "models"
DEFAULT_FEATURES_PATH = Path(
    os.environ.get("ARTLENS_FEATURES_PATH", _MODELS_DIR / "features.npy")
)
DEFAULT_FEATURE_IDS_PATH = Path(
    os.environ.get("ARTLENS_FEATURE_IDS_PATH", _MODELS_DIR / "feature_ids.npy")
)
RESNET_EMBEDDING_DIM = 2048
SEARCH_CHUNK_SIZE = 16384

# Lazy-loaded önbellekler (torch kurulu olmayan ortamda da import ve testler çalışsın diye)
_resnet_model = None
_resnet_device = None
_resnet_transform = None
_INDEX_CACHE: dict[tuple[Path, Path], tuple[np.ndarray, np.ndarray]] = {}


def _pick_device(torch_module):
    if torch_module.cuda.is_available():
        return torch_module.device("cuda")
    if hasattr(torch_module.backends, "mps") and torch_module.backends.mps.is_available():
        return torch_module.device("mps")
    return torch_module.device("cpu")


def build_transform():
    """İndeksteki görsellerle aynı ön işleme.

    Veri setindeki görseller 256x256 kare (en-boy oranı sıkıştırılmış) olduğu için sorgu
    fotoğrafı da önce 256x256'ya sıkıştırılır (style_model.py ile aynı). Resize(256) +
    CenterCrop kullanılsaydı kare olmayan fotoğrafların kenarları kesilir, indeksteki
    sıkıştırılmış tam tabloyla aynı görünmezdi. Veri setindeki kare görsellerde bu
    dönüşüm Resize(256) ile birebir aynıdır, bu yüzden indeksi yeniden üretmek gerekmez.
    """
    from torchvision import transforms

    return transforms.Compose(
        [
            transforms.Resize((256, 256)),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ]
    )


def _load_resnet_extractor():
    """ImageNet ağırlıklı, fine-tune edilmemiş ResNet50 özellik çıkarıcıyı ilk çağrıda yükler."""
    global _resnet_model, _resnet_device, _resnet_transform
    if _resnet_model is not None:
        return _resnet_model, _resnet_device, _resnet_transform

    import torch
    from torchvision import models

    weights = models.ResNet50_Weights.DEFAULT
    model = models.resnet50(weights=weights)
    model.fc = torch.nn.Identity()  # avgpool sonrası 2048 boyutlu vektör

    device = _pick_device(torch)
    model = model.to(device).eval()

    transform = build_transform()

    _resnet_model = model
    _resnet_device = device
    _resnet_transform = transform
    return _resnet_model, _resnet_device, _resnet_transform


def l2_normalize(vectors: np.ndarray, eps: float = 1e-12) -> np.ndarray:
    """1B veya 2B vektörleri satır bazında L2-normalize eder (float32 döner)."""
    arr = np.asarray(vectors, dtype=np.float32)
    if arr.ndim == 1:
        norm = float(np.linalg.norm(arr))
        return arr / max(norm, eps)
    if arr.ndim == 2:
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        norms = np.maximum(norms, eps)
        return arr / norms
    raise ValueError(f"Expected 1D or 2D array, got shape {arr.shape}")


def extract_resnet_feature(img: np.ndarray) -> np.ndarray:
    """RGB uint8 (H, W, 3) görüntüden L2-normalize 2048 boyutlu ResNet50 vektörü çıkarır.

    Döner: (2048,) float32 birim vektör.
    """
    model, device, transform = _load_resnet_extractor()
    import torch

    pil = Image.fromarray(np.asarray(img, dtype=np.uint8)).convert("RGB")
    tensor = transform(pil).unsqueeze(0).to(device)
    with torch.inference_mode():
        feat = model(tensor)[0].detach().cpu().numpy().astype(np.float32)
    return l2_normalize(feat)


def clear_feature_index_cache() -> None:
    """Bellekte önbelleklenmiş özellik indekslerini temizler."""
    _INDEX_CACHE.clear()


def _resolve_features_path(features_path: Path | str | None) -> Path:
    if features_path is not None:
        return Path(features_path).resolve()
    env_val = os.environ.get("ARTLENS_FEATURES_PATH")
    if env_val:
        return Path(env_val).resolve()
    return Path(DEFAULT_FEATURES_PATH).resolve()


def _resolve_ids_path(
    features_path: Path | str | None,
    resolved_feat_path: Path,
    ids_path: Path | str | None,
) -> Path:
    if ids_path is not None:
        return Path(ids_path).resolve()
    if features_path is None:
        env_val = os.environ.get("ARTLENS_FEATURE_IDS_PATH")
        return Path(env_val).resolve() if env_val else Path(DEFAULT_FEATURE_IDS_PATH).resolve()
    return resolved_feat_path.parent / "feature_ids.npy"


def load_feature_index(
    features_path: Path | str | None = None,
    ids_path: Path | str | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Kaydedilmiş özellik indeksini (features.npy ve feature_ids.npy) yükler.

    Bellek tasarrufu için matris float16 olarak tutulur.
    """
    feat_path = _resolve_features_path(features_path)
    resolved_ids_path = _resolve_ids_path(features_path, feat_path, ids_path)

    cache_key = (feat_path, resolved_ids_path)
    if cache_key in _INDEX_CACHE:
        return _INDEX_CACHE[cache_key]

    if not feat_path.exists():
        raise FileNotFoundError(
            f"Özellik indeksi bulunamadı: {feat_path}. "
            "Ortak Drive'daki artlens/models/features.npy (ve feature_ids.npy) "
            "dosyalarını repodaki models/ klasörüne koyun."
        )

    features = np.load(feat_path)
    if features.ndim != 2 or features.shape[0] == 0:
        raise ValueError(
            f"Geçersiz özellik matrisi boyutu: {features.shape}. (N, D) bekleniyordu."
        )

    # Satır numarası veri setindeki idx ile aynı olmadığı için ID dosyası zorunlu;
    # yoksa kart sessizce yanlış tabloyu gösterirdi.
    if not resolved_ids_path.exists():
        raise FileNotFoundError(
            f"Özellik ID dosyası bulunamadı: {resolved_ids_path}. "
            "Ortak Drive'daki artlens/models/feature_ids.npy dosyasını features.npy'nin "
            "yanına koyun."
        )
    feature_ids = np.asarray(np.load(resolved_ids_path), dtype=np.int64).ravel()
    if len(feature_ids) != features.shape[0]:
        raise ValueError(
            f"feature_ids uzunluğu ({len(feature_ids)}) ile "
            f"features satır sayısı ({features.shape[0]}) uyuşmuyor."
        )

    _INDEX_CACHE[cache_key] = (features, feature_ids)
    return features, feature_ids


def search_nearest(
    query_vec: np.ndarray,
    features: np.ndarray,
    feature_ids: np.ndarray | None = None,
    top_k: int = 1,
    chunk_size: int = SEARCH_CHUNK_SIZE,
) -> list[tuple[int, float]]:
    """L2-normalize sorgu vektörü ile indeks arasında en yakın top_k komşuyu bulur.

    İndeks float16 olsa bile iç çarpım parçalı float32 ile hesaplanır; böylece hem
    sayısal doğruluk korunur hem de büyük indekslerde (100k+) RAM artışı sınırlı kalır.

    Döner: [(veri_seti_idx, cosine_benzerlik), ...] azalan skor sırasıyla.
    """
    if top_k <= 0:
        return []
    n_items = features.shape[0]
    if n_items == 0:
        return []
    k = min(int(top_k), n_items)

    q = l2_normalize(query_vec)
    if q.shape[0] != features.shape[1]:
        raise ValueError(
            f"Sorgu boyutu ({q.shape[0]}) ile indeks boyutu ({features.shape[1]}) uyuşmuyor."
        )

    scores = np.empty(n_items, dtype=np.float32)
    step = max(1, int(chunk_size))
    for start in range(0, n_items, step):
        end = min(start + step, n_items)
        chunk = np.asarray(features[start:end], dtype=np.float32)
        scores[start:end] = chunk @ q

    if k == 1:
        best_pos = int(np.argmax(scores))
        top_positions = np.array([best_pos], dtype=np.int64)
    elif k == n_items:
        top_positions = np.argsort(scores)[::-1]
    else:
        part = np.argpartition(scores, -k)[-k:]
        top_positions = part[np.argsort(scores[part])[::-1]]

    results: list[tuple[int, float]] = []
    for pos in top_positions:
        row_pos = int(pos)
        dataset_idx = int(feature_ids[row_pos]) if feature_ids is not None else row_pos
        sim = float(np.clip(scores[row_pos], 0.0, 1.0))
        results.append((dataset_idx, sim))
    return results


def find_top_k(
    img: np.ndarray,
    k: int = 50,
    features_path: Path | str | None = None,
    ids_path: Path | str | None = None,
) -> list[tuple[int, float]]:
    """RGB uint8 görüntü için ResNet50 indeksindeki en benzer ilk k tabloyu döner.

    Cuma günkü SIFT/ORB yeniden sıralaması bu fonksiyonun döndürdüğü ilk 50 aday
    üzerinde çalışır.
    """
    features, feature_ids = load_feature_index(
        features_path=features_path,
        ids_path=ids_path,
    )
    query_vec = extract_resnet_feature(img)
    return search_nearest(query_vec, features, feature_ids=feature_ids, top_k=k)


def find_match(img):
    """Yüklenen görüntünün veri setindeki en benzer tablosunu bulur.

    img: RGB, uint8, (H, W, 3) düzeltilmiş tablo görüntüsü.
    Döner: (veri setindeki satır indeksi, benzerlik skoru 0-1).
    """
    matches = find_top_k(img, k=1)
    if not matches:
        return None, 0.0
    return matches[0]