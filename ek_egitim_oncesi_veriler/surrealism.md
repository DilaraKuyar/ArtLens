# Surrealism — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/surrealism.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **36/50 (%72.0)**
- **Top-3 Doğruluk:** **43/50 (%86.0)** *(İlk 3 dışı: 7 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%69.0` · Yanlış tahminlerde `%52.0`

## Neyle Karıştı? (14 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Expressionism** | 4 | %28.6 | 27 |
| **Abstract Expressionism** | 3 | %21.4 | 21 |
| **Symbolism** | 3 | %21.4 | 8 |
| **Naïve Art (Primitivism)** | 2 | %14.3 | 22 |
| **Art Nouveau (Modern)** | 1 | %7.1 | 9 |
| **Rococo** | 1 | %7.1 | 2 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Expressionism** (27), **Naïve Art (Primitivism)** (22), **Abstract Expressionism** (21), **Art Nouveau (Modern)** (9), **Symbolism** (8), **Post-Impressionism** (4), **Neoclassicism** (4), **Realism** (4)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | 🟡 | 6974 | *Still Life with Bottles and Breton Bonnets* (Pierre Roy, 1924.0) | Expressionism **%32.7** | Post-Impressionism %27.2 | Surrealism %12.3 |
| 2 | ✅ | 27453 | *The Acrobates* (Francis Picabia, 1925) | Surrealism **%47.5** | Naïve Art (Primitivism) %25.4 | Expressionism %18.5 |
| 3 | ✅ | 97731 | *Storm(Black Landscape)* (Yves Tanguy, 1926) | Surrealism **%58.4** | Naïve Art (Primitivism) %22.9 | Abstract Expressionism %3.6 |
| 4 | 🟡 | 14965 | *Configuration* (Jean Arp, 1927) | Abstract Expressionism **%92.8** | Surrealism %2.2 | Expressionism %1.0 |
| 5 | ✅ | 84817 | *Faithful Servants (Marine)* (Edward Wadsworth, 1928) | Surrealism **%91.2** | Expressionism %1.8 | Neoclassicism %1.5 |
| 6 | ✅ | 22389 | *El somni de la voluntat ferida* (Angel Planells, 1929.0) | Surrealism **%98.1** | Abstract Expressionism %0.6 | Expressionism %0.3 |
| 7 | ❌ | 44737 | *Saint-Valentin* (Jean Hugo, 1930.0) | Naïve Art (Primitivism) **%79.9** | Post-Impressionism %4.3 | Expressionism %2.6 |
| 8 | ✅ | 30145 | *Love on the Beach* (Georges Papazoff, 1931) | Surrealism **%56.4** | Abstract Expressionism %25.8 | Expressionism %7.3 |
| 9 | 🟡 | 25689 | *Self-Portrait* (M. H. Maxy, 1932.0) | Expressionism **%66.5** | Post-Impressionism %20.0 | Surrealism %4.1 |
| 10 | ✅ | 86955 | *Unexpected answer* (Rene Magritte, 1933) | Surrealism **%93.3** | Neoclassicism %1.3 | Baroque %0.8 |
| 11 | ✅ | 62521 | *Genesis #2* (Lorser Feitelson, 1934.0) | Surrealism **%97.3** | Expressionism %0.8 | Naïve Art (Primitivism) %0.6 |
| 12 | ❌ | 93683 | *Portrait of G.A. Escher* (M.C. Escher, 1935) | Art Nouveau (Modern) **%37.9** | Realism %22.9 | Symbolism %10.1 |
| 13 | ✅ | 13205 | *Sleeper near the shutters* (Pablo Picasso, 1936) | Surrealism **%65.8** | Expressionism %11.0 | Neoclassicism %4.8 |
| 14 | ✅ | 51090 | *Tower with Still-life on a Plate* (Vajda Lajos, 1936.0) | Surrealism **%68.7** | Expressionism %7.5 | Naïve Art (Primitivism) %6.8 |
| 15 | ✅ | 85295 | *Echo Of A Scream* (David Alfaro Siqueiros, 1937) | Surrealism **%84.8** | Expressionism %5.9 | Symbolism %3.8 |
| 16 | ✅ | 101917 | *Portrait IV* (Joan Miro, 1938) | Surrealism **%86.7** | Naïve Art (Primitivism) %3.7 | Abstract Expressionism %2.1 |
| 17 | ❌ | 544 | *Larchant* (Balthus, 1939) | Rococo **%23.8** | Realism %16.2 | Northern Renaissance %10.9 |
| 18 | ✅ | 75188 | *The Fabled Garden* (Conroy Maddox, 1939.0) | Surrealism **%83.1** | Abstract Expressionism %9.7 | Expressionism %2.3 |
| 19 | ✅ | 31214 | *The Shooting Gallery XI* (Toyen, 1940.0) | Surrealism **%97.3** | Expressionism %0.9 | Art Nouveau (Modern) %0.6 |
| 20 | 🟡 | 36600 | *Untitled* (Gunther Gerzso, 1941.0) | Expressionism **%51.4** | Naïve Art (Primitivism) %9.9 | Surrealism %9.0 |
| 21 | ✅ | 27476 | *The Elements* (Jimmy Ernst, 1942) | Surrealism **%93.3** | Art Nouveau (Modern) %1.0 | Abstract Expressionism %1.0 |
| 22 | ✅ | 44564 | *Mofumbe* (Wifredo Lam, 1943) | Surrealism **%61.6** | Abstract Expressionism %27.8 | Naïve Art (Primitivism) %3.6 |
| 23 | ✅ | 61533 | *Untitled* (Mark Rothko, 1944) | Surrealism **%43.9** | Abstract Expressionism %30.9 | Expressionism %6.1 |
| 24 | ✅ | 81829 | *Girl with a Skipping Rope* (Oscar Dominguez, 1945.0) | Surrealism **%67.1** | Naïve Art (Primitivism) %11.4 | Expressionism %9.4 |
| 25 | ✅ | 7607 | *Chantecler* (Enrico Donati, 1946.0) | Surrealism **%79.7** | Abstract Expressionism %13.0 | Symbolism %1.8 |
| 26 | ✅ | 102078 | *Circus* (Conrad Marca-Relli, 1947) | Surrealism **%88.5** | Naïve Art (Primitivism) %5.1 | Abstract Expressionism %1.8 |
| 27 | ✅ | 75968 | *L'Ourgouilloute et la Vivote (from La Vie Amoureuse des Spumifères)* (Georges Hugnet, 1948.0) | Surrealism **%78.0** | Art Nouveau (Modern) %9.5 | Expressionism %2.8 |
| 28 | 🟡 | 43319 | *Z 74* (Richard Oelze, 1949.0) | Symbolism **%46.1** | Surrealism %10.6 | Impressionism %10.5 |
| 29 | ✅ | 14397 | *Pommes* (Leon Arthur Tutundjian, 1950.0) | Surrealism **%95.7** | Naïve Art (Primitivism) %2.0 | Abstract Expressionism %0.3 |
| 30 | ✅ | 80668 | *Transpercer la transparence (12)* (Gherasim Luca, 1951.0) | Surrealism **%58.2** | Abstract Expressionism %15.8 | Romanticism %5.5 |
| 31 | ✅ | 102820 | *Dama en la playa* (Jose Manuel Capuletti, 1953.0) | Surrealism **%48.5** | Realism %12.1 | Romanticism %9.2 |
| 32 | ✅ | 24605 | *Revelation (The watch)* (Remedios Varo, 1955.0) | Surrealism **%88.0** | Symbolism %3.5 | Art Nouveau (Modern) %2.1 |
| 33 | ✅ | 58361 | *Le Pianiste* (Roberto Matta, 1956.0) | Surrealism **%69.9** | Naïve Art (Primitivism) %17.9 | Expressionism %5.6 |
| 34 | ✅ | 52384 | *Le tout en un* (Le tout en nain, 1958.0) | Surrealism **%51.8** | Naïve Art (Primitivism) %18.6 | Expressionism %12.7 |
| 35 | 🟡 | 92600 | *A jew with Torah* (Marc Chagall, c.1959) | Naïve Art (Primitivism) **%88.5** | Surrealism %9.4 | Expressionism %0.7 |
| 36 | ✅ | 76976 | *Portrait* (Victor Brauner, 1960) | Surrealism **%84.1** | Naïve Art (Primitivism) %7.9 | Expressionism %3.3 |
| 37 | ❌ | 46627 | *Untitled (Head of a Woman)* (Alexander Boghossian, 1961) | Abstract Expressionism **%28.3** | Expressionism %20.2 | Naïve Art (Primitivism) %16.1 |
| 38 | ✅ | 45254 | *Untitled* (Adrien Dax, 1962.0) | Surrealism **%39.3** | Naïve Art (Primitivism) %24.7 | Abstract Expressionism %16.4 |
| 39 | ❌ | 99849 | *Remembering Marga* (Gebre Kristos Desta, 1963.0) | Expressionism **%66.7** | Naïve Art (Primitivism) %10.2 | Abstract Expressionism %6.8 |
| 40 | ❌ | 22211 | *Elephant* (Sidney Nolan, 1965) | Symbolism **%50.9** | Expressionism %22.8 | Art Nouveau (Modern) %5.6 |
| 41 | 🟡 | 51286 | *Birth of a galaxy* (Max Ernst, 1969) | Symbolism **%39.9** | Abstract Expressionism %26.2 | Surrealism %22.0 |
| 42 | ❌ | 45567 | *Flower* (Abidin Dino, 1970.0) | Abstract Expressionism **%22.3** | Post-Impressionism %16.3 | Art Nouveau (Modern) %11.7 |
| 43 | ✅ | 40155 | *Olympias* (Felix Labisse, 1971) | Surrealism **%74.7** | Naïve Art (Primitivism) %5.5 | Symbolism %4.2 |
| 44 | ✅ | 64323 | *Thetis* (Alekos Kontopoulos, 1973.0) | Surrealism **%37.1** | Expressionism %29.6 | Abstract Expressionism %9.1 |
| 45 | ✅ | 6592 | *Province de Hainaut & Banane, Le carnaval de Rio* (Marcel Marien, 1974) | Surrealism **%31.4** | Naïve Art (Primitivism) %25.8 | Realism %12.3 |
| 46 | ✅ | 46625 | *A Noite de Natal* (Jose Escada, 1975) | Surrealism **%37.4** | Abstract Expressionism %30.4 | Art Nouveau (Modern) %14.4 |
| 47 | ✅ | 36805 | *Balmoral* (Brett Whiteley, 1978.0) | Surrealism **%67.8** | Expressionism %7.6 | Naïve Art (Primitivism) %6.9 |
| 48 | ✅ | 63346 | *The Prince of Sleep (El principe de ensueno)* (Salvador Dali, 1979) | Surrealism **%89.6** | Neoclassicism %1.4 | Northern Renaissance %1.3 |
| 49 | ✅ | 90227 | *Figures in a Garden* (Eileen Agar, 1981.0) | Surrealism **%32.2** | Naïve Art (Primitivism) %23.0 | Abstract Expressionism %17.8 |
| 50 | ✅ | 21349 | *Nello Stesso Palazzo* (Julio Galan, 1999.0) | Surrealism **%37.8** | Rococo %14.5 | Art Nouveau (Modern) %12.4 |
