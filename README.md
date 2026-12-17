# AsyaTextEditör

**Yazılım Kalitesi ve Sınaması Dersi Proje Çalışması — Grup 10**

AsyaTextEditör; ek kütüphane (`pip install`) gerektirmeden yalnızca **Python 3 standart kütüphanesi ve `tkinter`** ile çalışan, UTF-8 destekli, sade ve test edilebilir bir masaüstü metin editörüdür.

## Özellikler
- UTF-8 (BOM'lu dosyalar dahil) metin dosyası açma, kaydetme ve farklı kaydetme; 10 MB boyut sınırı
- Kaydedilmemiş değişiklik uyarısı ve son açılan 5 dosya listesi
- Türkçe harf kurallarına uygun bul, bul ve değiştir, büyük/küçük/başlık harf dönüşümü ve alfabetik sıralama
- Boş satır, satır sonu boşluğu ve tekrar eden satır temizleme; şüpheli (görünmez) karakter bulma
- Satır numaraları, araç çubuğu, açık/karanlık tema, yazı boyutu ve sözcük kaydırma
- Canlı durum çubuğu: satır, sütun, kelime, karakter ve okuma süresi

## Grup 10 Üyeleri
- `032390041` — Abdullah Eren Korkmaz
- `032390012` — Samet Astarcı
- `032390060` — Yusuf İslam Çelik
- `032390070` — Ahmet Şahin Yılmaz

## Hızlı Başlangıç

```bash
python main.py
```

*(Linux dağıtımlarında yalnızca `tkinter` paketi ayrıca kurulu değilse `sudo apt install python3-tk` gerekebilir.)*

## Testleri Çalıştırma

```bash
python -m unittest discover -s tests -v
```

## Proje Dokümantasyonu
- **Gereksinim Listesi:** [docs/GEREKSINIMLER.md](docs/GEREKSINIMLER.md)
- **Kurulum Bilgileri:** [docs/KURULUM.md](docs/KURULUM.md)
- **Kısa Kullanım Açıklaması:** [docs/KULLANIM.md](docs/KULLANIM.md)
- **4 Kişilik Görev Dağılımı:** [docs/GOREV_DAGILIMI.md](docs/GOREV_DAGILIMI.md)

## Teslim Paketi Oluşturma

```bash
python scripts/package_zip.py --check-only
python scripts/package_zip.py
```
