"""ArtLens - Eşleştirme ölçümü ve eşik (threshold) ayarı yardımcıları (Kişi 2 & 3, Cumartesi 5 Aralık).

Bu modül iki temel Cumartesi ölçümünü tekrarlanabilir ve test edilebilir hale getirir:
    1. Tablo eşleştirmede Top-1, Top-5 ve MRR (Mean Reciprocal Rank) metrikleri.
    2. Veri setinde olan (in-dataset) ve olmayan (out-of-dataset) görsellerle
       MATCH_THRESHOLD (cosine benzerliği) veya SIFT/ORB min_inliers eşiğinin
       Precision / Recall / F1 / FPR / ROC-AUC üzerinden sistematik olarak ayarlanması.
"""

from collections.abc import Sequence

import numpy as np


def compute_retrieval_metrics(
    ranked_ids: Sequence[Sequence[int]],
    true_ids: Sequence[int],
    ks: tuple[int, ...] = (1, 5),
) -> dict:
    """Sıralanmış tahmin listeleri için Top-k doğruluğu ve MRR hesaplar.

    Parametreler:
        ranked_ids: Her sorgu için en iyi tahminlerden başlayarak sıralanmış idx listeleri.
        true_ids  : Her sorgunun gerçek veri seti idx değeri.
        ks        : Hesaplanacak k değerleri (varsayılan: (1, 5)).
    """
    n = len(true_ids)
    if n != len(ranked_ids):
        raise ValueError(
            f"ranked_ids uzunluğu ({len(ranked_ids)}) ile true_ids uzunluğu ({n}) uyuşmuyor."
        )
    if n == 0:
        out = {"n_queries": 0, "mrr": 0.0}
        for k in ks:
            out[f"top{k}"] = 0.0
        return out

    hits = {k: 0 for k in ks}
    rr_sum = 0.0

    for preds, target in zip(ranked_ids, true_ids):
        target_int = int(target)
        pred_list = [int(p) for p in preds]
        for k in ks:
            if target_int in pred_list[:k]:
                hits[k] += 1
        if target_int in pred_list:
            rank = pred_list.index(target_int) + 1
            rr_sum += 1.0 / rank

    metrics: dict[str, float | int] = {
        "n_queries": n,
        "mrr": float(rr_sum / n),
    }
    for k in ks:
        metrics[f"top{k}"] = float(hits[k] / n)
    return metrics


def compute_roc_auc(pos_scores: Sequence[float], neg_scores: Sequence[float]) -> float:
    """Pozitif (veri setinde) ve negatif (veri seti dışı) skorlar için ROC-AUC hesaplar.

    Mann-Whitney U istatistiği / ikili karşılaştırma ile saf NumPy hesabı (eşitliklere 0.5 puan).
    """
    pos = np.asarray(pos_scores, dtype=np.float64)
    neg = np.asarray(neg_scores, dtype=np.float64)
    if len(pos) == 0 or len(neg) == 0:
        return 0.0
    diff = pos[:, None] - neg[None, :]
    wins = float(np.sum(diff > 0) + 0.5 * np.sum(diff == 0))
    return wins / float(len(pos) * len(neg))


def evaluate_threshold(
    in_scores: Sequence[float],
    out_scores: Sequence[float],
    threshold: float,
    in_correct_mask: Sequence[bool] | None = None,
) -> dict:
    """Tek bir eşik değeri için ikili kabul/red metriklerini hesaplar.

    in_correct_mask verilirse, veri setindeki bir görselin kabul edilmesi yalnızca
    eşik üstündeyse VE doğru tabloyu (top-1) bulduysa True Positive sayılır; eşik üstünde
    olup yanlış tablo döndürdüyse False Positive'e eklenir.
    """
    pos = np.asarray(in_scores, dtype=np.float64)
    neg = np.asarray(out_scores, dtype=np.float64)
    thr = float(threshold)

    pos_accepted = pos >= thr
    if in_correct_mask is not None:
        correct = np.asarray(in_correct_mask, dtype=bool)
        if len(correct) != len(pos):
            raise ValueError("in_correct_mask uzunluğu in_scores ile aynı olmalıdır.")
        tp = int(np.sum(pos_accepted & correct))
        fp_wrong_in = int(np.sum(pos_accepted & ~correct))
        fn = int(np.sum(~pos_accepted))
    else:
        tp = int(np.sum(pos_accepted))
        fp_wrong_in = 0
        fn = int(np.sum(~pos_accepted))

    fp_out = int(np.sum(neg >= thr))
    tn = int(np.sum(neg < thr))
    fp = fp_out + fp_wrong_in

    precision = float(tp / (tp + fp)) if (tp + fp) > 0 else 0.0
    recall = float(tp / len(pos)) if len(pos) > 0 else 0.0
    f1 = (
        float(2.0 * precision * recall / (precision + recall))
        if (precision + recall) > 0
        else 0.0
    )
    fpr_out = float(fp_out / len(neg)) if len(neg) > 0 else 0.0
    total = len(pos) + len(neg)
    accuracy = float((tp + tn) / total) if total > 0 else 0.0

    return {
        "threshold": thr,
        "tp": tp,
        "fp": fp,
        "fp_out": fp_out,
        "fp_wrong_in": fp_wrong_in,
        "tn": tn,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "fpr_out": fpr_out,
        "accuracy": accuracy,
    }


def tune_similarity_threshold(
    in_scores: Sequence[float],
    out_scores: Sequence[float],
    thresholds: Sequence[float] | None = None,
    max_fpr: float = 0.05,
    in_correct_mask: Sequence[bool] | None = None,
) -> dict:
    """Veri setinde olan ve olmayan skorlarla eşik taraması yapar.

    Döner:
        {
            "roc_auc": float,
            "best_f1": dict,      # F1 skorunu maksimize eden eşik satırı
            "best_safe": dict,    # Veri seti dışı FPR <= max_fpr koşulunda en yüksek recall veren eşik
            "sweep": list[dict],  # Tüm eşiklerin ayrıntılı tablosu
            "summary": {...},     # Ortalama / medyan / yüzdelik istatistikler
        }
    """
    pos = np.asarray(in_scores, dtype=np.float64)
    neg = np.asarray(out_scores, dtype=np.float64)
    if len(pos) == 0 or len(neg) == 0:
        raise ValueError("Eşik ayarı için hem in_scores hem out_scores dolu olmalıdır.")

    if thresholds is None:
        lo = min(float(np.min(pos)), float(np.min(neg)))
        hi = max(float(np.max(pos)), float(np.max(neg)))
        if hi <= 1.05 and lo >= -0.05:
            thresholds = [round(x, 2) for x in np.arange(0.30, 0.96, 0.05)]
        else:
            thresholds = [float(x) for x in np.unique(np.round(np.linspace(lo, hi, 21), 2))]

    sweep = [
        evaluate_threshold(pos, neg, thr, in_correct_mask=in_correct_mask)
        for thr in thresholds
    ]

    # F1 eşitliğinde daha düşük FPR, sonra daha yüksek precision tercih edilir
    best_f1 = max(sweep, key=lambda r: (r["f1"], -r["fpr_out"], r["precision"]))

    safe_candidates = [r for r in sweep if r["fpr_out"] <= max_fpr]
    if safe_candidates:
        best_safe = max(safe_candidates, key=lambda r: (r["recall"], r["f1"], -r["fpr_out"]))
    else:
        best_safe = min(sweep, key=lambda r: (r["fpr_out"], -r["f1"]))

    return {
        "roc_auc": compute_roc_auc(pos, neg),
        "max_fpr_target": float(max_fpr),
        "best_f1": best_f1,
        "best_safe": best_safe,
        "sweep": sweep,
        "summary": {
            "n_in": int(len(pos)),
            "n_out": int(len(neg)),
            "in_mean": float(np.mean(pos)),
            "in_median": float(np.median(pos)),
            "in_p10": float(np.percentile(pos, 10)),
            "out_mean": float(np.mean(neg)),
            "out_median": float(np.median(neg)),
            "out_p90": float(np.percentile(neg, 90)),
            "out_p95": float(np.percentile(neg, 95)),
        },
    }


def summarize_dip_comparison(
    dip_off: dict[str, float],
    dip_on: dict[str, float],
) -> list[dict]:
    """DIP kapalı vs açık metriklerini rapor tablosuna uygun fark sütunuyla özetler."""
    keys = list(dict.fromkeys([*dip_off.keys(), *dip_on.keys()]))
    rows = []
    for k in keys:
        off_val = dip_off.get(k)
        on_val = dip_on.get(k)
        delta = (
            round(float(on_val) - float(off_val), 4)
            if (off_val is not None and on_val is not None)
            else None
        )
        rows.append(
            {
                "metric": k,
                "dip_off": round(float(off_val), 4) if off_val is not None else None,
                "dip_on": round(float(on_val), 4) if on_val is not None else None,
                "delta": delta,
            }
        )
    return rows


def summarize_by_condition(
    records: Sequence[dict],
    condition_key: str = "condition",
    metric_keys: Sequence[str] = ("style_top1", "match_cnn_top1", "match_cnn_top5"),
) -> list[dict]:
    """Dayanıklılık deneyleri için kayıtları koşula (angle, blur, low_light, glare) göre özetler."""
    grouped: dict[str, list[dict]] = {}
    for rec in records:
        cond = str(rec.get(condition_key) or "unknown")
        grouped.setdefault(cond, []).append(rec)

    rows = []
    for cond in sorted(grouped.keys()):
        items = grouped[cond]
        row: dict[str, object] = {"condition": cond, "count": len(items)}
        for mk in metric_keys:
            vals = [float(it[mk]) for it in items if it.get(mk) is not None]
            row[mk] = round(float(np.mean(vals)), 4) if vals else None
        rows.append(row)
    return rows

