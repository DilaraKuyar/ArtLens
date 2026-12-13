"""ArtLens - Klasik özellik çıkarımı ve SVM taban modeli (Kişi 3).

Fonksiyonlar arasında görüntü her zaman RGB, uint8, (H, W, 3) olarak dolaşır.
OpenCV dönüşümleri yalnızca RGB sürümleriyle yapılır (COLOR_RGB2HSV, COLOR_RGB2GRAY).

Klasik özellik vektörü (SVM taban modeli için):
    - HSV renk histogramı : 16 + 8 + 8 = 32 boyut
    - LBP doku histogramı : n_points + 2 = 18 boyut (Ojala et al., 2002, uniform)
    - GLCM doku özellikleri: 6 özellik × 3 mesafe = 18 boyut (Haralick et al., 1973)
    Toplam: 68 boyutlu float32 vektör.
"""

import cv2  # RGB→HSV, RGB→Gray, histogram ve yeniden boyutlandırma
import numpy as np
from skimage.feature import graycomatrix, graycoprops, local_binary_pattern
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

FEATURE_IMG_SIZE = (256, 256)  # büyük ve küçük tablolarda LBP/GLCM mesafeleri aynı ölçekte olsun diye
HSV_BINS = (16, 8, 8)  # HSV: renk tonu - doygunluk - parlaklık

LBP_RADIUS = 2           # Her pikselin etrafında 2 piksel yarıçaplı çemberde 16 komşuya bakılır.
LBP_N_POINTS = 16        # "uniform" modu sadece anlamlı doku desenlerini
LBP_METHOD = "uniform"   # (kenar, köşe, düz alan) tutar, gürültüyü tek kutuda toplar → 16 + 2 = 18 kutu.

GLCM_DISTANCES = (1, 2, 4)
GLCM_ANGLES = (0.0, np.pi / 4, np.pi / 2, 3 * np.pi / 4)
GLCM_LEVELS = 32
GLCM_PROPS = ("contrast", "dissimilarity", "homogeneity", "energy", "correlation", "ASM")


def extract_hsv_hist(img, bins=HSV_BINS):
    """RGB görüntüden normalize edilmiş 1B HSV renk histogramı çıkarır.

    OpenCV HSV aralıkları: H in [0, 180), S in [0, 256), V in [0, 256).
    Her kanal kendi içinde L1-normalize edilir (çözünürlükten bağımsız).
    Döner: (sum(bins),) float32 vektör (varsayılan: 32 boyut).
    """
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    ranges = ((0, 180), (0, 256), (0, 256))
    hists = []
    for ch, n_bins, rng in zip(range(3), bins, ranges):
        h = cv2.calcHist([hsv], [ch], None, [n_bins], list(rng)).ravel().astype(np.float32)
        h /= h.sum() + 1e-7
        hists.append(h)
    return np.concatenate(hists)


def extract_lbp(img, radius=LBP_RADIUS, n_points=LBP_N_POINTS, method=LBP_METHOD):
    """RGB görüntüden uniform Local Binary Pattern (LBP) doku histogramı çıkarır.

    Döner: (n_points + 2,) float32 vektör (varsayılan: 18 boyut).
    """
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    lbp = local_binary_pattern(gray, P=n_points, R=radius, method=method)
    n_bins = n_points + 2 if method == "uniform" else int(lbp.max() + 1)
    hist, _ = np.histogram(lbp.ravel(), bins=n_bins, range=(0, n_bins))
    hist = hist.astype(np.float32)
    hist /= hist.sum() + 1e-7
    return hist


def extract_glcm(
    img,
    distances=GLCM_DISTANCES,
    angles=GLCM_ANGLES,
    levels=GLCM_LEVELS,
    props=GLCM_PROPS,
):
    """RGB görüntüden Gray-Level Co-occurrence Matrix (GLCM) doku özellikleri çıkarır.

    Gri seviye 0..255 -> 0..(levels-1) aralığına indirgenir, açılar üzerinden ortalama
    alınarak dönmeye karşı dayanıklı hale getirilir.
    Döner: (len(props) * len(distances),) float32 vektör (varsayılan: 18 boyut).
    """
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
    quant = ((gray.astype(np.uint16) * levels) // 256).astype(np.uint8)
    glcm = graycomatrix(
        quant,
        distances=list(distances),
        angles=list(angles),
        levels=levels,
        symmetric=True,
        normed=True,
    )
    feats = [graycoprops(glcm, p).mean(axis=1) for p in props]
    return np.concatenate(feats).astype(np.float32)


def extract_classical_features(img, size=FEATURE_IMG_SIZE):
    """HSV histogram + LBP + GLCM özelliklerini tek vektörde birleştirir.

    Önce sabit boyuta (varsayılan 256x256) ölçeklenir; böylece LBP yarıçapı ve
    GLCM piksel mesafeleri farklı çözünürlükteki tablolarda tutarlı kalır.
    Döner: (68,) float32 vektör.
    """
    h, w = img.shape[:2]
    interp = cv2.INTER_AREA if (h > size[1] or w > size[0]) else cv2.INTER_LINEAR
    resized = cv2.resize(img, size, interpolation=interp)
    return np.concatenate(
        [
            extract_hsv_hist(resized),
            extract_lbp(resized),
            extract_glcm(resized),
        ]
    ).astype(np.float32)


def train_classical_svm(X_train, y_train, C=10.0, gamma="scale", random_state=42):
    """Klasik özellik vektörleri (HSV + LBP + GLCM) üzerinde RBF-SVM eğitir.

    Özellik ölçekleri farklı olduğu için (ör. GLCM contrast vs normalize histogram)
    StandardScaler ile boru hattı (Pipeline) kurulur.
    """
    model = make_pipeline(
        StandardScaler(),
        SVC(
            kernel="rbf",
            C=C,
            gamma=gamma,
            class_weight="balanced",
            random_state=random_state,
        ),
    )
    model.fit(X_train, y_train)
    return model


def _compute_topk_accuracy(model, X_eval, y_eval, k=3):
    """Çok sınıflı SVM (decision_function veya predict_proba) için Top-k doğruluğu hesaplar."""
    y_arr = np.asarray(y_eval)
    if len(y_arr) == 0:
        return 0.0

    classes = getattr(model, "classes_", None)
    if classes is None:
        return float(accuracy_score(y_arr, model.predict(X_eval)))

    classes = np.asarray(classes)
    if len(classes) <= k:
        # Tüm sınıflar zaten ilk k içine girer; sadece sınıflarda bulunan etiketler doğru sayılır
        return float(np.mean(np.isin(y_arr, classes)))

    if hasattr(model, "decision_function"):
        scores = np.asarray(model.decision_function(X_eval))
    elif hasattr(model, "predict_proba"):
        scores = np.asarray(model.predict_proba(X_eval))
    else:
        return float(accuracy_score(y_arr, model.predict(X_eval)))

    if scores.ndim != 2 or scores.shape[1] != len(classes):
        return float(accuracy_score(y_arr, model.predict(X_eval)))

    top_idx = np.argsort(scores, axis=1)[:, -k:]
    top_labels = classes[top_idx]
    hits = np.any(top_labels == y_arr[:, None], axis=1)
    return float(np.mean(hits))


def evaluate_classical_svm(model, X_eval, y_eval):
    """Eğitilmiş SVM modelini değerlendirir; Top-1, Top-3, macro/weighted F1 ve rapor döner."""
    preds = model.predict(X_eval)
    labels = sorted(set(y_eval) | set(preds))
    return {
        "accuracy": float(accuracy_score(y_eval, preds)),
        "top3_accuracy": _compute_topk_accuracy(model, X_eval, y_eval, k=3),
        "macro_f1": float(f1_score(y_eval, preds, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(y_eval, preds, average="weighted", zero_division=0)),
        "labels": labels,
        "confusion_matrix": confusion_matrix(y_eval, preds, labels=labels),
        "report": classification_report(y_eval, preds, zero_division=0),
    }
