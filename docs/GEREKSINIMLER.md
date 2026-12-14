# AsyaTextEditör — Gereksinim Listesi

Bu belge, **Grup 10** tarafından geliştirilen **AsyaTextEditör** uygulamasının test edilebilir fonksiyonel (`FR`) ve fonksiyonel olmayan (`NFR`) gereksinimlerini tanımlar. Test grubu, kara kutu (sınır değer analizi, denklik sınıfları, durum geçişleri) ve birim test senaryolarını aşağıdaki gereksinim numaralarına göre doğrulayabilir.

---

## 1. Fonksiyonel Gereksinimler (FR)

### Dosya Yönetimi ve Belge Durumu
- **FR-01 (Yeni Belge):** Kullanıcı `Dosya > Yeni` (`Ctrl+N`) seçtiğinde başlığı `AsyaTextEditör - Adsız`, içeriği boş, kayıt durumu temiz (`is_dirty=False`) yeni bir belge açılmalıdır.
- **FR-02 (Dosya Açma ve Boyut Sınırı):** Kullanıcı `Dosya > Aç` (`Ctrl+O`) ile UTF-8 kodlamalı metin dosyalarını (`.txt`, `.md`, `.py`, `.log` vb.) açabilmelidir. Dosya boyutu **0 bayt ile 10 MB (`10.485.760` bayt)** arasında olmalıdır; `10 MB` üzeri dosyalarda `FileTooLargeError` uyarısı gösterilmeli ve mevcut belge bozulmamalıdır.
- **FR-03 (Kodlama Hatası Yönetimi):** Geçerli UTF-8 olmayan (ör. bozuk bayt dizisi veya ikili) dosya açılmaya çalışıldığında uygulama çökmemeli, kullanıcıya hata mesajı göstermelidir.
- **FR-04 (Kaydet ve Farklı Kaydet):** `Dosya > Kaydet` (`Ctrl+S`) dosya yolu varsa doğrudan aynı dosyanın üzerine UTF-8 olarak yazar; dosya yolu yoksa (`Adsız`) `Farklı Kaydet` (`Ctrl+Shift+S`) penceresini açar. Kayıt sonrası başlık çubuğundaki `*` işareti kaldırılmalıdır.
- **FR-05 (Kaydedilmemiş Değişiklik Koruması):** Belgede kaydedilmemiş değişiklik (`is_dirty=True`) varken pencere başlığında `*` görünmelidir. Kullanıcı `Yeni`, `Aç` veya `Çıkış` işlemi yaptığında "Kaydet / Kaydetme / İptal" (`Yes/No/Cancel`) onayı sorulmalıdır.
- **FR-06 (Son Açılan Dosyalar):** Başarıyla açılan veya kaydedilen dosya yolları tekrar etmeyecek şekilde en başa eklenerek en fazla **5** kayıt (`MAX_RECENT_FILES = 5`) olarak `settings.json` dosyasında saklanmalıdır.

### Düzenleme ve Arama
- **FR-07 (Geri Al / Yinele):** Editör `Ctrl+Z` (Geri Al) ve `Ctrl+Y` (Yinele) işlemlerini desteklemelidir.
- **FR-08 (Metin Arama):** `Düzenle > Bul` (`Ctrl+F`) ile metin içinde `Sonraki` ve `Önceki` yönlü arama yapılabilmelidir. Boş arama metni girildiğinde eşleşme aranmamalı ve kullanıcı bilgilendirilmelidir.
- **FR-09 (Arama Seçenekleri ve Başa/Sona Sarma):** Arama işleminde `Büyük/Küçük Harf Duyarlı` ve `Tam Sözcük` seçenekleri desteklenmeli; belgenin sonuna/başına gelindiğinde sarma (`wrap=True`) ile diğer uçtaki eşleşmeye geçilmelidir.
- **FR-10 (Tekil Değiştir ve Tümünü Değiştir):** `Düzenle > Bul ve Değiştir` (`Ctrl+H`) penceresinde `Değiştir` yalnızca mevcut/sonraki eşleşmeyi değiştirmeli; `Tümünü Değiştir` tüm eşleşmeleri değiştirip toplam değişiklik sayısını kullanıcıya bildirmelidir.
- **FR-11 (Satıra Git ve Sınır Değerleri):** `Düzenle > Satıra Git` (`Ctrl+G`) işleminde geçerli aralık `[1, toplam_satır_sayısı]` olmalıdır. `0`, negatif sayı, `toplam_satır_sayısı + 1` veya sayısal olmayan değerlerde uyarı gösterilmeli, imleç konumu bozulmamalıdır.

### Metin Dönüştürme ve İstatistikler
- **FR-12 (Harf Biçimi Dönüşümleri):** `Metin Araçları` menüsünden tüm metin `BÜYÜK HARF`, `küçük harf` ve `Başlık Harf` biçimlerine dönüştürülebilmelidir.
- **FR-13 (Satır Sıralama):** `Metin Araçları > Satırları Sırala (A-Z)` satırları alfabetik sıralamalıdır.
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

---

## 2. Fonksiyonel Olmayan Gereksinimler (NFR)
- **NFR-01 (Sıfır Harici Bağımlılık):** Uygulama Python 3.9+ standart kütüphanesi ve `tkinter` dışında hiçbir harici paket gerektirmeden çalışmalıdır.
- **NFR-02 (Platform Bağımsızlığı):** Windows, macOS ve Linux ortamlarında aynı kaynak kodla çalışmalıdır.
- **NFR-03 (UTF-8 ve Türkçe Karakter Desteği):** Türkçe karakterler (`ç, ğ, ı, ö, ş, ü, Ç, Ğ, İ, Ö, Ş, Ü`) dosya okuma/yazma, arama ve istatistik hesaplamalarında veri kaybı olmadan işlenmelidir.
- **NFR-04 (Test Edilebilir Mimari):** Çekirdek iş mantığı (`src/core/`) arayüz katmanından (`src/ui/`) ayrılmış olmalı ve `unittest` ile arayüz açılmadan otomatik test edilebilmelidir.
- **NFR-05 (Hata Toleransı):** Dosya bulunamaması, boyut aşımı, bozuk UTF-8 veya geçersiz `settings.json` gibi durumlarda uygulama kapanmamalı, kullanıcıya anlaşılır Türkçe uyarı vermelidir.
