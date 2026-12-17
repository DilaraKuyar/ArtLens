# Post-Impressionism — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/post_impressionism.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **23/50 (%46.0)**
- **Top-3 Doğruluk:** **44/50 (%88.0)** *(İlk 3 dışı: 6 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%59.3` · Yanlış tahminlerde `%53.4`

## Neyle Karıştı? (27 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Impressionism** | 12 | %44.4 | 35 |
| **Realism** | 4 | %14.8 | 18 |
| **Symbolism** | 4 | %14.8 | 11 |
| **Expressionism** | 3 | %11.1 | 23 |
| **Art Nouveau (Modern)** | 2 | %7.4 | 9 |
| **Romanticism** | 1 | %3.7 | 2 |
| **Naïve Art (Primitivism)** | 1 | %3.7 | 5 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Impressionism** (35), **Expressionism** (23), **Realism** (18), **Symbolism** (11), **Art Nouveau (Modern)** (9), **Naïve Art (Primitivism)** (5), **Romanticism** (2), **Neoclassicism** (1)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | ❌ | 102195 | *Market Day* (Louis Comfort Tiffany, 1873.0) | Romanticism **%34.0** | Realism %33.0 | Impressionism %8.7 |
| 2 | ❌ | 72296 | *Head of a Girl* (Georges Seurat, 1879) | Realism **%68.4** | Impressionism %9.8 | Romanticism %5.3 |
| 3 | 🟡 | 26496 | *Lake Thun* (Ferdinand Hodler, 1884) | Symbolism **%49.0** | Post-Impressionism %20.9 | Expressionism %9.4 |
| 4 | 🟡 | 68531 | *The Banks of the Seine* (Vincent van Gogh, 1887) | Impressionism **%61.6** | Post-Impressionism %31.5 | Neoclassicism %1.1 |
| 5 | ❌ | 57099 | *Man in a Shirt, From Behind* (Henri de Toulouse-Lautrec, 1888) | Realism **%40.6** | Symbolism %20.5 | Art Nouveau (Modern) %10.1 |
| 6 | ✅ | 73020 | *Still Life with Ham* (Meijer de Haan, 1889.0) | Post-Impressionism **%42.5** | Realism %20.7 | Impressionism %16.9 |
| 7 | ✅ | 21153 | *Still Life with Sugar* (Paul Cezanne, 1890) | Post-Impressionism **%87.6** | Expressionism %4.0 | Impressionism %1.9 |
| 8 | 🟡 | 59081 | *Breton Village* (Odilon Redon, c.1890) | Impressionism **%63.7** | Post-Impressionism %30.3 | Realism %2.6 |
| 9 | ✅ | 91366 | *Square with Street Lamp* (Paul Serusier, 1891) | Post-Impressionism **%59.8** | Expressionism %8.9 | Impressionism %7.4 |
| 10 | 🟡 | 29719 | *The Ladder in the Foliage* (Maurice Denis, 1892) | Art Nouveau (Modern) **%81.3** | Expressionism %3.4 | Post-Impressionism %3.4 |
| 11 | 🟡 | 11049 | *Woman Holding a Fruit* (Paul Gauguin, 1893) | Naïve Art (Primitivism) **%60.8** | Post-Impressionism %20.0 | Expressionism %4.1 |
| 12 | ✅ | 91354 | *African Woman* (Emile Bernard, 1895) | Post-Impressionism **%47.8** | Expressionism %37.2 | Impressionism %6.3 |
| 13 | 🟡 | 68430 | *Girl Embroidering, Seated in a Garden* (Albert Marquet, 1896.0) | Impressionism **%91.1** | Post-Impressionism %3.8 | Realism %0.9 |
| 14 | ❌ | 11449 | *The King walked in any weather…(Saint-Simon )* (Alexandre Benois, 1898.0) | Impressionism **%32.3** | Realism %14.8 | Art Nouveau (Modern) %12.2 |
| 15 | 🟡 | 101878 | *View of Winterswijk* (Piet Mondrian, 1899.0) | Symbolism **%34.6** | Post-Impressionism %27.4 | Impressionism %17.9 |
| 16 | ❌ | 10989 | *Lovers of the street* (Pablo Picasso, 1900) | Impressionism **%25.8** | Symbolism %20.9 | Expressionism %19.9 |
| 17 | ✅ | 19933 | *Safta the Flower Girl* (Stefan Luchian, 1901.0) | Post-Impressionism **%32.4** | Impressionism %23.9 | Realism %18.3 |
| 18 | 🟡 | 81196 | *Self Portrait* (Gwen John, 1902) | Realism **%33.5** | Post-Impressionism %27.2 | Symbolism %8.9 |
| 19 | ✅ | 56628 | *Lady in a Garden* (Victor Borisov-Musatov, c.1903) | Post-Impressionism **%40.6** | Expressionism %36.8 | Impressionism %4.4 |
| 20 | 🟡 | 27031 | *Beg-Meil at dusk* (Maxime Maufra, 1904) | Impressionism **%47.6** | Post-Impressionism %41.9 | Realism %3.0 |
| 21 | 🟡 | 27298 | *The beach and pier at Trouville* (Raoul Dufy, 1905) | Impressionism **%65.5** | Post-Impressionism %24.4 | Realism %2.4 |
| 22 | ✅ | 17965 | *Harbor, Afternoon* (Maurice Prendergast, c.1906) | Post-Impressionism **%80.8** | Impressionism %9.8 | Naïve Art (Primitivism) %3.8 |
| 23 | 🟡 | 49174 | *Greti* (Cuno Amiet, 1907.0) | Art Nouveau (Modern) **%50.7** | Symbolism %12.9 | Post-Impressionism %8.5 |
| 24 | ✅ | 9218 | *Moorland* (Umberto Boccioni, 1908) | Post-Impressionism **%37.5** | Impressionism %27.1 | Symbolism %13.1 |
| 25 | ✅ | 86246 | *Portrait of Andre Gide* (Theo van Rysselberghe, 1908) | Post-Impressionism **%77.9** | Impressionism %7.9 | Expressionism %5.0 |
| 26 | ✅ | 102470 | *House on the Banks of a River* (Maurice de Vlaminck, 1909) | Post-Impressionism **%73.6** | Expressionism %15.9 | Impressionism %4.3 |
| 27 | ✅ | 54630 | *Still Life* (Ilya Mashkov, 1910) | Post-Impressionism **%53.1** | Realism %11.9 | Expressionism %10.9 |
| 28 | ✅ | 51024 | *The Moskvoretsky Bridge* (Konstantin Yuon, 1911) | Post-Impressionism **%50.6** | Impressionism %27.8 | Realism %5.8 |
| 29 | 🟡 | 91526 | *Landscape* (Ion Theodorescu-Sion, 1912.0) | Symbolism **%26.8** | Post-Impressionism %20.8 | Art Nouveau (Modern) %15.9 |
| 30 | 🟡 | 44439 | *Five O'Clock, June* (Robert Spencer, 1913.0) | Impressionism **%63.4** | Post-Impressionism %20.1 | Naïve Art (Primitivism) %3.9 |
| 31 | 🟡 | 92131 | *Welsh Landscape* (Augustus John, 1914.0) | Impressionism **%45.0** | Post-Impressionism %26.4 | Symbolism %9.4 |
| 32 | ✅ | 85849 | *Spring in Kyiv`s Kurenivka District* (Abraham Manievich, 1915) | Post-Impressionism **%74.6** | Art Nouveau (Modern) %5.7 | Naïve Art (Primitivism) %4.6 |
| 33 | ✅ | 40700 | *Yvonne Printemps and Sacha Guitry* (Edouard Vuillard, 1917) | Post-Impressionism **%59.7** | Impressionism %16.5 | Expressionism %6.7 |
| 34 | ✅ | 68344 | *Two cats* (Suzanne Valadon, 1918) | Post-Impressionism **%73.5** | Expressionism %8.1 | Impressionism %5.1 |
| 35 | 🟡 | 45171 | *Brookside* (Bertalan Por, 1919.0) | Expressionism **%61.5** | Post-Impressionism %25.3 | Impressionism %5.0 |
| 36 | ✅ | 65019 | *Fecamp* (Gustave Loiseau, c.1920) | Post-Impressionism **%80.2** | Impressionism %15.3 | Northern Renaissance %0.9 |
| 37 | ✅ | 69424 | *Pine tree* (Pyotr Konchalovsky, 1921) | Post-Impressionism **%76.4** | Impressionism %14.6 | Realism %2.0 |
| 38 | 🟡 | 87209 | *Mario de Andrade I* (Anita Malfatti, 1922.0) | Expressionism **%75.7** | Post-Impressionism %10.5 | Art Nouveau (Modern) %2.0 |
| 39 | ✅ | 2934 | *Bank of the Seine in Paris* (Bela Czobel, 1925.0) | Post-Impressionism **%55.8** | Expressionism %30.3 | Impressionism %3.3 |
| 40 | ✅ | 69284 | *Lying nude* (Moise Kisling, 1927) | Post-Impressionism **%53.5** | Expressionism %15.9 | Impressionism %10.7 |
| 41 | ✅ | 34829 | *Pioggia al mare* (Carlo Carra, 1929.0) | Post-Impressionism **%47.2** | Impressionism %29.0 | Realism %10.1 |
| 42 | 🟡 | 8836 | *Flowers* (Christopher Wood, 1930.0) | Realism **%58.3** | Post-Impressionism %10.8 | Symbolism %6.0 |
| 43 | ❌ | 7541 | *A Young tree* (Emily Carr, 1931) | Symbolism **%45.6** | Surrealism %15.2 | Expressionism %9.3 |
| 44 | ✅ | 14019 | *Young wife keeping apples* (Istvan Nagy, 1934.0) | Post-Impressionism **%47.4** | Realism %15.7 | Art Nouveau (Modern) %14.8 |
| 45 | ✅ | 47719 | *Back Garden at 43 Chudleigh* (Jack Bush, 1936.0) | Post-Impressionism **%32.5** | Naïve Art (Primitivism) %24.3 | Expressionism %19.4 |
| 46 | 🟡 | 44271 | *Landing Stage* (Pierre Bonnard, 1939) | Impressionism **%79.7** | Post-Impressionism %11.6 | Realism %1.8 |
| 47 | 🟡 | 86496 | *Evening at Balcic* (Francisc Sirato, 1940.0) | Impressionism **%41.5** | Post-Impressionism %35.4 | Expressionism %10.0 |
| 48 | ✅ | 14301 | *Bouquet of flowers* (Martiros Saryan, 1945) | Post-Impressionism **%78.6** | Impressionism %11.1 | Expressionism %3.7 |
| 49 | 🟡 | 77550 | *Venice* (Corneliu Baba, 1957.0) | Impressionism **%43.7** | Post-Impressionism %21.2 | Expressionism %7.3 |
| 50 | 🟡 | 95147 | *The Waiting for* (George Stefanescu-Ramnic, 1963) | Expressionism **%60.5** | Post-Impressionism %25.3 | Art Nouveau (Modern) %4.5 |
