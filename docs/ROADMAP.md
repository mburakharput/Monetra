# Monetra geliştirme planı

Tasarım referansı: Monetra'nın onaylı koyu masaüstü eskizi. Açık tema da korunur; sahte örnek istatistikler gerçek veri olarak kullanılmaz.

## İlk mimari
- Python 3.12, PySide6, QML, SQLite.
- Sorumluluklar: QML görünümü, QObject köprüsü, veri deposu, resim servisi.
- Şema v4 ve v1–v3 geçişleri SQLite user_version ile denetlenir. Sonraki sürümler için ileri yönlü geçişler ve geri yükleme testi zorunlu. Daha sonraki ORM/Alembic geçişi mevcut kullanıcı verilerini korumalı.
- Nominal değerler ve değerlemeler Decimal uyumlu metin olarak saklanır. Yerel kullanıcı verisi depo dışında.
- Katalog kimliği ve fiziksel koleksiyon örneği ayrıdır. Bir serideki tek varyantın çok sayıda kopyası seri tamamlanma oranını artırmaz.

## Hedef kapsam (kısmen uygulandı, 0.3.0 durumunu README üzerinden izleyin)
1. İlk arayüzün Windows ortamında gerçek görsel doğrulaması: 100/125/150% DPI, uzun metin, klavye erişilebilirliği, responsive QML ve orijinal simgenin ikon boyutları.
2. Katalog sağlayıcıları: ülke/ihraç otoritesi/tarihsel sınırlar, para reformları, emisyon ve kupürler, varyantlar; merkez bankası önceliği; alan düzeyinde kaynaklar, lisanslı ön/arka yüz görselleri, veri kapsamı ve eşleşme doğrulaması. Atlas tüm ülkelerin tarihsel ve güncel banknot/madeni paralarını koleksiyondan bağımsız gösterir. Veri kapsamı dürüst belirtilir.
3. Koleksiyon: fiziksel örnek/lot ayrımı, kondisyon, seri numarası, darphane, istek listesi, kapsamı belirtilmiş kupür ve varyant tamamlama; mevcut kayda katalog eşleşmesi ekleme.
4. Telefon aktarımı: yerel ağda süreli tek kullanımlık token, QR, dokunmatik tarayıcı formu, fotoğraf boyut/içerik kontrolü, aktarım kuyruğu ve kullanıcı kontrolü.
5. Akıllı tanıma: OpenCV ön işleme, OCR, ONNX Runtime ve katalog benzerliği; iki yüz uyumu, kalite denetimi, ilk N aday ve kullanıcı onayı. Model yoksa veya belirsizse manuel kayıt çalışır.
6. Değer: adet başına alış ve tahmini değer, tarih/kaynak/kondisyon, geçmiş, kur kaynağı, eksik dönüşüm ve değerleme kapsamı. Katalog nominal değeri piyasa değeri sayılmaz.
7. İstatistikler, PDF/CSV/XLSX dışa aktarma, güvenli ve doğrulanmış tam koleksiyon yedeği, atomik geri yükleme, günlükler, performans testleri.
8. Windows paketleme: Qt/QML ve resim kaynakları dahil, kullanıcı verisi kurulum klasöründen ayrı. PackPilot ile imzalı yayın entegrasyonu gerektiğinde ayrıca eklenir.

## Çalışma kuralları
- GitHub Actions oluşturma veya çalıştırma; kullanıcı yerel testlerini manuel başlatır.
- Kaynaklar doğrudan kullanıcı tarafından seçilen depoya yazılır.
- Geliştirme sürümündeki boş modüller tamamlanmış gösterilmez.
- Görsellerin kullanma izni incelenir; katalog görselleri kişisel fotoğraflardan ayrılır.
- Gerçek kullanıcı verileri, kimlik bilgileri, tokenlar, kişisel fotoğraflar depoya gönderilmez.

## 0.3.0 doğrulama sınırları

Linux üzerinde Qt offscreen ve sentetik kayıtlar kullanıldı. Optik okuma testi sade, yapay bir 20 MANAT görseli kullanır. Gerçek banknot ve madeni para doğruluğu ölçülmedi. Telefon uçları FastAPI istemcisiyle kontrol edildi. Windows paketinin temiz bir bilgisayarda açılması, fiziksel ağ testi, büyük katalog performansı ve tasarımla farklı DPI değerlerinde karşılaştırma açık.

## 0.3.0 kapsamı

SQLite depolama katmanı korunuyor. Ek fotoğraf yönetimi, klasör seçimi, arka planda kayıt, tercih edilen para biriminde toplamlar, isteğe bağlı ECB güncellemesi ve Numista araması eklendi. Sağlayıcı testlerinde sabit örnek yanıtlar kullanıldı. Canlı servisler ve Inno Setup kurulum çıktısı ayrıca doğrulanmalı.

Dünya çapında eksiksiz tarihçe ve lisanslı görseller, sürekli kaynak doğrulaması, gerçek para fotoğraflarıyla ölçülmüş bir sınıflandırma modeli ve bağımsız mobil uygulama henüz yok. Telefon arayüzü yerel ağdaki masaüstü uygulamasına fotoğraf aktarmak için kullanılır.

## 0.4.0 · Monetra Cep

Çevrimdışı HTML sürümünde yerel koleksiyon, fotoğraflar, Atlas seçimi, seri ilerlemesi ve JSON yedeği çalışır. Masaüstü aktarımı tek yönlüdür. Chromium ile dar ekran, iki örnek fotoğraf, yeniden yükleme ve yedek dönüşü sınandı. Android cihazdaki dosya izinleri, kamera ve indirme akışı ayrıca kontrol edilmeli. Yerel Android paketi, mobil OCR ve iki yönlü eşitleme bu sürümde yoktur.

## 0.5.0

Şema 1–4 geçişleri korunur. Şema 5, Alembic Operations ve SQLAlchemy bağlantısı üzerinden tek işlemde uygulanır. Kondisyon tabloları ORM, doğrulaması Pydantic kullanır. Kalan depolar sqlite3 kullanmaya devam eder. Dönemler, hedef istisnaları, kondisyon notu ve tarihsel dönüşüm eklendi. Windows kurulumu ve fiziksel telefon testi bekliyor.

## 0.6.0

Türkiye'nin E1–E7 grupları, Atlas tarih sorgusu, gruplanmış nominal değerlerin OCR sonrası ayrıştırılması ve Cep'te kupür ile varyant sayımlarının ayrılması eklendi. Eski koleksiyon ve istisna koruması, tarih sınırları ve kaynak çelişkileri için testler eklendi. Fiziksel cihaz testleri ve lisanslı katalog görselleri bekliyor.

## 0.7.0 · Dünya kataloğu 1

ABD, Kanada ve Japonya için 101 banknot ve 19 madeni para kaydı eklendi. Kanada Merkez Bankası Müzesi serileri, Japonya Merkez Bankasının geçerli banknot listesi, ABD Para Eğitim Programı tasarım dönemleri ve resmî madeni para özellikleri kullanıldı. Kaynak bağlantıları kayıtlarla birlikte saklanır. Japonya'da ilk ihraç yılları, ABD'de tasarım dönemleri gruplama amacıyla kullanılır. İhracın durması geçerliliğin sona erdiği anlamına gelmez. Bütün darphane, baskı, imza ve yıllık tasarım çeşitleri kapsanmaz. Harici görsel eklenmedi.

## 0.8.0 · Komşu ülkeler

12 grupta 50 banknot ve 6 madeni para eklendi. Bulgar levası ve Yunan drahmisi tarihsel gruplardır. Ermenistan anma paraları ayrı izlenir. İran kayıtları ikincil katalogdan, Suriye kupürleri SANA tarafından bildirilen ilk duyurudan alınmıştır. Bu iki seçkide güncel geçerlilik doğrulanmamıştır. Kaynak bağlantıları her kayıtta yer alır.

## 0.9.0 · Avrasya

13 grupta 81 banknot ve 7 madeni para eklendi. Eski manat mevcut AZM dönemine bağlıdır. 1993 ve 2001 tarihli 1000 manat ayrı tasarımlardır. 1961 Sovyet hazine kâğıtları ile banka emisyonları ayrı gruplardadır. 1997 Rusya grupları ilk ihraçla sınırlıdır. Türkmenistan için Banknote News, Sovyetler için 1961 tarihli Soviet Life arşivi kullanıldı. Tüm yıllar ve baskılar kapsanmaz.

## 0.10.0 · Balkanlar ve çevresi

Arnavutluk, Bosna-Hersek, Sırbistan, Kuzey Makedonya, Hırvatistan, Slovenya, Romanya, Moldova, Macaristan ve Yugoslavya için 83 banknot ve 5 madeni para eklendi. Yugoslavya'nın 1993 reform öncesi ve sonrası yüksek kupürleri ayrı tutulur. YUR ve YUO, Numista katalog kodlarıdır. Kosova ve Karadağ aramaları ortak euro banknotlarına yönelir. Bu kullanım Avrupa Komisyonunun euro bölgesi dışındaki kullanım açıklamasına dayanır. Seçkiler tüm baskıları kapsamaz.

## 0.11.0–0.16.0 · Görsel kapsamı ve Windows doğrulaması

- Katalog 33 ülke/bölge başlığı altında 88 seri/grup ve 562 kayda (511 banknot, 51 madeni) ulaştı.
- 179 kayıt iki yüzlü çevrimdışı görsele sahiptir (17 kaydın 30 yüzü Lanczos + hafif keskinleştirme ile büyütülmüş ayrı WebP kopyasıdır). 316 kayıt çevrimiçi çift, 38 kayıt tek dosya, 28 kayıt dış sayfa bağlantısı içerir; yalnızca Suriye 5 SYP (`world-sy-2026-5`) görselsizdir.
- **Windows yerel test doğrulaması (27 Aralık 2026):** `Test-Windows.ps1` çalıştırmasında yakalanan iki gerçek Windows sorunu giderildi:
  - `monetra/profile.py`: `Path(parent).resolve(strict=True)` çağrısının kısıtlı Windows belirteçlerinde `WinError 5` üretmesi `resolve()` + açık dizin kontrolüyle düzeltildi.
  - `tests/test_workflows.py` ve `Test-Windows.ps1`: Qt Quick Controls'ın Windows'ta yerel stile düşüp QML uyarısı üretmesini önlemek için `QT_QUICK_CONTROLS_STYLE=Fusion` ayarlandı (`__main__.py` ile uyumlu).
  - `Test-Windows.ps1`: `py -3.12` bulunamadığında `python` komutuna düşüş eklendi.
- **Hata yönetimi ve değerleme görünürlüğü:**
  - `monetra/controller.py`: Arka plan işlemlerinde `PermissionError` ve disk doluluğu (`ENOSPC`) için anlaşılır Türkçe kullanıcı mesajları eklendi.
  - `monetra/qml/Main.qml`: Kısmi tahmini değer kartında eksik dönüşüm sayısını açık gösteren `"Tahmini değer · X/Y parça"` etiketi eklendi.
- **Yük testi (`python scripts/benchmark_load.py`):**
  - 1.000 kayıt: ekleme 30,6 ms · tam liste 24,8 ms · arama 38,5 ms · `stats()` 10,8 ms · `index()` 22,7 ms.
  - 10.000 kayıt: ekleme 263,7 ms · tam liste 257,5 ms · arama 375,7 ms · `stats()` 82,7 ms · `index()` 22,4 ms · tepe Python bellek 11,58 MB.
- **Çevrimiçi görsel bağlantıları (`python scripts/audit_links.py`):**
  - 703 benzersiz URL denetlendi: **644 (%91,6) HTTP 200 OK**, **0 adet 404 (kırık bağlantı)**.
  - 59 adet 200 dışı yanıt: `en.numista.com` (23 × 403 bot koruması), `www.usmint.gov` (12 × 403), `commons.wikimedia.org` (10 × 403), `uploads.cbar.az` (12 × `RemoteProtocolError`), `www.ecb.europa.eu` (2 × `RemoteProtocolError`).

## Windows Sorun Giderme

- **QML stil uyarısı:** Testleri veya doğrudan `desktop.py` dosyasını çalıştırırken `QT_QUICK_CONTROLS_STYLE=Fusion` ortam değişkeni tanımlı olmalıdır (`Test-Windows.ps1` ve `monetra/__main__.py` bunu otomatik ayarlar).
- **Klasör taşıma (`WinError 5`):** Hedef klasörün yazılabilir ve mevcut profil dışında olduğunu kontrol edin.
- **Telefon aktarımı (QR):** Bilgisayar ve telefon aynı özel Wi-Fi ağında olmalıdır; Windows Güvenlik Duvarı ilk bağlantıda yerel ağ izni isteyebilir.
- **Çevrimiçi Numista araması:** Uygulamayı başlatmadan önce `NUMISTA_API_KEY` ortam değişkenini tanımlayın.

## Hâlâ Açık Olan Başlıklar (Dış Donanım / Veri Gerektirir)

- Fiziksel Android telefon ile gerçek Wi-Fi aktarımı ve güvenlik duvarı kabul testi.
- Windows 11 temiz kurulumda %100 / %125 / %150 DPI ölçekleriyle görsel kabul ve Inno Setup paketleme testi.
- Suriye 5 SYP (`world-sy-2026-5`) için resmî ihraç ve lisanslı görsel doğrulaması.
- Özel eğitilmiş dünya parası sınıflandırıcısı (lisanslı veri kümesi gerektirir).
- Tek dosyalı 38 kayıt (özellikle Birleşik Krallık: 37 kayıt) ve 28 dış sayfanın izinli ön/arka yüz çiftlerine dönüştürülmesi.
