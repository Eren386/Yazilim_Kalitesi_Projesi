# AsyaTextEditör — 4 Kişilik Görev Dağılımı ve Yapay Zeka Rehberi

**Grup 10 Üyeleri:** Abdullah Eren Korkmaz, Samet Astarcı, Yusuf İslam Çelik, Ahmet Şahin Yılmaz  
**Teslim Tarihi:** 18 Aralık 2026, saat 23:59  
**Hedef Paket:** `Grup10 AsyaTextEditor.zip`

---

## 1. Çakışmasız Git Çalışma Düzeni

Herkes `main` branch'inden kendi görev branch'ini açar ve **yalnızca kendi sorumlu olduğu dosyaları** düzenler. `src/core/models.py` dosyası ortak sözleşmedir; değiştirmeden önce grupta haberleşin.

```bash
git clone https://github.com/Eren386/Yazilim_Kalitesi_Projesi.git
cd Yazilim_Kalitesi_Projesi
git checkout -b feat/modul-X-...
```

İşiniz bitince testleri çalıştırın (`python -m unittest discover -s tests -v`), commit atıp GitHub'a pushlayın ve `main` branch'e Pull Request açın:
```bash
git add <kendi-dosyalariniz>
git commit -m "feat(modul-X): aciklama"
git push -u origin feat/modul-X-...
```

---

## 2. Modül Sahiplikleri (4 Kişi)

| Modül | Branch Adı | Sorumlu Dosyalar | Görev Özeti |
|---|---|---|---|
| **Modül 1 (Dosya & Ayar)** | `feat/modul-1-dosya` | `src/core/file_manager.py`, `src/core/settings_manager.py` | BOM/UTF-8-SIG ve satır sonu normalizasyonu, güvenli dosya yazma, olmayan son dosyaları temizleme, kenar durum kontrolleri |
| **Modül 2 (Metin & Arama)** | `feat/modul-2-metin` | `src/core/search_replace.py`, `src/core/text_ops.py` | Türkçe `İ/ı` duyarlı büyük-küçük harf dönüşümleri, arama-değiştirme kenar durumları, ekstra metin araçları (ör. tekrar eden satırları temizle) |
| **Modül 3 (Arayüz & UX)** | `feat/modul-3-arayuz` | `src/ui/main_window.py`, `src/ui/dialogs.py`, `src/ui/themes.py` | Senkronize satır numarası paneli (gutter), üst araç çubuğu (toolbar), `Son Açılan Dosyalar` alt menüsü, arama eşleşme vurgulama |
| **Modül 4 (Test & Teslim)** | `feat/modul-4-test-dokuman` | `tests/*.py`, `docs/GEREKSINIMLER.md`, `docs/KURULUM.md`, `docs/KULLANIM.md` | Sınır değer (BVA), denklik sınıfı (EP) ve durum geçişi birim testlerini genişletme, belgeleri son özelliklerle eşitleme, `Grup10 AsyaTextEditor.zip` kontrolü |

---

## 3. Her Üye İçin Kopyala-Yapıştır Yapay Zeka Promptları

Aşağıdaki promptları kullandığınız yapay zeka aracına doğrudan yapıştırarak kendi modülünüzü ortak sözleşmeye (`src/core/models.py`) %100 uyumlu biçimde geliştirebilirsiniz.

### Modül 1 Promptu (Dosya & Ayar Yönetimi)
> Bu projede `AsyaTextEditör` adlı Python + Tkinter masaüstü metin editörünün **Modül 1 (Dosya ve Ayar Yönetimi)** sorumlusuyum.
> Sadece `src/core/file_manager.py` ve `src/core/settings_manager.py` dosyalarını düzenle; `src/core/models.py` içindeki imzaları, veri sınıflarını (`DocumentState`, `AppSettings`) ve sabitleri (`MAX_FILE_SIZE_BYTES`, `MIN_FONT_SIZE`, `MAX_FONT_SIZE`, `MAX_RECENT_FILES`) kesinlikle bozma.
> Şu iyileştirmeleri yap:
> 1. `open_file` fonksiyonunda UTF-8 BOM (`utf-8-sig`) dosyalarını da sorunsuz okuyabil, ancak ikili/bozuk baytları yine `FileEncodingError` ile yakala.
> 2. `save_file` ve `save_file_as` işlemlerini geçici dosya üzerinden atomik yazma ile güvenli hale getir (yazma yarıda kesilirse mevcut dosya bozulmasın).
> 3. `load_settings` içinde `recent_files` listesindeki diskte artık bulunmayan yolları temizle ve tüm sınırları `docs/GEREKSINIMLER.md` ile uyumlu tut.
> Değişikliklerden sonra `python -m unittest discover -s tests -v` çalıştırıp tüm testlerin geçtiğini doğrula.

### Modül 2 Promptu (Arama & Metin İşlemleri)
> Bu projede `AsyaTextEditör` adlı Python + Tkinter masaüstü metin editörünün **Modül 2 (Arama ve Metin İşlemleri)** sorumlusuyum.
> Sadece `src/core/search_replace.py` ve `src/core/text_ops.py` dosyalarını düzenle; `src/core/models.py` içindeki `SearchMatch`, `TextStats` ve `InvalidLineNumberError` sözleşmelerini koru.
> Şu iyileştirmeleri yap:
> 1. `to_uppercase` ve `to_lowercase` fonksiyonlarını Türkçe kurallarına (`i -> İ`, `ı -> I`, `İ -> i`, `I -> ı`) tam uyumlu hale getir.
> 2. `search_replace.py` içinde `case_sensitive=False` iken Türkçe `İ/i` ve `I/ı` eşleşmelerinin tutarlı çalışmasını sağla; regex özel karakterleri (`+`, `*`, `[`, `(` vb.) içeren aramaların hata vermediğini doğrula.
> 3. `text_ops.py` içine `remove_duplicate_lines(text: str) -> str` fonksiyonunu ekle (sırayı koruyarak tekrar eden satırları temizlesin).
> Değişikliklerden sonra `python -m unittest discover -s tests -v` çalıştırıp tüm testlerin geçtiğini doğrula.

### Modül 3 Promptu (Tkinter Arayüzü & Tema)
> Bu projede `AsyaTextEditör` adlı Python + Tkinter masaüstü metin editörünün **Modül 3 (Masaüstü Arayüzü)** sorumlusuyum.
> Sadece `src/ui/main_window.py`, `src/ui/dialogs.py` ve `src/ui/themes.py` dosyalarını düzenle; harici paket (`pip`) ekleme, yalnızca standart `tkinter` kullan ve `src/core/` API'lerini çağır.
> Şu iyileştirmeleri yap:
> 1. `main_window.py` sol tarafına metin alanıyla kaydırması senkronize bir satır numarası paneli (gutter) ekle ve Açık/Karanlık temaya göre renklendir.
> 2. `Dosya` menüsüne `settings.recent_files` üzerinden çalışan `Son Açılan Dosyalar` alt menüsü ekle (kaydedilmemiş değişiklik varsa onay sorsun).
> 3. Üst kısma sık kullanılan işlemler (Yeni, Aç, Kaydet, Geri Al, Yinele, Bul, Tema Değiştir) için sade bir araç çubuğu (toolbar) ekle.
> 4. Arama yapıldığında `sel` seçimine ek olarak tüm eşleşmeleri `highlight_bg` rengiyle geçici vurgula.
> Değişikliklerden sonra `python -m unittest discover -s tests -v` çalıştır ve uygulamayı `python main.py` ile açıp tüm özellikleri görsel olarak doğrula.

### Modül 4 Promptu (Testler, Kalite & Teslim Dokümantasyonu)
> Bu projede `AsyaTextEditör` adlı Python + Tkinter masaüstü metin editörünün **Modül 4 (Test, Kalite Kontrol ve Dokümantasyon)** sorumlusuyum.
> Sorumlu olduğum dosyalar: `tests/*.py`, `docs/GEREKSINIMLER.md`, `docs/KURULUM.md`, `docs/KULLANIM.md`.
> Şu iyileştirmeleri yap:
> 1. Her `tests/test_*.py` dosyasındaki `# TODO (Modül 4)` maddelerini tamamla: Sınır Değer Analizi (BVA: `0`, `1`, `MAX_FILE_SIZE_BYTES`, `MIN/MAX_FONT_SIZE`, boş metin), Denklik Sınıfları (EP) ve durum geçişi (temiz -> kirli -> kaydet -> temiz) testlerini ekle.
> 2. Diğer arkadaşların eklediği yeni özellikleri (`remove_duplicate_lines`, Son Açılan Dosyalar vb.) `docs/GEREKSINIMLER.md` ve `docs/KULLANIM.md` belgelerine eksiksiz işle.
> 3. Tüm PR'lar birleştikten sonra `python -m unittest discover -s tests -v`, `python scripts/package_zip.py --check-only` ve `python scripts/package_zip.py` komutlarını çalıştırarak `Grup10 AsyaTextEditor.zip` dosyasını üret ve temiz bir klasöre çıkartıp `python main.py` ile çalıştığını doğrula.

---

## 4. 4 Günlük Zaman Planı (14–18 Aralık 2026)
- **14 Aralık Akşam (Bugün):** İskelet ve repo kurulumu tamamlandı; herkes repoyu çekip kendi branch'ini açar.
- **15–16 Aralık:** Modül 1, 2 ve 3 kendi branch'lerinde geliştirmeleri tamamlayıp `main`'e Pull Request açar.
- **17 Aralık:** Modül 4 tüm birleştirilmiş kod üzerinde testleri ve dokümanları son haline getirir; ekipçe manuel test yapılır.
- **18 Aralık (Teslim Günü — Son 23:59):** `python scripts/package_zip.py` ile `Grup10 AsyaTextEditor.zip` üretilir, temiz bir klasörde kurulum testi yapılır ve öğretim elemanına gönderilir.
