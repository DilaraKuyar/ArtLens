# Baroque — Ek Eğitim Öncesi Test Raporu

- **Kaynak CSV:** `ek_egitim_gorselleri/baroque.csv`
- **Değerlendirilen Eser:** `50/50` *(saf ana model, 2. aşama kapalı)*
- **Top-1 Doğruluk:** **45/50 (%90.0)**
- **Top-3 Doğruluk:** **50/50 (%100.0)** *(İlk 3 dışı: 0 eser)*
- **Ortalama Top-1 Güven:** Doğru tahminlerde `%76.5` · Yanlış tahminlerde `%48.7`

## Neyle Karıştı? (5 Top-1 Hatası)

| Yanlış Tahmin Edilen Akım | Hata Sayısı | Hatalardaki Payı | İlk 3'te Görülme (50 eserde) |
|---|---:|---:|---:|
| **Neoclassicism** | 2 | %40.0 | 25 |
| **Rococo** | 2 | %40.0 | 30 |
| **Romanticism** | 1 | %20.0 | 10 |

## İlk 3'te En Sık Görünen Diğer Akımlar

**Rococo** (30), **Neoclassicism** (25), **Northern Renaissance** (18), **Romanticism** (10), **Impressionism** (7), **Realism** (5), **Naïve Art (Primitivism)** (2), **Abstract Expressionism** (1)

## 50 Eserin Tek Tek İlk-3 Tahminleri

*(✅ = Top-1 doğru · 🟡 = 2. veya 3. sırada doğru · ❌ = İlk 3'te yok)*

| # | Durum | ID | Eser (Ressam, Yıl) | 1. Tahmin | 2. Tahmin | 3. Tahmin |
|---:|:---:|---:|---|---|---|---|
| 1 | ✅ | 23671 | *Musicians* (Caravaggio, c.1595) | Baroque **%58.9** | Neoclassicism %12.2 | Impressionism %9.6 |
| 2 | ✅ | 34887 | *A Forest Pool* (Paul Bril, 1600.0) | Baroque **%50.9** | Northern Renaissance %16.4 | Rococo %14.6 |
| 3 | ✅ | 99055 | *Hommage to Diana* (Annibale Carracci, 1602) | Baroque **%83.7** | Rococo %5.1 | Neoclassicism %4.0 |
| 4 | ✅ | 71011 | *Raising of the Cross* (Sts Amand and Walpurgis, 1610) | Baroque **%91.9** | Neoclassicism %1.7 | Northern Renaissance %1.3 |
| 5 | ✅ | 27336 | *Table with Orange, Olives and Pie* (Clara Peeters, 1611.0) | Baroque **%57.6** | Northern Renaissance %22.1 | Neoclassicism %3.4 |
| 6 | ✅ | 92092 | *Farm near frozen river with skaters on the ice* (Esaias van de Velde, c.1616) | Baroque **%65.6** | Neoclassicism %22.4 | Realism %2.1 |
| 7 | ✅ | 39580 | *Adoration of the Shepherds* (Jacob Jordaens, 1617) | Baroque **%79.7** | Rococo %5.6 | Neoclassicism %4.4 |
| 8 | ✅ | 64976 | *Game Stall* (Frans Snyders, 1618) | Baroque **%88.7** | Rococo %2.8 | Northern Renaissance %1.7 |
| 9 | ✅ | 62107 | *The Adoration of the Magi* (Hendrick Terbrugghen, 1619) | Baroque **%78.7** | Rococo %5.8 | Northern Renaissance %4.8 |
| 10 | ✅ | 26497 | *San Francisco de Borja (Saint Francis Borgia)* (Alonzo Cano, 1624) | Baroque **%66.5** | Northern Renaissance %8.4 | Romanticism %3.2 |
| 11 | ✅ | 6375 | *Moses Striking the Rock* (Adriaen van de Venne, c.1625) | Baroque **%87.8** | Neoclassicism %3.8 | Northern Renaissance %1.9 |
| 12 | ✅ | 31599 | *St Gregory the Great with Sts Ignatius and Francis Xavier* (Guercino, 1626.0) | Baroque **%92.6** | Impressionism %1.2 | Romanticism %1.0 |
| 13 | ✅ | 8197 | *St. Gregory* (Francisco de Zurbaran, 1627) | Baroque **%85.1** | Northern Renaissance %3.8 | Impressionism %2.6 |
| 14 | ✅ | 31934 | *Landscape with City on a River* (Hercules Seghers, 1629) | Baroque **%90.8** | Rococo %2.8 | Neoclassicism %1.0 |
| 15 | ✅ | 29174 | *Summer* (Peter Paul Rubens, c.1630) | Baroque **%63.0** | Northern Renaissance %27.2 | Naïve Art (Primitivism) %2.2 |
| 16 | ✅ | 64007 | *Portrait of Jacques Le Roy* (Anthony van Dyck, 1631) | Baroque **%96.6** | Impressionism %0.7 | Abstract Expressionism %0.5 |
| 17 | ✅ | 98480 | *Interior with Smokers* (Adriaen Brouwer, 1632) | Baroque **%89.9** | Realism %2.7 | Rococo %2.3 |
| 18 | ✅ | 72709 | *Still Life with Oysters* (Pieter Claesz, 1633.0) | Baroque **%90.9** | Rococo %1.7 | Surrealism %1.3 |
| 19 | ✅ | 55901 | *Portait of a woman* (Frans Hals, 1635) | Baroque **%85.6** | Northern Renaissance %2.6 | Post-Impressionism %1.9 |
| 20 | ✅ | 12684 | *Country Concert* (Adriaen van Ostade, c.1636) | Baroque **%94.4** | Rococo %2.1 | Romanticism %1.2 |
| 21 | ✅ | 80688 | *The Ascension Of Christ* (Rembrandt, 1636) | Baroque **%47.6** | Neoclassicism %22.1 | Rococo %16.2 |
| 22 | 🟡 | 58072 | *Title page from the Flora* (Pietro da Cortona, 1638) | Neoclassicism **%48.3** | Baroque %20.0 | Northern Renaissance %9.4 |
| 23 | ✅ | 59624 | *Penitent Magdalene* (Guido Reni, c.1640) | Baroque **%79.9** | Neoclassicism %6.2 | Rococo %5.6 |
| 24 | ✅ | 555 | *The Gallery of Archduke Leopold in Brussels* (David Teniers the Younger, 1641) | Baroque **%84.5** | Rococo %4.4 | Neoclassicism %3.5 |
| 25 | ✅ | 82138 | *Smokers in an interior* (Le Nain brothers, 1643) | Baroque **%68.1** | Rococo %14.8 | Romanticism %6.0 |
| 26 | ✅ | 63566 | *Interior of a Kitchen* (Willem Kalf, 1644.0) | Baroque **%96.5** | Rococo %1.5 | Realism %0.7 |
| 27 | ✅ | 78412 | *John of Austria the Younger* (Jusepe de Ribera, 1648) | Baroque **%91.4** | Impressionism %1.3 | Romanticism %1.2 |
| 28 | ✅ | 24601 | *The Preaching of St. Paul at Ephesus* (Eustache Le Sueur, 1649) | Baroque **%39.7** | Rococo %25.2 | Neoclassicism %20.5 |
| 29 | ✅ | 65076 | *Cardinal Camillo Massimi* (Diego Velazquez, 1650) | Baroque **%96.8** | Rococo %0.8 | Romanticism %0.5 |
| 30 | 🟡 | 82097 | *Village at the Wood's Edge* (Jacob Isaakszoon van Ruisdael, 1651.0) | Romanticism **%31.4** | Baroque %30.3 | Rococo %9.0 |
| 31 | ✅ | 68187 | *The Physician* (Gerrit Dou, 1653) | Baroque **%83.3** | Northern Renaissance %3.4 | Neoclassicism %2.2 |
| 32 | ✅ | 21922 | *Flowers in a vase* (Judith Leyster, 1654) | Baroque **%81.3** | Realism %5.0 | Rococo %2.4 |
| 33 | ✅ | 90737 | *Dido auf dem Scheiterhaufen* (Heinrich Schonfeld, 1655) | Baroque **%35.1** | Rococo %19.8 | Neoclassicism %11.5 |
| 34 | ✅ | 63661 | *The Listening Housewife* (Nicolaes Maes, 1656.0) | Baroque **%94.8** | Neoclassicism %0.9 | Northern Renaissance %0.8 |
| 35 | ✅ | 55324 | *A Woman Drinking with Two Men* (Pieter de Hooch, c.1658) | Baroque **%80.9** | Neoclassicism %3.4 | Northern Renaissance %2.8 |
| 36 | ✅ | 9576 | *The Duet: Singer and Theorbo Player* (Gerard Terborch, c.1660) | Baroque **%77.5** | Impressionism %4.4 | Rococo %3.7 |
| 37 | ✅ | 5657 | *The Virginal Player* (Gabriel Metsu, c.1661) | Baroque **%87.6** | Impressionism %2.5 | Rococo %1.8 |
| 38 | ✅ | 44642 | *Dancing couple(detail)* (Jan Steen, 1663) | Baroque **%79.3** | Northern Renaissance %10.9 | Rococo %1.4 |
| 39 | ✅ | 14584 | *The Annunciation* (Adriaen van de Velde, 1667) | Baroque **%93.4** | Neoclassicism %1.5 | Northern Renaissance %1.1 |
| 40 | ✅ | 68898 | *Francis Xavier* (Bartolome Esteban Murillo, 1670) | Baroque **%87.1** | Romanticism %3.4 | Neoclassicism %2.0 |
| 41 | ✅ | 43589 | *Santa Ana enseñando a leer a la Virgen* (Juan Carreno de Miranda, 1676.0) | Baroque **%78.7** | Rococo %10.6 | Neoclassicism %1.8 |
| 42 | ✅ | 100913 | *Bacchus and Ariadne* (Luca Giordano, 1677.0) | Baroque **%86.2** | Northern Renaissance %6.0 | Neoclassicism %1.8 |
| 43 | ✅ | 66571 | *Sarah* (John Riley, 1690.0) | Baroque **%37.5** | Neoclassicism %22.8 | Rococo %19.1 |
| 44 | ✅ | 88181 | *Geometrician* (Antoine Pesne, c.1710) | Baroque **%25.6** | Rococo %20.2 | Northern Renaissance %17.2 |
| 45 | ✅ | 9555 | *The Seven Sacraments* (Confirmation, 1712.0) | Baroque **%89.4** | Rococo %2.3 | Realism %2.0 |
| 46 | ✅ | 61744 | *Peasants with Donkeys* (Giuseppe Maria Crespi, 1715.0) | Baroque **%93.6** | Rococo %2.8 | Romanticism %0.9 |
| 47 | ✅ | 78072 | *View of A. Menshikov's Palace on Vasilievsky Island* (Alexey Zubov, 1717.0) | Baroque **%25.7** | Naïve Art (Primitivism) %13.2 | Neoclassicism %12.7 |
| 48 | 🟡 | 79584 | *The Silver Tureen* (Jean-Baptiste-Simeon Chardin, 1728) | Rococo **%71.1** | Baroque %23.0 | Romanticism %1.9 |
| 49 | 🟡 | 9255 | *Fonteghetto della Farina* (Canaletto, c.1730) | Rococo **%64.0** | Baroque %23.6 | Neoclassicism %3.5 |
| 50 | 🟡 | 44143 | *Portrait of Madam Salter* (William Hogarth, 1744) | Neoclassicism **%28.7** | Baroque %26.9 | Rococo %23.6 |
