"""ArtLens - yapay "telefonla çekilmiş fotoğraf" bozulmaları (Kişi 1).

Stil modeli temiz WikiArt görselleriyle eğitiliyor ama uygulamada A4 çıktısının ya da
laptop ekranının telefonla çekilmiş fotoğrafını görüyor. Bu modül eğitim ve ölçüm için
o koşulları taklit eder. Gerçek 120 fotoğraf eğitimde KULLANILMAZ (test eserlerinden
çekiliyorlar); onların yerine bu bozulmalar kullanılır.

Türler (KINDS):
    "normal"    -> sadece ortak bozulmalar
    "low_light" -> karanlık + sensör gürültüsü
    "glare"     -> lamba yansıması (beyaz, yumuşak kenarlı leke)
    "angle"     -> eğik çekim (perspektif), kenarlarda kağıt/zemin
    "screen"    -> ekran fotoğrafı: moiré deseni, mavi kayma, yansıma
Ortak bozulmalar (her türde): beyaz dengesi kayması, hafif bulanıklık, JPEG sıkıştırma.

simulate_a4(img, seed, mode): A4 çıktısının masada telefonla çekilmiş hali (sunum koşulu);
model seçimindeki val/test A4 setleri bununla üretilir.

Görüntü her yerde RGB, uint8, (H, W, 3). Tüm rastgelelik verilen rng'den gelir,
böylece aynı seed aynı çıktıyı verir.
"""

import cv2
import numpy as np

KINDS = ("normal", "low_light", "glare", "angle", "screen")


def photo_distort(img, rng, kind=None):
    """img: RGB uint8 (H, W, 3). rng: np.random.Generator. kind: KINDS'ten biri ya da None (rastgele).
    Döner: aynı boyutta bozulmuş yeni görüntü (girdi değişmez)."""
    if kind is None:
        kind = KINDS[int(rng.integers(len(KINDS)))]
    if kind not in KINDS:
        raise ValueError(f"Bilinmeyen bozulma türü: {kind!r}. Geçerli: {KINDS}")
    out = img.copy()
    if kind == "low_light":
        out = _low_light(out, rng)
    elif kind == "glare":
        out = _glare(out, rng)
    elif kind == "angle":
        out = _angle(out, rng)
    elif kind == "screen":
        out = _screen(out, rng)
    return _common(out, rng)


def _common(img, rng):
    gains = rng.uniform(0.9, 1.1, size=3).astype(np.float32)
    out = np.clip(img.astype(np.float32) * gains, 0, 255).astype(np.uint8)
    sigma = rng.uniform(0.0, 1.0)
    if sigma > 0.2:
        out = cv2.GaussianBlur(out, (0, 0), sigma)
    quality = int(rng.integers(60, 91))
    ok, buf = cv2.imencode(".jpg", out[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, quality])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)[..., ::-1].copy()


def _low_light(img, rng):
    f = img.astype(np.float32) * rng.uniform(0.35, 0.6)
    f += rng.normal(0.0, rng.uniform(3.0, 8.0), size=img.shape).astype(np.float32)
    return np.clip(f, 0, 255).astype(np.uint8)


def _glare(img, rng):
    h, w = img.shape[:2]
    frac = rng.uniform(0.03, 0.12)
    ratio = rng.uniform(0.6, 1.6)
    b = np.sqrt(frac * h * w / (np.pi * ratio))
    axes = (max(1, int(b * ratio)), max(1, int(b)))
    center = (int(rng.integers(0, w)), int(rng.integers(0, h)))
    mask = np.zeros((h, w), np.float32)
    cv2.ellipse(mask, center, axes, float(rng.uniform(0, 180)), 0, 360, 1.0, -1)
    mask = cv2.GaussianBlur(mask, (0, 0), max(1.0, 0.25 * min(axes)))
    mask = np.clip(mask * 1.6, 0, 1)[..., None]   # merkez tamamen beyaz, kenarlar yumuşak
    out = img.astype(np.float32) * (1 - mask) + 255.0 * mask
    return np.clip(out, 0, 255).astype(np.uint8)


def _angle(img, rng):
    h, w = img.shape[:2]
    m = min(h, w)
    src = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    inward = np.float32([[1, 1], [-1, 1], [-1, -1], [1, -1]])
    shift = rng.uniform(0.0, 0.18, size=(4, 1)).astype(np.float32) * m
    shift[int(rng.integers(4))] = rng.uniform(0.08, 0.18) * m   # en az bir köşe belirgin kaysın
    dst = src + inward * shift
    M = cv2.getPerspectiveTransform(src, dst)
    paper = int(rng.integers(170, 236))
    return cv2.warpPerspective(img, M, (w, h), flags=cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_CONSTANT, borderValue=(paper, paper, paper))


def _screen(img, rng):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    theta = rng.uniform(0, np.pi)
    period = rng.uniform(2.5, 5.0)
    moire = rng.uniform(4.0, 10.0) * np.sin(2 * np.pi * (xx * np.cos(theta) + yy * np.sin(theta)) / period)
    f = img.astype(np.float32) + moire[..., None]
    f[..., 2] *= rng.uniform(1.05, 1.15)            # mavi kayma
    f[..., 0] *= rng.uniform(0.9, 0.97)
    ramp = (xx / max(w - 1, 1)) if rng.random() < 0.5 else (yy / max(h - 1, 1))
    f += (rng.uniform(0, 30) * ramp)[..., None]     # ekran yansıması
    return np.clip(f, 0, 255).astype(np.uint8)


# --- A4 çıktısı + telefon kamerası (5.5/10 seviyesi) ---
# Fine-tune hücresindeki simulate_a4_55of10 tarifinin birebir kopyası. Tek fark: torchvision'ın
# kendi rastgeleliği (döndürme hariç perspektif ve renk) de seed'e bağlanır, böylece aynı seed
# her seferinde aynı fotoğrafı verir (adaylar aynı val/test setinde kıyaslanabilsin diye).
# Global torch rastgeleliği bozulmaz.

A4_MODES = ("low_light", "glare_angle")
A4_SIZE = 224


def simulate_a4(img, seed, mode="glare_angle"):
    """img: RGB uint8 (H, W, 3). Resmi A4 kağıda basar, masaya koyar, telefonla çeker:
    asimetrik kağıt kenarı + masa zemini, ±8° döndürme ve perspektif, ışık/renk kayması,
    yönlü gölge, parlama, gürültü, hafif bulanıklık, JPEG. Döner: (224, 224, 3) uint8."""
    import io
    import random

    import torch
    import torchvision.transforms as T
    from PIL import Image, ImageFilter

    if mode not in A4_MODES:
        raise ValueError(f"Bilinmeyen A4 modu: {mode!r}. Geçerli: {A4_MODES}")
    seed = int(seed)
    rng = random.Random(seed)
    np_rng = np.random.default_rng(seed)
    pil = Image.fromarray(np.asarray(img, dtype=np.uint8)).convert("RGB")
    w, h = pil.size

    paper_l, paper_r = rng.randint(12, 30), rng.randint(12, 30)
    paper_t, paper_b = rng.randint(12, 30), rng.randint(12, 30)
    desk_l, desk_r = rng.randint(8, 28), rng.randint(8, 28)
    desk_t, desk_b = rng.randint(8, 28), rng.randint(8, 28)

    p_base = rng.randint(228, 245)
    paper_color = (p_base, p_base - rng.randint(0, 5), p_base - rng.randint(2, 9))
    desk_palettes = [(130, 98, 72), (165, 138, 110), (85, 80, 75), (190, 180, 165), (65, 58, 52)]
    d_col = desk_palettes[rng.randrange(len(desk_palettes))]
    desk_color = tuple(max(20, min(235, c + rng.randint(-14, 14))) for c in d_col)

    pw, ph = w + paper_l + paper_r, h + paper_t + paper_b
    paper = Image.new("RGB", (pw, ph), paper_color)
    paper.paste(pil, (paper_l, paper_t))
    dw, dh = pw + desk_l + desk_r, ph + desk_t + desk_b
    canvas = Image.new("RGB", (dw, dh), desk_color)
    canvas.paste(paper, (desk_l, desk_t))

    arr = np.asarray(canvas, dtype=np.float32)
    arr += np_rng.normal(0, 3.5, size=arr.shape).astype(np.float32)
    canvas = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(seed)
        rot_deg = rng.uniform(-8, 8)
        canvas = T.functional.rotate(canvas, rot_deg, fill=desk_color)
        persp_scale = 0.20 if mode == "glare_angle" else 0.16
        canvas = T.RandomPerspective(distortion_scale=persp_scale, p=1.0, fill=desk_color)(canvas)
        if mode == "low_light":
            canvas = T.ColorJitter(brightness=(0.60, 0.82), contrast=(0.78, 1.05),
                                   saturation=(0.75, 1.10), hue=0.03)(canvas)
        else:
            canvas = T.ColorJitter(brightness=0.28, contrast=0.25, saturation=0.20, hue=0.03)(canvas)

    arr = np.asarray(canvas, dtype=np.float32) / 255.0
    H, W = arr.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    ang = rng.uniform(0, 2 * np.pi)
    grad = (xx / W - 0.5) * np.cos(ang) + (yy / H - 0.5) * np.sin(ang)
    shadow = np.clip(1.0 + grad[..., None] * rng.uniform(0.18, 0.32), 0.65, 1.18)
    arr = arr * shadow

    glare_str = rng.uniform(0.22, 0.38) if mode == "glare_angle" else rng.uniform(0.10, 0.20)
    cx, cy = rng.uniform(0.2, 0.8) * W, rng.uniform(0.2, 0.8) * H
    rx, ry = rng.uniform(0.18, 0.35) * W, rng.uniform(0.15, 0.32) * H
    dist2 = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    arr = arr + np.exp(-dist2)[..., None] * glare_str

    arr += np_rng.normal(0, rng.uniform(0.015, 0.03), size=arr.shape).astype(np.float32)
    out = Image.fromarray((np.clip(arr, 0.0, 1.0) * 255).astype(np.uint8))
    if rng.random() < 0.65:
        out = out.filter(ImageFilter.GaussianBlur(radius=rng.uniform(0.4, 0.9)))
    buf = io.BytesIO()
    out.save(buf, format="JPEG", quality=rng.randint(50, 80))
    buf.seek(0)
    out = Image.open(buf).convert("RGB").resize((A4_SIZE, A4_SIZE), Image.BICUBIC)
    return np.asarray(out, dtype=np.uint8)
