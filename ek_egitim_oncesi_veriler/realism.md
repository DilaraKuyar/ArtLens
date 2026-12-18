# Realism — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/realism.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **33/50 (%66.0)**
- **Top-3 Doğruluk:** **45/50 (%90.0)** *(İlk 3 dışı: 5 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%59.8` · Yanlış tahminlerde `%51.6`

## Neyle Karıştı? (17 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Impressionism** | 6 | %35.3 | 29 |
| **Romanticism** | 4 | %23.5 | 27 |
| **Neoclassicism** | 3 | %17.6 | 7 |
| **Post-Impressionism** | 2 | %11.8 | 14 |
| **Symbolism** | 1 | %5.9 | 11 |
| **Naïve Art (Primitivism)** | 1 | %5.9 | 3 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Impressionism** (29), **Romanticism** (27), **Post-Impressionism** (14), **Symbolism** (11), **Neoclassicism** (7), **Art Nouveau (Modern)** (6), **Expressionism** (4), **Naïve Art (Primitivism)** (3)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | 🟡 | 53731 | *Leconte de Lisle* (Jean-Francois Millet, c.1840) | Neoclassicism **%74.8** | Realism %10.8 | Romanticism %6.3 |
| 2 | 🟡 | 11861 | *Portrait of Olga Ivanovna and Fedor Ivanov* (Pavel Fedotov, 1851) | Neoclassicism **%35.4** | Realism %30.0 | Romanticism %17.0 |
| 3 | ❌ | 75634 | *Portrait of E.A. Selivanovskaya* (Vasily Tropinin, 1852) | Neoclassicism **%62.8** | Romanticism %19.4 | Rococo %8.9 |
| 4 | ✅ | 61920 | *The Houses of the Chateau D'Ornans* (Gustave Courbet, 1853) | Realism **%42.3** | Romanticism %21.1 | Impressionism %6.7 |
| 5 | 🟡 | 72220 | *Le Havre, the Town Hotel and the Francois I Tower* (Eugene Boudin, 1859) | Impressionism **%62.8** | Realism %16.3 | Post-Impressionism %7.6 |
| 6 | 🟡 | 34195 | *Ipatyev Monastery near Kostroma* (Alexey  Bogolyubov, 1861) | Romanticism **%67.6** | Neoclassicism %13.4 | Realism %11.5 |
| 7 | ✅ | 22783 | *Parisian promenade* (Vasily Perov, 1863) | Realism **%46.4** | Romanticism %15.4 | Art Nouveau (Modern) %9.7 |
| 8 | ✅ | 71030 | *Steamboat leaving Boulogne* (Edouard Manet, 1864) | Realism **%44.5** | Impressionism %29.3 | Symbolism %4.1 |
| 9 | ✅ | 71714 | *Two Women Talking by a Gate* (Camille Corot, c.1865) | Realism **%70.1** | Impressionism %10.2 | Romanticism %7.1 |
| 10 | 🟡 | 90569 | *Sunset in the forest* (Theodore Rousseau, 1866) | Romanticism **%34.0** | Realism %25.2 | Symbolism %11.7 |
| 11 | ✅ | 9916 | *Watering* (Mihaly Munkacsy, 1869.0) | Realism **%82.2** | Impressionism %5.3 | Romanticism %5.2 |
| 12 | ✅ | 12820 | *River in Krasnoye Selo* (Fyodor Vasilyev, 1870.0) | Realism **%73.8** | Romanticism %20.3 | Impressionism %1.8 |
| 13 | ✅ | 49858 | *Sketch of Mrs. Currey Sketch of Mr. Cassatt* (Mary Cassatt, 1871) | Realism **%35.8** | Romanticism %15.8 | Impressionism %14.1 |
| 14 | 🟡 | 6385 | *Cattle on the Bank of the River* (Charles-Francois Daubigny, 1872) | Impressionism **%62.5** | Realism %24.9 | Post-Impressionism %4.8 |
| 15 | ✅ | 22345 | *Edge of the Forest* (Ivan Shishkin, 1873.0) | Realism **%71.8** | Impressionism %10.7 | Romanticism %5.1 |
| 16 | ✅ | 79207 | *Elizabeth Crowell with a Dog* (Thomas Eakins, 1874) | Realism **%46.1** | Impressionism %40.5 | Symbolism %5.8 |
| 17 | ✅ | 47288 | *Watching Dog* (Briton Riviere, 1875.0) | Realism **%48.7** | Romanticism %24.5 | Impressionism %12.2 |
| 18 | 🟡 | 41520 | *Brahminic temple in Adelnure* (Vasily Vereshchagin, 1876) | Romanticism **%58.6** | Realism %14.1 | Impressionism %7.9 |
| 19 | ✅ | 60975 | *Blackboard* (Winslow Homer, 1877) | Realism **%50.1** | Neoclassicism %20.4 | Romanticism %17.7 |
| 20 | ✅ | 28149 | *Pirámide del Sol* (Jose Maria Velasco, 1878.0) | Realism **%85.1** | Romanticism %5.7 | Impressionism %3.4 |
| 21 | ✅ | 77997 | *Pond in Ochtir* (Viktor Vasnetsov, 1880.0) | Realism **%72.5** | Symbolism %10.4 | Impressionism %7.3 |
| 22 | ✅ | 65757 | *Icon-lamp* (Vasily Surikov, c.1881) | Realism **%20.5** | Post-Impressionism %18.8 | Symbolism %17.0 |
| 23 | ✅ | 35299 | *Summer flowers in a quiet corner of the garden* (David Bates, 1882.0) | Realism **%52.9** | Romanticism %15.9 | Northern Renaissance %8.2 |
| 24 | ✅ | 96179 | *Flowers In A Clay Pot* (Henri Fantin-Latour, 1883) | Realism **%85.7** | Impressionism %5.7 | Romanticism %2.8 |
| 25 | ✅ | 3041 | *Portrait of a Woman* (Ivan Kramskoy, 1884) | Realism **%56.6** | Romanticism %19.3 | Neoclassicism %12.3 |
| 26 | 🟡 | 16774 | *Without A Dowry, aka Sunday In the Luxembourg Gardens* (James Tissot, 1885) | Impressionism **%47.4** | Realism %15.0 | Post-Impressionism %13.0 |
| 27 | 🟡 | 86604 | *Head of a Woman* (Vincent van Gogh, c.1885) | Symbolism **%29.4** | Realism %25.0 | Post-Impressionism %17.9 |
| 28 | ✅ | 26517 | *Wandering fiddler* (Vladimir Makovsky, 1886) | Realism **%77.5** | Romanticism %20.1 | Neoclassicism %0.7 |
| 29 | ✅ | 66210 | *Time of harvesting (Mowers)* (Grigoriy Myasoyedov, 1887.0) | Realism **%85.5** | Impressionism %7.0 | Romanticism %4.6 |
| 30 | ✅ | 55163 | *Edge of a wood* (Volodymyr Orlovsky, c.1888) | Realism **%62.0** | Impressionism %28.7 | Post-Impressionism %3.8 |
| 31 | ✅ | 69509 | *Christ and the Disciples Going out into the Garden of Gethsemane after the Last Supper* (Nikolai Ge, 1889) | Realism **%59.7** | Romanticism %20.5 | Symbolism %10.3 |
| 32 | 🟡 | 17874 | *Seascape* (Aleksey Savrasov, c.1890) | Romanticism **%41.1** | Realism %31.6 | Rococo %6.1 |
| 33 | ✅ | 9046 | *Portrait of actress Eleonora Duse* (Ilya Repin, 1891.0) | Realism **%77.0** | Romanticism %5.7 | Impressionism %4.3 |
| 34 | ✅ | 44754 | *Self Portrait* (Giovanni Boldini, 1892) | Realism **%46.1** | Impressionism %28.8 | Symbolism %6.9 |
| 35 | ✅ | 88502 | *Jomfruland* (Theodor Severin Kittelsen, 1893.0) | Realism **%51.3** | Romanticism %16.0 | Art Nouveau (Modern) %11.8 |
| 36 | ✅ | 7709 | *Baptism* (Vasily Polenov, 1896) | Realism **%78.8** | Impressionism %7.9 | Symbolism %5.3 |
| 37 | ✅ | 49643 | *Association de Malfaiteurs* (Theophile Steinlen, 1897.0) | Realism **%41.1** | Symbolism %32.3 | Expressionism %7.9 |
| 38 | ✅ | 91414 | *In the village. Girl with a bucket* (Andrei Ryabushkin, 1898) | Realism **%47.8** | Art Nouveau (Modern) %23.7 | Impressionism %12.2 |
| 39 | ✅ | 38440 | *Tempest. Rain.* (Isaac Levitan, 1899) | Realism **%37.4** | Impressionism %19.4 | Post-Impressionism %18.8 |
| 40 | ✅ | 28573 | *Drawing for the short story "The Ugly Sister" by D. Vikelas* (Georgios Jakobides, c.1901) | Realism **%81.6** | Surrealism %12.5 | Romanticism %2.1 |
| 41 | ✅ | 49457 | *Akaky Akakiyevich on Nevsky Prospekt* (Boris Kustodiev, 1905.0) | Realism **%68.3** | Impressionism %9.6 | Art Nouveau (Modern) %6.7 |
| 42 | ✅ | 98832 | *Portrait of Alexander Turchaninov* (Valentin Serov, 1906.0) | Realism **%80.4** | Impressionism %13.0 | Art Nouveau (Modern) %2.7 |
| 43 | 🟡 | 86758 | *Val D'Aosta, Purtud* (John Singer Sargent, 1907) | Impressionism **%49.9** | Realism %29.2 | Romanticism %8.0 |
| 44 | ❌ | 46960 | *Large Boquet on a Black Background* (Odilon Redon, c.1910) | Naïve Art (Primitivism) **%68.4** | Symbolism %17.1 | Post-Impressionism %2.9 |
| 45 | ✅ | 31661 | *Still Life With Fruit* (Constantin Stahi, 1915) | Realism **%32.8** | Naïve Art (Primitivism) %19.6 | Post-Impressionism %18.4 |
| 46 | 🟡 | 73992 | *Gums in sunlight* (Hans Heysen, 1923.0) | Impressionism **%36.8** | Realism %22.0 | Post-Impressionism %10.1 |
| 47 | ❌ | 88437 | *Balalaika Player* (Nikolay Bogdanov-Belsky, 1930) | Post-Impressionism **%36.0** | Art Nouveau (Modern) %30.1 | Expressionism %11.9 |
| 48 | ❌ | 51602 | *In Magnetogorsk* (Veniamin Kremer, 1932.0) | Impressionism **%72.3** | Post-Impressionism %13.9 | Expressionism %3.6 |
| 49 | ❌ | 61375 | *Still Life with Oranges* (Ilya Mashkov, 1939) | Post-Impressionism **%37.6** | Expressionism %17.7 | Impressionism %16.4 |
| 50 | ✅ | 48182 | *Spring flowers* (Martiros Saryan, 1947) | Realism **%60.9** | Post-Impressionism %14.7 | Naïve Art (Primitivism) %9.0 |
