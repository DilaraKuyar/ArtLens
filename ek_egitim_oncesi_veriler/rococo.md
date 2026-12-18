# Rococo — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/rococo.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **38/50 (%76.0)**
- **Top-3 Doğruluk:** **47/50 (%94.0)** *(İlk 3 dışı: 3 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%66.4` · Yanlış tahminlerde `%52.2`

## Neyle Karıştı? (12 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Baroque** | 5 | %41.7 | 30 |
| **Neoclassicism** | 3 | %25.0 | 38 |
| **Romanticism** | 2 | %16.7 | 24 |
| **Realism** | 1 | %8.3 | 5 |
| **Naïve Art (Primitivism)** | 1 | %8.3 | 3 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Neoclassicism** (38), **Baroque** (30), **Romanticism** (24), **Realism** (5), **Naïve Art (Primitivism)** (3), **Surrealism** (1), **Art Nouveau (Modern)** (1), **Impressionism** (1)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | 🟡 | 87843 | *Pastoral Landscape* (Claude Lorrain, 1677) | Baroque **%62.4** | Rococo %23.0 | Naïve Art (Primitivism) %3.0 |
| 2 | ✅ | 28953 | *Self-portrait Holding a Portrait of Her Sister* (Rosalba Carriera, 1709.0) | Rococo **%86.7** | Baroque %3.9 | Neoclassicism %3.5 |
| 3 | ✅ | 66069 | *The Music Lesson* (Jean-Marc Nattier, 1710) | Rococo **%86.9** | Neoclassicism %3.6 | Baroque %2.8 |
| 4 | ✅ | 53297 | *Autumn* (Antoine Watteau, c.1716) | Rococo **%68.3** | Baroque %8.4 | Romanticism %8.2 |
| 5 | ✅ | 4540 | *Mary Toft, apparently giving birth to rabbits* (William Hogarth, 1726) | Rococo **%77.3** | Baroque %7.7 | Surrealism %4.3 |
| 6 | ✅ | 36036 | *Breakfast* (Francois Boucher, 1739) | Rococo **%85.6** | Neoclassicism %4.1 | Baroque %3.4 |
| 7 | ✅ | 60530 | *Classical Landscape* (George Lambert, 1745.0) | Rococo **%87.4** | Neoclassicism %4.6 | Romanticism %2.7 |
| 8 | 🟡 | 69889 | *Demoiselle Crane, Toucan, and Tufted Crane* (Jean-Baptiste Oudry, 1745.0) | Baroque **%83.5** | Rococo %3.6 | Romanticism %3.0 |
| 9 | 🟡 | 76318 | *Johanna Holstein Gottorp* (Antoine Pesne, c.1746) | Baroque **%34.0** | Rococo %22.4 | Neoclassicism %20.3 |
| 10 | ✅ | 15383 | *Portrait of Maurice of Saxony* (Maurice Quentin de La Tour, 1747) | Rococo **%87.3** | Neoclassicism %4.0 | Baroque %1.7 |
| 11 | ✅ | 99775 | *Clara the Rhinoceros* (Pietro Longhi, 1751.0) | Rococo **%83.0** | Romanticism %6.0 | Realism %2.3 |
| 12 | ✅ | 16848 | *The Death of Hyacinthus* (Giovanni Battista Tiepolo, c.1753) | Rococo **%72.9** | Baroque %11.9 | Neoclassicism %8.1 |
| 13 | ❌ | 21213 | *Presentation in the Temple* (Giovanni Domenico Tiepolo, 1754) | Romanticism **%38.8** | Baroque %26.2 | Neoclassicism %11.2 |
| 14 | 🟡 | 12879 | *San Marco: the Interior* (Canaletto, c.1755) | Baroque **%36.4** | Rococo %32.3 | Neoclassicism %17.0 |
| 15 | ✅ | 19009 | *Broken Eggs* (Jean-Baptiste Greuze, 1756.0) | Rococo **%58.6** | Neoclassicism %31.2 | Baroque %3.4 |
| 16 | ✅ | 42844 | *Portrait of Prince William Augustus, Duke of Cumberland, Son of George II* (Joshua Reynolds, 1758) | Rococo **%50.9** | Neoclassicism %19.2 | Baroque %8.9 |
| 17 | ✅ | 24381 | *Anne or Molly Cracroft* (Joseph Wright, c.1760) | Rococo **%43.4** | Neoclassicism %32.8 | Baroque %7.5 |
| 18 | 🟡 | 90486 | *Architectural Fantasy* (Hubert Robert, 1760.0) | Neoclassicism **%56.2** | Rococo %22.1 | Romanticism %7.0 |
| 19 | ✅ | 6478 | *Charlotte Sophia of Mecklenburg-Strelitz* (Allan Ramsay, 1762) | Rococo **%40.7** | Neoclassicism %40.2 | Baroque %6.0 |
| 20 | ✅ | 38911 | *The Death of General Wolfe at Quebec, 1759* (George Romney, 1763.0) | Rococo **%76.1** | Romanticism %14.1 | Neoclassicism %3.1 |
| 21 | ✅ | 70589 | *Epes Sargent Bookplate* (Paul Revere, 1764.0) | Rococo **%49.4** | Art Nouveau (Modern) %8.9 | Baroque %7.6 |
| 22 | 🟡 | 41765 | *Greek Woman at the Bath* (Joseph-Marie Vien, 1767) | Neoclassicism **%62.5** | Rococo %24.1 | Baroque %3.9 |
| 23 | 🟡 | 25430 | *Basket of Peaches* (Jean-Baptiste-Simeon Chardin, 1768) | Realism **%50.2** | Rococo %26.8 | Baroque %11.3 |
| 24 | ✅ | 48176 | *Archduchess Maria Antonia of Austria* (Joseph Ducreux, 1769.0) | Rococo **%73.9** | Neoclassicism %5.5 | Baroque %3.3 |
| 25 | ✅ | 90775 | *Portrait of an Unknown man in a Green Caftan* (Fyodor Rokotov, c.1770) | Rococo **%75.2** | Baroque %4.7 | Neoclassicism %4.6 |
| 26 | ✅ | 44400 | *Roger Pocklington* (William Williams, 1773.0) | Rococo **%61.0** | Neoclassicism %25.3 | Romanticism %6.4 |
| 27 | ✅ | 52600 | *Mrs. Richard Paul Jodrell* (Joshua Reynolds, 1774) | Rococo **%64.6** | Romanticism %20.6 | Baroque %3.4 |
| 28 | ✅ | 73281 | *Vase of Flowers with a Bust of Flora* (Anne Vallayer-Coster, 1774.0) | Rococo **%63.1** | Baroque %14.6 | Neoclassicism %6.7 |
| 29 | ✅ | 74320 | *Huldigung an Gluck* (Johann Anton de Peters, 1775.0) | Rococo **%80.7** | Neoclassicism %7.9 | Baroque %2.5 |
| 30 | ✅ | 71364 | *The Souvenir* (Jean-Honore Fragonard, 1778) | Rococo **%78.8** | Neoclassicism %7.3 | Romanticism %3.5 |
| 31 | ✅ | 60334 | *View of the Square of Zelazna Brama, Warsaw* (Bernardo Bellotto, 1779) | Rococo **%82.9** | Neoclassicism %11.4 | Baroque %1.4 |
| 32 | ✅ | 45379 | *The watchfulness of Diogenes* (Luis Paret y Alcazar, 1780.0) | Rococo **%29.6** | Baroque %26.1 | Neoclassicism %8.6 |
| 33 | ✅ | 58176 | *Cicero's Villa and the Gulf of Pozzuoli* (Richard Wilson, 1780.0) | Rococo **%62.5** | Romanticism %13.5 | Neoclassicism %12.5 |
| 34 | ✅ | 10097 | *Miss Elizabeth Haverfield* (Thomas Gainsborough, c.1782) | Rococo **%67.8** | Romanticism %16.9 | Impressionism %3.7 |
| 35 | 🟡 | 24905 | *Coastal Scene, a Calm* (Thomas Gainsborough, 1783) | Romanticism **%37.1** | Baroque %20.5 | Rococo %19.9 |
| 36 | ✅ | 84158 | *Joshua Walker (1750–1815), of Clifton House* (John Russell, 1784.0) | Rococo **%71.0** | Romanticism %13.3 | Neoclassicism %10.3 |
| 37 | ✅ | 41032 | *El paseo de las Delicias, en Madrid* (Francisco Bayeu y Subias, 1785.0) | Rococo **%57.8** | Neoclassicism %10.6 | Romanticism %5.9 |
| 38 | ✅ | 61186 | *Clarissa Seymour (later Mrs. Truman Marsh)* (Ralph Earl, 1789) | Rococo **%49.7** | Neoclassicism %37.2 | Naïve Art (Primitivism) %3.9 |
| 39 | 🟡 | 73526 | *Retrato de un letrado eclesiástico* (Jose Campeche, 1790) | Baroque **%46.0** | Rococo %12.3 | Neoclassicism %10.8 |
| 40 | ✅ | 81728 | *Portrait of Countess Ekaterina Vorontsova as a Child* (Dmitry Levitzky, c.1790) | Rococo **%79.3** | Neoclassicism %5.5 | Baroque %3.5 |
| 41 | ✅ | 24370 | *Portrait of Maria Carolina of Austria* (Louise Elisabeth Vigee Le Brun, 1791) | Rococo **%40.8** | Neoclassicism %40.6 | Romanticism %3.7 |
| 42 | ✅ | 77861 | *Dogs In Landscape* (Setters & Pointer, 1792.0) | Rococo **%59.4** | Romanticism %21.4 | Realism %8.0 |
| 43 | ✅ | 1347 | *John Shaw* (Gilbert Stuart, 1793) | Rococo **%67.3** | Romanticism %19.6 | Neoclassicism %2.8 |
| 44 | ✅ | 87693 | *Lady Anna Powell* (Thomas Lawrence, 1794.0) | Rococo **%66.0** | Romanticism %21.3 | Neoclassicism %5.6 |
| 45 | ✅ | 84883 | *Outside an Inn, Winter* (George Morland, 1795.0) | Rococo **%87.3** | Romanticism %4.1 | Baroque %3.5 |
| 46 | ✅ | 83721 | *The Hope Family of Sydenham Kent* (Benjamin West, 1802) | Rococo **%51.3** | Romanticism %18.6 | Neoclassicism %13.8 |
| 47 | ❌ | 59157 | *Portrait of Yuri F. Lisyansky* (Vladimir Borovikovsky, 1810) | Neoclassicism **%56.1** | Romanticism %26.5 | Realism %8.4 |
| 48 | ❌ | 16359 | *Cabbage Patch, The Gardens of Belfield, Pennsylvania* (Charles Willson Peale, 1816.0) | Naïve Art (Primitivism) **%62.8** | Realism %7.5 | Neoclassicism %5.8 |
| 49 | ✅ | 33251 | *Mother Caressing Her Convalescant Daughter* (Charles Willson Peale, 1818.0) | Rococo **%49.5** | Neoclassicism %25.8 | Romanticism %13.5 |
| 50 | ✅ | 16272 | *Richard Clement Headington (1774–1831)* (John Jackson, 1830.0) | Rococo **%49.5** | Romanticism %27.5 | Neoclassicism %11.2 |
