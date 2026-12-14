"""ArtLens - DIP ön işleme (Kişi 2).

Fonksiyonlar arasında görüntü her zaman RGB, uint8, (H, W, 3) olarak dolaşır.

Adımlar (çalışma sırasıyla). Her biri `steps` listesiyle ayrı ayrı açılıp kapatılır:
    "perspective"   -> tablonun dört köşesini bulur (Canny + Hough + kenar desteği) ve
                       tabloyu düz, önden bakılmış hale getirir (homografi)
    "trim"          -> kenardaki dokusuz şeritleri (ör. laptop ekranının çerçevesi) kırpar;
                       yalnızca "perspective" açıkken ve tablo bulunduğunda çalışır
    "glare"         -> parlama lekelerini bulur (HSV: çok parlak + renksiz) ve inpainting ile doldurur
    "white_balance" -> gray-world beyaz dengesi (renk kaymasını düzeltir)
    "clahe"         -> LAB'ın L kanalında CLAHE (yerel kontrast; renkleri bozmadan)

Parlama, beyaz dengesi ve kontrast değişmeden önce, yani orijinal renklerde aranır.

Kullanım:
    preprocess(img)                          # tüm adımlar açık
    preprocess(img, steps=[])                # hiçbir adım yok (görüntü aynen döner)
    preprocess(img, steps=["perspective", "clahe"])
    preprocess_stages(img)                   # her adımdan sonraki ara görüntüler (rapor/demo için)
"""

import cv2
import numpy as np

ALL_STEPS = ["perspective", "trim", "glare", "white_balance", "clahe"]

# Tespit sırasında görüntü bu boyuta küçültülür (hız ve gürültüye karşı).
DETECT_MAX_SIDE = 800
# Tablo, fotoğrafın en az bu oranını kaplamalı; daha küçük şekiller yok sayılır.
MIN_AREA_RATIO = 0.10
# Bulunan dörtgenin HER kenarının en az bu oranı gerçek kenar piksellerinin üzerinden geçmeli.
# Böylece rastgele çizgilerden oluşan "hayali" dörtgenler (ör. yüzün üzerinden geçen bir kenar) elenir.
MIN_EDGE_SUPPORT = 0.5
# Bir Hough çizgisinin "gerçek kenar" sayılması için üzerindeki kenar pikseli oranı.
MIN_LINE_CONTINUITY = 0.85

# Kenar kırpma: her kenardan en fazla bu oran kadar gerçekten düz/dokusuz şerit kesilir.
# Göreli medyanın yanında mutlak Sobel ve standart sapma sınırı kullanılır; böylece
# koyu Barok arka planlı tablolarda (ör. Caravaggio) tablonun kendi karanlık alanı kesilmez.
TRIM_MAX_FRAC = 0.10
TRIM_MAX_FLAT_TEX = 3.5
TRIM_MAX_FLAT_STD = 5.0
# Parlama: HSV'de V bu değerin üstünde VE S bu değerin altındaysa parlama sayılır.
GLARE_MIN_V = 235
GLARE_MAX_S = 40
# Parlama alanı görüntünün bu oranından büyükse inpainting yapılmaz (o artık "leke" değil).
GLARE_MAX_FRAC = 0.15
# Beyaz dengesi: düzeltme şiddeti (1 = tam gray-world, 0 = hiç) ve kazanç sınırları.
# Tablolar çoğu zaman gerçekten tek bir renge baskındır (ör. sıcak kahverengi); tam
# gray-world bunları griye/maviye çeker. Bu yüzden yarı şiddet kullanıyoruz.
WB_STRENGTH = 0.5
WB_GAIN_RANGE = (0.75, 1.33)
# CLAHE ayarları
CLAHE_CLIP = 2.0
CLAHE_TILES = (8, 8)


def preprocess(img, steps=None):
    """img: RGB, uint8, (H, W, 3).
    steps: açık adımlar listesi (ALL_STEPS'ten). None ise hepsi açık, [] ise hiçbiri.
    Döner: düzeltilmiş tablo görüntüsü (RGB, uint8).
    """
    return _run(_check_image(img), _check_steps(steps))


def preprocess_stages(img, steps=None):
    """preprocess() ile aynı adımları uygular ama her adımdan sonraki görüntüyü de döndürür.
    Rapordaki "DIP öncesi/sonrası" görselleri ve demo için.
    Döner: [(ad, görüntü), ...]. İlk eleman ("input", img), son elemanın görüntüsü
    preprocess() çıktısıyla aynıdır. Tablo bulunursa köşeleri çizilmiş ("detect", ...) da eklenir.
    """
    stages = [("input", _check_image(img))]
    _run(img, _check_steps(steps), stages)
    return stages


def _run(img, steps, stages=None):
    """Adımları sırayla uygular. stages bir liste ise her ara görüntü (ad, görüntü) olarak eklenir."""
    def keep(name, im):
        if stages is not None:
            stages.append((name, im))

    out = img
    if "perspective" in steps:
        quad = detect_painting(out)
        if quad is not None:          # bulunamazsa görüntüyü olduğu gibi kullan
            keep("detect", draw_quad(out, quad))
            out = warp_painting(out, quad)
            keep("perspective", out)
            if "trim" in steps:
                out = trim_borders(out)
                keep("trim", out)
    if "glare" in steps:
        out = remove_glare(out)
        keep("glare", out)
    if "white_balance" in steps:
        out = white_balance(out)
        keep("white_balance", out)
    if "clahe" in steps:
        out = apply_clahe(out)
        keep("clahe", out)
    return out


def auto_select_dip_steps(img):
    """Görüntünün türüne göre yalnızca gerekli DIP adımlarını otomatik seçer.

    - Saf dijital beyaz/siyah kenarlı ekran görüntüsü -> yalnızca ['perspective', 'trim']
    - Kenarsız temiz dijital tablo                    -> [] (renklere dokunmaz)
    - Gerçek kamera / A4 fotoğrafı                    -> ['perspective', 'trim', 'glare', 'white_balance']
    - Düşük kontrastlı / ekran kamera fotoğrafı       -> + ['clahe']

    Döner: (steps_list, detected_mode)
    """
    _check_image(img)
    h, w = img.shape[:2]
    m = max(4, int(0.04 * min(h, w)))
    border = np.concatenate(
        [
            img[:m, :].reshape(-1, 3),
            img[-m:, :].reshape(-1, 3),
            img[:, :m].reshape(-1, 3),
            img[:, -m:].reshape(-1, 3),
        ],
        axis=0,
    )

    # 1) Dijital ekran görüntüsü: kenarlarda saf dijital beyaz (>=250) veya saf siyah (<=5)
    pure_white = float(((border[:, 0] >= 250) & (border[:, 1] >= 250) & (border[:, 2] >= 250)).mean())
    pure_black = float(((border[:, 0] <= 5) & (border[:, 1] <= 5) & (border[:, 2] <= 5)).mean())
    if pure_white >= 0.45 or pure_black >= 0.45:
        return ["perspective", "trim"], "screenshot_crop_only"

    # 2) Kamera fotoğrafı (kağıt/duvar/çerçeve arka planlı) vs temiz tam-ekran dijital tablo
    quad = detect_painting(img)
    area_ratio = float(cv2.contourArea(quad) / (h * w)) if quad is not None else 0.0
    gray = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32), (3, 3), 0)
    sob = np.abs(cv2.Sobel(gray, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(gray, cv2.CV_32F, 0, 1))

    # Bulunan dörtgen gerçekten düz bir arka planla çevrili tablo mu, yoksa tablonun
    # içinde (ör. ufuk/su çizgisinde) oluşmuş sahte bir dikdörtgen mi kontrol et.
    valid_surround_quad = False
    if quad is not None and 0.15 <= area_ratio <= 0.95:
        mask = np.zeros((h, w), dtype=np.uint8)
        cv2.fillConvexPoly(mask, quad.astype(np.int32), 255)
        if (mask == 0).any() and (mask > 0).any():
            out_sob = float(sob[mask == 0].mean())
            in_sob = float(sob[mask > 0].mean())
            if out_sob < 25.0 and out_sob < 0.42 * max(in_sob, 1e-3):
                valid_surround_quad = True

    border_tex = float(
        np.mean([sob[:m, :].mean(), sob[-m:, :].mean(), sob[:, :m].mean(), sob[:, -m:].mean()])
    )
    inner_tex = float(sob[m:-m, m:-m].mean()) if (h > 2 * m and w > 2 * m) else border_tex

    roi = warp_painting(img, quad) if valid_surround_quad else img
    l_ch = cv2.cvtColor(roi, cv2.COLOR_RGB2LAB)[..., 0]
    p5, p95 = np.percentile(l_ch, [5, 95])
    dyn_range = float(p95 - p5)

    border_hsv = cv2.cvtColor(border.reshape(1, -1, 3), cv2.COLOR_RGB2HSV).reshape(-1, 3)
    low_sat_border = float((border_hsv[:, 1] <= 45).mean())
    has_camera_surround = valid_surround_quad or (
        low_sat_border >= 0.55 and border_tex < 25.0 and border_tex < 0.65 * max(inner_tex, 1e-3)
    )

    if not has_camera_surround and (dyn_range >= 100.0 or float(p5) < 35.0):
        return [], "clean_digital"

    steps = []
    if has_camera_surround:
        steps.extend(["perspective", "trim"])
    steps.extend(["glare", "white_balance"])
    # CLAHE yalnızca gerçekten puslu/soluk veya aşırı dar kontrastlı fotoğraflarda açılsın;
    # koyu Barok/chiaroscuro tablolarda (p5 düşük) siyahları grileştirmesin.
    if dyn_range < 85.0 or (dyn_range < 110.0 and float(p5) >= 40.0):
        steps.append("clahe")
        return steps, "camera_photo_low_contrast"
    return steps, "camera_photo"


def _check_steps(steps):
    """Adım adlarını doğrular. Yazım hatası sessizce yok sayılırsa ablation deneyi
    yanlış sonuç verir (adım kapalı sanılır ama aslında hiç açılmamıştır)."""
    if steps is None:
        return list(ALL_STEPS)
    if isinstance(steps, str):
        raise TypeError(f'steps bir liste olmalı, ör. ["{steps}"]')
    unknown = [s for s in steps if s not in ALL_STEPS]
    if unknown:
        raise ValueError(f"Bilinmeyen adım(lar): {unknown}. Geçerli adımlar: {ALL_STEPS}")
    return list(steps)


def _check_image(img):
    """Ortak görüntü formatını kontrol eder: RGB, uint8, (H, W, 3)."""
    if not isinstance(img, np.ndarray) or img.ndim != 3 or img.shape[2] != 3 or img.dtype != np.uint8:
        got = f"{type(img).__name__} {getattr(img, 'shape', '')} {getattr(img, 'dtype', '')}"
        raise ValueError(f"Görüntü RGB, uint8, (H, W, 3) olmalı; gelen: {got}")
    return img


def trim_borders(
    img,
    max_frac=TRIM_MAX_FRAC,
    max_flat_tex=TRIM_MAX_FLAT_TEX,
    max_flat_std=TRIM_MAX_FLAT_STD,
):
    """Kenarlardaki dokusuz şeritleri (ekran çerçevesi, siyah/beyaz boşluk) kırpar.
    Her satırın yatay, her sütunun dikey ortalama türev büyüklüğüne (Sobel) ve
    parlaklık standart sapmasına bakar: yalnızca gerçekten tekdüze ve dokusuz
    çerçeveler kesilir, koyu arka planlı tabloların içi korunur."""
    gray = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
    gray = cv2.GaussianBlur(gray, (3, 3), 0)
    h, w = gray.shape
    row_tex = np.abs(cv2.Sobel(gray, cv2.CV_32F, 1, 0)).mean(axis=1)   # satır başına doku
    col_tex = np.abs(cv2.Sobel(gray, cv2.CV_32F, 0, 1)).mean(axis=0)   # sütun başına doku
    row_std = gray.std(axis=1)
    col_std = gray.std(axis=0)
    r_thr = min(0.4 * float(np.median(row_tex)), float(max_flat_tex))
    c_thr = min(0.4 * float(np.median(col_tex)), float(max_flat_tex))

    def first_textured(tex, std, thr, limit):
        for i in range(limit):
            if tex[i] >= thr or std[i] >= max_flat_std:
                return i
        return limit

    lim_h, lim_w = int(max_frac * h), int(max_frac * w)
    top = first_textured(row_tex, row_std, r_thr, lim_h)
    bottom = h - first_textured(row_tex[::-1], row_std[::-1], r_thr, lim_h)
    left = first_textured(col_tex, col_std, c_thr, lim_w)
    right = w - first_textured(col_tex[::-1], col_std[::-1], c_thr, lim_w)
    return img[top:bottom, left:right]


def remove_glare(img):
    """Parlama lekelerini bulur ve çevresindeki renklerle doldurur.
    Parlama = çok parlak (V yüksek) ve neredeyse renksiz (S düşük) pikseller."""
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    mask = ((hsv[..., 2] >= GLARE_MIN_V) & (hsv[..., 1] <= GLARE_MAX_S)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))   # tek piksellik gürültüyü at
    frac = (mask > 0).mean()
    if frac == 0 or frac > GLARE_MAX_FRAC:
        return img
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))                         # lekenin parlak halesini de al
    return cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA)


def white_balance(img):
    """Gray-world beyaz dengesi: her kanalın ortalamasını genel ortalamaya eşitler.
    Varsayım: sahnenin ortalama rengi gridir. Tek renge baskın tablolarda (ör. sıcak kahverengi)
    bu varsayım tutmaz; o yüzden kazançlar WB_GAIN_RANGE ile sınırlandırılır."""
    f = img.astype(np.float32)
    means = f.reshape(-1, 3).mean(axis=0)
    gains = (means.mean() / np.maximum(means, 1e-6)) ** WB_STRENGTH
    gains = np.clip(gains, *WB_GAIN_RANGE)
    return np.clip(f * gains, 0, 255).astype(np.uint8)


def apply_clahe(img):
    """Yerel kontrastı artırır. Sadece LAB'ın parlaklık (L) kanalına uygulanır,
    böylece renk tonları (a, b) değişmez."""
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
    clahe = cv2.createCLAHE(clipLimit=CLAHE_CLIP, tileGridSize=CLAHE_TILES)
    lab[..., 0] = clahe.apply(lab[..., 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)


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
    near = cv2.dilate(edges, np.ones((7, 7), np.uint8))   # kenar desteği için ±3 px tolerans
    if lines is not None:
        # 3) Uzun çizgileri yatay/dikey diye ayır; her (üst, alt, sol, sağ) dörtlüsünün
        #    kesişimlerinden bir dörtgen kur ve dört kenarı da gerçek kenarlar üzerinde
        #    duranlar arasından en iyisini seç. Böylece perde, klavye gibi ilgisiz
        #    çizgiler dörtgene karışmaz.
        tight = cv2.dilate(edges, np.ones((3, 3), np.uint8))   # ±1 px: çizgi kesintisizliği için
        quad = quad_from_lines(lines, near, tight, min_area)
        if quad is not None:
            return quad / scale

    # 4) Yedek yöntem: morfolojik kapama + kontur zarfı.
    k = max(5, int(0.015 * max(sh, sw)) | 1)
    closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (k, k)))
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        hull = max((cv2.convexHull(c) for c in contours), key=cv2.contourArea)
        if cv2.contourArea(hull) >= min_area:
            quad = order_corners(hull_to_quad(hull))
            if plausible_quad(quad) and min(edge_support(near, quad)) >= MIN_EDGE_SUPPORT:
                return quad / scale

    # 5) Güvenilir bir dörtgen yok: tablo bulunamadı say.
    return None


def quad_from_lines(lines, near, tight, min_area, top_k=15):
    """Hough çizgilerinden en iyi dörtgeni seçer (bkz. detect_painting adım 3)."""
    segs = lines.reshape(-1, 4).astype(np.float32)
    # Tablonun yoğun dokusundaki dağınık kenar noktaları Hough'a "sahte" uzun çizgiler
    # olarak görünür. Gerçek bir kenar boyunca kenar pikselleri kesintisizdir; o yüzden
    # üzerinde en az %85 kenar pikseli olmayan çizgileri atarız.
    segs = segs[np.array([continuity(tight, s) for s in segs]) >= MIN_LINE_CONTINUITY]
    if len(segs) < 4:
        return None
    dx, dy = segs[:, 2] - segs[:, 0], segs[:, 3] - segs[:, 1]
    angle = np.degrees(np.arctan2(dy, dx)) % 180
    length = np.hypot(dx, dy)
    is_h = (angle < 35) | (angle > 145)          # yataya yakın (perspektif için ±35°)
    is_v = (angle > 55) & (angle < 125)          # dikeye yakın
    horiz = segs[is_h][np.argsort(-length[is_h])][:top_k]   # en uzun top_k çizgi
    vert = segs[is_v][np.argsort(-length[is_v])][:top_k]
    if len(horiz) < 2 or len(vert) < 2:
        return None

    h, w = near.shape
    mid_y = (horiz[:, 1] + horiz[:, 3]) / 2
    mid_x = (vert[:, 0] + vert[:, 2]) / 2
    best, best_score = None, -1.0
    for i in range(len(horiz)):
        for j in range(i + 1, len(horiz)):
            if abs(mid_y[i] - mid_y[j]) < 0.2 * h:          # üst ve alt kenar birbirine çok yakın
                continue
            top, bot = (horiz[i], horiz[j]) if mid_y[i] < mid_y[j] else (horiz[j], horiz[i])
            for k in range(len(vert)):
                for m in range(k + 1, len(vert)):
                    if abs(mid_x[k] - mid_x[m]) < 0.2 * w:  # sol ve sağ kenar birbirine çok yakın
                        continue
                    left, right = (vert[k], vert[m]) if mid_x[k] < mid_x[m] else (vert[m], vert[k])
                    corners = [intersect(top, left), intersect(top, right),
                               intersect(bot, right), intersect(bot, left)]
                    if any(c is None for c in corners):
                        continue
                    quad = np.array(corners, np.float32)
                    # Köşeler fotoğrafın içinde (en fazla %2 dışında) olmalı.
                    if (quad[:, 0].min() < -0.02 * w or quad[:, 0].max() > 1.02 * w or
                            quad[:, 1].min() < -0.02 * h or quad[:, 1].max() > 1.02 * h):
                        continue
                    area = cv2.contourArea(quad)
                    if area < min_area or not cv2.isContourConvex(quad.reshape(-1, 1, 2)):
                        continue
                    if not plausible_quad(quad):
                        continue
                    support = min(edge_support(near, quad))
                    if support < MIN_EDGE_SUPPORT:
                        continue
                    # Önce kenar desteği + alan, karşılıklı kenarları aşırı yamuk adaylara ceza.
                    opp_diff = _max_opposite_angle_diff(quad)
                    score = support + 0.55 * area / (w * h) - 0.008 * opp_diff
                    if score > best_score:
                        best, best_score = quad, score
    return best


def _max_opposite_angle_diff(quad):
    """Karşılıklı kenar çiftlerinin (üst-alt, sol-sağ) en büyük açı farkı (derece)."""
    vecs = [quad[(i + 1) % 4] - quad[i] for i in range(4)]
    angs = [float(np.degrees(np.arctan2(v[1], v[0])) % 180.0) for v in vecs]

    def _diff(a, b):
        d = abs(a - b) % 180.0
        return min(d, 180.0 - d)

    return max(_diff(angs[0], angs[2]), _diff(angs[1], angs[3]))


def plausible_quad(quad):
    """Bir tablonun fotoğraftaki görüntüsü olabilecek bir dörtgen mi?
    - en-boy oranı 1:3 ile 3:1 arasında (ince şeritler tablo değil)
    - karşılıklı kenarlar birbirinin en az yarısı kadar (aşırı perspektif yok)
    - karşılıklı kenar açı farkı en fazla 25° (tek kenarı aşırı içeri yatmış sahte yamukları eler)
    - köşe açıları 55°–125° arasında (dikdörtgenin makul perspektif hali)"""
    sides = [np.linalg.norm(quad[(i + 1) % 4] - quad[i]) for i in range(4)]
    top, right, bottom, left = sides
    width, height = (top + bottom) / 2, (left + right) / 2
    if height == 0 or not (1 / 3 <= width / height <= 3):
        return False
    if min(top, bottom) < 0.5 * max(top, bottom) or min(left, right) < 0.5 * max(left, right):
        return False
    if _max_opposite_angle_diff(quad) > 25.0:
        return False
    for i in range(4):
        a, b = quad[i - 1] - quad[i], quad[(i + 1) % 4] - quad[i]
        cos = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)
        if not (55 <= np.degrees(np.arccos(np.clip(cos, -1, 1))) <= 125):
            return False
    return True


def continuity(near, seg, samples=100):
    """Bir doğru parçası boyunca noktaların ne kadarının kenar pikseline denk geldiği (0–1)."""
    h, w = near.shape
    t = np.linspace(0, 1, samples)[:, None]
    pts = np.round(seg[:2] + t * (seg[2:] - seg[:2])).astype(int)
    xs, ys = np.clip(pts[:, 0], 0, w - 1), np.clip(pts[:, 1], 0, h - 1)
    return float((near[ys, xs] > 0).mean())


def intersect(s1, s2):
    """İki doğru parçasının (sonsuz doğru olarak) kesişim noktası; paralellerse None."""
    x1, y1, x2, y2 = s1
    x3, y3, x4, y4 = s2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-6:
        return None
    a, b = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)


def edge_support(near, quad, samples=100):
    """Dörtgenin her kenarı boyunca noktaların ne kadarının bir kenar pikselinin yakınına
    denk geldiğini ölçer. near: genişletilmiş (dilate) kenar haritası.
    Döner: 4 kenar için 0–1 arası oranlar."""
    h, w = near.shape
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