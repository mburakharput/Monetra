# Atlas veri paketleri

JSON kökünde `schema: 1` ve `countries`, `currencies`, `series`, `variants` listeleri bulunur. Kimlikler sabit metinlerdir. İthalat tek işlemde tamamlanır: geçersiz kayıt, bağlantı veya çakışma varsa hiçbiri kaydedilmez. Aynı içerikli tekrar içe aktarım güvenlidir; mevcut kimlik değiştirilmez.

- countries: id, name, iso2 (isteğe bağlı).
- currencies: id, name, code, symbol.
- series: id, country_id, currency_id, title, kind (banknote/coin), issuer, start_year, end_year, source_url, checked_on (ISO tarih), coverage (partial/complete), description.
- variants: id, series_id, denomination (pozitif ondalık metin), title, issue_date, legal_from, legal_until (son geçerli gün), exchange_until, status_evidence (current/withdrawn/unknown), source_url, checked_on, description, catalog_number.

Tarih bilinmiyorsa null kullanılır. Tarihsel kayıtların durumu, tarih ve kaynak beyanı dışında tahmin edilmez. Kontrol tarihi eski olan güncel durum beyanları yeniden doğrulama gerektirir. Kaynak URL'si içe aktarımda ağdan otomatik doğrulanmaz; kullanıcı güvenilir bir kaynaktan hazırlanmış paketi seçmelidir.

Başlangıçtaki 88 gruba ek olarak katalog paketlerini içe aktararak atlası doldurmak mümkündür. Gelecek veri sağlayıcıları kaynak lisanslarını ve görsel kullanım izinlerini ayrı ayrı denetlemelidir. Dünyanın bütün para geçmişini kapsadığı doğrulanmadan hiçbir seri veya ülke eksiksiz aktarılmış sayılmaz.

## Görsel ve ayrıntı paketi

Kök seviyesindeki isteğe bağlı `details` dizisi mevcut bir varyanta veya aynı pakette tanımlanan bir varyanta bilgi ekler. Her nesnede `variant_id`, `source_url` ve metin çiftlerinden oluşan `fields` bulunur. Ölçü, malzeme, baskı, renk, ön ve arka yüz açıklaması, darphane, metal, ağırlık, imza gibi bilgiler bu alanda gösterilir. `front` ve `back` ham Base64 PNG/JPEG/WebP içerebilir. Görsel varsa `license` ve `credit` zorunludur. Aktaran kişi izinleri doğrulamalıdır. Yalnızca katalog önizlemeleri saklanır. Aynı kimliğin yeni ayrıntı paketi önceki ayrıntıları değiştirir, kişisel fotoğraflara dokunmaz. Paket sınırı 30 MB.

## Dönemler ve kullanım türü

İsteğe bağlı periods dizisinde id, country_id, currency_id, start, end, successor_id, factor, subunit, source_url ve checked_on alanları bulunur. Tarihler YYYY-AA-GG biçimindedir. factor, bir sonraki birime eşit eski birim sayısıdır. Para biriminin adının değiştiği gün ile fiziksel banknotun son geçerlilik günü ayrı tutulur. variants içinde collectible true ise yalnızca koleksiyonluk kayıt açılır. Bu durumda yasal tedavül beyanı girilmez.

## Türkiye E1–E7

[TCMB Sanal Müze](https://sanalmuze.tcmb.gov.tr/wps/wcm/connect/sanalmuze/tr/main%2Bmenu/Emisyon%2BGruplari/emisyon%2Bgruplari/) ve her tertibin kendi TCMB kartı 22 Aralık 2026 tarihinde karşılaştırıldı. 114 tertibin 84'ünde zorunlu tedavül sonu belirtiliyor. Diğer 30 kayıtta değişim tarihinden hareketle son geçerli gün tahmin edilmez. Kayıtlar 2005 öncesi lira biriminde tutulur. 50 kuruşun nominal değeri 0,5 liradır.

11 kayıtta kaynak farkı bulundu. Tarihler farklıysa tekil kartın tarihi kullanılır ve iki değer de ayrıntılarda gösterilir. Ölçü çelişkisinde tek bir boyut seçilmez. Çekilme tarihi, zorunlu tedavül sonu ve zaman aşımı farklı olaylardır. Gruplardaki yıl aralığı ilk ve son tertibin ihraç yıllarını gösterir. Kaynak görselleri pakete dahil edilmez. Seri kapsamı kısmi kalır.

## 0.11.0 · Çevrimdışı katalog fotoğrafları

Azerbaycan 1000 AZM fotoğrafları Ilgar Rimazi, Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Banknotlar Azərbaycan Respublikasının Mərkəzi Bankı. JPEG dosyaları değiştirilmeden dağıtılır.

- 1993 [ön](https://commons.wikimedia.org/wiki/File:1000_manat_1993,_Azerbaijan_(obverse).jpg) ve [arka](https://commons.wikimedia.org/wiki/File:1000_manat_1993,_Azerbaijan_(reverse).jpg)
- 2001 [ön](https://commons.wikimedia.org/wiki/File:1000_manat_2001,_Azerbaijan_(obverse).jpg) ve [arka](https://commons.wikimedia.org/wiki/File:1000_manat_2001,_Azerbaijan_(reverse).jpg)

Katalog görselleri baskıya bağlıdır. Kişisel fotoğraf alanlarına veya telefon yedeğine kopyalanmaz.

## 0.15.0 · Görsel kapsamı

562 kaydın 179’u için iki yüz çevrimdışı bulunur. 382 kayıtta dış kaynağa giden bağlantılar vardır. Bunlar tarayıcıda açılır ve kaynak zamanla değişebilir. Bazı sayfalarda iki yüz aynı dosyadadır. Genel kupür gruplarındaki görsel, örnek bir baskıyı temsil eder. Euro madeni paralarında Almanya ulusal yüzü örnek alınmıştır.

Kaynak ve lisans bilgileri yüz bazında masaüstü ve telefon için aynı photos.json dosyasından gelir. Wikimedia Commons görselleri en fazla 1200 piksel WebP önizlemelerine dönüştürülmüştür. Her yüz kaynakta belirtilen lisansını korur. PD kamu malını, CC0 kamuya tahsisi ifade eder. ECB örnekleri [resmî 72 dpi SPECIMEN dosyalarıdır](https://www.ecb.europa.eu/euro/banknotes/images/html/index.en.html). Kaynak adresleri ve telif bilgileri monetra/assets/catalog altında bulunur.

23 yeni Numista bağlantısı örnek baskı sayfalarını açar. Birden fazla yılı kapsayan sayfalarda yıl ve tasarımı kontrol edin. Görseller pakete kopyalanmamıştır. Gürcistan 50 lari, Özbekistan 2.000 ve 10.000 som ile Yugoslavya 50 milyar dinar artık çevrimdışı görüntülenebilir.

### Görsel bağlantısı eksik kayıtlar

- Suriye · 5 SYP · 2026

### Çevrimiçi görüntüleme

Windows’ta Atlas ayrıntılarında ve Monetra Cep’te “Çevrimiçi görüntüle” seçeneği yalnızca seçilen kayıt için kaynak siteye bağlanır. 316 kayıtta iki ayrı görsel, 38 kayıtta tek dosya bağlantısı vardır. Uzak sunucular görüntülemeyi engelleyebilir. Bu durumda kaynak bağlantısını kullanın. Diğer 28 kaynak yalnızca tarayıcıda açılır.

Moldova 20 leyi ve Moğolistan 1, 5, 100, 500 ve 1.000 tögrög için iki yüzün küçük kaynak görselleri kayıpsız WebP olarak saklanır. Önizlemeler 337–442 piksel genişliğindedir.

### 0.15.0 · Kişisel fotoğraflar

Windows Atlas ayrıntılarında “Kendi fotoğraflarım” aynı katalog varyantına bağlı tek bir koleksiyon kaydını gösterir. İki yüzü bulunan kayıtlar önceliklidir. Görsele tıklayınca varsa orijinali açılır. Kişisel görseller Monetra Cep paketine aktarılmaz.

1, 5, 10 ve 50 kapik ile 1 ve 2 ruble için [Bank of Russia](https://cbr.ru/eng/about/) kaynaklı 155–229 piksel önizlemeler eklenmiştir. Kaynak bağlantıları photos.json içinde yüz başına saklanır. Bu içerikler ticari kullanım dışındadır ve uygulamanın kod lisansına dahil değildir.

### 0.16.0 · Büyütülmüş önizlemeler

17 kaydın 30 yüzü için küçük kaynak dosyaları korunarak ayrı WebP kopyaları üretildi. Uzun kenarı 550 pikselin altındaki uygun görseller en fazla dört kat büyütülür. Banknotlarda hedef 1.200, madeni paralarda 800 pikseldir. ECB örnekleri değişmeden kalır. Lanczos ölçekleme ve hafif keskinleştirme yeni ayrıntı üretmez. Kaynak ve görüntüleme boyutları yüz bazında gösterilir. Kaynak dosyalarından yeniden üretmek için proje kökünde `python scripts/catalog_previews.py` çalıştırılır.

Monetra Cep’te görsele dokunup 2× veya 4× seçin. Büyütülen görseli kaydırabilir, Sığdır ile başlangıç boyutuna dönebilirsiniz.

## Telif ve Görsel Lisans Politikası

Monetra, izinsiz veya telif hakkı belirsiz görselleri uygulama paketine **dahil etmez**:
1. **Çevrimdışı paketlenen görseller (`photos.json` — 214 arşiv / 428 yüz + 2 `PAIRS`):** Yalnızca açık lisanslı (`PD`, `CC0`, `CC BY 4.0`, `CC BY-SA 3.0/4.0`) veya ilgili merkez bankasının atıf/ticari kullanım dışı şartlarına uygun (`ECB`, `CBR`, `BOE`, `BOJ`) görsellerdir. Her yüz için `credit`, `license` ve `https://` kaynak adresi tutulur (`python scripts/audit_licenses.py` ile doğrulanır — **0 sorun**).
2. **Yeni eklenen 27 ülke ve 3 madeni para serisi (`references.json` — toplam 528 kayıt):** Telif izni tek tek doğrulanmadan pakete kopyalanmaz; yalnızca **resmî merkez bankası bağlantısı** veya isteğe bağlı (**opt-in**) çevrimiçi önizleme olarak sunulur.
3. **Kişisel fotoğraflar:** Kullanıcının kendi çektiği ön/arka yüz fotoğrafları yalnızca yerel profil klasöründe saklanır, katalog verisine karıştırılmaz ve dışarı gönderilmez.
