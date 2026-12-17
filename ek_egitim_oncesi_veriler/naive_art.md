# Naïve Art (Primitivism) — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/naive_art.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **42/50 (%84.0)**
- **Top-3 Doğruluk:** **50/50 (%100.0)** *(İlk 3 dışı: 0 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%74.8` · Yanlış tahminlerde `%54.2`

## Neyle Karıştı? (8 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Expressionism** | 2 | %25.0 | 26 |
| **Surrealism** | 2 | %25.0 | 20 |
| **Abstract Expressionism** | 2 | %25.0 | 4 |
| **Art Nouveau (Modern)** | 1 | %12.5 | 10 |
| **Realism** | 1 | %12.5 | 5 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Expressionism** (26), **Surrealism** (20), **Post-Impressionism** (14), **Art Nouveau (Modern)** (10), **Realism** (5), **Symbolism** (5), **Romanticism** (4), **Abstract Expressionism** (4)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | ✅ | 26044 | *Adelina Morton* (Joshua Johnson, 1810.0) | Naïve Art (Primitivism) **%83.2** | Rococo %7.9 | Impressionism %2.3 |
| 2 | ✅ | 4777 | *John Jacob Anderson and Sons, John and Edward* (Joshua Johnson, 1815.0) | Naïve Art (Primitivism) **%75.9** | Rococo %12.9 | Romanticism %3.8 |
| 3 | ✅ | 8213 | *Peaceable Kingdom* (Edward Hicks, 1828) | Naïve Art (Primitivism) **%95.9** | Northern Renaissance %1.4 | Baroque %0.6 |
| 4 | ✅ | 80640 | *Peaceable Kingdom* (Edward Hicks, 1832) | Naïve Art (Primitivism) **%71.5** | Baroque %21.4 | Neoclassicism %1.7 |
| 5 | ✅ | 89030 | *Portrait of Catherine Rachel (Winant) Cole* (John Bradley, 1833.0) | Naïve Art (Primitivism) **%72.7** | Romanticism %8.0 | Rococo %4.7 |
| 6 | ✅ | 39641 | *Portrait of Pierre Loti* (Henri Rousseau, c.1891) | Naïve Art (Primitivism) **%67.0** | Surrealism %10.3 | Realism %3.4 |
| 7 | ✅ | 56505 | *A Small House in Moscow* (Pavel Filonov, 1894) | Naïve Art (Primitivism) **%65.3** | Symbolism %11.9 | Art Nouveau (Modern) %5.5 |
| 8 | ✅ | 46309 | *View of Malakoff Hauts de Seine* (Henri Rousseau, 1903) | Naïve Art (Primitivism) **%65.7** | Symbolism %6.7 | Surrealism %4.4 |
| 9 | ✅ | 102652 | *Self Portrait* (Henri Rousseau, c.1905) | Naïve Art (Primitivism) **%76.7** | Post-Impressionism %11.3 | Expressionism %5.3 |
| 10 | ✅ | 97746 | *Man with a horn for drinking wine (Portrait of Meliton Chkheidze)* (Niko Pirosmani, 1906) | Naïve Art (Primitivism) **%88.2** | Realism %2.6 | Baroque %2.5 |
| 11 | 🟡 | 12945 | *Cain and Abel* (Marc Chagall, 1911) | Expressionism **%40.9** | Symbolism %19.2 | Naïve Art (Primitivism) %12.0 |
| 12 | ✅ | 35107 | *The emblem of the Union of Armenian Artists* (Martiros Saryan, 1916) | Naïve Art (Primitivism) **%81.8** | Surrealism %4.3 | Art Nouveau (Modern) %3.1 |
| 13 | ✅ | 5661 | *Sleeping Woman* (Oskar Kokoschka, 1917) | Naïve Art (Primitivism) **%35.0** | Art Nouveau (Modern) %24.1 | Expressionism %11.0 |
| 14 | 🟡 | 37855 | *People on the Jetty (Leute auf See-Steg)* (Lyonel Feininger, 1918.0) | Surrealism **%51.3** | Naïve Art (Primitivism) %20.9 | Abstract Expressionism %9.9 |
| 15 | ✅ | 60877 | *Família* (Lasar Segall, 1922.0) | Naïve Art (Primitivism) **%58.7** | Expressionism %25.7 | Surrealism %5.1 |
| 16 | ✅ | 40281 | *The Mediterranean* (Raoul Dufy, 1923) | Naïve Art (Primitivism) **%73.3** | Surrealism %8.1 | Expressionism %6.2 |
| 17 | 🟡 | 13608 | *General and palace porter* (Boris Kustodiev, 1924.0) | Art Nouveau (Modern) **%82.2** | Naïve Art (Primitivism) %7.4 | Symbolism %3.1 |
| 18 | ✅ | 79782 | *An Angler* (Tarsila do Amaral, c.1925) | Naïve Art (Primitivism) **%85.2** | Neoclassicism %2.6 | Post-Impressionism %2.4 |
| 19 | ✅ | 37328 | *Hawaiian Boy and Girl* (Arman Manookian, 1928.0) | Naïve Art (Primitivism) **%73.8** | Expressionism %9.6 | Symbolism %4.6 |
| 20 | ✅ | 64356 | *The Cathedrals of Broadway* (Florine Stettheimer, 1929.0) | Naïve Art (Primitivism) **%27.1** | Expressionism %17.7 | Post-Impressionism %15.1 |
| 21 | 🟡 | 80604 | *Zapata* (Diego Rivera, 1931) | Realism **%24.6** | Naïve Art (Primitivism) %22.7 | Romanticism %15.6 |
| 22 | ✅ | 48451 | *Les bouquinistes devant Notre Dame* (Jules Lefranc, 1935.0) | Naïve Art (Primitivism) **%81.7** | Surrealism %8.7 | Post-Impressionism %4.3 |
| 23 | ✅ | 4160 | *Funeral* (Ivan Generalic, 1937.0) | Naïve Art (Primitivism) **%83.1** | Expressionism %6.8 | Surrealism %2.8 |
| 24 | 🟡 | 21521 | *Crying woman* (Pablo Picasso, 1937) | Surrealism **%63.6** | Naïve Art (Primitivism) %10.6 | Expressionism %8.7 |
| 25 | ✅ | 72346 | *Sleigh Ride* (Adolf Dietrich, 1939.0) | Naïve Art (Primitivism) **%87.9** | Post-Impressionism %2.3 | Expressionism %1.8 |
| 26 | 🟡 | 18174 | *Seated Female Nude* (William H. Johnson, 1940) | Expressionism **%69.9** | Naïve Art (Primitivism) %17.5 | Post-Impressionism %3.5 |
| 27 | ✅ | 71986 | *Gladioli* (Raoul Dufy, 1942) | Naïve Art (Primitivism) **%46.1** | Post-Impressionism %18.0 | Realism %15.1 |
| 28 | ✅ | 5869 | *Checkered House* (Grandma Moses, 1943.0) | Naïve Art (Primitivism) **%96.2** | Post-Impressionism %1.0 | Impressionism %0.7 |
| 29 | ✅ | 9622 | *Domino Players* (Horace Pippin, 1943.0) | Naïve Art (Primitivism) **%93.5** | Expressionism %2.7 | Post-Impressionism %0.9 |
| 30 | ✅ | 33315 | *David and Goliath* (William H. Johnson, 1944) | Naïve Art (Primitivism) **%72.2** | Expressionism %10.6 | Surrealism %4.1 |
| 31 | ✅ | 7436 | *Study for a Portrait* (Fernand Leger, 1945.0) | Naïve Art (Primitivism) **%81.3** | Expressionism %9.4 | Surrealism %3.9 |
| 32 | ✅ | 1251 | *Birthday, two women* (Fernand Leger, 1950.0) | Naïve Art (Primitivism) **%92.5** | Expressionism %4.9 | Surrealism %1.2 |
| 33 | ✅ | 13423 | *Cinq personnages dans un paysage de montagne* (Andre Bauchant, 1953.0) | Naïve Art (Primitivism) **%92.0** | Post-Impressionism %1.6 | Surrealism %1.4 |
| 34 | ✅ | 50235 | *Landscape* (Ivan Generalic, 1954.0) | Naïve Art (Primitivism) **%98.3** | Northern Renaissance %0.3 | Surrealism %0.2 |
| 35 | ✅ | 96166 | *Pássaro* (Aldemir Martins, 1958.0) | Naïve Art (Primitivism) **%69.6** | Expressionism %12.2 | Surrealism %3.8 |
| 36 | ✅ | 87681 | *Serpent* (Maria Primachenko, 1959) | Naïve Art (Primitivism) **%70.4** | Art Nouveau (Modern) %15.7 | Expressionism %2.9 |
| 37 | ✅ | 34258 | *Still life with bread* (Kateryna Bilokur, 1960) | Naïve Art (Primitivism) **%43.4** | Art Nouveau (Modern) %17.8 | Realism %13.7 |
| 38 | ✅ | 30758 | *Maquette for the record cover of Xarkakos's One Afternoon* (Yiannis Tsaroychis, 1966) | Naïve Art (Primitivism) **%45.9** | Surrealism %34.1 | Expressionism %5.2 |
| 39 | ✅ | 24212 | *The Green Dreams* (Radi Nedelchev, 1967) | Naïve Art (Primitivism) **%91.7** | Expressionism %2.3 | Surrealism %2.3 |
| 40 | ✅ | 29061 | *Les deux vaches et la paysanne* (Jean Hugo, 1970.0) | Naïve Art (Primitivism) **%91.2** | Expressionism %2.0 | Post-Impressionism %1.5 |
| 41 | ✅ | 32738 | *Dear Soviet People, Congratulationson the Anniversary of Great October* (Maria Primachenko, 1976) | Naïve Art (Primitivism) **%90.8** | Art Nouveau (Modern) %2.8 | Expressionism %1.0 |
| 42 | ✅ | 61397 | *In the Village* (Grégoire Michonze, 1978.0) | Naïve Art (Primitivism) **%57.1** | Post-Impressionism %12.4 | Expressionism %12.3 |
| 43 | 🟡 | 62592 | *Early Summer* (Walasse Ting, 1980.0) | Abstract Expressionism **%74.7** | Expressionism %10.7 | Naïve Art (Primitivism) %5.0 |
| 44 | ✅ | 94301 | *The Urgent State of Emergency Military Paratroopers* (Nzante Spee, 1995.0) | Naïve Art (Primitivism) **%62.2** | Expressionism %15.3 | Surrealism %8.2 |
| 45 | 🟡 | 56004 | *Snake woman* (Endre Bartos, 2005.0) | Abstract Expressionism **%26.0** | Naïve Art (Primitivism) %25.0 | Expressionism %20.9 |
| 46 | ✅ | 42341 | *Still life with bottle and shells* (Mary Fedden, 2006.0) | Naïve Art (Primitivism) **%81.1** | Surrealism %6.7 | Art Nouveau (Modern) %3.5 |
| 47 | ✅ | 4799 | *Motor Vessel near Land* (Alfred Wallis, ?) | Naïve Art (Primitivism) **%91.7** | Abstract Expressionism %1.1 | Surrealism %1.1 |
| 48 | ✅ | 31303 | *Le Consult d'Auvergne et Le Sacre-Couer* (Louis Vivin, ?) | Naïve Art (Primitivism) **%83.3** | Post-Impressionism %9.5 | Art Nouveau (Modern) %1.6 |
| 49 | ✅ | 43975 | *Banana Launch* (Leon Underwood, ?) | Naïve Art (Primitivism) **%95.5** | Post-Impressionism %1.3 | Expressionism %0.6 |
| 50 | ✅ | 97479 | *Where The Wild Things Are* (Maurice Sendak, ?) | Naïve Art (Primitivism) **%48.1** | Art Nouveau (Modern) %20.2 | Romanticism %4.2 |
