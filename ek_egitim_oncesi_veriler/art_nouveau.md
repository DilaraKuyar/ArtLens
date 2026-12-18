# Art Nouveau (Modern) — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/art_nouveau.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **35/50 (%70.0)**
- **Top-3 Doğruluk:** **45/50 (%90.0)** *(İlk 3 dışı: 5 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%70.9` · Yanlış tahminlerde `%50.7`

## Neyle Karıştı? (15 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Symbolism** | 6 | %40.0 | 25 |
| **Neoclassicism** | 2 | %13.3 | 5 |
| **Impressionism** | 2 | %13.3 | 5 |
| **Realism** | 2 | %13.3 | 10 |
| **Post-Impressionism** | 2 | %13.3 | 17 |
| **Expressionism** | 1 | %6.7 | 15 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Symbolism** (25), **Post-Impressionism** (17), **Expressionism** (15), **Realism** (10), **Naïve Art (Primitivism)** (10), **Romanticism** (9), **Surrealism** (8), **Neoclassicism** (5)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | ✅ | 58239 | *Months of year first page* (Theodor Severin Kittelsen, 1890.0) | Art Nouveau (Modern) **%85.1** | Symbolism %3.8 | Realism %2.1 |
| 2 | 🟡 | 14796 | *Orpheus* (Franz Stuck, 1891) | Neoclassicism **%56.4** | Symbolism %28.4 | Art Nouveau (Modern) %3.2 |
| 3 | ✅ | 4860 | *Muguette* (Theophile Steinlen, 1892.0) | Art Nouveau (Modern) **%81.9** | Naïve Art (Primitivism) %4.9 | Realism %3.5 |
| 4 | ✅ | 41718 | *Sketches of ornaments painted Vladimir Cathedral* (Viktor Vasnetsov, 1893.0) | Art Nouveau (Modern) **%85.5** | Symbolism %5.6 | Romanticism %3.0 |
| 5 | ✅ | 62888 | *Flowers on the windowsill* (Carl Larsson, 1894) | Art Nouveau (Modern) **%97.2** | Symbolism %0.4 | Realism %0.4 |
| 6 | 🟡 | 7061 | *The Flowers of Evil* (Thomas Theodor Heine, 1895.0) | Symbolism **%69.6** | Surrealism %18.8 | Art Nouveau (Modern) %5.3 |
| 7 | ✅ | 11120 | *Troupe de Mlle Elegantine (affiche)* (Henri de Toulouse-Lautrec, 1896) | Art Nouveau (Modern) **%92.0** | Post-Impressionism %1.9 | Symbolism %1.7 |
| 8 | ✅ | 21937 | *Third tableau* (Aubrey Beardsley, 1896) | Art Nouveau (Modern) **%77.1** | Symbolism %6.0 | Surrealism %3.4 |
| 9 | ✅ | 9242 | *Volkhova, the sea princess (Costume design for the opera "Sadko")* (Mikhail Vrubel, 1897) | Art Nouveau (Modern) **%88.9** | Symbolism %6.5 | Expressionism %1.0 |
| 10 | ✅ | 40783 | *Portrait of French poet Tristan Corbière* (Felix Vallotton, 1898) | Art Nouveau (Modern) **%82.7** | Naïve Art (Primitivism) %9.0 | Expressionism %2.9 |
| 11 | ❌ | 53108 | *Lady in Yellow Dress* (Max Kurzweil, 1899) | Impressionism **%34.4** | Realism %14.6 | Neoclassicism %13.8 |
| 12 | 🟡 | 69019 | *Portrait Of Mrs Eben Richards* (Anders Zorn, 1899) | Realism **%69.4** | Impressionism %17.3 | Art Nouveau (Modern) %7.7 |
| 13 | ✅ | 60813 | *Illustration for the fairy tale "Vasilisa the Beautiful"* (Ivan Bilibin, 1900.0) | Art Nouveau (Modern) **%93.6** | Naïve Art (Primitivism) %1.2 | Romanticism %1.1 |
| 14 | ✅ | 77009 | *Apple Blossom Vase* (Emile Galle, 1900.0) | Art Nouveau (Modern) **%96.8** | Realism %0.5 | Post-Impressionism %0.4 |
| 15 | 🟡 | 85623 | *Peterhof Palace. Grand Cascade* (Alexandre Benois, 1901.0) | Symbolism **%48.0** | Art Nouveau (Modern) %30.7 | Post-Impressionism %5.2 |
| 16 | ✅ | 8909 | *The Supper* (Leon Bakst, 1902.0) | Art Nouveau (Modern) **%47.2** | Expressionism %15.5 | Post-Impressionism %12.4 |
| 17 | ✅ | 38146 | *Sea. Stones.* (Anna Ostroumova-Lebedeva, 1902.0) | Art Nouveau (Modern) **%37.3** | Symbolism %18.0 | Surrealism %12.0 |
| 18 | ✅ | 38537 | *Love Flowers* (Raphael Kirchner, 1903.0) | Art Nouveau (Modern) **%90.1** | Symbolism %1.7 | Surrealism %1.6 |
| 19 | 🟡 | 67102 | *Ego sum via, veritas et vita* (Aladar Korosfoi-Kriesch, 1903.0) | Symbolism **%85.7** | Art Nouveau (Modern) %9.7 | Realism %1.0 |
| 20 | ✅ | 924 | *The Game of Solitaire* (Jacques Villon, 1904.0) | Art Nouveau (Modern) **%73.6** | Expressionism %11.3 | Post-Impressionism %6.6 |
| 21 | ✅ | 19470 | *Spring* (Konstantin Somov, 1905) | Art Nouveau (Modern) **%74.4** | Symbolism %8.5 | Post-Impressionism %4.9 |
| 22 | ✅ | 60923 | *Necklace* (Louis Comfort Tiffany, 1906.0) | Art Nouveau (Modern) **%83.4** | Surrealism %7.4 | Symbolism %1.6 |
| 23 | ❌ | 84758 | *Pier in Novgorod* (Konstantin Korovin, 1906) | Post-Impressionism **%34.7** | Impressionism %22.3 | Realism %15.1 |
| 24 | 🟡 | 86236 | *The Golden Fleece Magazine. The End* (Konstantin Yuon, 1907) | Realism **%26.2** | Post-Impressionism %19.7 | Art Nouveau (Modern) %16.3 |
| 25 | ✅ | 95882 | *Hans Sollfrank* (Fritz Rehm, 1908.0) | Art Nouveau (Modern) **%62.4** | Expressionism %14.2 | Symbolism %5.3 |
| 26 | ✅ | 33488 | *Envelope for the score to the opera Julius Bittner's opera 'The musician'* (Koloman Moser, 1909) | Art Nouveau (Modern) **%83.6** | Northern Renaissance %2.9 | Expressionism %2.7 |
| 27 | 🟡 | 52755 | *The Gallien girl* (Frantisek Kupka, 1910) | Expressionism **%59.7** | Post-Impressionism %33.6 | Art Nouveau (Modern) %4.1 |
| 28 | ✅ | 95536 | *The Rape of Europa* (Valentin Serov, 1910.0) | Art Nouveau (Modern) **%44.4** | Expressionism %24.1 | Post-Impressionism %16.3 |
| 29 | ✅ | 44568 | *Svipdag speaks with Thokk* (John Bauer, 1911.0) | Art Nouveau (Modern) **%81.4** | Symbolism %11.9 | Romanticism %1.2 |
| 30 | 🟡 | 74800 | *Unity* (Ferdinand Hodler, 1911) | Neoclassicism **%72.5** | Art Nouveau (Modern) %7.5 | Romanticism %4.6 |
| 31 | ✅ | 103063 | *Illustration to 'Nightingale' by Hans Christian Andersen* (Heorhiy Narbut, 1912.0) | Art Nouveau (Modern) **%38.8** | Surrealism %27.8 | Naïve Art (Primitivism) %14.2 |
| 32 | 🟡 | 38651 | *The offering* (Saturnino Herran, 1913.0) | Symbolism **%27.6** | Art Nouveau (Modern) %27.5 | Post-Impressionism %20.8 |
| 33 | 🟡 | 46753 | *Stein on the Danube, Seen from the Kreuzberg* (Egon Schiele, 1913) | Symbolism **%18.8** | Expressionism %18.4 | Art Nouveau (Modern) %16.2 |
| 34 | ✅ | 79303 | *Polonia* (Jacek Malczewski, 1914) | Art Nouveau (Modern) **%62.0** | Symbolism %29.3 | Romanticism %2.5 |
| 35 | ✅ | 94595 | *Bova the prince'. Sketch of a carpet.* (Pyotr Konchalovsky, 1914) | Art Nouveau (Modern) **%33.9** | Romanticism %26.6 | Naïve Art (Primitivism) %9.1 |
| 36 | ✅ | 34150 | *Escape* (Sergey Solomko, c.1915) | Art Nouveau (Modern) **%51.0** | Romanticism %25.2 | Symbolism %7.1 |
| 37 | ❌ | 9354 | *Turkey* (Zinaida Serebriakova, 1916) | Symbolism **%47.3** | Neoclassicism %25.4 | Romanticism %8.3 |
| 38 | ❌ | 81153 | *Mary von Stuck* (Fernand Khnopff, 1916) | Impressionism **%47.4** | Symbolism %17.1 | Post-Impressionism %9.6 |
| 39 | ✅ | 86881 | *Costume design for ballet "Tricorne"* (Pablo Picasso, 1917) | Art Nouveau (Modern) **%71.3** | Expressionism %11.9 | Naïve Art (Primitivism) %7.2 |
| 40 | ✅ | 87835 | *The Women Friends* (Gustav Klimt, 1917) | Art Nouveau (Modern) **%71.2** | Expressionism %19.9 | Post-Impressionism %2.0 |
| 41 | ✅ | 54937 | *Vignette for book "N. K. Roerich"* (Nicholas Roerich, 1918) | Art Nouveau (Modern) **%32.7** | Romanticism %21.4 | Symbolism %21.0 |
| 42 | ✅ | 12426 | *Vegetables Merchant* (Boris Kustodiev, 1920.0) | Art Nouveau (Modern) **%67.6** | Naïve Art (Primitivism) %10.6 | Realism %7.3 |
| 43 | ✅ | 15313 | *Poster for the Brooklyn Exhibition* (Alphonse Mucha, 1921) | Art Nouveau (Modern) **%93.8** | Expressionism %1.5 | Naïve Art (Primitivism) %0.9 |
| 44 | ✅ | 97373 | *The Lion Bridge in Petrograd* (Mstislav Dobuzhinsky, 1922) | Art Nouveau (Modern) **%55.3** | Symbolism %15.7 | Post-Impressionism %10.7 |
| 45 | ✅ | 72638 | *Tales of Mystery and Imagination by Edgar Allan Poe* (Harry Clarke, 1923) | Art Nouveau (Modern) **%82.1** | Surrealism %5.5 | Symbolism %3.0 |
| 46 | ❌ | 26028 | *Bouleternère* (Charles Rennie Mackintosh, 1926.0) | Post-Impressionism **%63.0** | Naïve Art (Primitivism) %8.6 | Impressionism %7.0 |
| 47 | ✅ | 71114 | *Costume study for a chancelor from "The Magic Flute"* (Serge Sudeikin, 1927) | Art Nouveau (Modern) **%60.5** | Expressionism %11.2 | Naïve Art (Primitivism) %9.5 |
| 48 | ✅ | 20606 | *Ilmarinen ploughing the Viper-field and The Defense of the Sampo* (Akseli Gallen-Kallela, 1928.0) | Art Nouveau (Modern) **%42.9** | Post-Impressionism %14.7 | Neoclassicism %7.9 |
| 49 | ✅ | 71910 | *HITTY by Rachel Field 8* (Dorothy Lathrop, 1929.0) | Art Nouveau (Modern) **%85.9** | Expressionism %3.2 | Surrealism %2.2 |
| 50 | ✅ | 17425 | *Nellie Lake* (A.Y. Jackson, 1933.0) | Art Nouveau (Modern) **%74.7** | Post-Impressionism %10.3 | Expressionism %3.8 |
