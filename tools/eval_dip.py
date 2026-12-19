"""DIP değerlendirmesi: gerçek telefon fotoğraflarında DIP ayarlarını karşılaştırır.

Repo kökünden çalıştır (models/ ve data/ yerinde olmalı):

    python tools/eval_dip.py                       # V1 stil modeli
    ARTLENS_STYLE_MODEL_DIR=models/v3_siglip python tools/eval_dip.py --tag v3

Ölçülenler (her fotoğraf x her DIP ayarı):
    - kırpma IoU'su: GT tablo köşeleri, fotoğraf ile dijital orijinal arasında SIFT + RANSAC
      homografisiyle otomatik çıkarılır (elle işaretleme yok)
    - stil: top-1 / top-3 doğruluk, macro-F1
    - eşleştirme: ResNet50 top-1 ve pipeline'daki SIFT doğrulamalı kabul (doğru eser mi)
    - kaynak sınıflandırması (dijital / kamera): gerçek fotoğraflar + kişi klasörlerindeki
      dijital orijinaller üzerinde confusion matrix

Fotoğraflar esere göre "tune" (eşik ayarı için kullanıldı) ve "test" (hiç bakılmadan
ayrılan) olarak ikiye bölünür; raporda test satırları verilmelidir.

Çıktılar data/dip_eval/ altına yazılır (data/ .gitignore'da).
"""
import argparse
import hashlib
import importlib.util
import subprocess
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import pipeline  # noqa: E402
from src import preprocess as P  # noqa: E402

BASELINE_COMMIT = "1e4007d"   # yeniden tasarımdan önceki main
PHOTOS = ROOT / "data" / "test_photos"
OUT = ROOT / "data" / "dip_eval"
REF_DIRS = {"dilara": "dilara/cekim-listesi-dilara", "miray": "miray/cekim-listesi-miray-tablolar",
            "bugra": "bugra", "cihan": "cihan"}
SKIP = {"IMG_3610.jpg"}   # kâğıdın arka yüzü çekilmiş; GT yok

CONFIGS = {
    # ad: (modül, adımlar)  adımlar "auto" ise o modülün auto_select_dip_steps'i kullanılır
    "no_dip": ("new", []),
    "old_all": ("old", "all"),
    "old_auto": ("old", "auto"),
    "new_auto": ("new", "auto"),
    "new_geo+paper": ("new", ["perspective", "trim", "paper_white"]),
    "new_geo+glare": ("new", ["perspective", "trim", "glare"]),
    "new_geo+wb": ("new", ["perspective", "trim", "white_balance"]),
    "new_geo+clahe": ("new", ["perspective", "trim", "clahe"]),
    "new_all": ("new", "all"),
}


def load_old_module():
    """Yeniden tasarımdan önceki preprocess.py'yi git'ten okuyup ayrı bir modül olarak yükler."""
    try:
        src = subprocess.run(["git", "show", f"{BASELINE_COMMIT}:src/preprocess.py"], cwd=ROOT,
                             capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        print(f"UYARI: {BASELINE_COMMIT} okunamadı, eski DIP ayarları atlanıyor.")
        return None
    path = Path(tempfile.gettempdir()) / "artlens_preprocess_old.py"
    path.write_text(src, encoding="utf-8")
    spec = importlib.util.spec_from_file_location("artlens_preprocess_old", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_photo(path):
    img = pipeline.decode_image(Path(path).read_bytes())
    return pipeline._downscale_if_needed(img)


def eser_of(name):
    return "miray_30.jpg" if name == "IMG_3610.jpg" else "_".join(name[:-4].split("_")[:2]) + ".jpg"


def split_of(eser):
    return "tune" if int(hashlib.md5(eser.encode()).hexdigest(), 16) % 2 == 0 else "test"


def norm_style(s):
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return s.lower().replace("_", " ").replace("(", "").replace(")", "").replace("-", " ").strip()


_sift = cv2.SIFT_create(nfeatures=8000)


def gt_quad(photo, ref):
    """Dijital orijinalin köşelerinin fotoğraftaki yeri (SIFT + RANSAC homografi)."""
    g1 = cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY)
    g2 = cv2.cvtColor(photo, cv2.COLOR_RGB2GRAY)
    k1, d1 = _sift.detectAndCompute(g1, None)
    k2, d2 = _sift.detectAndCompute(g2, None)
    if d1 is None or d2 is None:
        return None, 0
    good = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * b.distance]
    if len(good) < 10:
        return None, len(good)
    src = np.float32([k1[a.queryIdx].pt for a in good])
    dst = np.float32([k2[a.trainIdx].pt for a in good])
    H, mask = cv2.findHomography(src, dst, cv2.RANSAC, 4.0)
    if H is None:
        return None, 0
    h, w = ref.shape[:2]
    quad = cv2.perspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]])[None], H)[0]
    return quad, int(mask.sum())


def poly_iou(a, b, shape):
    h, w = shape[:2]
    pad = max(h, w)
    ma = np.zeros((h + 2 * pad, w + 2 * pad), np.uint8)
    mb = ma.copy()
    cv2.fillPoly(ma, [np.int32(np.asarray(a) + pad)], 1)
    cv2.fillPoly(mb, [np.int32(np.asarray(b) + pad)], 1)
    return float((ma & mb).sum()) / max(1.0, float((ma | mb).sum()))


def run_config(mod, steps, img):
    """Döner: (stil girdisi, eşleştirme girdisi, kırpma çokgeni (girdi koordinatlarında), adımlar)."""
    h, w = img.shape[:2]
    full = [[0, 0], [w, 0], [w, h], [0, h]]
    if steps == "auto":
        steps = mod.auto_select_dip_steps(img)[0]
    elif steps == "all":
        steps = list(mod.ALL_STEPS)
    out = mod.preprocess(img, steps=steps)
    # pipeline ile aynı: stil modeline özgü renk düzeltmesi eşleştirme girdisine uygulanmaz
    match_out = mod.preprocess(img, steps=mod.match_steps(steps)) if hasattr(mod, "match_steps") else out
    poly = full
    if "perspective" in steps:
        if hasattr(mod, "find_painting"):
            det = mod.find_painting(img)
            poly = det["poly"] if det is not None else full
        else:
            q = mod.detect_painting(img)
            poly = q if q is not None else full
    return out, match_out, poly, steps


def macro_f1(y_true, y_pred):
    labels = sorted(set(y_true))
    f1s = []
    for c in labels:
        tp = sum(t == c and p == c for t, p in zip(y_true, y_pred))
        fp = sum(t != c and p == c for t, p in zip(y_true, y_pred))
        fn = sum(t == c and p != c for t, p in zip(y_true, y_pred))
        f1s.append(0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn))
    return float(np.mean(f1s)) if f1s else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="v1", help="çıktı dosya adlarına eklenir (ör. v1, v3)")
    ap.add_argument("--configs", nargs="*", default=list(CONFIGS))
    ap.add_argument("--no-match", action="store_true", help="eşleştirmeyi atla (hızlı)")
    ap.add_argument("--save-crops", action="store_true", help="her ayarın çıktısını kaydet")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    labels = pd.read_csv(PHOTOS / "cekim_listesi_hepsi.csv")
    labels["key"] = labels["filename"]
    lab = labels.set_index("key")
    old = load_old_module()
    mods = {"new": P, "old": old}
    images_dir = pipeline._resolve_images_dir()
    run_sift = pipeline.has_reference_images(images_dir) and not args.no_match

    rows = []
    photos = sorted(p for p in (PHOTOS / "cekilen_jpg").glob("*.jpg") if p.name not in SKIP)
    print(f"{len(photos)} fotoğraf, ayarlar: {args.configs}")
    for i, path in enumerate(photos, 1):
        eser = eser_of(path.name)
        person = eser.split("_")[0]
        img = load_photo(path)
        ref = load_photo(PHOTOS / REF_DIRS[person] / eser)
        quad, inl = gt_quad(img, ref)
        true_style = norm_style(lab.loc[eser, "style"])
        true_idx = int(lab.loc[eser, "idx"])
        for cname in args.configs:
            mname, steps = CONFIGS[cname]
            if mods[mname] is None:
                continue
            if true_style == "nan":
                true_style = None
            t0 = time.time()
            out, match_out, poly, used = run_config(mods[mname], steps, img)
            dt = time.time() - t0
            row = dict(photo=path.name, eser=eser, split=split_of(eser), config=cname, steps="+".join(used),
                       dip_sec=round(dt, 3), gt_inliers=inl,
                       iou=poly_iou(poly, quad, img.shape) if quad is not None else np.nan,
                       true_style=true_style, true_idx=true_idx)
            try:
                styles = pipeline.predict_style(out)
                preds = [norm_style(s) for s, _ in styles]
                row.update(pred_style=preds[0], style_conf=styles[0][1],
                           style_top1=(preds[0] == true_style) if true_style else np.nan,
                           style_top3=(true_style in preds[:3]) if true_style else np.nan)
            except (FileNotFoundError, ModuleNotFoundError) as exc:
                row.update(pred_style=None, style_error=str(exc))
            if not args.no_match:
                try:
                    idx, sim = pipeline.find_match(match_out)
                except (FileNotFoundError, ModuleNotFoundError, OSError) as exc:
                    sys.exit(f"Eşleştirme indeksi yüklenemedi ({exc}). --no-match ile çalıştırabilirsin.")
                row.update(resnet_idx=idx, resnet_sim=sim, resnet_top1=(idx is not None and int(idx) == true_idx))
                if run_sift:
                    r = pipeline.find_match_reranked(
                        match_out, image_loader=lambda k: pipeline.load_reference_artwork(k, images_dir=images_dir),
                        method="sift", cnn_top_k=pipeline.SIFT_TOP_K, min_inliers=pipeline.SIFT_MIN_INLIERS,
                        cnn_fallback_threshold=pipeline.MATCH_THRESHOLD, feature_cache=pipeline._SIFT_FEATURE_CACHE)
                    ok = bool(r.get("found")) and r.get("idx") is not None and int(r["idx"]) == true_idx
                    row.update(sift_found=bool(r.get("found")), sift_correct=ok)
            if args.save_crops:
                d = OUT / f"crops_{cname}"
                d.mkdir(exist_ok=True)
                cv2.imwrite(str(d / path.name), cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
            rows.append(row)
        print(f"[{i}/{len(photos)}] {path.name}")

    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"dip_eval_{args.tag}.csv", index=False)

    # Özet tablo
    agg = {"iou": "mean", "dip_sec": "mean"}
    for c in ["style_top1", "style_top3", "resnet_top1", "sift_correct"]:
        if c in df:
            agg[c] = "mean"
    summ = []
    for split in ["test", "tune", "all"]:
        d = df if split == "all" else df[df.split == split]
        for cname, g in d.groupby("config", sort=False):
            s = g.agg(agg).to_dict()
            s["iou>=0.9"] = float((g.iou >= 0.9).mean())
            if "pred_style" in g and g.pred_style.notna().any():
                gg = g[g.true_style.notna() & g.pred_style.notna()]
                s["style_macroF1"] = macro_f1(list(gg.true_style), list(gg.pred_style))
            summ.append(dict(split=split, config=cname, n=len(g), **s))
    summ = pd.DataFrame(summ)
    summ.to_csv(OUT / f"dip_eval_{args.tag}_summary.csv", index=False)
    with pd.option_context("display.width", 200, "display.max_columns", 20):
        print(summ.round(3).to_string(index=False))

    # Kaynak sınıflandırması: dijital orijinaller vs gerçek fotoğraflar (yalnızca yeni DIP)
    truth, pred = [], []
    for person, sub in REF_DIRS.items():
        for p in sorted((PHOTOS / sub).glob("*.jpg")):
            truth.append("digital")
            pred.append("digital" if P.auto_select_dip_steps(load_photo(p))[1].startswith("digital") else "camera")
    for p in photos:
        truth.append("camera")
        pred.append("digital" if P.auto_select_dip_steps(load_photo(p))[1].startswith("digital") else "camera")
    cm = pd.crosstab(pd.Series(truth, name="gerçek"), pd.Series(pred, name="tahmin"))
    cm.to_csv(OUT / "source_confusion.csv")
    print("\nKaynak sınıflandırması (dijital/kamera):\n", cm)
    print(f"\nKaydedildi: {OUT}")


if __name__ == "__main__":
    main()
