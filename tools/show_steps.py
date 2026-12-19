"""DIP adımlarını bir fotoğraf üzerinde yan yana gösteren tek bir görsel üretir
(rapordaki "6.2 Qualitative" ve sunum için). Repo kökünden çalıştır:

    python tools/show_steps.py ~/Desktop/tablo1.jpg ~/Desktop/tablo2.jpg

Her fotoğrafın yanına <ad>_steps.jpg kaydedilir. Görseller .gitignore'da olduğu için
yanlışlıkla GitHub'a gitmez.
"""
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.preprocess import preprocess_stages  # noqa: E402

LABELS = {
    "input": "1. Input photo",
    "detect": "2. Detected painting",
    "paper_white": "3. Paper-white color fix",
    "perspective": "4. Cropped + rectified",
    "trim": "5. Border trimmed",
    "glare": "6. Glare removed",
    "white_balance": "7. White balance",
    "clahe": "8. CLAHE (final)",
}
TILE_W, TILE_H, BAR_H, COLS = 480, 360, 36, 4


def tile(img, label):
    """Görüntüyü oranını bozmadan kutuya sığdırır ve üstüne etiket yazar."""
    h, w = img.shape[:2]
    s = min(TILE_W / w, TILE_H / h)
    small = cv2.resize(img, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA)
    out = np.full((TILE_H + BAR_H, TILE_W, 3), 255, np.uint8)
    y0 = BAR_H + (TILE_H - small.shape[0]) // 2
    x0 = (TILE_W - small.shape[1]) // 2
    out[y0:y0 + small.shape[0], x0:x0 + small.shape[1]] = small
    cv2.putText(out, label, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2, cv2.LINE_AA)
    return out


def make_figure(stages):
    tiles = [tile(img, LABELS.get(name, name)) for name, img in stages]
    while len(tiles) % COLS:
        tiles.append(np.full_like(tiles[0], 255))
    rows = [np.hstack(tiles[i:i + COLS]) for i in range(0, len(tiles), COLS)]
    return np.vstack(rows)


def main(paths):
    if not paths:
        sys.exit("Kullanım: python tools/show_steps.py foto1.jpg [foto2.jpg ...]")
    for path in paths:
        bgr = cv2.imread(path)
        if bgr is None:
            print(f"Okunamadı: {path} (dosya adı/uzantısı doğru mu? HEIC ise önce JPEG'e çevir)")
            continue
        stages = preprocess_stages(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        found = any(name == "detect" for name, _ in stages)
        out_path = os.path.splitext(path)[0] + "_steps.jpg"
        cv2.imwrite(out_path, cv2.cvtColor(make_figure(stages), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(f"{os.path.basename(path)}: tablo {'bulundu' if found else 'BULUNAMADI'} -> {out_path}")


if __name__ == "__main__":
    main(sys.argv[1:])