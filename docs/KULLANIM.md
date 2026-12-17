# AsyaTextEditör — Kısa Kullanım Açıklaması

## 1. Arayüz Bölümleri
1. **Üst Menü Çubuğu:** `Dosya`, `Düzenle`, `Metin Araçları`, `Görünüm` ve `Yardım` menülerini içerir.
2. **Araç Çubuğu:** Menünün hemen altında `Yeni`, `Aç`, `Kaydet`, `Geri Al`, `Yinele`, `Bul` ve `Tema Değiştir` düğmeleri bulunur.
3. **Başlık Çubuğu:** `AsyaTextEditör - <Dosya Adı>` biçiminde görünür. Kaydedilmemiş değişiklik varsa dosya adının sonunda `*` işareti yer alır.
4. **Satır Numaraları:** Metin alanının solunda, metinle birlikte kayan satır numarası paneli bulunur. `Görünüm > Satır Numaraları` ile gizlenip gösterilebilir.
5. **Metin Düzenleme Alanı:** Geri al/yinele destekli, kaydırma çubuklu ana yazım alanıdır.
6. **Alt Durum Çubuğu:** İmlecin bulunduğu `Satır` ve `Sütun` numarasını, `Kelime` ve `Karakter` sayısını, tahmini okuma süresini ve kayıt durumunu (`Kaydedildi` / `Kaydedilmedi`) anlık gösterir.

## 2. Temel İşlemler ve Klavye Kısayolları

| Kısayol | Menü / İşlem | Açıklama |
|---|---|---|
| `Ctrl + N` | `Dosya > Yeni` | Yeni boş belge oluşturur (değişiklik varsa onay ister). |
| `Ctrl + O` | `Dosya > Aç...` | UTF-8 kodlamalı metin dosyası açar (maks. 10 MB). |
| — | `Dosya > Son Açılan Dosyalar` | Son açılan veya kaydedilen 5 dosyadan birini açar. |
| `Ctrl + S` | `Dosya > Kaydet` | Açık dosyayı kaydeder; adı yoksa Farklı Kaydet açar. |
| `Ctrl + Shift + S` | `Dosya > Farklı Kaydet...` | Belgeyi yeni bir dosya adıyla kaydeder. |
| `Ctrl + Z` / `Ctrl + Y` | `Düzenle > Geri Al / Yinele` | Yapılan düzenlemeleri geri alır veya yineler. |
| `Ctrl + F` | `Düzenle > Bul...` | Belge içinde ileri/geri arama yapar; tüm eşleşmeleri vurgular. |
| `Ctrl + H` | `Düzenle > Bul ve Değiştir...` | Eşleşmeleri tek tek veya topluca değiştirir. |
| `Ctrl + G` | `Düzenle > Satıra Git...` | Girilen satır numarasına imleci taşır. |
| `Ctrl + +` / `Ctrl + -` | `Görünüm > Yazı Tipini Büyüt / Küçült` | Yazı boyutunu 2 pt adımla `8–48 pt` aralığında değiştirir. |
| `Ctrl + 0` | `Görünüm > Yazı Boyutunu Sıfırla` | Yazı boyutunu `12 pt` değerine döndürür. |

## 3. Arama ve Değiştirme
- Arama penceresinde `Büyük/Küçük Harf Duyarlı` ve `Tam Sözcük` seçenekleri bulunur. Yazarken tüm eşleşmeler vurgulanır ve toplam eşleşme sayısı gösterilir.
- Belgenin sonuna gelindiğinde arama başa, başına gelindiğinde sona sarar.
- Aranan metin düz metin olarak ele alınır; `a+b`, `[test]`, `(1)` gibi ifadeler olduğu gibi aranır.
- Büyük/küçük harf duyarsız aramada Türkçe kuralları geçerlidir: `istanbul` araması `İstanbul` ile eşleşir, `Istanbul` ile eşleşmez.

## 4. Metin Araçları
- **Harf Dönüşümleri:** Tüm metni `BÜYÜK HARF`, `küçük harf` veya `Başlık Harf` yapar. Türkçe harfler doğru çevrilir (`istanbul → İSTANBUL`, `IĞDIR → ığdır`).
- **Satırları Sırala (A-Z):** Satırları Türk alfabesine göre sıralar (`c, ç, d … g, ğ, h … ı, i …`).
- **Boş Satırları Temizle:** Boş veya yalnızca boşluk içeren satırları siler.
- **Satır Sonu Boşlukları Temizle:** Her satırın sonundaki boşluk ve sekmeleri siler.
- **Tekrar Eden Satırları Temizle:** Aynı satırın yalnızca ilk geçtiği yeri bırakır; satır sırası ve boş satırlar korunur.
- **Şüpheli Karakterleri Bul...:** Gözle görülmeyen veya başka bir harfi taklit eden karakterleri (sıfır genişlikli boşluk, yön değiştirme karakteri, Latin harfi yerine yazılmış Kiril `а` vb.) bulur, vurgular ve satır-sütun bilgisiyle listeler.

## 5. Görünüm ve Ayarlar
- `Görünüm` menüsünden `Açık Tema` / `Karanlık Tema` geçişi yapılabilir (araç çubuğundaki `Tema Değiştir` düğmesi de aynı işi yapar).
- `Sözcük Kaydırma` ve `Satır Numaraları` seçenekleri açılıp kapatılabilir.
- Tema, yazı boyutu, sözcük kaydırma, satır numaraları ve son açılan dosyalar otomatik olarak `settings.json` dosyasına kaydedilir. Bu dosya silinir veya bozulursa uygulama varsayılan ayarlarla açılır.
