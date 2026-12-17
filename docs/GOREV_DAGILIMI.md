# AsyaTextEditör — 4 Kişilik Görev Dağılımı

**Grup 10 Üyeleri:** Abdullah Eren Korkmaz, Samet Astarcı, Yusuf İslam Çelik, Ahmet Şahin Yılmaz  
**Teslim Tarihi:** 18 Aralık 2026, saat 23:59  
**Teslim Paketi:** `Grup10 AsyaTextEditor.zip`

---

## 1. Çakışmasız Git Çalışma Düzeni

Her üye `main` branch'inden kendi görev branch'ini açar ve **yalnızca kendi sorumlu olduğu dosyaları** düzenler. `src/core/models.py` dosyası ortak sözleşmedir; değiştirmeden önce grupta haberleşilir.

```bash
git clone https://github.com/Eren386/Yazilim_Kalitesi_Projesi.git
cd Yazilim_Kalitesi_Projesi
git checkout -b feat/modul-X-...
```

İş bitince testler çalıştırılır (`python -m unittest discover -s tests -v`), değişiklikler commit edilip GitHub'a gönderilir ve `main` branch'e Pull Request açılır:
```bash
git add <kendi-dosyalariniz>
git commit -m "feat(modul-X): aciklama"
git push -u origin feat/modul-X-...
```

---

## 2. Modül Sahiplikleri

| Modül | Sorumlu | Branch Adı | Sorumlu Dosyalar |
|---|---|---|---|
| **Proje İskeleti** | Abdullah Eren Korkmaz | `main` | `main.py`, `src/core/models.py`, `scripts/package_zip.py`, ilk belge taslakları |
| **Modül 1 (Dosya & Ayar)** | Abdullah Eren Korkmaz | `feat/modul-1-dosya` | `src/core/file_manager.py`, `src/core/settings_manager.py` |
| **Modül 2 (Metin & Arama)** | Ahmet Şahin Yılmaz | `feat/modul-2-metin` | `src/core/search_replace.py`, `src/core/text_ops.py` |
| **Modül 3 (Arayüz & UX)** | Yusuf İslam Çelik | `feat/modul-3-arayuz` | `src/ui/main_window.py`, `src/ui/dialogs.py`, `src/ui/themes.py` |
| **Modül 4 (Test & Teslim)** | Samet Astarcı | `feat/modul-4-test-dokuman` | `tests/*.py`, `docs/*.md`, teslim paketi kontrolü |

---

## 3. Modül Görev Ayrıntıları

### Modül 1 — Dosya ve Ayar Yönetimi
1. UTF-8 BOM (`utf-8-sig`) dosyalarının okunması; ikili veya bozuk baytlarda `FileEncodingError`.
2. Kaydetme işlemlerinin geçici dosya üzerinden atomik yapılması (yazma yarıda kesilirse mevcut dosya bozulmaz).
3. `settings.json` içindeki geçersiz değerlerin varsayılanlara çekilmesi ve diskte artık bulunmayan son dosyaların temizlenmesi.

### Modül 2 — Arama ve Metin İşlemleri
1. Türkçe kurallarına uygun büyük/küçük/başlık harf dönüşümleri (`i ↔ İ`, `ı ↔ I`).
2. Büyük/küçük harf duyarsız aramada Türkçe `İ/i` ve `I/ı` ayrımı; regex özel karakterlerinin düz metin olarak aranması.
3. Türk alfabesine göre satır sıralama, `Tekrar Eden Satırları Temizle` ve `Şüpheli Karakterleri Bul` araçları.

### Modül 3 — Masaüstü Arayüzü
1. Metin alanıyla senkronize kayan satır numarası paneli.
2. `Dosya > Son Açılan Dosyalar` alt menüsü.
3. Sık kullanılan işlemler için araç çubuğu (Yeni, Aç, Kaydet, Geri Al, Yinele, Bul, Tema Değiştir).
4. Arama yapıldığında tüm eşleşmelerin vurgulanması.

### Modül 4 — Test, Kalite Kontrol ve Dokümantasyon
1. Sınır Değer Analizi (BVA), Denklik Sınıfları (EP) ve Durum Geçişi testleri ile birim test kapsamının genişletilmesi.
2. Yeni özelliklerin `docs/GEREKSINIMLER.md` ve `docs/KULLANIM.md` belgelerine işlenmesi.
3. `Grup10 AsyaTextEditor.zip` paketinin üretilmesi ve temiz bir klasörde çalıştırılarak doğrulanması.

---

## 4. Zaman Planı (14–18 Aralık 2026)
- **14 Aralık:** İskelet ve repo kurulumu.
- **15–16 Aralık:** Modül 1, 2 ve 3 geliştirmeleri ve Pull Request'ler.
- **17 Aralık:** Modül 4 testleri ve belgeleri; ekipçe manuel test.
- **18 Aralık (Son 23:59):** `python scripts/package_zip.py` ile paket üretimi, temiz klasörde kurulum testi ve teslim.
