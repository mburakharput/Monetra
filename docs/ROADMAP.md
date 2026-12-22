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
