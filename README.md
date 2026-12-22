# Monetra

Banknot ve madeni para koleksiyonu, fotoğraftan eşleşme önerileri ve dünya paraları atlası.

![Monetra](monetra/assets/monetra-logo.png)

## Windows için 0.2.0 geliştirme sürümü

Python 3.12 ile `Baslat.bat` dosyasını açın. İlk kurulumda internet gerekir. Yerel testler için `Test-Windows.ps1`, testten sonra taşınabilir klasör oluşturmak için `Build-Windows.ps1` kullanılır. GitHub Actions yoktur.

- **Koleksiyon** bölümünden iki yüzü, adet, kondisyon, darphane, seri numarası, edinme tarihi ve notları kaydedin. Seri numarası olan bir örnek tek parçadır.
- **Atlas** içinden kupür seçerek kaydı bağlayın. Türkiye E8 ve E9, Azerbaycan manat ve qəpik grupları, Euro Bölgesi birinci ve Europa serileri başlangıç kapsamıdır. 38 kupür kaydı vardır. Bu gruplar bütün tasarım ve baskı çeşitlerini kapsamaz. Görsel lisansları doğrulanmadan harici katalog resimleri paketlenmez. [Veri biçimi](docs/CATALOG.md)
- **Akıllı Tanıma** ekranında fotoğraf seçin veya özel ağdaki bilgisayar IPv4 adresiyle QR kod oluşturun. Bağlantı tek gönderim için beş dakika geçerlidir. HTTP şifrelenmez. Yalnızca güvenilir ağda kullanın. Gönderilen görüntüler profilin incoming dizininde kalır. OCR ve kayıtlı fotoğraf benzerliği yereldir. Puan tahmindir. Yıl, baskı ve iki yüzün aynı fiziksel örneğe ait olup olmadığı elle kontrol edilmelidir.
- **Değer Analizi** ekranında alış bedeli ve tahmini değeri parça başına girin. Kur olarak bir yabancı birimin TL karşılığını girin. En yeni tarihli kurlar kullanılır. Eksik kur veya değer bulunan parçalar toplam dışında kalır.
- **Rapor** düğmesi filtrelenen envanteri PDF, XLSX veya CSV olarak dışa aktarır.
- **Yedekleme** veritabanını ve fotoğraf arşivini kapsar. Kişisel arşivde silinen kayıtların resimleri de kalır. Bekleyen telefon aktarımları yedeklenmez. ZIP şifrelenmez. Yalnızca kendi güvenilir yedeğinizi geri yükleyin. Önceki koleksiyon backups klasöründe korunur. Otomatik yedek seçilirse günün ilk açılışında yerel kopya alınır.

[Onaylı tasarım eskizi](docs/approved-interface-reference.png) · [Geliştirme notları](docs/ROADMAP.md)

Windows paketleme ve gerçek telefon bağlantısı henüz cihaz üzerinde doğrulanmadı.
