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
