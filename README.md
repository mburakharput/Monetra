# Monetra

Banknot ve madeni para koleksiyonu, fotoğraftan eşleşme önerileri ve dünya paraları atlası.

![Monetra](monetra/assets/monetra-192.png)

## Windows için 0.11.0 geliştirme sürümü

Python 3.12 ile `Baslat.bat` dosyasını açın. İlk kurulumda internet gerekir. Yerel testler için `Test-Windows.ps1`, testten sonra taşınabilir klasör oluşturmak için `Build-Windows.ps1` kullanılır. Kurulum dosyası için Inno Setup 6.3 veya üstünün ISCC.exe programını PATH’e ekleyip PowerShell üzerinden `.\Build-Windows.ps1 -Installer` çalıştırın. Çıktı `dist` klasöründedir. GitHub Actions kullanılmaz.

- **Koleksiyon** bölümünden iki yüzü, ek ayrıntı fotoğraflarını, adet, kondisyon, darphane, seri numarası, edinme tarihi ve notları kaydedin. Seri numarası olan bir örnek tek parçadır.
- **Atlas** içinden kupür seçerek kaydı bağlayın. Türkiye E1–E9, Azerbaycan manat ve qəpik grupları, Euro Bölgesi banknotları ve madeni paraları, Birleşik Krallık tarihî ve güncel banknotları, Avustralya, ABD, Kanada, Japonya, Gürcistan, Ermenistan, İran, Irak, Suriye, Bulgaristan, Yunanistan, Kazakistan, Özbekistan, Türkmenistan, Kırgızistan, Tacikistan, Moğolistan, Rusya ve Sovyetler Birliği seçkileriyle Balkanlar dahil 88 grupta toplam 562 kayıt vardır. Bu gruplar bütün tasarım ve baskı çeşitlerini kapsamaz. Görsel lisansları doğrulanmadan harici katalog resimleri paketlenmez. [Veri biçimi](docs/CATALOG.md)
- **Çevrimiçi arama** için uygulamayı başlatmadan önce kendi Numista API anahtarınızı `NUMISTA_API_KEY` ortam değişkeninde tanımlayın. Anahtarı kaynak koduna yazmayın. Arama terimleri Numista’ya iletilir. Fotoğraflar gönderilmez. Sonuçlar yerel Atlas’a otomatik eklenmez.
- **Akıllı Tanıma** ekranında fotoğraf seçin veya özel ağdaki bilgisayar IPv4 adresiyle QR kod oluşturun. Bağlantı tek gönderim için beş dakika geçerlidir. HTTP şifrelenmez. Yalnızca güvenilir ağda kullanın. Gönderilen görüntüler profilin incoming dizininde kalır. OCR ve kayıtlı fotoğraf benzerliği yereldir. Puan tahmindir. Yıl, baskı ve iki yüzün aynı fiziksel örneğe ait olup olmadığı elle kontrol edilmelidir.
- **Değer Analizi** ekranında alış bedeli ve tahmini değeri parça başına girin. Kur olarak bir yabancı birimin TL karşılığını girin. Toplamların para birimini ayarlardan seçebilirsiniz. En yeni tarihli kurlar kullanılır. Avrupa Merkez Bankası kurlarını elle güncelleyebilir veya açılışta günlük güncellemeyi etkinleştirebilirsiniz. Listede bulunmayan dövizler için elle kur girin. Eksik kur veya değer bulunan parçalar toplam dışında kalır.
- **Rapor** düğmesi filtrelenen envanteri PDF, XLSX veya CSV olarak dışa aktarır.
- **Veri klasörü** ilk açılışta veya ayarlardan değiştirilebilir. Seçilen konumda yeni bir `MonetraData` klasörü oluşturulur. Eski koleksiyon, yedekler ve bekleyen aktarımlar önceki konumda kalır. Yeni kopyayı kullanırken harici diski bağlı tutun.
- **Yedekleme** veritabanını ve fotoğraf arşivini kapsar. Kişisel arşivde silinen kayıtların resimleri de kalır. Bekleyen telefon aktarımları yedeklenmez. ZIP şifrelenmez. Yalnızca kendi güvenilir yedeğinizi geri yükleyin. Önceki koleksiyon backups klasöründe korunur. Otomatik yedek seçilirse günün ilk açılışında yerel kopya alınır.

[Onaylı tasarım eskizi](docs/approved-interface-reference.png) · [Geliştirme notları](docs/ROADMAP.md)

Windows paketleme ve gerçek telefon bağlantısı henüz cihaz üzerinde doğrulanmadı.

## Monetra Cep

`python -m mobile.build` komutu depo kökünde tek dosyalık `Monetra-Cep.html` üretir. `mobile/index.html` kaynak şablondur. Oluşturulan dosyayı JavaScript ve IndexedDB destekleyen bir tarayıcıda açın. APK kurulumu veya sunucu gerekmez. Yerel dosyalar için tarayıcı izinleri cihazdan cihaza değişebilir.

1. Atlas’tan bir kupür seçin veya **Ekle** ile bilgileri girin. İki yüz için kamera ya da galeri seçeneklerini telefonun dosya seçicisi sunar. Mobil sürüm fotoğrafları uzun kenarı en fazla 1800 piksel olacak şekilde JPEG olarak saklar. Özgün çekimleri ayrıca koruyun. Fotoğraftan tanıma masaüstündedir.
2. **Aktarım → Tüm kayıtları indir** ile şifrelenmemiş JSON yedeğini güvenli bir konuma kaydedin. 50 MB veya 500 kayıt sınırı aşılırsa kartlardaki **İndir** seçeneğini kullanın. Tarayıcı verilerini temizlemek veya HTML dosyasını taşımak kayıtları erişilemez kılabilir.
3. Telefonunuzdaki başka bir kopyada **Aktarım** üzerinden yedeği seçin. Bilgisayarda **Akıllı Tanıma → Monetra Cep dosyasını içe aktar** ile aynı dosyayı açın. Bu işlem yeni kayıtları ekler. Aynı kimliğe sahip eski kayıt ve sonradan yapılmış düzenlemeler eşitlenmez. Farklı yıllardan veya ayrı fiziksel örneklerden oluşan kayıtları ayrıca kontrol edin.

Atlas durumu dosyanın üretildiği sıradaki kaynak kontrol tarihini yansıtır. Kaynak bağlantılarını açmak için internet gerekir.

## 0.5.0 ile gelen değişiklikler

İlk açılışta v4 koleksiyonu v5 şemasına taşınır. Önceki uygulamayla tekrar kullanmanız gerekirse yükseltmeden önce v4 ZIP yedeği alın. Yedekleme ve Ayarlar bölümünde banknot ve madeni para kondisyon sıralamalarını ayrı ayrı düzenleyebilirsiniz. Mevcut kondisyonları değiştirmeden yeni seçenekler tanımlanır. Yeni değerlemeler, o andaki kondisyonu ve notu saklar. Geçmiş satırlarında değerleme günündeki veya önceki son bilinen kurlar, portföy toplamında son kayıtlı kurlar kullanılır.

Atlas → Detay ekranından bir varyantı kişisel hedef dışında bırakabilirsiniz. Seri sırası korunur. Bir kupür ancak tüm varyantları hariç tutulursa hedeflerden çıkar. Fotoğraf şeridi varsa kişisel önizlemeyi, ardından katalog görselini kullanır. Görsel yoksa kupür değeri görünür. Ülkeler ekranında Türkiye ve Azerbaycan için para birimi dönemleri yer alır. Telefon aktarımına izin vermek sunucuyu başlatmaz. Sunucu QR oluşturulduğunda açılır.

## 0.6.0 · Tarihsel Atlas

Dünya Paraları Atlası’nda seriyi seçin, YYYY-AA-GG biçiminde geçmiş bir tarih girip **Tarihe bak** düğmesine basın. Bu seçim yalnızca Atlas’taki durumları değiştirir. **Bugün** düğmesi güncel görünüme döner. **Detay** ile kaynak farklılıklarını ve tertip bilgilerini görebilirsiniz. E1–E7 tertip bazında, E8–E9 kupür bazında sunuluyor.

Cep dosyasını değiştirirken önce eski dosyanın Aktarım bölümünden yedek alın. Yeni dosyada aynı bölümden içe aktarın. Tek bir nominal değerin farklı tertipleri aynı kupür sırasında, farklı varyantlar olarak sayılır.
