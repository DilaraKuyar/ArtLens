# src/style_model.py (Kişi 1 - Cihan Kudret Malçok)
# Şimdilik SAHTE sürüm: Kişi 4 arayüzü bununla kurabilsin diye.
# Gerçek model (ResNet50) eğitilince fonksiyonun içi doldurulacak, imza değişmeyecek.


def predict_style(img):
    """img: RGB, uint8, (H, W, 3) numpy dizisi (preprocess() çıktısı).
    Döner: ilk 3 (stil, olasılık) listesi, olasılığa göre azalan sırada."""
    return [("Impressionism", 0.7), ("Realism", 0.2), ("Romanticism", 0.1)]
