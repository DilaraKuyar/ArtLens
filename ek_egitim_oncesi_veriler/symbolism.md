# Symbolism — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/symbolism.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **27/50 (%54.0)**
- **Top-3 Doğruluk:** **46/50 (%92.0)** *(İlk 3 dışı: 4 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%58.7` · Yanlış tahminlerde `%47.5`

## Neyle Karıştı? (23 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Art Nouveau (Modern)** | 6 | %26.1 | 27 |
| **Impressionism** | 3 | %13.0 | 8 |
| **Realism** | 3 | %13.0 | 10 |
| **Expressionism** | 3 | %13.0 | 11 |
| **Romanticism** | 2 | %8.7 | 10 |
| **Post-Impressionism** | 2 | %8.7 | 11 |
| **Surrealism** | 2 | %8.7 | 11 |
| **Abstract Expressionism** | 1 | %4.3 | 3 |
| **Naïve Art (Primitivism)** | 1 | %4.3 | 6 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Art Nouveau (Modern)** (27), **Surrealism** (11), **Post-Impressionism** (11), **Expressionism** (11), **Romanticism** (10), **Realism** (10), **Impressionism** (8), **Neoclassicism** (7)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | ✅ | 77565 | *Illustration to Milton`s Paradise Lost* (William Blake, 1808) | Symbolism **%57.0** | Neoclassicism %26.3 | Romanticism %5.6 |
| 2 | ✅ | 99140 | *Carlisle Wall (The Lovers)* (Dante Gabriel Rossetti, 1853) | Symbolism **%56.2** | Romanticism %15.8 | Impressionism %8.1 |
| 3 | ✅ | 58281 | *Hesperus. The Evening Star* (Edward Burne-Jones, 1870) | Symbolism **%63.8** | Surrealism %8.2 | Romanticism %6.7 |
| 4 | 🟡 | 14653 | *Euterpe* (Arnold Böcklin, 1872) | Romanticism **%62.5** | Symbolism %21.6 | Neoclassicism %4.7 |
| 5 | 🟡 | 14105 | *The Lady of Shalott* (John Atkinson Grimshaw, c.1875) | Romanticism **%55.9** | Symbolism %14.9 | Realism %10.9 |
| 6 | ✅ | 66078 | *The Satanic. Calvary* (Felicien Rops, 1882) | Symbolism **%71.4** | Art Nouveau (Modern) %11.4 | Realism %6.3 |
| 7 | ✅ | 68733 | *The Victorious Sphinx* (Gustave Moreau, 1886) | Symbolism **%91.3** | Neoclassicism %1.9 | Romanticism %1.8 |
| 8 | ✅ | 66343 | *Four Horsemen of Apocalypse* (Viktor Vasnetsov, 1887.0) | Symbolism **%96.5** | Art Nouveau (Modern) %1.2 | Neoclassicism %0.5 |
| 9 | ✅ | 100785 | *Hamlet and Ophelia* (Mikhail Vrubel, 1888) | Symbolism **%82.7** | Art Nouveau (Modern) %3.9 | Impressionism %3.8 |
| 10 | ✅ | 65117 | *Portrait of Yvonne Seys* (Fernand Khnopff, 1890) | Symbolism **%37.9** | Post-Impressionism %26.9 | Art Nouveau (Modern) %10.8 |
| 11 | 🟡 | 66926 | *Portrait of Mrs. Pataki* (Jozsef Rippl-Ronai, 1892.0) | Impressionism **%52.4** | Realism %15.7 | Symbolism %11.0 |
| 12 | 🟡 | 52052 | *Melancholia* (Jacek Malczewski, 1894) | Realism **%41.4** | Romanticism %24.4 | Symbolism %13.0 |
| 13 | 🟡 | 88108 | *The Halberdier* (Ferdinand Hodler, 1895) | Art Nouveau (Modern) **%23.8** | Symbolism %20.6 | Expressionism %18.5 |
| 14 | ✅ | 2847 | *Young woman on the shore* (Edvard Munch, 1896.0) | Symbolism **%67.8** | Art Nouveau (Modern) %11.9 | Expressionism %6.7 |
| 15 | ✅ | 15286 | *Interior in Louis Seize style. From the artist's home. Rahbeks Allé* (Vilhelm Hammershoi, 1897.0) | Symbolism **%16.8** | Impressionism %12.0 | Art Nouveau (Modern) %11.6 |
| 16 | ✅ | 74608 | *Lady Macbeth* (Odilon Redon, c.1898) | Symbolism **%47.9** | Expressionism %36.2 | Post-Impressionism %7.1 |
| 17 | ✅ | 68727 | *Jeune Femme Au Chat* (Charles Maurin, 1899.0) | Symbolism **%42.7** | Art Nouveau (Modern) %19.9 | Expressionism %10.8 |
| 18 | ✅ | 3345 | *The Race Track (Death on a Pale Horse)* (Albert Pinkham Ryder, 1900.0) | Symbolism **%61.6** | Surrealism %8.2 | Impressionism %7.9 |
| 19 | 🟡 | 65335 | *Homeward Bound* (Hugo Simberg, 1901.0) | Realism **%55.7** | Symbolism %19.0 | Art Nouveau (Modern) %13.6 |
| 20 | ✅ | 68221 | *Adam and Eve Driven from Paradise* (James Tissot, c.1902) | Symbolism **%87.3** | Art Nouveau (Modern) %3.0 | Neoclassicism %3.0 |
| 21 | ❌ | 88431 | *Mother and child on the beach* (Pablo Picasso, 1902) | Post-Impressionism **%43.3** | Neoclassicism %14.4 | Expressionism %12.9 |
| 22 | ✅ | 40549 | *The Way of Silence* (Frantisek Kupka, c.1903) | Symbolism **%51.3** | Realism %21.2 | Art Nouveau (Modern) %8.0 |
| 23 | 🟡 | 77076 | *Birch in a Forest* (Gustav Klimt, c.1903) | Realism **%44.1** | Symbolism %23.0 | Art Nouveau (Modern) %10.9 |
| 24 | ❌ | 63561 | *Under the trees* (Martiros Saryan, 1904) | Abstract Expressionism **%46.3** | Surrealism %23.8 | Expressionism %7.7 |
| 25 | 🟡 | 89584 | *A Small House in St. Petersburg* (Mstislav Dobuzhinsky, 1905) | Art Nouveau (Modern) **%43.7** | Symbolism %25.1 | Post-Impressionism %8.7 |
| 26 | ❌ | 21666 | *Sitter* (Kuzma Petrov-Vodkin, 1906) | Expressionism **%34.9** | Surrealism %10.3 | Realism %9.4 |
| 27 | ✅ | 798 | *Ad Astra* (Akseli Gallen-Kallela, 1907.0) | Symbolism **%61.7** | Surrealism %21.8 | Art Nouveau (Modern) %7.9 |
| 28 | 🟡 | 11565 | *Frontispiece to the Book of Poems V. Ivanov 'Cor Ardens'* (Konstantin Somov, 1907) | Art Nouveau (Modern) **%90.5** | Naïve Art (Primitivism) %2.5 | Symbolism %2.2 |
| 29 | ✅ | 48596 | *Andante (Sonata of the Summer)* (Mikalojus Ciurlionis, 1908) | Symbolism **%61.2** | Art Nouveau (Modern) %26.6 | Post-Impressionism %4.6 |
| 30 | ✅ | 58512 | *Panel 1. Eros is Struck by Psyche's Beauty* (Maurice Denis, 1908) | Symbolism **%38.9** | Neoclassicism %25.1 | Post-Impressionism %13.4 |
| 31 | ✅ | 91009 | *Spring* (Franz Stuck, 1909) | Symbolism **%25.5** | Impressionism %23.6 | Art Nouveau (Modern) %19.8 |
| 32 | ✅ | 11830 | *Lovers under the moon* (Serge Sudeikin, 1910) | Symbolism **%36.4** | Surrealism %15.0 | Naïve Art (Primitivism) %14.8 |
| 33 | 🟡 | 68755 | *Beatrice* (Fedir Krychevsky, 1911) | Art Nouveau (Modern) **%34.6** | Symbolism %28.8 | Romanticism %13.4 |
| 34 | 🟡 | 36217 | *White Bear King Valemon* (Theodor Severin Kittelsen, 1912.0) | Naïve Art (Primitivism) **%52.3** | Symbolism %21.2 | Surrealism %6.4 |
| 35 | ✅ | 72931 | *Autumn Landscape* (Zinaida Serebriakova, 1914) | Symbolism **%20.5** | Post-Impressionism %12.6 | Art Nouveau (Modern) %11.9 |
| 36 | ❌ | 44897 | *Clash of the Titans* (Koloman Moser, c.1915) | Surrealism **%33.4** | Naïve Art (Primitivism) %20.2 | Expressionism %18.1 |
| 37 | ✅ | 50591 | *Archbishop (Portrait of Antoniy Volynskiy)* (Mikhail Nesterov, 1917) | Symbolism **%31.4** | Romanticism %22.0 | Art Nouveau (Modern) %20.2 |
| 38 | 🟡 | 85408 | *Ayunkara* (George Washington Lambert, 1918.0) | Impressionism **%52.2** | Post-Impressionism %13.3 | Symbolism %12.6 |
| 39 | 🟡 | 8906 | *Sailing Vessel at Sea* (Leon Spilliaert, 1920.0) | Art Nouveau (Modern) **%42.1** | Symbolism %33.8 | Naïve Art (Primitivism) %10.9 |
| 40 | 🟡 | 65114 | *The Symphony of Action* (Konstantin Yuon, 1922) | Expressionism **%28.3** | Symbolism %26.6 | Art Nouveau (Modern) %10.8 |
| 41 | ✅ | 231 | *Ienno-Guio-Dia* (friend of travelers, 1924) | Symbolism **%88.7** | Post-Impressionism %3.6 | Art Nouveau (Modern) %2.7 |
| 42 | ✅ | 7905 | *The setting sun* (Konstantin Bogaevsky, c.1925) | Symbolism **%72.2** | Art Nouveau (Modern) %12.4 | Realism %3.7 |
| 43 | ✅ | 21993 | *Holy Mount Athos* (Alphonse Mucha, 1926) | Symbolism **%63.2** | Art Nouveau (Modern) %20.5 | Romanticism %3.7 |
| 44 | 🟡 | 71480 | *Great rider. Rigden Jyepo* (Messenger of Shambhala, 1927) | Art Nouveau (Modern) **%48.1** | Symbolism %35.7 | Naïve Art (Primitivism) %3.7 |
| 45 | ✅ | 24580 | *Crucifixion* (Jan Toorop, c.1928) | Symbolism **%63.7** | Art Nouveau (Modern) %13.6 | Realism %10.6 |
| 46 | 🟡 | 37554 | *Portrait of Ivan Kliun* (Kazimir Malevich, 1933) | Post-Impressionism **%58.2** | Expressionism %31.5 | Symbolism %4.1 |
| 47 | 🟡 | 18726 | *On the Shore* (Kimon Loghi, 1934.0) | Impressionism **%60.9** | Post-Impressionism %18.3 | Symbolism %9.9 |
| 48 | ✅ | 63487 | *Himalayas. Nearly Sandahpu.* (Nicholas Roerich, 1936) | Symbolism **%90.4** | Surrealism %2.3 | Abstract Expressionism %2.0 |
| 49 | 🟡 | 31099 | *Jordan* (Albert Bloch, 1946) | Expressionism **%28.5** | Surrealism %17.1 | Symbolism %14.3 |
| 50 | 🟡 | 90076 | *A Fate of the Parthenon* (Salvador Dali, 1960) | Surrealism **%58.3** | Symbolism %12.0 | Abstract Expressionism %6.3 |
