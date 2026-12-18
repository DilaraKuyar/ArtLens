# Romanticism — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/romanticism.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **20/50 (%40.0)**
- **Top-3 Doğruluk:** **42/50 (%84.0)** *(İlk 3 dışı: 8 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%65.1` · Yanlış tahminlerde `%41.3`

## Neyle Karıştı? (30 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Realism** | 11 | %36.7 | 31 |
| **Neoclassicism** | 4 | %13.3 | 15 |
| **Rococo** | 3 | %10.0 | 16 |
| **Naïve Art (Primitivism)** | 2 | %6.7 | 3 |
| **Impressionism** | 2 | %6.7 | 14 |
| **Baroque** | 2 | %6.7 | 7 |
| **Symbolism** | 2 | %6.7 | 12 |
| **Surrealism** | 1 | %3.3 | 1 |
| **Art Nouveau (Modern)** | 1 | %3.3 | 3 |
| **Northern Renaissance** | 1 | %3.3 | 1 |
| **Expressionism** | 1 | %3.3 | 1 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Realism** (31), **Rococo** (16), **Neoclassicism** (15), **Impressionism** (14), **Symbolism** (12), **Baroque** (7), **Post-Impressionism** (4), **Naïve Art (Primitivism)** (3)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | ✅ | 91517 | *The Nightmare* (Henry Fuseli, 1781.0) | Romanticism **%37.9** | Symbolism %17.8 | Neoclassicism %9.7 |
| 2 | ✅ | 51068 | *Portrait of the Artist* (Gilbert Stuart, 1786) | Romanticism **%69.2** | Rococo %17.8 | Neoclassicism %2.2 |
| 3 | 🟡 | 65777 | *Jedediah Strutt* (Joseph Wright, c.1790) | Neoclassicism **%50.9** | Rococo %37.7 | Romanticism %3.2 |
| 4 | ✅ | 74785 | *Pembroke Caselt, South Wales, Thunder Storm Approaching* (William Turner, 1801) | Romanticism **%87.3** | Rococo %6.5 | Baroque %2.9 |
| 5 | ❌ | 42270 | *Portrait of Don José Queralto* (Francisco Goya, c.1802) | Rococo **%56.8** | Baroque %7.8 | Neoclassicism %6.1 |
| 6 | ✅ | 1634 | *Portrait of Petr Shalikov* (Alexander Orlowski, 1809) | Romanticism **%48.3** | Neoclassicism %31.0 | Realism %12.4 |
| 7 | 🟡 | 75525 | *Works on the shore* (Pavel Svinyin, c.1812) | Naïve Art (Primitivism) **%30.5** | Rococo %27.0 | Romanticism %8.5 |
| 8 | 🟡 | 36475 | *Portrait of Varvara Andreyevna Tomilova* (Orest Kiprensky, 1813) | Neoclassicism **%64.8** | Romanticism %20.0 | Realism %5.4 |
| 9 | ✅ | 43307 | *Sir James Campbell, Bt* (Charles Turner, 1815.0) | Romanticism **%81.7** | Rococo %12.1 | Neoclassicism %2.8 |
| 10 | 🟡 | 57490 | *Postwick Grove, Norwich* (John Crome, 1817.0) | Realism **%40.0** | Romanticism %33.3 | Rococo %9.6 |
| 11 | 🟡 | 18784 | *The Right Honourable Edward Pellew* (Thomas Lawrence, 1818.0) | Rococo **%48.8** | Neoclassicism %25.6 | Romanticism %15.6 |
| 12 | ✅ | 30277 | *The Epsom Derby* (Theodore Gericault, 1821) | Romanticism **%70.7** | Rococo %11.3 | Neoclassicism %4.2 |
| 13 | ✅ | 94426 | *The Natchez* (Eugene Delacroix, 1825) | Romanticism **%44.9** | Neoclassicism %20.2 | Symbolism %8.9 |
| 14 | ❌ | 16192 | *Les Salinieres by Trouville* (Richard Parkes Bonington, 1826) | Impressionism **%40.8** | Post-Impressionism %25.5 | Realism %9.1 |
| 15 | ❌ | 14088 | *The Roman Campagna (La Cervara)* (Camille Corot, c.1827) | Realism **%37.4** | Baroque %20.7 | Rococo %13.5 |
| 16 | 🟡 | 54380 | *Portrait of Cristina di Belgiojoso Trivulzio* (Francesco Hayez, 1832) | Rococo **%36.4** | Symbolism %10.9 | Romanticism %10.8 |
| 17 | 🟡 | 17267 | *Moonlight, a Landscape with Sheep* (Samuel Palmer, 1833.0) | Naïve Art (Primitivism) **%32.6** | Romanticism %11.2 | Symbolism %11.1 |
| 18 | 🟡 | 38703 | *The Love Letter* (Thomas Sully, 1834.0) | Neoclassicism **%50.9** | Romanticism %40.7 | Rococo %2.5 |
| 19 | 🟡 | 45609 | *Self-portrait with Baroness Ye. N. Meller-Zakomelskaya and a Girl in a Boat* (Karl Bryullov, 1835) | Realism **%40.0** | Romanticism %27.4 | Impressionism %8.5 |
| 20 | 🟡 | 72070 | *The Falcon* (Edwin Henry Landseer, 1837) | Realism **%39.4** | Romanticism %18.5 | Rococo %14.8 |
| 21 | 🟡 | 40982 | *Calvary* (John Martin, 1840) | Surrealism **%36.0** | Symbolism %27.3 | Romanticism %15.1 |
| 22 | ✅ | 8633 | *Near Knaresborough* (David Cox, 1844.0) | Romanticism **%46.6** | Realism %24.9 | Impressionism %16.1 |
| 23 | ❌ | 47025 | *Landscape with kurgan stelae* (Taras Shevchenko, 1845.0) | Art Nouveau (Modern) **%25.5** | Realism %25.2 | Symbolism %17.1 |
| 24 | ✅ | 83180 | *The Eddystone Lighthouse* (Anton Melbye, 1846) | Romanticism **%72.7** | Realism %18.6 | Impressionism %3.5 |
| 25 | ✅ | 63660 | *Study for Two Youths Enter Upon a Pilgrimage* (Thomas Cole, 1848) | Romanticism **%67.7** | Symbolism %16.1 | Realism %6.0 |
| 26 | 🟡 | 43510 | *Portrait of Nicolae Bălcescu* (Gheorghe Tattarescu, 1851.0) | Neoclassicism **%41.5** | Realism %21.1 | Romanticism %17.2 |
| 27 | ❌ | 52872 | *Portrait of S. Menshikov* (Vasily Tropinin, 1852) | Baroque **%19.8** | Rococo %15.2 | Realism %15.0 |
| 28 | ❌ | 47435 | *Reverie* (Alfred Stevens, 1854) | Realism **%50.2** | Impressionism %13.4 | Neoclassicism %10.0 |
| 29 | 🟡 | 7342 | *In the Pass of Killiecrankie* (John Ruskin, 1857.0) | Impressionism **%28.4** | Romanticism %23.8 | Post-Impressionism %13.3 |
| 30 | 🟡 | 21092 | *Egor Ivanovich Makovsky* (Konstantin Makovsky, 1859) | Realism **%67.7** | Romanticism %12.5 | Neoclassicism %4.4 |
| 31 | 🟡 | 98360 | *Una and the Red Cross Knight* (George Frederick Watts, c.1860) | Northern Renaissance **%27.9** | Baroque %27.4 | Romanticism %10.1 |
| 32 | ✅ | 101264 | *Breezy Day off a Headland* (William Bradford, 1862.0) | Romanticism **%79.1** | Realism %6.3 | Naïve Art (Primitivism) %2.7 |
| 33 | ✅ | 34501 | *Lady Fairbairn with her Children* (William Holman Hunt, 1864) | Romanticism **%68.6** | Realism %14.5 | Neoclassicism %7.3 |
| 34 | ✅ | 13150 | *The Burial of Sarah* (Gustave Dore, 1866) | Romanticism **%68.3** | Realism %16.3 | Baroque %6.2 |
| 35 | 🟡 | 89123 | *The Negro Scipio* (Paul Cezanne, 1867) | Expressionism **%54.5** | Romanticism %11.7 | Post-Impressionism %11.2 |
| 36 | ✅ | 17301 | *The Ressurection of Jair's daughter* (Vasily Polenov, 1870) | Romanticism **%87.3** | Realism %6.6 | Symbolism %2.2 |
| 37 | ✅ | 39393 | *A moonlit lane* (John Atkinson Grimshaw, 1874) | Romanticism **%59.7** | Realism %14.8 | Impressionism %7.6 |
| 38 | ✅ | 11241 | *The Shipwreck on Northern sea* (Ivan Aivazovsky, 1875) | Romanticism **%72.4** | Realism %21.6 | Impressionism %2.2 |
| 39 | ✅ | 61691 | *Dinant, Belgium* (James Webb, 1876.0) | Romanticism **%78.4** | Realism %10.2 | Rococo %3.8 |
| 40 | ❌ | 60354 | *Annie Miller* (Dante Gabriel Rossetti, 1877) | Realism **%25.4** | Impressionism %17.4 | Post-Impressionism %16.2 |
| 41 | ✅ | 52855 | *Sentinel Rock, Yosemite* (Thomas Hill, 1880.0) | Romanticism **%48.9** | Realism %23.9 | Impressionism %19.7 |
| 42 | ❌ | 9465 | *St. Sergius of Radonezh* (Viktor Vasnetsov, 1882.0) | Symbolism **%44.1** | Art Nouveau (Modern) %23.3 | Realism %12.2 |
| 43 | ✅ | 6172 | *Western Scene* (Charles M. Russell, 1885.0) | Romanticism **%29.8** | Realism %26.8 | Impressionism %15.6 |
| 44 | 🟡 | 39522 | *New England Landscape* (Albert Bierstadt, 1889) | Realism **%48.4** | Romanticism %45.1 | Impressionism %4.0 |
| 45 | 🟡 | 22860 | *Departure from an Island at Night* (Henryk Siemiradzki, c.1890) | Realism **%52.9** | Romanticism %19.9 | Symbolism %13.5 |
| 46 | 🟡 | 3842 | *The large pine in Gastein* (Rudolf von Alt, 1895) | Realism **%47.3** | Romanticism %23.5 | Impressionism %12.8 |
| 47 | 🟡 | 25593 | *After the Hunt* (Alexander Pope, 1900.0) | Baroque **%29.8** | Rococo %17.1 | Romanticism %14.2 |
| 48 | 🟡 | 73116 | *Summer Offering* (Sir Lawrence Alma-Tadema, 1911) | Realism **%30.9** | Impressionism %21.0 | Romanticism %20.2 |
| 49 | ✅ | 33127 | *I am Half Sick of Shadows', said the Lady of Shalott* (John William Waterhouse, 1915) | Romanticism **%81.8** | Art Nouveau (Modern) %4.9 | Symbolism %2.6 |
| 50 | 🟡 | 40338 | *Slave and Lion* (Xu Beihong, 1924.0) | Symbolism **%39.1** | Realism %23.1 | Romanticism %16.5 |
