"""ArtLens - DIP ön işleme (Kişi 2).

Fonksiyonlar arasında görüntü her zaman RGB, uint8, (H, W, 3) olarak dolaşır.

Adımlar:
    "detect"        -> tablonun dört köşesini bulur (kenar tespiti + kontur)
    "perspective"   -> tabloyu düz, önden bakılmış hale getirir
    "white_balance" -> (Çarşamba) gray-world beyaz dengesi
    "clahe"         -> (Çarşamba) LAB'ın L kanalında CLAHE
    "glare"         -> (Çarşamba) parlama tespiti + inpainting
"""

import cv2
import numpy as np

ALL_STEPS = ["detect", "perspective", "white_balance", "clahe", "glare"]

# Tespit sırasında görüntü bu boyuta küçültülür (hız ve gürültüye karşı).
DETECT_MAX_SIDE = 800
# Tablo, fotoğrafın en az bu oranını kaplamalı; daha küçük şekiller yok sayılır.
MIN_AREA_RATIO = 0.10
# Bulunan dörtgenin HER kenarının en az bu oranı gerçek kenar piksellerinin üzerinden geçmeli.
# Böylece rastgele çizgilerden oluşan "hayali" dörtgenler (ör. yüzün üzerinden geçen bir kenar) elenir.
MIN_EDGE_SUPPORT = 0.5


def preprocess(img, steps=None):
    """img: RGB, uint8, (H, W, 3).
    steps: açık adımlar listesi. None ise hepsi açık.
    Döner: düzeltilmiş tablo görüntüsü (RGB, uint8).
    """
    if steps is None:
        steps = ALL_STEPS
    out = img

    if "detect" in steps and "perspective" in steps:
        quad = detect_painting(out)
        if quad is not None:          # bulunamazsa görüntüyü olduğu gibi kullan
            out = warp_painting(out, quad)

    # Çarşamba eklenecek adımlar; şimdilik görüntüyü değiştirmiyorlar.
    if "white_balance" in steps:
        pass
    if "clahe" in steps:
        pass
    if "glare" in steps:
        pass

    return out


def detect_painting(img):
    """Tablonun dört köşesini bulur.
    Döner: orijinal görüntü koordinatlarında (4, 2) float32 dizi
           [sol-üst, sağ-üst, sağ-alt, sol-alt] ya da bulunamazsa None.
    """
    h, w = img.shape[:2]
    scale = DETECT_MAX_SIDE / max(h, w)
    small = cv2.resize(img, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA) if scale < 1 else img
    if scale >= 1:
        scale = 1.0

    sh, sw = small.shape[:2]
    min_area = MIN_AREA_RATIO * sh * sw

    # 1) Kenar haritası. Tablo ile zemin bazen parlaklıkta değil renkte ayrışır,
    #    o yüzden Canny'yi R, G, B kanallarında ayrı ayrı çalıştırıp birleştiririz.
    #    Gaussian bulanıklaştırma ince doku ve gürültünün kenar sayılmasını engeller.
    edges = np.zeros((sh, sw), np.uint8)
    for ch in cv2.split(cv2.GaussianBlur(small, (5, 5), 0)):
        med = float(np.median(ch))
        edges |= cv2.Canny(ch, int(max(0, 0.66 * med)), int(min(255, 1.33 * med)))

    # 2) Olasılıksal Hough dönüşümü: yalnızca UZUN düz çizgileri al (tablo kenarları).
    #    maxLineGap aynı doğru üzerindeki kopuk parçaları birleştirir; kısa çizgiler
    #    (tablonun içindeki fırça darbeleri, arka plandaki küçük nesneler) elenir.
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=60,
                            minLineLength=int(0.20 * min(sh, sw)),
                            maxLineGap=int(0.03 * max(sh, sw)))
    if lines is not None:
        # 3) Uzun çizgilerin uç noktalarının dışbükey zarfı ≈ tablonun dış sınırı.
        pts = lines.reshape(-1, 2).astype(np.float32)
        hull = cv2.convexHull(pts)
        if cv2.contourArea(hull) >= min_area:
            quad = order_corners(hull_to_quad(hull))
            if min(edge_support(edges, quad)) >= MIN_EDGE_SUPPORT:
                return quad / scale

    # 4) Yedek yöntem: morfolojik kapama + kontur zarfı.
    k = max(5, int(0.015 * max(sh, sw)) | 1)
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (k, k)))
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        hull = max((cv2.convexHull(c) for c in contours), key=cv2.contourArea)
        if cv2.contourArea(hull) >= min_area:
            quad = order_corners(hull_to_quad(hull))
            if min(edge_support(edges, quad)) >= MIN_EDGE_SUPPORT:
                return quad / scale

    # 5) Güvenilir bir dörtgen yok: tablo bulunamadı say.
    return None


def edge_support(edges, quad, samples=100, tol=3):
    """Dörtgenin her kenarı boyunca, noktaların ne kadarının gerçek bir kenar pikseline
    (tol piksel yakınında) denk geldiğini ölçer. Döner: 4 kenar için 0–1 arası oranlar."""
    near = cv2.dilate(edges, np.ones((2 * tol + 1, 2 * tol + 1), np.uint8))
    h, w = edges.shape
    support = []
    for i in range(4):
        p, q = quad[i], quad[(i + 1) % 4]
        t = np.linspace(0, 1, samples)[:, None]
        pts = np.round(p + t * (q - p)).astype(int)
        xs, ys = np.clip(pts[:, 0], 0, w - 1), np.clip(pts[:, 1], 0, h - 1)
        support.append(float((near[ys, xs] > 0).mean()))
    return support


def hull_to_quad(hull):
    """Dışbükey zarfı, toleransı adım adım artırarak 4 köşeye indirger.
    4 köşeye inmezse zarfı saran en küçük dönmüş dikdörtgeni döndürür."""
    peri = cv2.arcLength(hull, True)
    for eps in np.linspace(0.01, 0.10, 19):
        approx = cv2.approxPolyDP(hull, eps * peri, True)
        if len(approx) == 4:
            return approx.reshape(4, 2).astype(np.float32)
        if len(approx) < 4:
            break
    return cv2.boxPoints(cv2.minAreaRect(hull)).astype(np.float32)


def order_corners(pts):
    """Köşeleri [sol-üst, sağ-üst, sağ-alt, sol-alt] sırasına koyar."""
    s = pts.sum(axis=1)                 # x + y: sol-üstte en küçük, sağ-altta en büyük
    d = np.diff(pts, axis=1).ravel()    # y - x: sağ-üstte en küçük, sol-altta en büyük
    return np.array([pts[np.argmin(s)], pts[np.argmin(d)],
                     pts[np.argmax(s)], pts[np.argmax(d)]], dtype=np.float32)


def warp_painting(img, quad):
    """Dört köşeyi dikdörtgene eşleyen perspektif dönüşümü (homografi) uygular."""
    tl, tr, br, bl = quad
    width = int(round(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl))))
    height = int(round(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl))))
    dst = np.array([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(quad, dst)
    return cv2.warpPerspective(img, M, (width, height), flags=cv2.INTER_CUBIC)


def draw_quad(img, quad, color=(0, 255, 0)):
    """Hata ayıklama için: bulunan köşeleri görüntünün üzerine çizer."""
    out = img.copy()
    if quad is not None:
        t = max(2, max(img.shape[:2]) // 300)
        cv2.polylines(out, [quad.astype(np.int32)], True, color, t)
        for p in quad.astype(np.int32):
            cv2.circle(out, tuple(int(v) for v in p), 3 * t, (255, 0, 0), -1)
    return out