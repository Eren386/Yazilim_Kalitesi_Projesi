# AsyaTextEditör — Kurulum Bilgileri

Bu belge, projeyi test edecek grup üyelerinin uygulamayı kendi bilgisayarlarında en hızlı ve sorunsuz şekilde kurup çalıştırması için hazırlanmıştır.

## 1. Sistem Gereksinimleri
- **İşletim Sistemi:** Windows 10/11, macOS veya Linux
- **Python Sürümü:** Python **3.9** veya üzeri (önerilen: 3.10+)
- **Ek Bağımlılık:** **Yok** (`pip install` gerekmez; yalnızca Python standart kütüphanesi ve `tkinter` kullanılır).

## 2. Adım Adım Kurulum ve Çalıştırma

### Windows
1. Teslim edilen ZIP dosyasını (`Grup10 AsyaTextEditor.zip`) bir klasöre çıkartın.
2. Klasör içinde komut satırını (PowerShell veya CMD) açın.
3. Python ve Tkinter'ın kurulu olduğunu doğrulayın:
   ```powershell
   python --version
   python -c "import tkinter; print('Tkinter hazir')"
   ```
4. Uygulamayı başlatın:
   ```powershell
   python main.py
   ```

### macOS / Linux
1. ZIP dosyasını bir klasöre çıkartıp terminalde proje dizinine geçin.
2. *(Yalnızca Ubuntu/Debian gibi Linux sistemlerde `tkinter` eksikse)*:
   ```bash
   sudo apt update && sudo apt install -y python3-tk
   ```
3. Uygulamayı başlatın:
   ```bash
   python3 main.py
   ```

## 3. Otomatik Birim Testlerini Çalıştırma
Uygulamanın çekirdek modüllerini (`src/core/`) doğrulayan otomatik testleri çalıştırmak için proje kök dizininde aşağıdaki komutu çalıştırın:

```bash
python -m unittest discover -s tests -v
```
*(macOS/Linux'ta `python3 -m unittest discover -s tests -v`)*

## 4. Klasör Yapısı
- `main.py` — Uygulama başlangıç noktası
- `src/core/` — Dosya, ayar, arama-değiştirme ve metin işleme modülleri
- `src/ui/` — Tkinter masaüstü arayüzü, temalar ve iletişim pencereleri
- `tests/` — Otomatik birim testleri
- `docs/` — Gereksinim listesi, kurulum ve kullanım dokümanları
