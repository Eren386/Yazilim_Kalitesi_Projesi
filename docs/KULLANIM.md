# AsyaTextEditör — Kısa Kullanım Açıklaması

## 1. Arayüz Bölümleri
1. **Üst Menü Çubuğu:** `Dosya`, `Düzenle`, `Metin Araçları`, `Görünüm` ve `Yardım` menülerini içerir.
2. **Başlık Çubuğu:** `AsyaTextEditör - <Dosya Adı>` biçiminde görünür. Kaydedilmemiş değişiklik varsa dosya adının sonunda `*` işareti yer alır.
3. **Metin Düzenleme Alanı:** Geri al/yinele destekli, kaydırma çubuklu ana yazım alanıdır.
4. **Alt Durum Çubuğu:** İmlecin bulunduğu `Satır` ve `Sütun` numarasını, `Kelime` ve `Karakter` sayısını, tahmini okuma süresini ve kayıt durumunu (`Kaydedildi` / `Kaydedilmedi`) anlık gösterir.

## 2. Temel İşlemler ve Klavye Kısayolları

| Kısayol | Menü / İşlem | Açıklama |
|---|---|---|
| `Ctrl + N` | `Dosya > Yeni` | Yeni boş belge oluşturur (değişiklik varsa onay ister). |
| `Ctrl + O` | `Dosya > Aç...` | UTF-8 kodlamalı metin dosyası açar (maks. 10 MB). |
| `Ctrl + S` | `Dosya > Kaydet` | Açık dosyayı kaydeder; adı yoksa Farklı Kaydet açar. |
| `Ctrl + Shift + S` | `Dosya > Farklı Kaydet...` | Belgeyi yeni bir dosya adıyla kaydeder. |
| `Ctrl + Z` / `Ctrl + Y` | `Düzenle > Geri Al / Yinele` | Yapılan düzenlemeleri geri alır veya yineler. |
| `Ctrl + F` | `Düzenle > Bul...` | Belge içinde ileri/geri arama yapar. |
| `Ctrl + H` | `Düzenle > Bul ve Değiştir...` | Eşleşmeleri tek tek veya topluca değiştirir. |
| `Ctrl + G` | `Düzenle > Satıra Git...` | Girilen satır numarasına imleci taşır. |
| `Ctrl + +` / `Ctrl + -` | `Görünüm > Büyüt / Küçült` | Yazı boyutunu `8–48 pt` aralığında değiştirir. |
| `Ctrl + 0` | `Görünüm > Yazı Boyutunu Sıfırla` | Yazı boyutunu `12 pt` değerine döndürür. |

## 3. Metin Araçları ve Görünüm
- **Metin Araçları:** Tüm metni `BÜYÜK HARF`, `küçük harf` veya `Başlık Harf` yapabilir; satırları alfabetik sıralayabilir; boş satırları veya satır sonu boşluklarını tek tıkla temizleyebilirsiniz.
- **Tema ve Sözcük Kaydırma:** `Görünüm` menüsünden `Açık Tema` / `Karanlık Tema` geçişi yapabilir ve `Sözcük Kaydırma` seçeneğini açıp kapatabilirsiniz. Tercihleriniz otomatik olarak `settings.json` dosyasına kaydedilir.
