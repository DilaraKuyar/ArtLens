# Ek Eğitim Öncesi Genel Özet — 11 Akım (550 Hiç Görülmemiş Eser)

- **Test edilen model:** Ana `CLIP ViT-L/14 + MLP` modeli *(2. aşama kapalı, `auto_dip` açık)*
- **Genel Top-1 Doğruluk:** **354/550 (%64.4)**
- **Genel Top-3 Doğruluk:** **498/550 (%90.5)**

## Akım Bazlı Sıralama (En Zayıftan En Güçlüye)

| Sıra | Akım | Top-1 | Top-3 | Hata | En Çok Karıştığı Akımlar | Detay Dosyası |
|---:|---|---:|---:|---:|---|---|
| 1 | **Romanticism** | 20/50 (**%40.0**) | 42/50 (%84.0) | 30 | Realism (11), Neoclassicism (4), Rococo (3) | `romanticism.md` |
| 2 | **Post-Impressionism** | 23/50 (**%46.0**) | 44/50 (%88.0) | 27 | Impressionism (12), Realism (4), Symbolism (4) | `post_impressionism.md` |
| 3 | **Expressionism** | 27/50 (**%54.0**) | 40/50 (%80.0) | 23 | Surrealism (5), Abstract Expressionism (4), Post-Impressionism (4) | `expressionism.md` |
| 4 | **Symbolism** | 27/50 (**%54.0**) | 46/50 (%92.0) | 23 | Art Nouveau (Modern) (6), Impressionism (3), Realism (3) | `symbolism.md` |
| 5 | **Impressionism** | 28/50 (**%56.0**) | 46/50 (%92.0) | 22 | Post-Impressionism (9), Realism (8), Symbolism (2) | `impressionism.md` |
| 6 | **Realism** | 33/50 (**%66.0**) | 45/50 (%90.0) | 17 | Impressionism (6), Romanticism (4), Neoclassicism (3) | `realism.md` |
| 7 | **Art Nouveau (Modern)** | 35/50 (**%70.0**) | 45/50 (%90.0) | 15 | Symbolism (6), Neoclassicism (2), Impressionism (2) | `art_nouveau.md` |
| 8 | **Surrealism** | 36/50 (**%72.0**) | 43/50 (%86.0) | 14 | Expressionism (4), Abstract Expressionism (3), Symbolism (3) | `surrealism.md` |
| 9 | **Rococo** | 38/50 (**%76.0**) | 47/50 (%94.0) | 12 | Baroque (5), Neoclassicism (3), Romanticism (2) | `rococo.md` |
| 10 | **Naïve Art (Primitivism)** | 42/50 (**%84.0**) | 50/50 (%100.0) | 8 | Expressionism (2), Surrealism (2), Abstract Expressionism (2) | `naive_art.md` |
| 11 | **Baroque** | 45/50 (**%90.0**) | 50/50 (%100.0) | 5 | Neoclassicism (2), Rococo (2), Romanticism (1) | `baroque.md` |

## En Sık Görülen Hata Çiftleri (Gerçek Akım → Yanlış Tahmin)

| Sıra | Gerçek Akım | Yanlış Tahmin | Hata Sayısı |
|---:|---|---|---:|
| 1 | **Post-Impressionism** | Impressionism | 12 |
| 2 | **Romanticism** | Realism | 11 |
| 3 | **Impressionism** | Post-Impressionism | 9 |
| 4 | **Impressionism** | Realism | 8 |
| 5 | **Art Nouveau (Modern)** | Symbolism | 6 |
| 6 | **Realism** | Impressionism | 6 |
| 7 | **Symbolism** | Art Nouveau (Modern) | 6 |
| 8 | **Expressionism** | Surrealism | 5 |
| 9 | **Rococo** | Baroque | 5 |
| 10 | **Expressionism** | Abstract Expressionism | 4 |
| 11 | **Expressionism** | Post-Impressionism | 4 |
| 12 | **Expressionism** | Naïve Art (Primitivism) | 4 |
| 13 | **Post-Impressionism** | Realism | 4 |
| 14 | **Post-Impressionism** | Symbolism | 4 |
| 15 | **Realism** | Romanticism | 4 |
| 16 | **Romanticism** | Neoclassicism | 4 |
| 17 | **Surrealism** | Expressionism | 4 |
| 18 | **Expressionism** | Realism | 3 |
| 19 | **Post-Impressionism** | Expressionism | 3 |
| 20 | **Realism** | Neoclassicism | 3 |
