"""ArtLens - SIFT ve ORB yerel özellik eşleştirme / yeniden sıralama (Kişi 3, Cuma 4 Aralık).

100 bin görselle doğrudan SIFT/ORB çalıştırmak yerine, ResNet50 indeksinin (src/matcher.py)
getirdiği ilk K aday (varsayılan K=50) üzerinde yerel anahtar nokta eşleştirme ve RANSAC
homografi geometrik doğrulaması uygular.

Fonksiyonlar arasında görüntü her zaman RGB, uint8, (H, W, 3) olarak dolaşır.
Kaynaklar:
    - SIFT: Lowe, D. G. (2004). Distinctive image features from scale-invariant keypoints.
    - ORB : Rublee, E., Rabaud, V., Konolige, K., & Bradski, G. (2011). ORB.
"""

from collections.abc import Callable

import cv2
import numpy as np

from src.matcher import find_top_k

DEFAULT_MAX_SIDE = 512
DEFAULT_NFEATURES = 1000
DEFAULT_RATIO_SIFT = 0.75
DEFAULT_RATIO_ORB = 0.80
DEFAULT_MIN_MATCHES = 8
DEFAULT_RANSAC_THRESHOLD = 5.0


def _to_gray_resized(img: np.ndarray, max_side: int = DEFAULT_MAX_SIDE) -> np.ndarray:
    """RGB uint8 (H, W, 3) veya gri uint8 (H, W) görüntüyü griye çevirip küçültür."""
    arr = np.asarray(img, dtype=np.uint8)
    if arr.ndim == 3:
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    elif arr.ndim == 2:
        gray = arr
    else:
        raise ValueError(f"Expected 2D or 3D image array, got shape {arr.shape}")

    h, w = gray.shape[:2]
    longest = max(h, w)
    if max_side and longest > max_side:
        scale = max_side / float(longest)
        new_w = max(1, int(round(w * scale)))
        new_h = max(1, int(round(h * scale)))
        gray = cv2.resize(gray, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return gray


def _create_detector(method: str, nfeatures: int = DEFAULT_NFEATURES):
    key = method.lower().strip()
    if key == "sift":
        return cv2.SIFT.create(nfeatures=nfeatures)
    if key == "orb":
        return cv2.ORB.create(nfeatures=nfeatures)
    raise ValueError(f"Desteklenmeyen yerel özellik yöntemi: {method!r}. 'sift' veya 'orb' kullanın.")


def extract_local_features(
    img: np.ndarray,
    method: str = "sift",
    max_side: int = DEFAULT_MAX_SIDE,
    nfeatures: int = DEFAULT_NFEATURES,
) -> tuple[tuple, np.ndarray | None]:
    """RGB uint8 görüntüden SIFT veya ORB anahtar noktaları ve tanımlayıcıları çıkarır."""
    gray = _to_gray_resized(img, max_side=max_side)
    detector = _create_detector(method, nfeatures=nfeatures)
    keypoints, descriptors = detector.detectAndCompute(gray, None)
    return tuple(keypoints or ()), descriptors


def verify_pair(
    kp_q: tuple,
    des_q: np.ndarray | None,
    kp_c: tuple,
    des_c: np.ndarray | None,
    method: str = "sift",
    ratio: float | None = None,
    min_matches: int = DEFAULT_MIN_MATCHES,
    ransac_reproj_threshold: float = DEFAULT_RANSAC_THRESHOLD,
) -> dict:
    """İki görüntünün SIFT/ORB tanımlayıcılarını Lowe ratio test + RANSAC homografiyle doğrular.

    Döner:
        {
            "good_matches": int,   # Lowe oran testini geçen eşleşme sayısı
            "inliers": int,        # RANSAC homografi ile geometrik olarak tutarlı nokta sayısı
            "inlier_ratio": float, # inliers / good_matches (0-1)
        }
    """
    empty = {"good_matches": 0, "inliers": 0, "inlier_ratio": 0.0}
    if des_q is None or des_c is None or len(des_q) < 2 or len(des_c) < 2:
        return empty

    key = method.lower().strip()
    if key == "sift":
        norm = cv2.NORM_L2
        ratio_thr = DEFAULT_RATIO_SIFT if ratio is None else float(ratio)
    elif key == "orb":
        norm = cv2.NORM_HAMMING
        ratio_thr = DEFAULT_RATIO_ORB if ratio is None else float(ratio)
    else:
        raise ValueError(f"Desteklenmeyen yöntem: {method!r}. 'sift' veya 'orb' kullanın.")

    matcher = cv2.BFMatcher(norm, crossCheck=False)
    raw_matches = matcher.knnMatch(des_q, des_c, k=2)

    good = [
        pair[0]
        for pair in raw_matches
        if len(pair) == 2 and pair[0].distance < ratio_thr * pair[1].distance
    ]
    n_good = len(good)
    if n_good < min_matches:
        return {"good_matches": n_good, "inliers": 0, "inlier_ratio": 0.0}

    src_pts = np.asarray([kp_q[m.queryIdx].pt for m in good], dtype=np.float32).reshape(-1, 1, 2)
    dst_pts = np.asarray([kp_c[m.trainIdx].pt for m in good], dtype=np.float32).reshape(-1, 1, 2)
    _, mask = cv2.findHomography(src_pts, dst_pts, cv2.RANSAC, ransac_reproj_threshold)
    inliers = int(mask.sum()) if mask is not None else 0
    return {
        "good_matches": n_good,
        "inliers": inliers,
        "inlier_ratio": float(inliers / n_good) if n_good > 0 else 0.0,
    }


def match_images(
    query_img: np.ndarray,
    candidate_img: np.ndarray,
    method: str = "sift",
    max_side: int = DEFAULT_MAX_SIDE,
    nfeatures: int = DEFAULT_NFEATURES,
    ratio: float | None = None,
    min_matches: int = DEFAULT_MIN_MATCHES,
    ransac_reproj_threshold: float = DEFAULT_RANSAC_THRESHOLD,
) -> dict:
    """İki RGB uint8 görüntü arasında SIFT/ORB + RANSAC eşleşme skorunu hesaplar."""
    kp_q, des_q = extract_local_features(
        query_img, method=method, max_side=max_side, nfeatures=nfeatures
    )
    kp_c, des_c = extract_local_features(
        candidate_img, method=method, max_side=max_side, nfeatures=nfeatures
    )
    return verify_pair(
        kp_q,
        des_q,
        kp_c,
        des_c,
        method=method,
        ratio=ratio,
        min_matches=min_matches,
        ransac_reproj_threshold=ransac_reproj_threshold,
    )


def rerank_candidates(
    query_img: np.ndarray,
    candidates: list[tuple[int, float]],
    image_loader: Callable[[int], np.ndarray | None],
    method: str = "sift",
    top_k: int | None = None,
    max_side: int = DEFAULT_MAX_SIDE,
    nfeatures: int = DEFAULT_NFEATURES,
    ratio: float | None = None,
    min_matches: int = DEFAULT_MIN_MATCHES,
    ransac_reproj_threshold: float = DEFAULT_RANSAC_THRESHOLD,
    feature_cache: dict | None = None,
) -> list[dict]:
    """CNN'in getirdiği ilk aday listesini (ör. ilk 50) SIFT veya ORB + RANSAC ile yeniden sıralar.

    Parametreler:
        query_img    : RGB uint8 sorgu görüntüsü.
        candidates   : [(dataset_idx, cnn_cosine_score), ...] listesi (ör. find_top_k(..., k=50)).
        image_loader : dataset_idx -> RGB uint8 görüntü (veya bulunamazsa None) dönen fonksiyon.
        method       : "sift" veya "orb".
        top_k        : Döndürülecek üst sonuç sayısı (None ise tüm adaylar).
        feature_cache: Toplu deneylerde aday SIFT/ORB özelliklerini tekrar hesaplamamak için
                       isteğe bağlı sözlük {(method, idx): (kp, des)}.

    Sıralama ölçütü: (inliers, good_matches, cnn_score) azalan sırada.
    """
    if not candidates:
        return []

    kp_q, des_q = extract_local_features(
        query_img, method=method, max_side=max_side, nfeatures=nfeatures
    )
    method_key = method.lower().strip()

    scored: list[dict] = []
    for raw_idx, raw_cnn in candidates:
        idx = raw_idx if isinstance(raw_idx, int) else int(raw_idx)
        cnn_score = float(raw_cnn)

        cache_key = (method_key, idx)
        if feature_cache is not None and cache_key in feature_cache:
            kp_c, des_c = feature_cache[cache_key]
        else:
            cand_img = image_loader(idx)
            if cand_img is None:
                kp_c, des_c = (), None
            else:
                kp_c, des_c = extract_local_features(
                    cand_img, method=method_key, max_side=max_side, nfeatures=nfeatures
                )
            if feature_cache is not None:
                feature_cache[cache_key] = (kp_c, des_c)

        stats = verify_pair(
            kp_q,
            des_q,
            kp_c,
            des_c,
            method=method_key,
            ratio=ratio,
            min_matches=min_matches,
            ransac_reproj_threshold=ransac_reproj_threshold,
        )
        scored.append(
            {
                "idx": idx,
                "cnn_score": cnn_score,
                "good_matches": int(stats["good_matches"]),
                "inliers": int(stats["inliers"]),
                "inlier_ratio": float(stats["inlier_ratio"]),
            }
        )

    scored.sort(
        key=lambda item: (item["inliers"], item["good_matches"], item["cnn_score"]),
        reverse=True,
    )
    if top_k is not None:
        return scored[: max(0, top_k)]
    return scored


def find_match_reranked(
    img: np.ndarray,
    image_loader: Callable[[int], np.ndarray | None],
    method: str = "sift",
    cnn_top_k: int = 50,
    min_inliers: int = 15,
    cnn_fallback_threshold: float = 0.80,
    features_path=None,
    ids_path=None,
    feature_cache: dict | None = None,
) -> dict:
    """Hibrit eşleştirme: ResNet50 top-50 aday getirir, SIFT/ORB + RANSAC yeniden sıralar.

    Eğer en iyi adayın RANSAC inlier sayısı >= min_inliers ise geometrik eşleşme kabul edilir;
    değilse CNN en yakın komşusunun cnn_fallback_threshold üstünde olup olmadığına bakılır.
    """
    candidates = find_top_k(
        img,
        k=cnn_top_k,
        features_path=features_path,
        ids_path=ids_path,
    )
    if not candidates:
        return {
            "found": False,
            "idx": None,
            "cnn_score": 0.0,
            "inliers": 0,
            "good_matches": 0,
            "decision": "no_candidates",
        }

    reranked = rerank_candidates(
        img,
        candidates,
        image_loader=image_loader,
        method=method,
        top_k=5,
        feature_cache=feature_cache,
    )
    best = reranked[0]
    if best["inliers"] >= min_inliers:
        return {
            "found": True,
            "idx": best["idx"],
            "cnn_score": best["cnn_score"],
            "inliers": best["inliers"],
            "good_matches": best["good_matches"],
            "decision": f"{method.lower()}_verified",
            "top5": reranked,
        }

    cnn_idx, cnn_score = candidates[0]
    if cnn_score >= cnn_fallback_threshold:
        return {
            "found": True,
            "idx": cnn_idx if isinstance(cnn_idx, int) else int(cnn_idx),
            "cnn_score": float(cnn_score),
            "inliers": best["inliers"],
            "good_matches": best["good_matches"],
            "decision": "cnn_fallback",
            "top5": reranked,
        }

    return {
        "found": False,
        "idx": None,
        "cnn_score": float(cnn_score),
        "inliers": best["inliers"],
        "good_matches": best["good_matches"],
        "decision": "rejected_below_threshold",
        "top5": reranked,
    }
