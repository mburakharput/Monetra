# Atlas veri paketleri

JSON kökünde `schema: 1` ve `countries`, `currencies`, `series`, `variants` listeleri bulunur. Kimlikler sabit metinlerdir. İthalat tek işlemde tamamlanır: geçersiz kayıt, bağlantı veya çakışma varsa hiçbiri kaydedilmez. Aynı içerikli tekrar içe aktarım güvenlidir; mevcut kimlik değiştirilmez.

- countries: id, name, iso2 (isteğe bağlı).
- currencies: id, name, code, symbol.
- series: id, country_id, currency_id, title, kind (banknote/coin), issuer, start_year, end_year, source_url, checked_on (ISO tarih), coverage (partial/complete), description.
- variants: id, series_id, denomination (pozitif ondalık metin), title, issue_date, legal_from, legal_until (son geçerli gün), exchange_until, status_evidence (current/withdrawn/unknown), source_url, checked_on, description, catalog_number.

Tarih bilinmiyorsa null kullanılır. Tarihsel kayıtların durumu, tarih ve kaynak beyanı dışında tahmin edilmez. Kontrol tarihi eski olan güncel durum beyanları yeniden doğrulama gerektirir. Kaynak URL'si içe aktarımda ağdan otomatik doğrulanmaz; kullanıcı güvenilir bir kaynaktan hazırlanmış paketi seçmelidir.

Başlangıçtaki altı gruba ek olarak katalog paketlerini içe aktararak atlası doldurmak mümkündür. Gelecek veri sağlayıcıları kaynak lisanslarını ve görsel kullanım izinlerini ayrı ayrı denetlemelidir. Dünyanın bütün para geçmişini kapsadığı doğrulanmadan hiçbir seri veya ülke eksiksiz aktarılmış sayılmaz.
