# AsyaTextEditör — Gereksinim Listesi

Bu belge, **Grup 10** tarafından geliştirilen **AsyaTextEditör** uygulamasının test edilebilir fonksiyonel (`FR`) ve fonksiyonel olmayan (`NFR`) gereksinimlerini tanımlar. Test grubu, kara kutu (sınır değer analizi, denklik sınıfları, durum geçişleri) ve birim test senaryolarını aşağıdaki gereksinim numaralarına göre doğrulayabilir.

---

## 1. Fonksiyonel Gereksinimler (FR)

### Dosya Yönetimi ve Belge Durumu
- **FR-01 (Yeni Belge):** Kullanıcı `Dosya > Yeni` (`Ctrl+N`) seçtiğinde başlığı `AsyaTextEditör - Adsız`, içeriği boş, kayıt durumu temiz (`is_dirty=False`) yeni bir belge açılmalıdır.
- **FR-02 (Dosya Açma ve Boyut Sınırı):** Kullanıcı `Dosya > Aç` (`Ctrl+O`) ile UTF-8 kodlamalı metin dosyalarını (`.txt`, `.md`, `.py`, `.log` vb.) açabilmelidir. Dosya boyutu **0 bayt ile 10 MB (`10.485.760` bayt)** arasında olmalıdır; `10 MB` üzeri dosyalarda `FileTooLargeError` uyarısı gösterilmeli ve mevcut belge bozulmamalıdır.
- **FR-03 (Kodlama Hatası Yönetimi):** Geçerli UTF-8 olmayan (ör. bozuk bayt dizisi veya ikili) dosya açılmaya çalışıldığında uygulama çökmemeli, kullanıcıya hata mesajı göstermelidir. UTF-8 BOM (`utf-8-sig`) içeren dosyalar sorunsuz açılmalı, kaydedilirken BOM korunmalıdır. `CRLF` ve `CR` satır sonları `LF` biçimine çevrilmelidir.
- **FR-04 (Kaydet ve Farklı Kaydet):** `Dosya > Kaydet` (`Ctrl+S`) dosya yolu varsa doğrudan aynı dosyanın üzerine UTF-8 olarak yazar; dosya yolu yoksa (`Adsız`) `Farklı Kaydet` (`Ctrl+Shift+S`) penceresini açar. Kayıt sonrası başlık çubuğundaki `*` işareti kaldırılmalıdır. Yazma işlemi geçici dosya üzerinden yapılmalı; yazma yarıda kesilirse mevcut dosya bozulmamalıdır.
- **FR-05 (Kaydedilmemiş Değişiklik Koruması):** Belgede kaydedilmemiş değişiklik (`is_dirty=True`) varken pencere başlığında `*` görünmelidir. Kullanıcı `Yeni`, `Aç` veya `Çıkış` işlemi yaptığında "Kaydet / Kaydetme / İptal" (`Yes/No/Cancel`) onayı sorulmalıdır.
- **FR-06 (Son Açılan Dosyalar):** Başarıyla açılan veya kaydedilen dosya yolları tekrar etmeyecek şekilde en başa eklenerek en fazla **5** kayıt (`MAX_RECENT_FILES = 5`) olarak `settings.json` dosyasında saklanmalıdır. Bu dosyalar `Dosya > Son Açılan Dosyalar` alt menüsünden açılabilmeli; diskte artık bulunmayan yollar uygulama açılışında listeden temizlenmelidir.

### Düzenleme ve Arama
- **FR-07 (Geri Al / Yinele):** Editör `Ctrl+Z` (Geri Al) ve `Ctrl+Y` (Yinele) işlemlerini desteklemelidir. `Metin Araçları` dönüşümleri ile `Değiştir` / `Tümünü Değiştir` işlemleri tek adımda geri alınabilmelidir.
- **FR-08 (Metin Arama):** `Düzenle > Bul` (`Ctrl+F`) ile metin içinde `Sonraki` ve `Önceki` yönlü arama yapılabilmelidir. Boş arama metni girildiğinde eşleşme aranmamalı ve kullanıcı bilgilendirilmelidir.
- **FR-09 (Arama Seçenekleri ve Başa/Sona Sarma):** Arama işleminde `Büyük/Küçük Harf Duyarlı` ve `Tam Sözcük` seçenekleri desteklenmeli; belgenin sonuna/başına gelindiğinde sarma (`wrap=True`) ile diğer uçtaki eşleşmeye geçilmelidir.
- **FR-10 (Tekil Değiştir ve Tümünü Değiştir):** `Düzenle > Bul ve Değiştir` (`Ctrl+H`) penceresinde `Değiştir` yalnızca mevcut/sonraki eşleşmeyi değiştirmeli; `Tümünü Değiştir` tüm eşleşmeleri değiştirip toplam değişiklik sayısını kullanıcıya bildirmelidir.
- **FR-11 (Satıra Git ve Sınır Değerleri):** `Düzenle > Satıra Git` (`Ctrl+G`) işleminde geçerli aralık `[1, toplam_satır_sayısı]` olmalıdır. `0`, negatif sayı, `toplam_satır_sayısı + 1` veya sayısal olmayan değerlerde uyarı gösterilmeli, imleç konumu bozulmamalıdır.

### Metin Dönüştürme ve İstatistikler
- **FR-12 (Harf Biçimi Dönüşümleri):** `Metin Araçları` menüsünden tüm metin `BÜYÜK HARF`, `küçük harf` ve `Başlık Harf` biçimlerine dönüştürülebilmelidir. Dönüşümler Türkçe kurallarına uymalıdır (`i → İ`, `ı → I`, `İ → i`, `I → ı`).
- **FR-13 (Satır Sıralama):** `Metin Araçları > Satırları Sırala (A-Z)` satırları Türk alfabesine göre (`c < ç < d`, `g < ğ < h`, `ı < i`), büyük/küçük harf ayırmadan sıralamalıdır. Büyük/küçük harf duyarsız aramada da `i/İ` ve `ı/I` ayrı harfler olarak eşlenmelidir.
- **FR-14 (Boş Satırları Temizleme):** `Metin Araçları > Boş Satırları Temizle` yalnızca boş veya tamamen boşluk içeren satırları kaldırmalıdır.
- **FR-15 (Satır Sonu Boşlukları Temizleme):** `Metin Araçları > Satır Sonu Boşlukları Temizle` her satırın sağındaki boşluk ve sekme karakterlerini kaldırmalıdır.
- **FR-16 (Canlı Durum Çubuğu ve İstatistik Kuralları):** Alt durum çubuğunda imlecin bulunduğu 1-tabanlı `Satır` ve `Sütun` konumu, `Kelime` sayısı, `Karakter` sayısı, tahmini `Okuma Süresi` (dakikada 200 kelime baz alınarak yukarı yuvarlanmış saniye) ve kayıt durumu (`Kaydedildi` / `Kaydedilmedi`) canlı gösterilmelidir.
  - Boş metin (`""`) için kesin kural: `char_count = 0`, `word_count = 0`, `line_count = 0`, `reading_time_seconds = 0`.
  - Boş olmayan metin için: `line_count = text.count("\n") + 1`.

### Görünüm ve Ayar Kalıcılığı
- **FR-17 (Tema Değiştirme):** Kullanıcı `Görünüm` menüsünden `Açık Tema` (`light`) ve `Karanlık Tema` (`dark`) arasında geçiş yapabilmelidir.
- **FR-18 (Yazı Tipi Boyutu Sınırları):** `Ctrl++` (büyütme) ve `Ctrl+-` (küçültme) 2 pt adımla çalışmalı, `Ctrl+0` varsayılan `12 pt` değerine sıfırlamalıdır. Yazı tipi boyutu kesinlikle **`8 pt` ile `48 pt`** (`[MIN_FONT_SIZE, MAX_FONT_SIZE]`) arasında sınırlandırılmalıdır.
- **FR-19 (Sözcük Kaydırma):** `Görünüm > Sözcük Kaydırma` açılıp kapatılabilmelidir.
- **FR-20 (Ayarların Kalıcılığı):** Tema, yazı tipi boyutu, sözcük kaydırma ve son açılan dosyalar `settings.json` dosyasına kaydedilmeli; dosya yoksa veya bozuk JSON içeriyorsa uygulama çökmeden varsayılan ayarlarla açılmalıdır.

### Ek Metin Araçları ve Arayüz Özellikleri
- **FR-21 (Tekrar Eden Satırları Temizleme):** `Metin Araçları > Tekrar Eden Satırları Temizle` birebir aynı olan satırların yalnızca ilkini, sırayı bozmadan bırakmalıdır. Boş satırlara dokunulmamalı, metnin sonundaki satır sonu korunmalıdır.
- **FR-22 (Şüpheli Karakterleri Bulma):** `Metin Araçları > Şüpheli Karakterleri Bul...` görünmez karakterleri (ör. `U+200B`), yazı yönünü değiştiren karakterleri (ör. `U+202E`), farklı boşluk ve kontrol karakterlerini ve Latin harflerle karışık yazılmış Kiril/Yunan harflerini satır-sütun bilgisiyle listelemeli ve vurgulamalıdır. Normal Türkçe metin ve emoji dizileri şüpheli sayılmamalıdır.
- **FR-23 (Araç Çubuğu):** Menünün altında `Yeni`, `Aç`, `Kaydet`, `Geri Al`, `Yinele`, `Bul` ve `Tema Değiştir` düğmelerini içeren bir araç çubuğu bulunmalıdır.
- **FR-24 (Satır Numaraları):** Metin alanının solunda, kaydırma ile senkron çalışan bir satır numarası paneli bulunmalı ve `Görünüm > Satır Numaraları` ile açılıp kapatılabilmelidir.
- **FR-25 (Arama Vurgusu):** Bul / Bul ve Değiştir penceresinde arama yapıldığında belgedeki tüm eşleşmeler vurgulanmalı ve eşleşme sayısı gösterilmelidir; pencere kapatıldığında vurgular kaldırılmalıdır.

---

## 2. Fonksiyonel Olmayan Gereksinimler (NFR)
- **NFR-01 (Sıfır Harici Bağımlılık):** Uygulama Python 3.9+ standart kütüphanesi ve `tkinter` dışında hiçbir harici paket gerektirmeden çalışmalıdır.
- **NFR-02 (Platform Bağımsızlığı):** Windows, macOS ve Linux ortamlarında aynı kaynak kodla çalışmalıdır.
- **NFR-03 (UTF-8 ve Türkçe Karakter Desteği):** Türkçe karakterler (`ç, ğ, ı, ö, ş, ü, Ç, Ğ, İ, Ö, Ş, Ü`) dosya okuma/yazma, arama ve istatistik hesaplamalarında veri kaybı olmadan işlenmelidir.
- **NFR-04 (Test Edilebilir Mimari):** Çekirdek iş mantığı (`src/core/`) arayüz katmanından (`src/ui/`) ayrılmış olmalı ve `unittest` ile arayüz açılmadan otomatik test edilebilmelidir.
- **NFR-05 (Hata Toleransı):** Dosya bulunamaması, boyut aşımı, bozuk UTF-8 veya geçersiz `settings.json` gibi durumlarda uygulama kapanmamalı, kullanıcıya anlaşılır Türkçe uyarı vermelidir.

---

## 3. Test İzlenebilirliği

Çekirdek gereksinimler ve arayüz geri alma/yineleme davranışları `tests/` altındaki otomatik testlerle doğrulanır (`python -m unittest discover -s tests -v`). Diğer görsel arayüz gereksinimleri (FR-05, FR-17, FR-19, FR-23, FR-24, FR-25) elle test edilir.

| Gereksinim | Test Dosyası | Kullanılan Teknik |
|---|---|---|
| FR-01, FR-04, FR-05 | `test_file_manager.py` | Durum geçişi (temiz → kirli → kaydet → temiz) |
| FR-02 | `test_file_manager.py` | Sınır değer analizi (0 bayt, 10 MB − 1, 10 MB, 10 MB + 1) |
| FR-03, NFR-03 | `test_file_manager.py` | Denklik sınıfları (UTF-8, UTF-8 BOM, bozuk UTF-8, ikili dosya) |
| FR-06, FR-20 | `test_settings_manager.py` | Denklik sınıfları (eksik/bozuk/yanlış tipli JSON, silinmiş son dosya) |
| FR-07 | `test_ui_undo.py` | Durum geçişi ve kelime/satır bazlı geri alma/yineleme, kayıt durumu senkronizasyonu |
| FR-08, FR-09, FR-10 | `test_search_replace.py` | Denklik sınıfları (regex özel karakterleri, Türkçe İ/ı, boş metin), sarma sınırları |
| FR-11 | `test_text_ops.py` | Sınır değer analizi (0, 1, son satır, son satır + 1, boş metin) |
| FR-12, FR-13 | `test_text_ops.py` | Denklik sınıfları (Türkçe özel harfler, kesme işaretli kelimeler) |
| FR-14, FR-15, FR-21 | `test_text_ops.py` | Kenar durumlar (boş metin, tek satır, sondaki satır sonu) |
| FR-16 | `test_text_ops.py` | Sınır değer analizi (0, 1, 199, 200, 201 kelime) |
| FR-18 | `test_settings_manager.py` | Sınır değer analizi (7, 8, 9, 47, 48, 49 pt) |
| FR-22 | `test_text_ops.py` | Denklik sınıfları (her şüpheli karakter türü, temiz Türkçe metin, emoji) |
| NFR-05 | `test_file_manager.py` | Hata enjeksiyonu (yazma sırasında hata → eski dosya korunur) |
