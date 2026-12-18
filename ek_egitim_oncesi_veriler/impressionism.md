# Impressionism — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/impressionism.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **28/50 (%56.0)**
- **Top-3 Doğruluk:** **46/50 (%92.0)** *(İlk 3 dışı: 4 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%70.6` · Yanlış tahminlerde `%57.6`

## Neyle Karıştı? (22 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Post-Impressionism** | 9 | %40.9 | 35 |
| **Realism** | 8 | %36.4 | 28 |
| **Symbolism** | 2 | %9.1 | 10 |
| **Romanticism** | 1 | %4.5 | 8 |
| **Art Nouveau (Modern)** | 1 | %4.5 | 4 |
| **Expressionism** | 1 | %4.5 | 7 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Post-Impressionism** (35), **Realism** (28), **Symbolism** (10), **Romanticism** (8), **Expressionism** (7), **Art Nouveau (Modern)** (4), **Abstract Expressionism** (3), **Neoclassicism** (3)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | 🟡 | 43569 | *Battersea Reach from Lindsey Houses* (James McNeill Whistler, c.1863) | Symbolism **%88.9** | Impressionism %4.2 | Post-Impressionism %1.4 |
| 2 | 🟡 | 14077 | *Portrait of Alphonse Tissie* (Frederic Bazille, 1868) | Realism **%53.9** | Impressionism %31.1 | Post-Impressionism %4.5 |
| 3 | 🟡 | 63595 | *Still Life Skull and Waterjug* (Paul Cezanne, c.1870) | Realism **%30.8** | Symbolism %21.1 | Impressionism %18.4 |
| 4 | ✅ | 21440 | *Fishermen's Wives at the Seaside* (Eugene Boudin, 1872) | Impressionism **%58.9** | Realism %31.4 | Romanticism %4.1 |
| 5 | ❌ | 85996 | *The Valley of Mexico from the Santa Isabel Mountain Range* (Jose Maria Velasco Gomez, 1875.0) | Romanticism **%65.4** | Realism %22.4 | Surrealism %1.9 |
| 6 | 🟡 | 88747 | *Stephane Mallarme* (Edouard Manet, 1876) | Post-Impressionism **%38.1** | Impressionism %32.7 | Realism %17.4 |
| 7 | ✅ | 65249 | *The Gardeners* (Gustave Caillebotte, 1877) | Impressionism **%77.4** | Realism %10.4 | Post-Impressionism %3.8 |
| 8 | ✅ | 59323 | *The Dance Studio* (Edgar Degas, c.1878) | Impressionism **%91.5** | Art Nouveau (Modern) %1.9 | Realism %1.9 |
| 9 | ✅ | 1680 | *Vase of Flowers* (Georges Seurat, 1879) | Impressionism **%47.8** | Post-Impressionism %28.3 | Symbolism %15.5 |
| 10 | ✅ | 99848 | *Flowers on the Banks of Seine near Vetheuil* (Claude Monet, 1880) | Impressionism **%73.1** | Post-Impressionism %16.4 | Abstract Expressionism %1.7 |
| 11 | ✅ | 15127 | *View Towards Pontoise Prison, in Spring* (Camille Pissarro, 1881) | Impressionism **%72.8** | Post-Impressionism %19.9 | Northern Renaissance %1.4 |
| 12 | ✅ | 45753 | *Connoisseur* (The Studio Corner, 1882) | Impressionism **%53.1** | Realism %32.4 | Romanticism %5.4 |
| 13 | 🟡 | 18039 | *Port en Bessin, a Cliff* (Paul Signac, 1883) | Post-Impressionism **%79.9** | Impressionism %12.1 | Expressionism %2.2 |
| 14 | ✅ | 24309 | *The Drunkards* (James Ensor, 1883) | Impressionism **%34.6** | Post-Impressionism %28.1 | Expressionism %16.1 |
| 15 | 🟡 | 103087 | *Rue Jouvenet, Rouen* (Paul Gauguin, 1884) | Post-Impressionism **%59.2** | Impressionism %30.7 | Expressionism %1.8 |
| 16 | 🟡 | 55306 | *Figure Study (I)* (William Merritt Chase, c.1885) | Realism **%93.7** | Impressionism %3.5 | Romanticism %0.7 |
| 17 | ✅ | 7262 | *The Lesson in the Garden* (Berthe Morisot, 1886) | Impressionism **%97.1** | Post-Impressionism %0.7 | Realism %0.4 |
| 18 | ✅ | 21616 | *Two Women Asleep in a Punt under the Willows* (John Singer Sargent, 1887) | Impressionism **%94.0** | Realism %1.8 | Art Nouveau (Modern) %0.8 |
| 19 | ✅ | 37521 | *The Seine at Argenteuil* (Pierre-Auguste Renoir, 1888) | Impressionism **%81.4** | Post-Impressionism %11.8 | Naïve Art (Primitivism) %1.1 |
| 20 | ✅ | 1054 | *Saplings* (Tom Roberts, 1889.0) | Impressionism **%68.3** | Abstract Expressionism %7.6 | Post-Impressionism %7.2 |
| 21 | ✅ | 72247 | *La Petite Angèle, II* (Lilla Cabot Perry, 1889.0) | Impressionism **%71.0** | Realism %15.3 | Neoclassicism %4.5 |
| 22 | 🟡 | 53847 | *Forest Lake. Cloud* (Arkhip Kuindzhi, 1890) | Symbolism **%37.7** | Realism %33.2 | Impressionism %13.0 |
| 23 | ✅ | 3382 | *Cottages in the Snow* (Maxime Maufra, 1891) | Impressionism **%82.0** | Post-Impressionism %10.3 | Realism %3.2 |
| 24 | ✅ | 82098 | *Banks of the Loing at Moret* (Alfred Sisley, 1892) | Impressionism **%74.6** | Post-Impressionism %13.9 | Realism %2.6 |
| 25 | 🟡 | 93174 | *Cabbage Field with Willows* (Victor Borisov-Musatov, c.1893) | Post-Impressionism **%49.7** | Impressionism %29.8 | Realism %7.7 |
| 26 | 🟡 | 35073 | *A Romance* (Santiago Rusinol, 1894.0) | Realism **%66.7** | Impressionism %22.9 | Symbolism %3.4 |
| 27 | 🟡 | 68005 | *Beech Trees* (T. C. Steele, 1895) | Realism **%65.7** | Impressionism %17.1 | Romanticism %7.6 |
| 28 | ❌ | 30550 | *Portrait of Elizabeth van Rysselberghe* (Theo van Rysselberghe, 1896) | Art Nouveau (Modern) **%35.3** | Post-Impressionism %22.2 | Symbolism %14.8 |
| 29 | ✅ | 90470 | *Nurse and Child* (Mary Cassatt, 1897) | Impressionism **%97.7** | Post-Impressionism %0.7 | Neoclassicism %0.4 |
| 30 | 🟡 | 64445 | *Village* (Valentin Serov, 1898.0) | Realism **%68.7** | Post-Impressionism %9.5 | Impressionism %6.3 |
| 31 | ✅ | 20609 | *In the North* (Konstantin Korovin, 1899) | Impressionism **%84.5** | Post-Impressionism %9.1 | Realism %3.1 |
| 32 | ✅ | 18186 | *Bricklayers* (Childe Hassam, c.1900) | Impressionism **%84.0** | Post-Impressionism %12.5 | Realism %0.6 |
| 33 | 🟡 | 23432 | *Gipsies* (Karoly Ferenczy, 1901) | Realism **%55.1** | Romanticism %18.9 | Impressionism %17.4 |
| 34 | ✅ | 76522 | *Paddel-Petermannchen* (Lovis Corinth, 1902.0) | Impressionism **%93.6** | Realism %3.0 | Romanticism %1.1 |
| 35 | 🟡 | 36689 | *Portrait of the Artist's Sister, Suzanne Dufy* (Raoul Dufy, 1904) | Post-Impressionism **%87.3** | Expressionism %5.3 | Impressionism %4.0 |
| 36 | 🟡 | 15808 | *Radisson and Groseilliers* (Frederic Remington, 1905.0) | Realism **%66.1** | Impressionism %18.0 | Romanticism %9.8 |
| 37 | 🟡 | 26801 | *Snow at Haut Isle* (Auguste Herbin, 1906.0) | Post-Impressionism **%51.2** | Impressionism %30.1 | Art Nouveau (Modern) %4.1 |
| 38 | ✅ | 74374 | *Capri. Almond trees in blossom.* (Mikhail Nesterov, 1908) | Impressionism **%50.7** | Post-Impressionism %23.1 | Realism %11.1 |
| 39 | ✅ | 69631 | *Women on the Pond Shore* (Nikolay Bogdanov-Belsky, 1909) | Impressionism **%48.6** | Post-Impressionism %10.9 | Symbolism %9.1 |
| 40 | ✅ | 45028 | *Little Lizie Lynch* (Julian Alden Weir, c.1910) | Impressionism **%65.3** | Realism %14.7 | Symbolism %4.5 |
| 41 | ❌ | 94058 | *Backyard* (Istvan Nagy, 1911.0) | Post-Impressionism **%56.5** | Naïve Art (Primitivism) %15.8 | Expressionism %10.7 |
| 42 | ✅ | 11063 | *Veneţia spre Campanile di San Marco* (Jean Alexandru Steriadi, 1914.0) | Impressionism **%46.8** | Post-Impressionism %42.4 | Baroque %2.0 |
| 43 | ✅ | 15047 | *A Stroll in the Park* (William James Glackens, c.1915) | Impressionism **%94.6** | Post-Impressionism %1.8 | Symbolism %0.5 |
| 44 | ✅ | 73254 | *Indian Tobacco Trees, La Jolla* (Guy Rose, 1916) | Impressionism **%66.3** | Post-Impressionism %26.0 | Abstract Expressionism %1.3 |
| 45 | ✅ | 11277 | *Mount St Quentin* (Arthur Streeton, 1918) | Impressionism **%78.8** | Realism %12.8 | Post-Impressionism %2.7 |
| 46 | 🟡 | 35519 | *Autumn Allegory (The Art and The Wine)* (Nicolae Vermont, 1924.0) | Post-Impressionism **%27.4** | Symbolism %26.3 | Impressionism %23.1 |
| 47 | ✅ | 48195 | *Gurzuf* (Ilya Mashkov, 1925) | Impressionism **%34.4** | Post-Impressionism %21.1 | Realism %15.1 |
| 48 | 🟡 | 68858 | *Veneţia* (Samuel Mutzner, 1928.0) | Post-Impressionism **%45.3** | Impressionism %36.5 | Baroque %3.8 |
| 49 | ❌ | 84174 | *Portrait of a Man* (Kazimir Malevich, 1933) | Expressionism **%45.1** | Post-Impressionism %27.5 | Neoclassicism %6.6 |
| 50 | ✅ | 78351 | *Summer Landscape* (Henri Catargi, 1966.0) | Impressionism **%54.4** | Post-Impressionism %30.8 | Expressionism %3.8 |
