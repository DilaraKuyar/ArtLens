# Expressionism — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/expressionism.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **27/50 (%54.0)**
- **Top-3 Doğruluk:** **40/50 (%80.0)** *(İlk 3 dışı: 10 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%51.0` · Yanlış tahminlerde `%46.8`

## Neyle Karıştı? (23 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Surrealism** | 5 | %21.7 | 14 |
| **Abstract Expressionism** | 4 | %17.4 | 8 |
| **Post-Impressionism** | 4 | %17.4 | 30 |
| **Naïve Art (Primitivism)** | 4 | %17.4 | 21 |
| **Realism** | 3 | %13.0 | 6 |
| **Impressionism** | 2 | %8.7 | 6 |
| **Symbolism** | 1 | %4.3 | 10 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Post-Impressionism** (30), **Naïve Art (Primitivism)** (21), **Surrealism** (14), **Art Nouveau (Modern)** (12), **Symbolism** (10), **Abstract Expressionism** (8), **Realism** (6), **Impressionism** (6)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | ✅ | 26045 | *Skeletons Fighting over a Hanged Man* (James Ensor, 1891) | Expressionism **%18.0** | Art Nouveau (Modern) %12.7 | Surrealism %12.7 |
| 2 | ✅ | 68001 | *The Flower of Pain* (Edvard Munch, 1897.0) | Expressionism **%35.3** | Art Nouveau (Modern) %26.6 | Symbolism %18.7 |
| 3 | 🟡 | 46357 | *Landscape with trees* (Paula Modersohn-Becker, c.1902) | Abstract Expressionism **%34.2** | Expressionism %26.3 | Post-Impressionism %11.7 |
| 4 | ✅ | 52599 | *Untitled* (Andre Derain, c.1906) | Expressionism **%82.0** | Post-Impressionism %13.5 | Naïve Art (Primitivism) %0.8 |
| 5 | 🟡 | 86736 | *The Prisoners* (Kathe Kollwitz, 1908.0) | Realism **%50.9** | Expressionism %15.6 | Symbolism %13.8 |
| 6 | ✅ | 52222 | *Arabs I (Cemetery)* (Wassily Kandinsky, 1909) | Expressionism **%45.3** | Post-Impressionism %26.2 | Naïve Art (Primitivism) %14.7 |
| 7 | ✅ | 15486 | *The French are Sitting on the Couch* (Ernst Ludwig Kirchner, 1910) | Expressionism **%60.2** | Abstract Expressionism %18.1 | Naïve Art (Primitivism) %5.0 |
| 8 | ✅ | 35490 | *Nile near Aswan* (Martiros Saryan, 1911) | Expressionism **%23.9** | Symbolism %23.6 | Realism %14.6 |
| 9 | ✅ | 86558 | *Female Torso, Squatting* (Egon Schiele, 1912) | Expressionism **%86.8** | Art Nouveau (Modern) %7.3 | Post-Impressionism %1.1 |
| 10 | 🟡 | 47158 | *Vom Strande. Page 3* (Arthur Segal, 1913.0) | Post-Impressionism **%19.5** | Expressionism %19.1 | Naïve Art (Primitivism) %14.7 |
| 11 | 🟡 | 80493 | *Self Portrait* (George Bouzianis, 1913) | Post-Impressionism **%40.6** | Expressionism %27.9 | Impressionism %11.5 |
| 12 | ❌ | 35862 | *Svanen* (Hilma af Klint, 1914) | Abstract Expressionism **%42.8** | Surrealism %20.9 | Symbolism %10.5 |
| 13 | 🟡 | 44411 | *Ofrenda Cuori* (Xul Solar, 1915) | Surrealism **%49.4** | Expressionism %16.4 | Abstract Expressionism %10.7 |
| 14 | ✅ | 79429 | *The Window* (Henri Matisse, 1916) | Expressionism **%38.0** | Post-Impressionism %28.8 | Naïve Art (Primitivism) %19.3 |
| 15 | ❌ | 82793 | *Weehawken Sequence, No. 30* (John Marin, 1916.0) | Symbolism **%43.5** | Post-Impressionism %22.9 | Impressionism %11.9 |
| 16 | 🟡 | 21422 | *Mother and Two Children* (Tsuguharu Foujita, 1917.0) | Naïve Art (Primitivism) **%39.1** | Expressionism %32.3 | Post-Impressionism %7.7 |
| 17 | ✅ | 71033 | *A Young Girl with a Black Overall* (Amedeo Modigliani, 1918) | Expressionism **%85.4** | Post-Impressionism %7.2 | Naïve Art (Primitivism) %2.2 |
| 18 | ✅ | 43952 | *Girl in Red* (Chaim Soutine, c.1919) | Expressionism **%83.2** | Post-Impressionism %7.1 | Naïve Art (Primitivism) %2.4 |
| 19 | ❌ | 84821 | *Boulders on a Riverbank* (George Luks, 1919) | Post-Impressionism **%29.9** | Impressionism %20.3 | Art Nouveau (Modern) %20.1 |
| 20 | 🟡 | 70336 | *Walchensee* (Lovis Corinth, 1920.0) | Abstract Expressionism **%28.0** | Expressionism %26.1 | Post-Impressionism %12.6 |
| 21 | ❌ | 40574 | *Bretagne* (David Kakabadze, 1921) | Naïve Art (Primitivism) **%40.5** | Abstract Expressionism %28.5 | Surrealism %5.3 |
| 22 | 🟡 | 41007 | *For Auderghem* (Paul Delvaux, 1923.0) | Impressionism **%41.3** | Post-Impressionism %32.1 | Expressionism %10.7 |
| 23 | ✅ | 76803 | *Encontro* (Lasar Segall, 1924.0) | Expressionism **%75.8** | Naïve Art (Primitivism) %7.5 | Surrealism %6.8 |
| 24 | ✅ | 47403 | *Portrait of Zinoviev* (Jury Annenkov, 1926) | Expressionism **%20.3** | Realism %18.9 | Neoclassicism %16.4 |
| 25 | ✅ | 48631 | *Nude at Door* (Yasuo Kuniyoshi, 1928.0) | Expressionism **%56.5** | Post-Impressionism %15.3 | Symbolism %6.6 |
| 26 | ❌ | 100001 | *View of Constantinople* (Oskar Kokoschka, 1929) | Impressionism **%60.9** | Baroque %16.7 | Post-Impressionism %9.2 |
| 27 | ❌ | 99579 | *Turkmen. Khairat* (Alexandre Jacovleff, 1931.0) | Realism **%63.2** | Art Nouveau (Modern) %9.9 | Symbolism %7.7 |
| 28 | ❌ | 4056 | *The Circus* (Alexander Calder, 1932.0) | Surrealism **%59.2** | Art Nouveau (Modern) %9.1 | Naïve Art (Primitivism) %6.7 |
| 29 | ✅ | 99643 | *Young Breton* (Zinaida Serebriakova, 1934) | Expressionism **%34.3** | Realism %20.2 | Post-Impressionism %17.0 |
| 30 | ✅ | 8897 | *Grazing Cow* (Gustave de Smet, 1935.0) | Expressionism **%40.3** | Post-Impressionism %25.8 | Naïve Art (Primitivism) %16.5 |
| 31 | ✅ | 82642 | *Song Without Words* (Lynd Ward, 1936.0) | Expressionism **%44.8** | Surrealism %34.7 | Symbolism %11.5 |
| 32 | ✅ | 73753 | *Turks at the Cafe* (Iosif Iser, 1937.0) | Expressionism **%32.5** | Post-Impressionism %32.2 | Naïve Art (Primitivism) %14.8 |
| 33 | ✅ | 5732 | *Breton Nude* (William Scott, 1939) | Expressionism **%53.8** | Post-Impressionism %23.6 | Naïve Art (Primitivism) %5.9 |
| 34 | 🟡 | 101172 | *Blumenblatt* (Vogelvase, 1940.0) | Naïve Art (Primitivism) **%38.9** | Art Nouveau (Modern) %30.5 | Expressionism %11.1 |
| 35 | 🟡 | 41056 | *Föhnstimmung (Zürichsee)* (Cuno Amiet, 1943.0) | Post-Impressionism **%37.9** | Impressionism %21.7 | Expressionism %12.9 |
| 36 | 🟡 | 20602 | *The Billiard Table* (Georges Braque, 1944) | Surrealism **%45.4** | Expressionism %8.9 | Art Nouveau (Modern) %7.8 |
| 37 | ✅ | 92342 | *Self-Portrait* (Elaine de Kooning, 1946) | Expressionism **%65.9** | Post-Impressionism %16.7 | Surrealism %3.7 |
| 38 | 🟡 | 6101 | *Claude in the arms of his mother* (Pablo Picasso, 1948) | Surrealism **%70.4** | Naïve Art (Primitivism) %12.7 | Expressionism %4.9 |
| 39 | ✅ | 44954 | *Carabinieri* (Ottone Rosai, 1950) | Expressionism **%54.2** | Naïve Art (Primitivism) %14.1 | Post-Impressionism %8.9 |
| 40 | ✅ | 89800 | *Still Life (Sanseveria and Jar)* (Karl Schmidt-Rottluff, 1956) | Expressionism **%43.5** | Naïve Art (Primitivism) %26.5 | Post-Impressionism %22.4 |
| 41 | ✅ | 21068 | *The Toilet* (Balthus, 1957) | Expressionism **%38.6** | Post-Impressionism %37.2 | Symbolism %7.3 |
| 42 | ❌ | 13644 | *Untitled (Question Marks)* (Saul Steinberg, 1961) | Surrealism **%75.0** | Art Nouveau (Modern) %5.3 | Symbolism %3.0 |
| 43 | ✅ | 82916 | *Naked Girl Asleep I* (Lucian Freud, 1967) | Expressionism **%95.8** | Post-Impressionism %1.1 | Art Nouveau (Modern) %0.9 |
| 44 | ✅ | 97192 | *Selected Details after Rodin* (Marcel Duchamp, 1968) | Expressionism **%44.4** | Art Nouveau (Modern) %14.2 | Post-Impressionism %11.5 |
| 45 | ✅ | 10669 | *Les Folles: La mariée* (Bernard Buffet, 1970) | Expressionism **%48.1** | Naïve Art (Primitivism) %20.9 | Surrealism %16.1 |
| 46 | ❌ | 47525 | *Daisies* (Avigdor Arikha, 1973.0) | Realism **%49.5** | Post-Impressionism %8.8 | Abstract Expressionism %8.1 |
| 47 | ❌ | 20782 | *Motherhood* (Louay Kayyali, 1974.0) | Naïve Art (Primitivism) **%38.4** | Post-Impressionism %19.9 | Neoclassicism %9.7 |
| 48 | 🟡 | 93494 | *Flying Man* (George Stefanescu-Ramnic, 1976) | Abstract Expressionism **%77.2** | Expressionism %6.6 | Surrealism %6.0 |
| 49 | ✅ | 49070 | *Big Tree and Distant Figures* (Karl Schrag, 1983.0) | Expressionism **%36.4** | Post-Impressionism %28.2 | Art Nouveau (Modern) %7.9 |
| 50 | ✅ | 17102 | *Untitled (Devdas Series)* (M.F. Husain, 2002.0) | Expressionism **%32.5** | Surrealism %28.2 | Naïve Art (Primitivism) %8.1 |
