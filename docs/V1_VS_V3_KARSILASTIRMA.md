# ArtLens: V1 (CLIP ViT-L/14) vs V3 (SigLIP-SO400M-384) Karşılaştırma Raporu

Bu rapor, projenin ilk stil sınıflandırma modeli (**V1**) ile RTX 5080 üzerinde 3'lü ağırlıklandırma ve yeni nesil görsel motorla sıfırdan eğitilen **V3** modelinin mimari, veri, eğitim ve **%100 hiç görülmemiş 550 eserlik dış test** sonuçlarını karşılaştırır.

---

## 1. Mimari, Veri ve Eğitim Farkları

| **Özellik** | V1 *(Eski Model — `models/`)* | V3 *(Yeni Model — `models/v3_siglip/`)* |
|---|---|---|
| **Görsel Motor (Backbone)** | OpenAI `CLIP ViT-L/14` *(2021)* | Google `SigLIP-SO400M-patch14-384` *(yeni nesil)* |
| **Giriş Çözünürlüğü & Detay** | `224 × 224` (`256` patch) | **`384 × 384` (`729` patch — 2.85× daha fazla uzamsal detay)** |
| **Transformer & Vektör Boyutu** | 24 blok · `768` boyutlu embedding | **27 blok + MAP Attention Pooler · `1152` boyutlu embedding** |
| **Karar Katmanı (`MLPHead`)** | `768 → 768 → 14` (`0.60M` param) | `1152 → 1152 → 14` (`1.34M` param, `dropout=0.45`) |
| **Eğitim Verisi Miktarı** | `19.972` eser *(her akımdan 1.426–1.427, 43k+ eser atıldı)* | **`71.153` eser *(14 akımın neredeyse tamamı — 3.56× veri)*** |
| **Akım Dengeleme** | Küçük akıma göre kesme (`2.038` tavan) | Veri atmadan **`1/14` tam eşit epoch örneklemesi** |
| **Ressam Dengeleme** | Yok *(baskın 5 ressam bazı akımlarda %50–59 pay alıyor)* | **`1 / n_ressam^0.50` ağırlığı** *(baskın ressam ezberi kırıldı)* |
| **Yıl / Dönem Dengeleme** | Yok | **`1 / n_dönem^0.35` ağırlığı** *(5 kronolojik dönem dengeli)* |
| **Fine-Tuning Stratejisi** | Son 2 ViT bloğu + MLP | **4 epoch Head Warmup + 8 epoch son 4/27 blok + MAP Pooler (LLRD)** |
| **Genelleme Teknikleri** | Label smoothing `0.1`, flip | **LLRD + Mixup (`α=0.2`) + EMA (`0.996`) + Label Smoothing (`0.10`) + TTA Flip** |
| **Kamera / A4 Dayanıklılığı** | Sabit önbellekli bozulma setleri | Her epoch'ta canlı (*on-the-fly*) `src/photo_aug.py` (`angle`, `glare`, `low_light`, `screen`, `A4`) |

---

## 2. Dış Test Sonuçları — 550 Hiç Görülmemiş Eşit-Ressam Eser *(Sıfır Sızıntı)*

Test seti, `splits_disi_14_stil_liste_gorselli.csv` dosyasından **ne V1 ne de V3'ün eğitiminde hiç yer almamış**, 11 akımın her birinden **50'şer eser** (maksimum ressam çeşitliliği ve 10 kronolojik dönem dilimiyle dengelenmiş) seçilerek oluşturuldu (`ek_egitim_gorselleri/`).

| Metrik | V1 (`CLIP ViT-L/14`) | **V3 (`SigLIP-SO400M-384`)** | Fark (Δ) |
|---|---:|---:|---:|
| **Top-1 Doğruluk** | `%64.5` *(355 / 550)* | **`%72.2`** *(397 / 550)* | **`+7.6 puan` (+42 doğru tablo)** |
| **Top-3 Doğruluk** | `%90.9` *(500 / 550)* | **`%94.9`** *(522 / 550)* | **`+4.0 puan` (+22 doğru tablo)** |
| **Macro-F1** | `0.5554` | **`0.5748`** | **`+0.0194`** |

---

## 3. 11 Akım Bazlı Detaylı Karşılaştırma

| Akım | V1 Top-1 | **V3 Top-1** | Top-1 Fark | V1 Top-3 | **V3 Top-3** | Top-3 Fark | V3'ün En Çok Karıştığı Akımlar |
|---|---:|---:|---:|---:|---:|---:|---|
| **Romanticism** | `%40.0` | **`%76.0`** | **`+36.0`** | `%84.0` | **`%94.0`** | **`+10.0`** | Realism (5), Rococo (3) |
| **Art Nouveau (Modern)** | `%70.0` | **`%86.0`** | **`+16.0`** | `%90.0` | **`%98.0`** | **`+8.0`** | Symbolism (4), Neoclassicism (1) |
| **Symbolism** | `%54.0` | **`%64.0`** | **`+10.0`** | `%92.0` | **`%96.0`** | **`+4.0`** | Art Nouveau (4), Impressionism (3) |
| **Post-Impressionism** | `%46.0` | **`%54.0`** | **`+8.0`** | `%88.0` | `%86.0` | `-2.0` | Impressionism (9), Realism (5) |
| **Rococo** | `%76.0` | **`%84.0`** | **`+8.0`** | `%94.0` | **`%100.0`** | **`+6.0`** | Baroque (5), Neoclassicism (2) |
| **Realism** | `%66.0` | **`%70.0`** | **`+4.0`** | `%92.0` | **`%98.0`** | **`+6.0`** | Romanticism (7), Impressionism (5) |
| **Surrealism** | `%72.0` | **`%76.0`** | **`+4.0`** | `%88.0` | **`%94.0`** | **`+6.0`** | Expressionism (5), Abstract Expr. (3) |
| **Impressionism** | `%56.0` | **`%60.0`** | **`+4.0`** | `%92.0` | **`%94.0`** | **`+2.0`** | Post-Impressionism (8), Realism (6) |
| **Baroque** | `%92.0` | **`%92.0`** | `0.0` | `%100.0` | **`%100.0`** | `0.0` | Neoclassicism (2), N. Renaissance (1) |
| **Naïve Art (Primitivism)** | `%84.0` | `%82.0` | `-2.0` | `%100.0` | `%96.0` | `-4.0` | Expressionism (6), Art Nouveau (2) |
| **Expressionism** | `%54.0` | `%50.0` | `-4.0` | `%80.0` | **`%88.0`** | **`+8.0`** | Post-Impressionism (8), Symbolism (4) |

---

## 4. Özet Değerlendirme

- **Büyük kazanç:** 11 akımın **8'inde Top-1 doğrudan yükseldi**, 1'inde eşitlendi (`Baroque %92/%100`); özellikle V1'in en zayıf olduğu **Romanticism (`%40 → %76`, +36 puan)**, **Art Nouveau (`%70 → %86`, +16 puan)**, **Symbolism (`%54 → %64`, +10 puan)** ve **Post-Impressionism (`%46 → %54`, +8 puan)** belirgin biçimde güçlendi.
- **Top-3 kapsama:** 550 hiç görülmemiş tablonun **522'sinde (%94.9)** doğru akım ilk 3 tahmin arasında yer aldı; `Baroque` ve `Rococo` **%100**, `Art Nouveau` ve `Realism` **%98**, `Naïve Art` ve `Symbolism` **%96** Top-3'e ulaştı.
- **Kalan zayıf nokta:** `Expressionism` (341 farklı ressamla en heterojen akım) Top-3'te `%80 → %88` (+8 puan) gelişse de Top-1'de `%50` ile hâlâ en zor sınıf olmaya devam ediyor (`Post-Impressionism` ve `Symbolism` ile sınır geçişleri nedeniyle).

---

## 5. V3 Modelini Uygulamada Çalıştırma

`src/style_model.py` SigLIP desteğine sahip olduğu için mevcut `models/` (V1) klasörünü bozmadan V3 ile açmak için:

```powershell
$env:ARTLENS_STYLE_MODEL_DIR="models\v3_siglip"; .\.venv\Scripts\python.exe app.py
```
