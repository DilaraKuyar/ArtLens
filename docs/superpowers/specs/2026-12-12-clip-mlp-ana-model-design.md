# CLIP + MLP ana stil modeli — tasarım (12 Aralık 2026, Kişi 1 - Cihan)

## Amaç
Hoca sunumda telefonla A4 çıktıların fotoğrafını çekecek. Uygulamanın stil modeli, bu koşula en
yakın ölçümde (val A4) en iyi sonucu veren CLIP + MLP (+ R50) modeli olmalı. Rapordaki sayılar
uygulamanın gerçekten kullandığı modelle birebir aynı olmalı. Branch (gun-5-cihan) PR olup main'e
merge edildiğinde, model dosyaları models/ klasörüne indirildiği anda uygulama ek ayar gerektirmeden
çalışmalı.

## Hedefler
- Dondurulmuş CLIP + MLP (14. hücrenin kazanan ayarı) yeniden eğitilip kaydedilir.
- Üç aday aynı val setlerinde (temiz, eski bozuk, A4) ölçülür; kazanan val A4'e göre seçilir.
- Seçilen model (head + gerekirse fine-tune CLIP) tek bir checkpoint'ten yüklenir; style_model.py
  hem linear hem MLP head'i, hem donuk hem fine-tune CLIP'i okuyabilir.
- DIP varsayılan olarak kapalı; kullanıcı Gradio'da kutucukla açar.
- Tek bir final Colab notebook'u (04_model_secimi_colab.ipynb) baştan sona çalışır, tekrar
  düzenleme gerektirmez.

## Kapsam dışı
- Word raporu (iş bitince ayrıca), README güncellemesi (kullanıcı en sonda yapacak),
  Drive/yerel klasör temizliği (en sonda ayrıca), fine-tune'a ek epoch (sadece ölçülür).
- 03 notebook'u ve eski sonuç dosyaları değiştirilmez.

## Yaklaşımlar
- A) MLP+R50'yi doğrudan koymak: hızlı ama fine-tune ile kıyas yok.
- B) Val'de adil kıyas (SEÇİLEN): dondurulmuş CLIP+MLP+R50, fine-tune CLIP+MLP,
  fine-tune CLIP+MLP+R50 aynı setlerde ölçülür, val A4 ile seçilir, test tek sefer.
- C) Sadece fine-tune+R50: hiç ölçülmemiş bir birleşimi tahminle seçmek olur.

## Kararlar
- A4 setleri: fine-tune hücresindeki simulate_a4_55of10 tarifinin birebir kopyası
  (src/photo_aug.py, simulate_a4), val tabanı seed 10000, test 20000, çift idx low_light, tek idx
  glare_angle. torchvision rastgeleliği de seed'e bağlanır (tekrar üretilebilir).
- Dondurulmuş MLP: LayerNorm → Linear(768,768) → GELU → Dropout(0,4) → Linear(768,14), içerde
  L2 normalize; AdamW lr 5e-4, wd 0,05, label smoothing 0,1, cosine, 35 epoch, batch 512, seed 42;
  epoch seçimi val bozuk (eski cycle) top-1 ile — 14. hücreyle aynı.
- Fine-tune modeli yeniden eğitilmez, Drive'daki clip_ft_exp/ dosyalarıyla ölçülür.
- R50 ağırlığı w ∈ {0; 0,1; 0,2; 0,25; 0,3; 0,4; 0,5}, TTA kapalı (CPU 3 sn kuralı).
  R50 ancak val A4 top-1'i en az 0,5 puan artırırsa tutulur (projenin kuralı).
- Seçim: en yüksek val A4 top-1; eşitlikte val temiz top-1.
- Eşik: projenin kuralı (eminken doğruluk ≥ %80 olan en düşük eşik), kazananın val temiz + val A4
  olasılıklarında. 0,4 çıkarsa aynen kalır; farklı çıkarsa merge'den önce kullanıcıya sorulur.
- Test: sadece seçim kaydedildikten sonra, bir kez.
- Checkpoint formatı (models/style_clip_head.pt): arch ("mlp" ya da eski "clip_vitl14_linear"),
  head_config, clip_subdir ("clip_vitl14" ya da "clip_vitl14_ft"), state_dict, class_names,
  tta_flip, ensemble_resnet_weight, threshold, val/test metrikleri. Eski linear head
  models/style_clip_head_linear.pt olarak yedeklenir. Fine-tune kazanırsa clip_vitl14_ft/
  models/ altına kopyalanır.
- Notebook'un son hücresi kaydedilen dosyaları repo'nun style_model.py'si ile yükleyip notebook
  olasılıklarıyla karşılaştırır ve CPU süresini ölçer (entegrasyon kanıtı).
- Notebook kodu Drive'daki kod_gun5/src_final.zip'ten alır (repo'nun final src'si).

## Builder'a kalanlar
Test detayları, hücre metinleri, sonuç dosyası (models/style_results.md) biçimi.
