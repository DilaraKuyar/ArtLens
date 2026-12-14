# buradaki görselleri proje dizinine ArtLens/pictures_report/.. şeklinde koydum ordan yerleştirin
# ArtLens — Final Rapor İskeleti ve Methodology Taslakları

> **Ders:** COMP 4360 — Image Processing (Yaşar Üniversitesi)  
> **Proje:** ArtLens — Fotoğraftan Sanat Eseri ve Stil Tanıma Sistemi  
> **Ekip:**
> - **Kişi 1:** Cihan Kudret Malçok (Veri hazırlama, derin öğrenme stil modelleri)
> - **Kişi 2:** Miray Yıldırım (DIP ön işleme pipeline'ı)
> - **Kişi 3:** Dilara Kuyar (Klasik özellikler + SVM, tablo eşleştirme, SIFT/ORB, eşik ayarı, APA kaynakça)
> - **Kişi 4:** İsmail Buğra Akgün (Gradio arayüzü, entegrasyon, bilgi kartı, FastAPI + Expo mobil)
>
> **Not:** Bölüm sırası PDF sayfa 8'deki planla birebir aynıdır (en az 5 sayfa, APA kaynaklar, tüm şekiller kaynaklı).

---

## 1. Kapak + 2. Abstract *(Yazan: Kişi 4 — en son yazılır, 150–200 kelime)*
- Proje adı, grup adı, isimler/numaralar, ders kodu, hoca, tarih.
- Problem, 4 bileşenli sistem mimarisi (DIP → Stil Sınıflandırma + Tablo Eşleştirme → Bilgi Kartı), temel nicel bulgular (SVM vs ResNet18 vs ResNet50 vs CLIP; CNN vs SIFT/ORB; DIP açık vs kapalı etkisi).

---

## 3. Introduction *(Yazan: Kişi 4)*
- **Problem ve Motivasyon:** Müze ve sergi ziyaretçilerinin bir tabloyu telefonla fotoğraflayarak sanat akımını ve eser bilgilerini (başlık, sanatçı, dönem, tür) anında öğrenebilmesi.
- **Zorluklar:** Farklı çekim açıları (perspektif bozulması), çerçeve ve arka plan gürültüsü, düşük/sarı müze ışığı, cam/ekran parlaması ve görsel olarak birbirine yakın sanat akımları (ör. Impressionism vs Post-Impressionism).
- **Kapsam:** WikiArt'tan dengelenmiş 14 sanat akımı (28.532 tablo), 5 adımlı klasik DIP ön işleme, klasik (HSV+LBP+GLCM+SVM) ve derin öğrenme (ResNet18, ResNet50, CLIP ViT-L/14+MLP) stil sınıflandırıcıları, ResNet50 özellik indeksi + SIFT/ORB geometrik doğrulamalı tablo eşleştirme ve Gradio web arayüzü (+ isteğe bağlı FastAPI/Expo mobil).

---

## 4. Methodology

### 4.1 DIP Pipeline *(Yazan: Kişi 2 — `src/preprocess.py`)*
Fonksiyonlar arasında tüm görüntüler `RGB, uint8, (H, W, 3)` biçiminde dolaşır. Her adım `preprocess(img, steps=...)` parametresiyle bağımsız açılıp kapatılabilir (ablation deneyleri için):
1. **Tablo Tespiti (`detect`):** Görüntü uzun kenarı en fazla `800 px` olacak şekilde ölçeklenir (`DETECT_MAX_SIDE = 800`). Parlaklık yerine renkte ayrışan çerçeveleri yakalamak için `R, G, B` kanallarında ayrı ayrı `5×5` Gaussian blur + medyan tabanlı adaptif Canny kenar tespiti birleştirilir. Olasılıksal Hough dönüşümü (`HoughLinesP`) ile uzun kesintisiz kenar çizgileri (`MIN_LINE_CONTINUITY = 0.85`) yatay/dikey gruplanır; dışbükey, makul en-boy oranlı (`1:3`–`3:1`), köşe açıları `55°–125°` arasında ve kenar desteği `>= 0.5` olan en iyi dörtgen seçilir. Bulunamazsa morfolojik kapama + convex hull yedek yöntemi çalışır.
2. **Perspektif Düzeltme ve Kenar Kırpma (`perspective`):** Bulunan 4 köşe `[sol-üst, sağ-üst, sağ-alt, sol-alt]` sırasına dizilip homografi (`cv2.getPerspectiveTransform` + `cv2.warpPerspective`, `INTER_CUBIC`) ile önden görünüm elde edilir. Ardından Sobel yatay/dikey doku profiline göre kenarlardaki dokusuz siyah/ekran çerçeveleri en fazla `%15` oranında kırpılır (`trim_borders`).
3. **Parlama Azaltma (`glare`):** Renk ve kontrast değiştirilmeden önce HSV uzayında çok parlak (`V >= 235`) ve renksiz (`S <= 40`) pikseller parlama maskesi olarak işaretlenir. Maske toplam alanın `%15`'inden büyükse gerçek beyaz bölge olabileceği için dokunulmaz; değilse morfolojik açma + `5×5` genişletme sonrası Telea inpainting (`cv2.INPAINT_TELEA`, yarıçap 5) uygulanır.
4. **Beyaz Dengesi (`white_balance`):** Gray-world varsayımı (Buchsbaum, 1980) ile kanal ortalamaları eşitlenir. Tek baskın renkli tablolarda (ör. sıcak Barok tonları) renk karakterini bozmamak için yarı şiddet (`WB_STRENGTH = 0.5`) ve kazanç sınırları (`[0.75, 1.33]`) kullanılır.
5. **Yerel Kontrast İyileştirme (`clahe`):** Görüntü `RGB → LAB` uzayına çevrilir; renk tonlarını (`a, b`) koruyarak yalnızca parlaklık (`L`) kanalına CLAHE (`clipLimit=2.0`, `tileGridSize=(8, 8)`) uygulanır.

### 4.2 AI/ML Component *(Yazan: Kişi 1 ve Kişi 3)*

#### A) Klasik Özellik Çıkarımı ve SVM Taban Modeli *(Kişi 3 — `src/classical.py`)*
- Tüm görseller tutarlı doku ölçeği için `256×256` boyutuna ölçeklenir (`INTER_AREA` / `INTER_LINEAR`).
- **68 boyutlu klasik özellik vektörü (`float32`):**
  - **HSV Renk Histogramı (32 boyut):** H (16 kutu, `[0, 180)`), S (8 kutu, `[0, 256)`), V (8 kutu, `[0, 256)`); her kanal L1-normalize edilir.
  - **Uniform LBP Doku Histogramı (18 boyut, Ojala et al., 2002):** Gri görüntüde `R=2`, `P=16`, `method="uniform"` → `16 + 2 = 18` L1-normalize kutu.
  - **GLCM Doku Özellikleri (18 boyut, Haralick et al., 1973):** 32 gri seviye, mesafeler `(1, 2, 4)`, açılar `(0°, 45°, 90°, 135°)` üzerinden ortalama alınarak dönmeye dayanıklı 6 özellik (`contrast`, `dissimilarity`, `homogeneity`, `energy`, `correlation`, `ASM`).
- **Sınıflandırıcı:** `StandardScaler + RBF-SVM` (`class_weight="balanced"`, `seed=42`). Eğitim setinden stil başına 300 görsel (`4.200` örnek) üzerinde `val` split'inde `C ∈ {1, 5, 10, 20}` taranarak `C=5.0` seçildi.

#### B) Derin Öğrenme Stil Sınıflandırıcıları *(Kişi 1 — `src/style_model.py`, `notebooks/02–04`)*
- **ResNet50 ve ResNet18 (Taban Derin Modeller):** ImageNet ağırlıklı (`V2` / `V1`), `256×256 → CenterCrop(224)` girişli, 14 sınıflı son katmanlı modeller; `CrossEntropyLoss` (`label_smoothing=0.1`) ve `AdamW` + cosine scheduler ile 2 epoch yalnız son katman (`lr=1e-3`) + 6 epoch tüm ağ (`lr=1e-4`) fine-tune edildi (`RandomResizedCrop(0.35–1.0)` ve yatay çevirme).
- **CLIP ViT-L/14 + MLP (Final Stil Modeli — opsiyonel/gun-5-cihan):** Domain farkını azaltmak için CLIP ViT-L/14 görüntü kodlayıcısının son 2 transformer bloğu fine-tune edilip `LayerNorm → Linear(768) → GELU → Dropout(0.4) → Linear(14)` MLP başlığı eklendi. En yüksek olasılık `0.4` eşiğinin altındaysa düşük güven uyarısı gösterilir.

#### C) Tablo Eşleştirme: ResNet50 Özellik İndeksi + SIFT/ORB Doğrulaması *(Kişi 3 — `src/matcher.py`, `src/local_match.py`)*
- **Özellik İndeksi (`src/matcher.py`):** Fine-tune edilmemiş ImageNet ağırlıklı ResNet50 (`fc = Identity()`) ile tüm 28.532 tablonun 2048 boyutlu `avgpool` vektörleri çıkarılır, `float32`'de L2-normalize edilip bellek tasarrufu için `float16` olarak `models/features.npy` (~117 MB) ve karşılık gelen WikiArt kimlikleri `models/feature_ids.npy` olarak kaydedilir.
- **Hızlı En Yakın Komşu Araması:** Sorgu görüntüsü `256×256 → CenterCrop(224)` dönüşümünden geçirilerek birim vektöre çevrilir; saf NumPy parçalı (`chunk_size=16384`) `float32` iç çarpım ile cosine benzerliği hesaplanır.
- **SIFT / ORB Yerel Doğrulama (`src/local_match.py`):** 28.5k–100k görselin tamamında yerel özellik eşleştirmek hesaplama açısından mümkün olmadığından, yalnızca ResNet50 indeksinin getirdiği **ilk 50 aday (`find_top_k(img, k=50)`)** üzerinde **SIFT (Lowe, 2004)** ve **ORB (Rublee et al., 2011)** anahtar noktaları (`max_side=512`, `nfeatures=1000`) çıkarılır. `BFMatcher` (`NORM_L2` / `NORM_HAMMING`) + Lowe oran testi (`ratio=0.75 / 0.80`) + `RANSAC` homografi (`ransac_reproj_threshold=5.0`) ile geometrik tutarlı nokta (`inliers`) sayısına göre adaylar yeniden sıralanır.
- **Eşleşme Eşiği (`src/eval_matching.py`):** Veri setinde olan (pozitif) ve olmayan (negatif / OOD) fotoğraflarla `MATCH_THRESHOLD` ve `min_inliers` değerleri taranarak yanlış bilgi kartı üretme oranı (`FPR <= %5`) sınırlandırılır; eşik altında bilgi kartı yerine yalnızca stil tahmini gösterilir.

### 4.3 Uygulama ve Entegrasyon *(Yazan: Kişi 4 — `app.py`, `src/pipeline.py`, `src/metadata.py`, `src/card.py`)*
- Ortak analiz boru hattı (`src/pipeline.py`): EXIF yönlendirme düzeltmesi (`ImageOps.exif_transpose`), uzun kenarı `1600 px`'e indirme, isteğe bağlı DIP, stil tahmini, tablo eşleştirme ve eşik kontrolü.
- Önbellekli `metadata.csv` arama (`src/metadata.py`) ve tema uyumlu HTML bilgi kartı (`src/card.py`).
- Gradio arayüzü (`app.py`, kamera + yükleme) ve isteğe bağlı FastAPI + Expo React Native mobil istemci.

---

## 5. Experimental Setup *(Yazan: Kişi 1)*
- **Veri Seti:** Hugging Face `Artificio/WikiArt` veri setinden en çok görsele sahip **14 sanat akımı**, her stilden tam dengeli **2.038 görsel** (toplam `28.532`), `seed=42` ile katmanlı `%70 / %15 / %15` bölünme (`train: 19.972`, `val: 4.280`, `test: 4.280`), kısa kenar `256 px` küçültme.
- **Donanım & Yazılım:** Eğitim ve indeksleme Google Colab GPU (T4 / L4); uygulama çıkarımı Mac/PC CPU veya PyTorch MPS. Python 3.11, PyTorch + torchvision, OpenCV, scikit-image, scikit-learn, Gradio, NumPy, Pandas.
- **Gerçek Test Seti:** Ekip üyelerinin A4 çıktı, ekran ve kitaptan farklı açı, ışık ve parlama koşullarında çektiği etiketli test fotoğrafları + veri setinde bulunmayan negatif resimler (`docs/test_photos_template.csv` şemasıyla).

---

## 6. Results

### 6.1 Quantitative Results *(Yazan: Kişi 1 ve Kişi 3)*

#### Tablo 1 — Stil Sınıflandırma Karşılaştırması (WikiArt Test Split, `n = 4.280`, 14 sınıf)
| Model | Eğitim Görseli | Test Top-1 | Test Top-3 | Macro-F1 | Boyut | CPU Süre / Görsel |
|---|---:|---:|---:|---:|---:|---:|
| Klasik SVM (HSV+LBP+GLCM, `C=5`) | 4.200 | 0.314 | 0.592 | 0.310 | 3.1 MB | ~29 ms |
| ResNet18 (fine-tune) | 19.972 | 0.605 | 0.856 | 0.604 | 44.8 MB | ~54 ms |
| ResNet50 (fine-tune) | 19.972 | 0.630 | 0.869 | 0.628 | 94.5 MB | ~111 ms |
| CLIP ViT-L/14 + MLP *(gun-5-cihan)* | 19.972 | 0.761 | 0.946 | *(eklenecek)* | ~1.2 GB | ~400 ms |

*(SVM özellik grubu ablatifi — Test Macro-F1: Sadece HSV `0.203`, Sadece LBP `0.222`, Sadece GLCM `0.181`, Birleşik `0.310`.)*

#### Tablo 2 — Tablo Eşleştirme Karşılaştırması (`notebooks/kisi3_gun4_sift_orb.ipynb` çıktıları)
| Yöntem | Simüle Top-1 (`n=150`) | Simüle Top-5 (`n=150`) | Gerçek A4 DIP Kapalı Top-1 (`n=43`) | Gerçek A4 DIP Açık Top-1 (`n=43`) | Gerçek A4 DIP Açık Top-5 (`n=43`) | Ort. Süre (ms) |
|---|---:|---:|---:|---:|---:|---:|
| CNN (ResNet50 cosine) | 0.973 | 0.980 | 0.093 | 0.558 | 0.605 | 999 |
| CNN Top-50 + ORB (RANSAC) | 0.980 | 0.987 | 0.326 | 0.837 | 0.860 | 2374 |
| **CNN Top-50 + SIFT (RANSAC)** | **0.980** | **0.987** | **0.326** | **0.860** | **0.860** | **3373** |

#### Tablo 3 — DIP Ablation, Dayanıklılık ve Eşik Ayarı (`notebooks/kisi3_gun5_eval_threshold.ipynb` çıktıları)
- **DIP Ablation (`n=43` gerçek A4 foto):**
  - DIP kapalı: CNN Top-1 `0.093`, SIFT Top-1 `0.326`, Stil Top-3 `0.721`.
  - **Tümü açık:** CNN Top-1 `0.558`, SIFT Top-1 `0.860`, Stil Top-1 `0.535`, Stil Top-3 `0.884`.
  - `perspective` kapalı: CNN Top-1 `0.163`, SIFT Top-1 `0.419`, Stil Top-3 `0.744` (en kritik adım).
  - `clahe` kapalı: CNN Top-1 `0.605`, Stil Top-1 `0.581`, ama SIFT Top-1 `0.814`'e düşüyor (`clahe` SIFT anahtar noktalarına +4.6 puan kazandırıyor).
- **Eşik Ayarı (`n_in=43` gerçek A4 vs `n_out=40` veri seti dışı):**
  - CNN cosine: `ROC-AUC = 0.624`, **`MATCH_THRESHOLD = 0.80`** → Precision `0.778`, OOD FPR `0.050` (yanlış tablo `0`).
  - **SIFT RANSAC:** **`ROC-AUC = 0.969`**, **`min_inliers = 15`** → Precision `0.973`, Recall `0.837`, F1 `0.900`, OOD FPR `0.025` (40 OOD'de yalnızca 1 yanlış).
- **Dayanıklılık (`n=60` / koşul, CNN Match Top-1):** `normal 0.817`, `angle 0.800`, `glare 0.717`, `blur 0.700`, `screen 0.683`, `low_light 0.600`.

### 6.2 Qualitative Results *(Yazan: Kişi 2)*
- DIP öncesi / sonrası adım adım görseller (`tools/show_steps.py`).
- Gradio arayüzü ve HTML bilgi kartı ekran görüntüleri (eşleşme bulundu vs eşik altı "sadece stil tahmini").
- Hata örnekleri galerisi (benzer stiller, aşırı parlama/açı, veri setinde olmayan tablolar).

### 6.3 Discussion + 7. Conclusion *(Yazan: Herkes, Kişi 4 toparlar)*
- Klasik özellikler (renk + doku) tek başına ~%31 doğruluğa ulaşırken derin öğrenme modelleri (%60–%76) anlamsal kompozisyonu yakalayarak büyük fark yaratmıştır.
- Gerçek telefon fotoğraflarında DIP (özellikle tablo tespiti ve perspektif düzeltme) tablo eşleştirme başarısını belirgin biçimde artırmaktadır (ön ölçümde %9 → %56).
- Benzer tarihsel akımların (Realism, Romanticism, Expressionism, Symbolism) karışması model hatasından çok sanat tarihindeki stil örtüşmesini yansıtmaktadır.
- Gelecek çalışmalar: Daha büyük gerçek fotoğraf veri setiyle domain adaptasyonu, hibrit CNN+SIFT doğrulamasının doğrudan uygulamaya bağlanması.

---

## 8. References (APA) *(Yazan: Kişi 3)*

- Artificio. (2023). *WikiArt dataset* [Data set]. Hugging Face. https://huggingface.co/datasets/Artificio/WikiArt
- Buchsbaum, G. (1980). A spatial processor model for object colour perception. *Journal of the Franklin Institute*, 310(1), 1–26. https://doi.org/10.1016/0016-0032(80)90058-7
- Cortes, C., & Vapnik, V. (1995). Support-vector networks. *Machine Learning*, 20(3), 273–297. https://doi.org/10.1007/BF00994018
- Fischler, M. A., & Bolles, R. C. (1981). Random sample consensus: A paradigm for model fitting with applications to image analysis and automated cartography. *Communications of the ACM*, 24(6), 381–395. https://doi.org/10.1145/358669.358692
- Haralick, R. M., Shanmugam, K., & Dinstein, I. (1973). Textural features for image classification. *IEEE Transactions on Systems, Man, and Cybernetics*, SMC-3(6), 610–621. https://doi.org/10.1109/TSMC.1973.4309314
- He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)* (pp. 770–778). https://doi.org/10.1109/CVPR.2016.90
- Lowe, D. G. (2004). Distinctive image features from scale-invariant keypoints. *International Journal of Computer Vision*, 60(2), 91–110. https://doi.org/10.1023/B:VISI.0000029664.99615.94
- Ojala, T., Pietikäinen, M., & Mäenpää, T. (2002). Multiresolution gray-scale and rotation invariant texture classification with local binary patterns. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 24(7), 971–987. https://doi.org/10.1109/TPAMI.2002.1017623
- Radford, A., Kim, J. W., Hallacy, C., Ramesh, A., Goh, G., Agarwal, S., Sastry, G., Askell, A., Mishkin, P., Clark, J., Krueger, G., & Sutskever, I. (2021). Learning transferable visual models from natural language supervision. In *Proceedings of the 38th International Conference on Machine Learning (ICML)* (Vol. 139, pp. 8748–8763). PMLR.
- Rublee, E., Rabaud, V., Konolige, K., & Bradski, G. (2011). ORB: An efficient alternative to SIFT or SURF. In *2011 International Conference on Computer Vision (ICCV)* (pp. 2564–2571). IEEE. https://doi.org/10.1109/ICCV.2011.6126544
- Telea, A. (2004). An image inpainting technique based on the fast marching method. *Journal of Graphics Tools*, 9(1), 23–34. https://doi.org/10.1080/10867651.2004.10487596
- Zuiderveld, K. (1994). Contrast limited adaptive histogram equalization. In P. S. Heckbert (Ed.), *Graphics Gems IV* (pp. 474–485). Academic Press.
