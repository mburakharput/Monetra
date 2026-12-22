# Monetra

Akıllı banknot ve madeni para koleksiyon yönetimi, otomatik para tanıma ve kapsamlı dünya paraları atlası.

![Monetra](monetra/assets/monetra-logo.png)

**0.1.0 — geliştirme başlangıcı** · Windows hedefli Python + PySide6 + Qt Quick/QML masaüstü uygulaması.

## Başlatma (Windows)

Python 3.12 kurulu olmalı. `Baslat.bat` ile bağımlılıkları sanal ortamda kurup uygulamayı açın. Alternatif:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m monetra
```

## Bu sürüm

- Onaylı tasarım referansına dayalı koyu/açık tema, sol menü, dinamik istatistik kartları.
- Banknot ve madeni para manuel kayıtları, fotoğrafın iki yüzü, düzenleme/silme, arama ve filtreleme.
- Yerel SQLite veritabanı ve kullanıcı profili altındaki resim arşivi.
- Dünya Paraları Atlası: ayrı ülke, para birimi, emisyon ve varyant tabloları, kaynak tarihli JSON içe aktarma, koleksiyon bağlantısı.
- Seri tamamlamada benzersiz varyant sayımı; kısmi katalog durumu gösterilir.
- Kaynaklı TRY değerlemeleri ve kapsam bilgisi; diğer para birimleri otomatik birleştirilmez.

**Henüz tamamlanmadı:** doğrulanmış dünya kataloğu ve görselleri, tanıma modelleri/OCR, telefon aktarımı, katalog güncelleme adaptörleri, eksik parça istek listesi, kur dönüşümü, yedekleme/geri yükleme, raporlama, Windows paketleme. İlk atlas boş gelir; doğrulanmış veri seti olmadan tarihsel bilgi uydurulmaz.

Tasarım eskizindeki görseller ve istatistikler yalnızca görsel referanstır; veri seti değildir. [Tasarım referansı](docs/approved-interface-reference.png).

## Testler (manuel)

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

GitHub Actions yoktur. Testler yerel ortamda manuel çalıştırılır. Kişisel fotoğraflar ve veritabanı depoya eklenmez.

- [Teknik yol haritası](docs/ROADMAP.md)
- [Katalog veri paketi biçimi](docs/CATALOG.md)
