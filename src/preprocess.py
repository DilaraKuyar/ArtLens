"""ArtLens - DIP ön işleme (Kişi 2).

Fonksiyonlar arasında görüntü her zaman RGB, uint8, (H, W, 3) olarak dolaşır.

Adımlar (çalışma sırasıyla). Her biri `steps` listesiyle ayrı ayrı açılıp kapatılır:
    "perspective"   -> tabloyu bulur (dörtgen ya da elips) ve kırpar:
                       dörtgen -> homografi ile önden bakış; kenarları eksenlere paralelse
                       (ekran görüntüsü) yeniden örnekleme yapmadan piksel piksel kesilir;
                       elips (tondo/oval) -> döndürülüp dik hale getirilir, elips dışı beyaz
    "trim"          -> kırpılan görüntünün kenarındaki tamamen düz şeritleri atar;
                       yalnızca "perspective" açıkken ve tablo bulunduğunda çalışır
    "paper_white"   -> tablo beyaz kâğıda basılıysa (A4) kâğıdı beyaz referans alır: kâğıt
                       halkasının rengi beyaza çekilir (kanal kazançları), sonra baskının
                       açılan orta tonları gama ile geri koyulaştırılır. Kâğıt yoksa (çerçeve,
                       ekran, renkli duvar) hiçbir şey yapmaz. Kırpmadan önce, tam fotoğrafta çalışır.
    "glare"         -> parlama lekelerini bulur (HSV: çok parlak + renksiz) ve inpainting ile doldurur
    "white_balance" -> gray-world beyaz dengesi
    "clahe"         -> LAB'ın L kanalında CLAHE

Tablo bulma (find_painting) üç aşamalıdır:
    1. Aday üretimi: Lab kanallarında Canny -> morfolojik kapama (3 ölçek) -> İÇ İÇE tüm
       konturlar (RETR_LIST). Her konturdan bir dörtgen (approxPolyDP) ve bir elips (fitEllipse).
       İç içe konturlar sayesinde A4 kâğıdı da, içindeki tablo da aday olur. Ayrıca Hough
       çizgilerinin kesişimlerinden dörtgenler (kenarı kopuk tablolar için). Her aday, yakınındaki
       ve sınıra dik gradyanlı kenar piksellerine yeniden uydurulur.
    2. Puanlama: sınır boyunca kenar desteği + sınırın iki yanı arasındaki Lab renk farkı
       + sınırın hemen dışındaki halkanın düzlüğü (kâğıt, duvar, ekran çerçevesi düzdür).
       Tablonun kendi kenarı bu üç ölçütte de kâğıt kenarından güçlüdür.
    3. Baskı payı: bölge beyaz kâğıt üzerindeyse, görselin kâğıda basılı krem kenar boşluğu
       da (dijital görselin parçası olduğu için) sınıra katılır.
    4. Çerçeve soyma: seçilen bölgenin içinde, eşit kalınlıkta bir halka bırakan güçlü bir
       iç aday varsa (çerçeve, paspartu, ekran kenarı) içe doğru ilerlenir.

Dijital/kamera ayrımı (classify_source): kamera fotoğrafında tablonun sınırı hiçbir zaman
piksel hassasiyetinde eksenlere paralel olmaz; dijital görselde ya hiç zemin yoktur ya da
kenar boşluğu eksenlere tam paraleldir. auto_select_dip_steps bu ayrıma göre adım seçer;
dijital görsele renk adımı hiçbir zaman uygulanmaz.

Kullanım:
    preprocess(img)                          # tüm adımlar açık
    preprocess(img, steps=[])                # hiçbir adım yok (görüntü aynen döner)
    preprocess(img, steps=["perspective"])
    preprocess_stages(img)                   # her adımdan sonraki ara görüntüler (rapor/demo için)
    steps, mode = auto_select_dip_steps(img) # görüntüye uygun adımlar
"""

import hashlib

import cv2
import numpy as np

ALL_STEPS = ["perspective", "trim", "paper_white", "glare", "white_balance", "clahe"]

# Kamera fotoğrafında otomatik modda açılan adımlar. "paper_white" yalnızca stil modelinin
# girdisine uygulanır; eşleştirme (SIFT/ResNet) renk düzeltmesiz kırpımla yapılır
# (bkz. pipeline.analyze ve match_steps).
CAMERA_STEPS = ["perspective", "trim", "paper_white"]
# Eşleştirme girdisinde kullanılmayan adımlar.
STYLE_ONLY_STEPS = ("paper_white",)

# Tespit sırasında görüntü bu boyuta küçültülür (hız ve gürültüye karşı).
DETECT_MAX_SIDE = 800
# Aday bölge fotoğrafın en az bu oranını kaplamalı.
MIN_AREA_RATIO = 0.03
# Kareyi neredeyse tamamen kaplayan aday kırpılacak bir şey bırakmaz (çoğu zaman görüntü kenarıdır).
MAX_AREA_RATIO = 0.92
# Sınırının bu oranından fazlası görüntü kenarına yapışık aday, görüntü kenarıdır, tablo değil.
MAX_BORDER_FRAC = 0.25
BORDER_MARGIN = 0.015
# Morfolojik kapama çekirdek boyları (kopuk kenarları birleştirir).
CLOSE_SIZES = (3, 5, 9)
# Bir adayın tablo sayılması için gereken en düşük değerler.
MIN_SUPPORT_MEAN = 0.70      # sınır noktalarının kenar pikseline yakın olma oranı
MIN_SUPPORT_SIDE = 0.40      # en zayıf kenarın (elipste en zayıf çeyreğin) desteği
MIN_CONTRAST = 12.0          # sınırın içi ile dışı arasındaki Lab medyan farkı
MIN_SCORE = 1.6
# Dış halka içerden bu oranda (ve bu mutlak değerden) daha dokuluysa aday sahne içi nesnedir.
SURROUND_MAX_TEX_RATIO = 1.5
SURROUND_MAX_TEX_ABS = 20.0
# En dış adayın çevresi (kâğıt, duvar, masa) en fazla bu kadar dokulu olabilir.
TOP_MAX_FAR_TEX = 50.0
# Çerçeve soyma: iç adayın dış bölgeye göre alan oranı ve halka kalınlığı tutarlılığı.
PEEL_AREA = (0.04, 0.95)
PEEL_MAX_MARGIN_RATIO = 1.8
# Çerçeve halkası, dış bölgenin kenar uzunluğunun en fazla bu oranı kalınlıkta olabilir.
PEEL_MAX_RING_WIDTH = 0.30
PEEL_MIN_SUPPORT = 0.85
PEEL_MIN_CONTRAST = 20.0
# Halka düz sayılır: ortalama gradyanı iç bölgeninkinin bu oranından ve bu mutlak değerden küçükse.
PEEL_PLAIN_RING = 0.35
PEEL_PLAIN_ABS = 12.0
# Adayın dış halkasının en az bu oranı görüntünün içinde kalmalı (kareyi dolduran sahte adaylar).
MIN_VISIBLE_RING = 0.6
# Eksenlere paralellik toleransı: uzun kenarın bu oranı (en az 2 px). Altındaysa düz kesim.
AXIS_TOL_FRAC = 0.004

# Perspektif düzeltmesinden sonra her kenardan kesilen güvenlik payı (kısa kenarın oranı).
EDGE_INSET_FRAC = 0.012
# Kenar kırpma: her kenardan en fazla bu oran kadar gerçekten düz/dokusuz şerit kesilir.
TRIM_MAX_FRAC = 0.10
TRIM_MAX_FLAT_TEX = 3.5
TRIM_MAX_FLAT_STD = 5.0
# Kâğıt beyazı: kâğıt halkasının hedef rengi, sonrasında uygulanan gama (ayar yarısında seçildi),
# kanal kazancı sınırları ve kâğıt sayılma koşulları (halkanın renksiz ve parlak olması).
PAPER_TARGET = 250.0
PAPER_GAMMA = 1.2
PAPER_GAIN_RANGE = (0.8, 2.5)
PAPER_MAX_CHROMA = 20.0
PAPER_MIN_FRAC = 0.6
PAPER_MIN_L = 110
# Soyma: dış halka bu kadar parlak (Lab L, 0-255) ve dokusuzsa bölge kâğıt üzerindedir.
PAPER_SURROUND_MIN_L = 170
PAPER_SURROUND_MAX_TEX = 15.0
# Baskı kenar boşluğuna genişleme: yeni bölge en fazla bu kadar büyük olabilir (alan oranı).
EXPAND_MAX_AREA = 1.6
EXPAND_MIN_DARKER = 3.0
EXPAND_MIN_MARGIN = 0.015
# Parlama: HSV'de V bu değerin üstünde VE S bu değerin altındaysa parlama sayılır.
GLARE_MIN_V = 235
GLARE_MAX_S = 40
GLARE_MAX_FRAC = 0.15
# Beyaz dengesi
WB_STRENGTH = 0.5
WB_GAIN_RANGE = (0.75, 1.33)
# CLAHE
CLAHE_CLIP = 2.0
CLAHE_TILES = (8, 8)


# --------------------------------------------------------------------------- API

def preprocess(img, steps=None):
    """img: RGB, uint8, (H, W, 3).
    steps: açık adımlar listesi (ALL_STEPS'ten). None ise hepsi açık, [] ise hiçbiri.
    Döner: işlenmiş tablo görüntüsü (RGB, uint8). Girdi hiçbir zaman değiştirilmez.
    """
    return _run(_check_image(img), _check_steps(steps))


def preprocess_stages(img, steps=None):
    """preprocess() ile aynı adımları uygular ama her adımdan sonraki görüntüyü de döndürür.
    Döner: [(ad, görüntü), ...]. İlk eleman ("input", img); son elemanın görüntüsü
    preprocess() çıktısıyla aynıdır. Tablo bulunursa sınırı çizilmiş ("detect", ...) da eklenir.
    """
    stages = [("input", _check_image(img))]
    _run(img, _check_steps(steps), stages)
    return stages


def auto_select_dip_steps(img):
    """Görüntünün türüne göre DIP adımlarını seçer. Döner: (steps, mode).

    mode:
        "digital"          -> temiz dijital görsel; hiçbir adım yok (görüntü aynen döner)
        "digital_margin"   -> dijital görsel + düz kenar boşluğu/arayüz; yalnızca kesim
                              (eksenlere paralel olduğu için pikseller ve renkler değişmez)
        "camera"           -> kamera fotoğrafı, tablo bulundu: CAMERA_STEPS (kırpma + kâğıt beyazı;
                              kâğıt yoksa paper_white kendiliğinden hiçbir şey yapmaz)
        "camera_no_detect" -> kamera fotoğrafı ama güvenilir tablo yok: görüntüye dokunma
    """
    _check_image(img)
    det = find_painting(img)
    source = classify_source(img, det)
    if source == "digital":
        if det is not None and det["kind"] == "quad":
            return ["perspective"], "digital_margin"
        return [], "digital"
    if det is None:
        return [], "camera_no_detect"
    return list(CAMERA_STEPS), "camera"


def match_steps(steps):
    """Eşleştirme girdisi için adımlar: stil modeline özgü renk düzeltmeleri çıkarılır.
    Ölçüm: kâğıt beyazı stil sonucunu iyileştiriyor, SIFT doğrulamasını biraz düşürüyor."""
    return [s for s in steps if s not in STYLE_ONLY_STEPS]


def classify_source(img, det=None):
    """"digital" ya da "camera" döndürür.

    Kamera fotoğrafında bulunan sınır eksenlere piksel hassasiyetinde paralel olmaz (elle
    tutulan telefon hep biraz eğiktir). Dijital görselde zemin yoksa tablo bulunamaz; varsa
    (ekran görüntüsü kenar boşluğu, arayüz) sınır eksenlere tam paraleldir.
    Zemin bulunamazsa (tablo kareyi dolduruyor) görüntü dijital sayılır: bu durumda kırpılacak
    bir şey yoktur ve renklere dokunmamak en güvenli seçimdir.
    """
    _check_image(img)
    if det is None:
        det = find_painting(img)
    if det is None:
        return "digital"
    # Kareyi dolduran, eksenlere paralel elips: dijital oval/tondo görseli.
    if det["kind"] == "ellipse":
        (_, _), (a, b), ang = det["ellipse"]
        h, w = img.shape[:2]
        tilt = min(ang % 90, 90 - ang % 90)
        ex, ey = (a, b) if (ang % 180) < 45 or (ang % 180) > 135 else (b, a)
        if tilt <= 1.0 and ex >= 0.9 * w and ey >= 0.9 * h:
            return "digital"
    # Eksenlere piksel hassasiyetinde paralel düz kenarlar kamera fotoğrafında oluşmaz.
    if det["kind"] == "quad" and _is_axis_aligned(det["quad"]):
        return "digital"
    return "camera"


_DETECT_CACHE = {}   # aynı görüntü app'te birkaç kez aranıyor (adım seçimi, aşamalar, analiz)


def find_painting(img):
    """Tabloyu bulur. Döner: None ya da sözlük:
        kind:  "quad" ya da "ellipse"
        quad:  (4, 2) float32 [sol-üst, sağ-üst, sağ-alt, sol-alt] (elipste dışını saran dörtgen)
        ellipse: ((cx, cy), (eksen1, eksen2), açı) – yalnızca elipste
        poly:  sınır çokgeni (N, 2), orijinal görüntü koordinatlarında
        score: güven puanı
    """
    key = (img.shape, hashlib.md5(np.ascontiguousarray(img).data).hexdigest())
    if key not in _DETECT_CACHE:
        if len(_DETECT_CACHE) >= 8:
            _DETECT_CACHE.pop(next(iter(_DETECT_CACHE)))
        _DETECT_CACHE[key] = _find_painting(img)
    return _DETECT_CACHE[key]


def _find_painting(img):
    small, scale = _downscale(img, DETECT_MAX_SIDE)
    ctx = _Context(small)
    pool = []      # kenarı ve renk farkı yeterli tüm adaylar (soyma için)
    for kind, geom in _candidates(ctx):
        if not _plausible(kind, geom, ctx.shape):
            continue
        # Eksenlere tam paralel (dijital kenar boşluğu) adaylar zaten piksel doğruluğundadır.
        if not (kind == "quad" and _is_axis_aligned(geom)):
            kind, geom = _refine(ctx, kind, geom)
        if not _plausible(kind, geom, ctx.shape):
            continue
        if _border_fraction(kind, geom, ctx.shape) > MAX_BORDER_FRAC:
            continue
        f = _features(ctx, kind, geom)
        if f is None or f["area"] > MAX_AREA_RATIO:
            continue
        if f["smean"] >= MIN_SUPPORT_MEAN and f["smin"] >= MIN_SUPPORT_SIDE and f["contrast"] >= MIN_CONTRAST:
            pool.append((_score(f), kind, geom, f))
    # En dış seçim: puan eşiğini geçmeli. Çevresi içinden daha dokulu olan aday, bir sahnenin
    # içindeki nesnedir (ör. soyut tablonun içindeki düz renkli kare), tablonun kendisi değil.
    # Bu kural soyma adaylarına uygulanmaz: süslü çerçevenin içindeki tablonun dışı da dokuludur.
    top = [c for c in pool if c[0] >= MIN_SCORE and c[3]["t_far"] <= TOP_MAX_FAR_TEX
           and not (c[3]["t_far"] > SURROUND_MAX_TEX_RATIO * c[3]["t_in"] and c[3]["t_far"] > SURROUND_MAX_TEX_ABS)]
    if not top:
        return None
    best = _peel(ctx, max(top, key=lambda t: t[0]), pool)
    best = _expand_print_margin(ctx, best, pool)
    return _to_result(best, scale)


def detect_painting(img):
    """Geriye dönük uyumluluk: tablonun dört köşesi ya da None (elipste saran dörtgen)."""
    det = find_painting(_check_image(img))
    return None if det is None else det["quad"]


# --------------------------------------------------------------------- iç işleyiş

def _run(img, steps, stages=None):
    def keep(name, im):
        if stages is not None:
            stages.append((name, im))

    out = img
    det = find_painting(out) if ("perspective" in steps or "paper_white" in steps) else None
    if det is not None:
        keep("detect", draw_detection(out, det))
        if "paper_white" in steps:
            out = paper_white(out, det)
            keep("paper_white", out)
        if "perspective" in steps:
            out = rectify(out, det)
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


def _check_steps(steps):
    """Adım adlarını doğrular (yazım hatası sessizce yok sayılırsa ablation yanlış çıkar)."""
    if steps is None:
        return list(ALL_STEPS)
    if isinstance(steps, str):
        raise TypeError(f'steps bir liste olmalı, ör. ["{steps}"]')
    unknown = [s for s in steps if s not in ALL_STEPS]
    if unknown:
        raise ValueError(f"Bilinmeyen adım(lar): {unknown}. Geçerli adımlar: {ALL_STEPS}")
    return list(steps)


def _check_image(img):
    if not isinstance(img, np.ndarray) or img.ndim != 3 or img.shape[2] != 3 or img.dtype != np.uint8:
        got = f"{type(img).__name__} {getattr(img, 'shape', '')} {getattr(img, 'dtype', '')}"
        raise ValueError(f"Görüntü RGB, uint8, (H, W, 3) olmalı; gelen: {got}")
    return img


def _downscale(img, max_side):
    h, w = img.shape[:2]
    s = min(1.0, max_side / max(h, w))
    if s < 1:
        return cv2.resize(img, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA), s
    return img, 1.0


class _Context:
    """Küçültülmüş görüntü üzerinde bir kez hesaplanan haritalar."""

    def __init__(self, small):
        self.small = small
        self.shape = small.shape[:2]
        self.lab = cv2.cvtColor(small, cv2.COLOR_RGB2LAB).astype(np.float32)
        L = self.lab[..., 0]
        self.grad = cv2.magnitude(cv2.Sobel(L, cv2.CV_32F, 1, 0), cv2.Sobel(L, cv2.CV_32F, 0, 1))
        # Tablo ile zemin bazen parlaklıkta değil renkte ayrışır: Canny'yi L, a, b'de ayrı çalıştır.
        blur = cv2.GaussianBlur(small, (5, 5), 0)
        self.edges = np.zeros(self.shape, np.uint8)
        for ch in cv2.split(cv2.cvtColor(blur, cv2.COLOR_RGB2LAB)):
            self.edges |= cv2.Canny(ch, 20, 50)
        self.near = cv2.dilate(self.edges, np.ones((5, 5), np.uint8))   # ±2 px tolerans
        self.edge_pts = np.nonzero(self.edges)
        gx = cv2.Sobel(cv2.GaussianBlur(L, (5, 5), 0), cv2.CV_32F, 1, 0)
        gy = cv2.Sobel(cv2.GaussianBlur(L, (5, 5), 0), cv2.CV_32F, 0, 1)
        nrm = np.hypot(gx, gy) + 1e-6
        self._lab_u8 = cv2.cvtColor(blur, cv2.COLOR_RGB2LAB)
        self.edge_dir = np.stack([gx[self.edge_pts] / nrm[self.edge_pts], gy[self.edge_pts] / nrm[self.edge_pts]], 1)


def _region_masks(ctx):
    """Otsu eşiklemesiyle üç ikili maske: koyu bölgeler (L), doygun bölgeler (HSV S) ve
    renkli bölgeler (a, b kanallarının gri noktadan uzaklığı)."""
    lab = ctx._lab_u8
    hsv = cv2.cvtColor(cv2.GaussianBlur(ctx.small, (5, 5), 0), cv2.COLOR_RGB2HSV)
    chroma = np.clip(np.hypot(lab[..., 1].astype(np.float32) - 128, lab[..., 2].astype(np.float32) - 128) * 4,
                     0, 255).astype(np.uint8)
    out = []
    for ch, inv in ((lab[..., 0], True), (hsv[..., 1], False), (chroma, False)):
        mode = cv2.THRESH_BINARY_INV if inv else cv2.THRESH_BINARY
        _, m = cv2.threshold(ch, 0, 255, mode + cv2.THRESH_OTSU)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        out.append(m)
    return out


_Context.region_masks = _region_masks


def _candidates(ctx):
    h, w = ctx.shape
    min_area = MIN_AREA_RATIO * h * w
    seen = []
    for k in CLOSE_SIZES:
        closed = cv2.morphologyEx(ctx.edges, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
        contours, _ = cv2.findContours(closed, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        for c in contours:
            hull = cv2.convexHull(c)
            if cv2.contourArea(hull) < min_area:
                continue
            quad = _hull_to_quad(hull)
            if quad is not None and not _duplicate(seen, quad):
                seen.append(quad)
                yield "quad", quad
            if len(c) >= 20:
                (cx, cy), (a, b), ang = cv2.fitEllipse(c)
                yield "ellipse", ((cx, cy), (a, b), ang)
    for quad in _line_candidates(ctx):
        if not _duplicate(seen, quad):
            seen.append(quad)
            yield "quad", quad
    # Bölge adayları: zeminden (kâğıt, duvar) koyuluk ya da renk doygunluğuyla ayrışan bölgeler.
    # Kenarı yer yer kaybolan tabloları kenar haritasından bağımsız olarak yakalar.
    for mask in ctx.region_masks():
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        for c in contours:
            hull = cv2.convexHull(c)
            if cv2.contourArea(hull) < min_area:
                continue
            quad = _hull_to_quad(hull)
            if quad is not None and not _duplicate(seen, quad):
                seen.append(quad)
                yield "quad", quad
            if len(c) >= 20:
                yield "ellipse", cv2.fitEllipse(c)


def _line_candidates(ctx, top_k=12, keep=8):
    """Hough çizgilerinden dörtgen adayları: uzun yataya/dikeye yakın çizgilerin her
    (üst, alt, sol, sağ) dörtlüsünün kesişimleri. Kontur yönteminin kaçırdığı, kenarı kopuk
    ya da düşük kontrastlı tabloları yakalar."""
    h, w = ctx.shape
    lines = cv2.HoughLinesP(ctx.edges, 1, np.pi / 180, threshold=60,
                            minLineLength=int(0.15 * min(h, w)), maxLineGap=int(0.03 * max(h, w)))
    if lines is None:
        return []
    segs = lines.reshape(-1, 4).astype(np.float32)
    dx, dy = segs[:, 2] - segs[:, 0], segs[:, 3] - segs[:, 1]
    ang = np.degrees(np.arctan2(dy, dx)) % 180
    horiz = segs[(ang < 30) | (ang > 150)]
    vert = segs[(ang > 60) & (ang < 120)]
    horiz = horiz[np.argsort(-np.hypot(horiz[:, 2] - horiz[:, 0], horiz[:, 3] - horiz[:, 1]))][:top_k]
    vert = vert[np.argsort(-np.hypot(vert[:, 2] - vert[:, 0], vert[:, 3] - vert[:, 1]))][:top_k]
    if len(horiz) < 2 or len(vert) < 2:
        return []
    my = (horiz[:, 1] + horiz[:, 3]) / 2
    mx = (vert[:, 0] + vert[:, 2]) / 2
    found = []
    for i in range(len(horiz)):
        for j in range(i + 1, len(horiz)):
            if abs(my[i] - my[j]) < 0.12 * h:
                continue
            top, bot = (horiz[i], horiz[j]) if my[i] < my[j] else (horiz[j], horiz[i])
            for k in range(len(vert)):
                for m in range(k + 1, len(vert)):
                    if abs(mx[k] - mx[m]) < 0.12 * w:
                        continue
                    left, right = (vert[k], vert[m]) if mx[k] < mx[m] else (vert[m], vert[k])
                    corners = [_intersect(top, left), _intersect(top, right),
                               _intersect(bot, right), _intersect(bot, left)]
                    if any(c is None for c in corners):
                        continue
                    q = np.float32(corners)
                    if (q[:, 0].min() < -0.02 * w or q[:, 0].max() > 1.02 * w
                            or q[:, 1].min() < -0.02 * h or q[:, 1].max() > 1.02 * h):
                        continue
                    if not cv2.isContourConvex(q.reshape(-1, 1, 2)) or not _plausible("quad", q, ctx.shape):
                        continue
                    smin, smean = _boundary_support("quad", q, ctx.near)
                    if smin >= MIN_SUPPORT_SIDE:
                        found.append((smean + 0.5 * smin, q))
    found.sort(key=lambda t: -t[0])
    out = []
    for _, q in found:
        if not _duplicate(out, q, tol=4.0):
            out.append(q)
        if len(out) >= keep:
            break
    return out


def _intersect(s1, s2):
    """İki doğru parçasının (sonsuz doğru olarak) kesişimi; paralellerse None."""
    x1, y1, x2, y2 = s1
    x3, y3, x4, y4 = s2
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-6:
        return None
    a, b = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)


def _refine(ctx, kind, geom, iters=3):
    """Adayı yakınındaki kenar piksellerine yeniden uydurur: dörtgende her kenara Huber
    doğrusu (köşeler komşu doğruların kesişimi), elipste fitEllipse. Konturdan gelen kaba
    şekli alt piksel doğruluğuna yaklaştırır."""
    ys, xs = ctx.edge_pts
    pts = np.stack([xs, ys], 1).astype(np.float32)
    h, w = ctx.shape
    band = max(3.0, 0.012 * np.hypot(h, w))
    for _ in range(iters):
        if kind == "quad":
            lines = []
            for i in range(4):
                p, q = geom[i], geom[(i + 1) % 4]
                d = q - p
                L = float(np.hypot(*d))
                if L < 1:
                    return kind, geom
                u = d / L
                n = np.array([-u[1], u[0]], np.float32)
                rel = pts - p
                t = rel @ u
                dist = np.abs(rel @ n)
                # yalnızca gradyanı kenara dik olan kenar pikselleri (iç dokudan gelenleri ele)
                sel = ((dist <= band) & (t >= 0.05 * L) & (t <= 0.95 * L)
                       & (np.abs(ctx.edge_dir @ n) >= 0.9))
                if sel.sum() < 10:
                    lines.append((p, u))
                    continue
                vx, vy, x0, y0 = cv2.fitLine(pts[sel], cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
                lines.append((np.float32([x0, y0]), np.float32([vx, vy])))
            new = []
            for i in range(4):
                (p1, d1), (p2, d2) = lines[i - 1], lines[i]
                A = np.array([d1, -d2], np.float32).T
                if abs(np.linalg.det(A)) < 1e-6:
                    return kind, geom
                t = np.linalg.solve(A, p2 - p1)
                new.append(p1 + t[0] * d1)
            # köşe i: kenar i-1 ile kenar i'nin kesişimi
            geom = np.float32(new)
        else:
            (cx, cy), (a, b), ang = geom
            r = np.deg2rad(ang)
            rel = pts - np.float32([cx, cy])
            xr = rel[:, 0] * np.cos(r) + rel[:, 1] * np.sin(r)
            yr = -rel[:, 0] * np.sin(r) + rel[:, 1] * np.cos(r)
            rad = np.sqrt((xr / max(a / 2, 1)) ** 2 + (yr / max(b / 2, 1)) ** 2)
            # elips normali (gradyan yönüyle hizalı olmalı)
            nx = xr / max(a / 2, 1) ** 2
            ny = yr / max(b / 2, 1) ** 2
            nxx = nx * np.cos(r) - ny * np.sin(r)
            nyy = nx * np.sin(r) + ny * np.cos(r)
            nn = np.hypot(nxx, nyy) + 1e-9
            align = np.abs(ctx.edge_dir[:, 0] * nxx / nn + ctx.edge_dir[:, 1] * nyy / nn)
            sel = (np.abs(rad - 1) * min(a, b) / 2 <= band) & (align >= 0.9)
            if sel.sum() < 30:
                return kind, geom
            geom = cv2.fitEllipse(pts[sel])
        band = max(2.0, band / 2)
    return kind, geom


def _duplicate(seen, quad, tol=2.0):
    return any(np.abs(q - quad).max() < tol for q in seen)


def _hull_to_quad(hull):
    peri = cv2.arcLength(hull, True)
    for eps in np.linspace(0.01, 0.08, 15):
        approx = cv2.approxPolyDP(hull, eps * peri, True)
        if len(approx) == 4:
            return order_corners(approx.reshape(4, 2).astype(np.float32))
        if len(approx) < 4:
            break
    return None


def _plausible(kind, geom, shape):
    """Bir tablonun fotoğraftaki görüntüsü olabilecek bir şekil mi?"""
    h, w = shape
    if kind == "ellipse":
        (cx, cy), (a, b), _ = geom
        if min(a, b) < 0.15 * min(h, w) or max(a, b) > 3 * max(min(a, b), 1):
            return False
        return -0.05 * w <= cx <= 1.05 * w and -0.05 * h <= cy <= 1.05 * h
    q = geom
    sides = [np.linalg.norm(q[(i + 1) % 4] - q[i]) for i in range(4)]
    if min(sides) < 0.12 * min(h, w):
        return False
    width, height = (sides[0] + sides[2]) / 2, (sides[1] + sides[3]) / 2
    if not (1 / 3.5 <= width / height <= 3.5):
        return False
    if (min(sides[0], sides[2]) < 0.6 * max(sides[0], sides[2])
            or min(sides[1], sides[3]) < 0.6 * max(sides[1], sides[3])):
        return False
    for i in range(4):
        a, b = q[i - 1] - q[i], q[(i + 1) % 4] - q[i]
        cos = np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9)
        if not 60 <= np.degrees(np.arccos(np.clip(cos, -1, 1))) <= 120:
            return False
    return True


def _border_fraction(kind, geom, shape):
    """Sınır noktalarının görüntü kenarına BORDER_MARGIN'den yakın olanlarının oranı."""
    h, w = shape
    p = shape_poly(kind, geom, 64)
    if kind == "quad":
        t = np.linspace(0, 1, 16, endpoint=False)[:, None]
        p = np.concatenate([p[i] + t * (p[(i + 1) % 4] - p[i]) for i in range(4)])
    m = BORDER_MARGIN * min(h, w)
    near = (p[:, 0] <= m) | (p[:, 1] <= m) | (p[:, 0] >= w - 1 - m) | (p[:, 1] >= h - 1 - m)
    return float(near.mean())


def _shape_mask(kind, geom, shape):
    m = np.zeros(shape, np.uint8)
    if kind == "quad":
        cv2.fillPoly(m, [np.int32(np.round(geom))], 255)
    else:
        (cx, cy), (a, b), ang = geom
        cv2.ellipse(m, ((float(cx), float(cy)), (float(a), float(b)), float(ang)), 255, -1)
    return m


def shape_poly(kind, geom, n=64):
    """Şeklin sınırını çokgen olarak verir (elips için n nokta)."""
    if kind == "quad":
        return np.float32(geom)
    (cx, cy), (a, b), ang = geom
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    x, y = a / 2 * np.cos(t), b / 2 * np.sin(t)
    r = np.deg2rad(ang)
    return np.float32(np.stack([cx + x * np.cos(r) - y * np.sin(r), cy + x * np.sin(r) + y * np.cos(r)], 1))


def _boundary_support(kind, geom, near):
    """Sınır boyunca noktaların kenar pikseline yakın olma oranı. Döner: (en zayıf parça, ortalama).
    Dörtgende parçalar 4 kenar, elipste 4 çeyrek yaydır."""
    h, w = near.shape
    if kind == "quad":
        t = np.linspace(0.05, 0.95, 50)[:, None]
        parts = [geom[i] + t * (geom[(i + 1) % 4] - geom[i]) for i in range(4)]
    else:
        poly = shape_poly(kind, geom, 200)
        parts = [poly[i * 50:(i + 1) * 50] for i in range(4)]
    vals = []
    for pts in parts:
        p = np.round(pts).astype(int)
        inside = (p[:, 0] >= 0) & (p[:, 0] < w) & (p[:, 1] >= 0) & (p[:, 1] < h)
        v = np.zeros(len(p))
        v[inside] = near[p[inside, 1], p[inside, 0]] > 0
        vals.append(v.mean())
    return float(min(vals)), float(np.mean(vals))


def _features(ctx, kind, geom):
    h, w = ctx.shape
    m = _shape_mask(kind, geom, ctx.shape)
    area = float(np.count_nonzero(m))
    if area < 1:
        return None
    b = max(4, int(0.05 * np.sqrt(area)))                    # halka kalınlığı
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * b + 1, 2 * b + 1))
    grown = cv2.copyMakeBorder(m, b, b, b, b, cv2.BORDER_CONSTANT, value=0)
    full_ring = float(np.count_nonzero(cv2.dilate(grown, ker))) - area
    outer = (cv2.dilate(m, ker) > 0) & (m == 0)
    if full_ring <= 0 or outer.sum() < MIN_VISIBLE_RING * full_ring:
        return None
    core = cv2.erode(m, ker) > 0
    band = (m > 0) & ~core
    if outer.sum() < 10 or band.sum() < 10 or core.sum() < 10:
        return None
    lo, li = ctx.lab[outer], ctx.lab[band]
    # Sınırdaki kenarın kendisini saymamak için 3 px boşluk bırakılmış dış halka dokusu
    gap = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    far = outer & ~(cv2.dilate(m, gap) > 0)
    t_far = float(ctx.grad[far].mean()) if far.sum() >= 10 else float(ctx.grad[outer].mean())
    smin, smean = _boundary_support(kind, geom, ctx.near)
    med_out = np.median(lo, 0)
    return dict(
        out_L=float(med_out[0]),
        out_chroma=float(np.hypot(med_out[1] - 128, med_out[2] - 128)),
        area=area / (h * w),
        contrast=float(np.linalg.norm(np.median(li, 0) - np.median(lo, 0))),
        std_out=float(lo[:, 0].std()),                         # dış halkanın parlaklık dalgalanması
        t_out=float(ctx.grad[outer].mean()),
        t_in=float(ctx.grad[core].mean()),
        t_far=t_far,
        smin=smin, smean=smean,
    )


def _score(f):
    """Kenar desteği + iç/dış renk farkı + dış halkanın dokusuzluğu (iç dokuya göre);
    büyük alana hafif öncelik. Parlaklık sapması yerine doku kullanılır: ışık eğimi ve
    parlama zeminin düzlüğünü bozmaz."""
    plain = min(f["t_far"] / max(f["t_in"], 1.0), 1.5)       # 0: dış halka dümdüz
    return (f["smean"] + 0.5 * f["smin"] + min(f["contrast"] / 80.0, 1.0)
            - 0.8 * plain + 0.5 * f["area"])


def _contains(outer_mask, kind, geom, shape):
    m = _shape_mask(kind, geom, shape) > 0
    return m.sum() > 0 and (m & ~outer_mask).sum() <= 0.01 * m.sum()


def _margins(outer_kind, outer_geom, inner_kind, inner_geom):
    """İç şeklin dış şekle göre dört kenar boşluğu (sol, üst, sağ, alt) ve dış şeklin boyu.
    Dış şekil dörtgense ölçüm, dörtgen dikdörtgene düzeltildikten sonra yapılır; böylece
    perspektif ve dönme, eşit kalınlıktaki bir çerçeveyi eşitsiz göstermez."""
    inner = shape_poly(inner_kind, inner_geom, 64)
    if outer_kind == "quad":
        q = np.float32(outer_geom)
        W = float((np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2)
        H = float((np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2)
        M = cv2.getPerspectiveTransform(q, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
        p = cv2.perspectiveTransform(inner[None], M)[0]
        x0, y0, x1, y1 = 0.0, 0.0, W, H
    else:
        (cx, cy), (a, b), ang = outer_geom
        r = np.deg2rad(ang)
        rel = inner - np.float32([cx, cy])
        p = np.stack([rel[:, 0] * np.cos(r) + rel[:, 1] * np.sin(r),
                      -rel[:, 0] * np.sin(r) + rel[:, 1] * np.cos(r)], 1)
        x0, y0, x1, y1 = -a / 2, -b / 2, a / 2, b / 2
        W, H = a, b
    mg = np.array([p[:, 0].min() - x0, p[:, 1].min() - y0, x1 - p[:, 0].max(), y1 - p[:, 1].max()])
    return mg, float(min(W, H))


def _ring_texture(ctx, outer_mask, inner_mask):
    """İki sınır arasındaki halkanın (kenarlardan uzak kısmının) ortalama gradyanı."""
    ring = outer_mask & ~inner_mask
    ring = cv2.erode(ring.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    if ring.sum() < 20:
        return None
    return float(ctx.grad[ring].mean())


def _on_paper(f):
    """Bölgenin hemen dışı beyaz kâğıt mı (parlak, renksiz, dokusuz)?"""
    return (f["out_L"] >= PAPER_SURROUND_MIN_L and f["out_chroma"] <= PAPER_MAX_CHROMA / 2
            and f["t_far"] <= PAPER_SURROUND_MAX_TEX)


def _side_darkness(ctx, quad, ring):
    """Dörtgenin her kenarı için: dışındaki şeridin medyan L'si - halkanın o kenardaki medyan L'si."""
    h, w = ctx.shape
    M = cv2.getPerspectiveTransform(np.float32(quad), np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]))
    m = _shape_mask("quad", quad, ctx.shape)
    k = max(5, int(0.02 * np.sqrt(np.count_nonzero(m))))
    out = (cv2.dilate(m, np.ones((2 * k + 1, 2 * k + 1), np.uint8)) > 0) & (m == 0)
    L = ctx.lab[..., 0]
    res = []
    def side_of(mask):
        ys, xs = np.nonzero(mask)
        uv = cv2.perspectiveTransform(np.float32(np.stack([xs, ys], 1))[None], M)[0]
        d = np.stack([uv[:, 0], uv[:, 1], 1 - uv[:, 0], 1 - uv[:, 1]], 1)   # sol, üst, sağ, alt
        return ys, xs, np.argmin(np.abs(d), 1)
    ry, rx, rs = side_of(ring)
    oy, ox, os_ = side_of(out)
    for i in range(4):
        a, b = L[ry[rs == i], rx[rs == i]], L[oy[os_ == i], ox[os_ == i]]
        res.append(float(np.median(b) - np.median(a)) if len(a) > 10 and len(b) > 10 else -1e9)
    return np.array(res)


def _expand_print_margin(ctx, best, pool):
    """Kâğıda basılı görselin kendi kenar boşluğu (krem kenar, alt yazı payı) dijital görselin
    parçasıdır. Seçilen bölge kâğıt üzerindeyse ve onu saran, kenarı güçlü, beyaz kâğıttan
    renkçe ayrışan, arada düz bir halka bırakan biraz daha büyük bir aday varsa ona genişlenir."""
    _, kind, geom, f = best
    if kind != "quad" or not _on_paper(f):
        return best
    inner = _shape_mask(kind, geom, ctx.shape) > 0
    grown = []
    for cand in pool:
        s, k2, g2, f2 = cand
        if cand is best or k2 != "quad" or not (1.0 < f2["area"] / f["area"] <= EXPAND_MAX_AREA):
            continue
        if f2["smean"] < PEEL_MIN_SUPPORT or not _on_paper(f2):
            continue
        outer = _shape_mask(k2, g2, ctx.shape) > 0
        if (inner & ~outer).sum() > 0.01 * inner.sum():
            continue
        t_ring = _ring_texture(ctx, outer, inner)
        if t_ring is None or t_ring > PEEL_PLAIN_ABS:
            continue
        # Baskı payı, DÖRT kenarda da çevresindeki beyaz kâğıttan koyudur (kâğıdın kendisi ise
        # duvardan açıktır; bir kenarı kâğıda taşan sahte dörtgen de o kenarda koyu değildir).
        if _side_darkness(ctx, g2, outer & ~inner).min() < EXPAND_MIN_DARKER:
            continue
        # Baskı payı görseli en az üç yandan çevreler (yalnızca bir yana uzanan dörtgen değildir;
        # seçilen bölgenin bir kenarı payın dış kenarına zaten oturmuş olabilir).
        mg, size = _margins(k2, g2, kind, geom)
        if (mg >= EXPAND_MIN_MARGIN * size).sum() < 3 or mg.min() < -0.01 * size:
            continue
        grown.append(cand)
    return max(grown, key=lambda t: t[3]["area"]) if grown else best


def _peel(ctx, best, scored, max_depth=4):
    """Kâğıt/paspartu/ekran kenarı/çerçeve soyma. Seçilen bölgenin içinde, kenarı güçlü bir
    aday varsa ve ikisinin arasındaki halka
        - düz ve dokusuzsa (kâğıt payı, paspartu, ekran çerçevesi, siyah bantlar) ya da
        - her yönde yaklaşık eşit kalınlıktaysa (süslü çerçeve)
    içe geçilir. Birden çok aday varsa en dıştaki seçilir ve işlem tekrarlanır."""
    for _ in range(max_depth):
        _, kind, geom, f = best
        outer = _shape_mask(kind, geom, ctx.shape) > 0
        A = f["area"]
        inner = []
        for cand in scored:
            s, k2, g2, f2 = cand
            if cand is best or not (PEEL_AREA[0] * A <= f2["area"] <= PEEL_AREA[1] * A):
                continue
            if f2["smean"] < PEEL_MIN_SUPPORT or f2["contrast"] < PEEL_MIN_CONTRAST:
                continue
            if not _contains(outer, k2, g2, ctx.shape):
                continue
            mg, size = _margins(kind, geom, k2, g2)
            if mg.min() <= 1:
                continue
            m2 = _shape_mask(k2, g2, ctx.shape) > 0
            t_ring = _ring_texture(ctx, outer, m2)
            if t_ring is None:
                continue
            # Çevresi beyaz kâğıt olan bölge bir baskıdır: kâğıda basılan her şey (krem kenar
            # boşluğu, alt yazı) dijital görselin parçasıdır, düz halka soyulmaz.
            plain = (t_ring <= PEEL_PLAIN_RING * max(f2["t_in"], 1e-3) and t_ring <= PEEL_PLAIN_ABS
                     and not _on_paper(f))
            # Süslü çerçeve: halka her yönde yaklaşık eşit kalınlıkta, dar ve içten belirgin
            # renkte; üstelik iç bölge halkadan daha sakin olmamalı (aksi halde tablonun içindeki
            # bir nesneye, ör. bir figüre ya da yazıta, inilmiş olur).
            ring_w = mg.max() / max(1.0, size)
            concentric = (mg.max() <= PEEL_MAX_MARGIN_RATIO * mg.min() and ring_w <= PEEL_MAX_RING_WIDTH
                          and f2["t_far"] <= SURROUND_MAX_TEX_RATIO * f2["t_in"])
            if plain or concentric:
                inner.append(cand)
        if not inner:
            return best
        best = max(inner, key=lambda t: t[3]["area"])
    return best


def _to_result(best, scale):
    s, kind, geom, f = best
    if kind == "quad":
        quad = (geom / scale).astype(np.float32)
        return {"kind": "quad", "quad": quad, "poly": quad, "score": s, "features": f}
    (cx, cy), (a, b), ang = geom
    ell = ((cx / scale, cy / scale), (a / scale, b / scale), ang)
    poly = shape_poly("ellipse", ell, 64)
    rect = cv2.boxPoints(ell).astype(np.float32)
    return {"kind": "ellipse", "ellipse": ell, "quad": order_corners(rect), "poly": poly,
            "score": s, "features": f}


def _is_axis_aligned(quad):
    tl, tr, br, bl = quad
    tol = max(2.0, AXIS_TOL_FRAC * float(np.ptp(quad, axis=0).max()))
    return (abs(tl[1] - tr[1]) <= tol and abs(bl[1] - br[1]) <= tol
            and abs(tl[0] - bl[0]) <= tol and abs(tr[0] - br[0]) <= tol)


def rectify(img, det):
    """Bulunan tabloyu kırpar ve düzeltir (bkz. modül açıklaması)."""
    if det["kind"] == "ellipse":
        return _rectify_ellipse(img, det["ellipse"])
    quad = det["quad"]
    if _is_axis_aligned(quad):
        h, w = img.shape[:2]
        x0, y0 = int(round(max(0, min(quad[0][0], quad[3][0])))), int(round(max(0, min(quad[0][1], quad[1][1]))))
        x1, y1 = int(round(min(w, max(quad[1][0], quad[2][0])))), int(round(min(h, max(quad[2][1], quad[3][1]))))
        return img[y0:y1, x0:x1].copy()
    out = warp_painting(img, quad)
    # Kenar, tespit doğruluğu (~1-2 px) yüzünden ince bir kâğıt/çerçeve şeridi bırakabilir:
    # her kenardan küçük, sabit bir pay kesilir.
    h, w = out.shape[:2]
    m = max(2, int(round(EDGE_INSET_FRAC * min(h, w))))
    return out[m:h - m, m:w - m].copy() if h > 4 * m and w > 4 * m else out


def _rectify_ellipse(img, ell):
    """Elipsi eksenleri yatay/dikey olacak şekilde döndürür, saran dikdörtgeni keser,
    elips dışını beyaz yapar."""
    (cx, cy), (a, b), ang = ell
    # En yakın dik konuma döndür (oval tablolar dik ya da yatay asılır).
    rot = ang if ang <= 45 else (ang - 90 if ang <= 135 else ang - 180)
    if ang > 45 and ang <= 135:
        a, b = b, a
    M = cv2.getRotationMatrix2D((cx, cy), rot, 1.0)
    h, w = img.shape[:2]
    turned = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255))
    x0, y0 = int(round(cx - a / 2)), int(round(cy - b / 2))
    x1, y1 = int(round(cx + a / 2)), int(round(cy + b / 2))
    pad = ((max(0, -y0), max(0, y1 - h)), (max(0, -x0), max(0, x1 - w)), (0, 0))
    turned = np.pad(turned, pad, constant_values=255)
    x0, x1 = x0 + pad[1][0], x1 + pad[1][0]
    y0, y1 = y0 + pad[0][0], y1 + pad[0][0]
    crop = turned[y0:y1, x0:x1].copy()
    crop[_ellipse_outside(crop.shape)] = 255
    return crop


def _ellipse_outside(shape):
    """Elips kırpımının saran dikdörtgeninde elipsin dışında kalan pikseller (bkz. _rectify_ellipse).
    Elips, sınırda kâğıt/çerçeve şeridi kalmasın diye EDGE_INSET_FRAC kadar içeriden çizilir."""
    ch, cw = shape[:2]
    m = max(2, int(round(EDGE_INSET_FRAC * min(ch, cw))))
    mask = np.zeros((ch, cw), np.uint8)
    cv2.ellipse(mask, (cw // 2, ch // 2), (max(1, cw // 2 - m), max(1, ch // 2 - m)), 0, 0, 360, 255, -1, cv2.LINE_8)
    return mask == 0


def ellipse_display(img, color=(0, 0, 0)):
    """Yalnızca arayüzde göstermek için: elips kırpımının beyaz köşelerini verilen renge boyar.
    Modeller (stil, eşleştirme) beyaz köşeli görüntüyü kullanmaya devam eder."""
    out = img.copy()
    out[_ellipse_outside(img.shape)] = color
    return out


def warp_painting(img, quad):
    """Dört köşeyi dikdörtgene eşleyen perspektif dönüşümü (homografi) uygular."""
    tl, tr, br, bl = quad
    width = int(round(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl))))
    height = int(round(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl))))
    dst = np.array([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], dtype=np.float32)
    M = cv2.getPerspectiveTransform(np.float32(quad), dst)
    return cv2.warpPerspective(img, M, (width, height), flags=cv2.INTER_CUBIC)


def order_corners(pts):
    """Köşeleri [sol-üst, sağ-üst, sağ-alt, sol-alt] sırasına koyar."""
    s = pts.sum(axis=1)
    d = np.diff(pts, axis=1).ravel()
    return np.array([pts[np.argmin(s)], pts[np.argmin(d)],
                     pts[np.argmax(s)], pts[np.argmax(d)]], dtype=np.float32)


def draw_detection(img, det, color=(0, 255, 0)):
    """Bulunan sınırı (dörtgen ya da elips) görüntünün üzerine çizer."""
    out = img.copy()
    t = max(2, max(img.shape[:2]) // 300)
    cv2.polylines(out, [np.int32(np.round(det["poly"]))], True, color, t)
    if det["kind"] == "quad":
        for p in det["quad"].astype(np.int32):
            cv2.circle(out, (int(p[0]), int(p[1])), 3 * t, (255, 0, 0), -1)
    return out


def draw_quad(img, quad, color=(0, 255, 0)):
    """Geriye dönük uyumluluk."""
    return img.copy() if quad is None else draw_detection(img, {"kind": "quad", "quad": quad, "poly": quad}, color)


def trim_borders(img, max_frac=TRIM_MAX_FRAC, max_flat_tex=TRIM_MAX_FLAT_TEX, max_flat_std=TRIM_MAX_FLAT_STD):
    """Kenarlardaki tamamen düz ve dokusuz şeritleri kırpar (ör. kırpımda kalan ince kâğıt payı)."""
    gray = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32), (3, 3), 0)
    h, w = gray.shape
    row_tex = np.abs(cv2.Sobel(gray, cv2.CV_32F, 1, 0)).mean(axis=1)
    col_tex = np.abs(cv2.Sobel(gray, cv2.CV_32F, 0, 1)).mean(axis=0)
    row_std, col_std = gray.std(axis=1), gray.std(axis=0)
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


def paper_white(img, det):
    """Beyaz kâğıt referanslı renk düzeltmesi (bkz. modül açıklaması). Kâğıt bulunamazsa
    görüntü aynen döner."""
    h, w = img.shape[:2]
    poly = np.int32(np.round(det["poly"]))
    mask = np.zeros((h, w), np.uint8)
    cv2.fillPoly(mask, [poly], 255)
    side = np.sqrt(max(1.0, float(np.count_nonzero(mask))))
    k_in = max(3, int(0.01 * max(h, w)))
    k_out = max(k_in + 5, int(0.06 * side))
    outer = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k_out + 1, 2 * k_out + 1)))
    inner = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k_in + 1, 2 * k_in + 1)))
    ring = (outer > 0) & (inner == 0)
    if ring.sum() < 200:
        return img
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
    chroma = np.hypot(lab[..., 1].astype(np.float32) - 128, lab[..., 2].astype(np.float32) - 128)
    paper = ring & (chroma < PAPER_MAX_CHROMA)
    if paper.sum() < PAPER_MIN_FRAC * ring.sum():
        return img                                            # renkli zemin: kâğıt değil
    L = lab[..., 0]
    paper &= L >= np.percentile(L[paper], 50)                 # gölge, yazı, arkadan geçen baskı
    white = np.median(img[paper].astype(np.float32), axis=0)
    if float(np.median(L[paper])) < PAPER_MIN_L:
        return img                                            # koyu zemin: kâğıt değil
    gains = np.clip(PAPER_TARGET / np.maximum(white, 1.0), *PAPER_GAIN_RANGE)
    lut = np.stack([np.clip(255.0 * (np.clip(np.arange(256) * g, 0, 255) / 255.0) ** PAPER_GAMMA, 0, 255)
                    for g in gains], 1).astype(np.uint8)
    out = np.empty_like(img)
    for c in range(3):
        out[..., c] = cv2.LUT(img[..., c], lut[:, c])
    return out


def remove_glare(img):
    """Parlama lekelerini (çok parlak + renksiz) bulur ve çevresindeki renklerle doldurur."""
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    mask = ((hsv[..., 2] >= GLARE_MIN_V) & (hsv[..., 1] <= GLARE_MAX_S)).astype(np.uint8) * 255
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    frac = (mask > 0).mean()
    if frac == 0 or frac > GLARE_MAX_FRAC:
        return img
    mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
    return cv2.inpaint(img, mask, 5, cv2.INPAINT_TELEA)


def white_balance(img):
    """Gray-world beyaz dengesi (yarı şiddet, sınırlı kazanç)."""
    f = img.astype(np.float32)
    means = f.reshape(-1, 3).mean(axis=0)
    gains = np.clip((means.mean() / np.maximum(means, 1e-6)) ** WB_STRENGTH, *WB_GAIN_RANGE)
    return np.clip(f * gains, 0, 255).astype(np.uint8)


def apply_clahe(img):
    """LAB'ın L kanalında CLAHE (renk tonları değişmez)."""
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
    lab[..., 0] = cv2.createCLAHE(clipLimit=CLAHE_CLIP, tileGridSize=CLAHE_TILES).apply(lab[..., 0])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
