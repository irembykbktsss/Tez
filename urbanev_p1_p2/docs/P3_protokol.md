# P3 sınırlı pilot deney protokolü

29 Kasım 2026. Bu protokol, değerlendirme dönemi P3 sonuçları hesaplanmadan önce yazılmıştır. Amaç, sınırlı hızlı onarım kaynağı altında zamansal çözünürlüğün hangi koşullarda karar kalitesini etkilediğini incelemektir. Beş dakikalık yöntemin üstünlüğü bir başarı koşulu değildir. Bu çalışma danışmanın onayladığı sınırlı P3 kapsamındadır; tam P4–P5 çalışması değildir.

## Veri ve seçim sınırı

Ana ağ, mevcut 30 istasyon ve 432 adet 7 kW AC cihazdan oluşur. Eğitim 10–23 Aralık 2022; değerlendirme 24 Aralık 2022–6 Ocak 2023'tür. Kayıt saatleri Shenzhen yerel saat etiketi olarak kullanılır. `[t,t+5 dakika)` kabulü korunur; bunun kaynaktan doğrulanmış bir zaman etiketi yorumu olduğu ileri sürülmez. Ham dosyalar, P1 kalite kuralları ve SHA-256 kontrolleri korunur. Eksik kayıt sıfıra çevrilmez; beklenen ızgara eksikse deney durur.

İstasyon seçimleri yalnız eğitim verisinden hesaplanır ve değerlendirme verisi yüklenmeden `selection_frozen.json` dosyasına yazılır. Teste bakarak parametre, dönem, başlangıç saati veya istasyon seçimi değiştirilmez. Ana analiz 1063, 1068 ve 1088 istasyonlarını içerir. Önceden belirtilen duyarlılık analizinde bu üç istasyon hem arızalanabilir istasyonlardan hem alternatif kapasite ağından çıkarılır. Diğer 27 istasyon ve tarihler aynıdır.

`duration`, durum kayıtlarından türetilmiş cihaz-saat göstergesidir. Gerçek istenen enerji, kullanıcı sayısı, arıza veya onarım ölçümü değildir. `idle × 5/60`, aynı aralıkta aktarım için ayrılabilecek kapasitenin vekilidir. `busy` aktif şarj süresiyle özdeş sayılmaz.

## Sabit parametreler ve senaryolar

Normal onarım 120, hızlı onarım 30 dakikadır. Her yöntemde üç istasyona öncelik verilir. Aynı anda yalnız bir istasyon arızalanır. Alternatifler 1, 2 veya 3 km büyük daire mesafesi içinde kalan diğer örneklem istasyonlarıdır. Bu geometrik mesafe gerçek yolculuk süresi değildir. Aktarılabilen boş kapasite payı rho = 0, 0.5 veya 1'dir. Ana koşul 30 istasyon, 2 km ve rho = 1'dir.

Her 18 ağ koşulu (2 örneklem × 3 mesafe × 3 kapasite payı) üç kesinti başlangıcı varsayımıyla çalıştırılır:

- Bütün geçerli beş dakikalık başlangıçlar eşit ağırlıklı.
- Her gün 08.00 dahil–10.00 hariç başlangıçlar eşit ağırlıklı.
- Her gün 17.00 dahil–19.00 hariç başlangıçlar eşit ağırlıklı.

Saat aralıkları veri sonuçlarına bakılmadan belirlenmiştir; gerçek arıza dağılımı veya doğrulanmış yoğun saat olarak sunulmaz. Toplam 54 koşul vardır. Her koşulda altı yöntem aynı olay listesini kullanır. Başlangıçlar, 120 dakikalık pencerenin tamamının kendi eğitim veya değerlendirme dönemi içinde kalması koşuluyla oluşturulur. Gece yarısını aşan gerçek kayıtlar kullanılabilir; dönem sonu başa sarılmaz. Tek bir gerçekleşmiş kesinti varsayılır; sayılan olaylar birbirine alternatif karşı-olgusal senaryolardır.

## Öncelik skoru ve referanslar

Beş dakikalık hizmet `x[i,t] = duration[i,t]`, boş kapasite `a[i,t] = idle[i,t]/12` olsun. Günlük ve saatlik verilerde blok toplamı blok içindeki beş dakikalık aralıklara eşit dağıtılır; toplamlar değişmez. Hem hizmet hem alternatif kapasite aynı çözünürlükte temsil edilir.

Tek istasyon kesintisinde kalan hizmet açığı:

`e_r[i,t] = max(0, x_r[i,t] - rho × sum(a_r[j,t], j in N_R(i)))`.

Her alternatifin kapasitesi bir olayda bir kez sayılır. Aktarım aynı aralıkta ve bölünebilir hizmet olarak modellenir. Kullanım başka zamana ertelenmez. Kuyruk, ekip rotası, araç güzergâhı ve eşzamanlı çoklu arıza modellenmez.

`L_r(i,s,tau) = sum(e_r[i,t], t in [s,s+tau))`.

`S_r(i) = mean_s[L_r(i,s,120) - L_r(i,s,30)]`.

Skor yalnız kesintiden sonraki 30–120. dakikalardaki önlenebilir kaybı içerir. İlk 30 dakika kaybı korunur. Eğitim başlangıçları aynı rejim içinde bütün yöntemler için aynıdır. En yüksek üç skor seçilir. Eşitlik 10 ondalıkta küçük istasyon kimliğiyle çözülür. İstasyonların arıza olasılıkları eşit varsayılır. Her koşul için seçim bir kez yapılır; test sırasında güncellenmez.

Altı yöntem: günlük skor, saatlik skor, beş dakikalık skor, eğitimde toplam hizmet, statik cihaz sayısı ve sabit rastgele seçim. Rastgele yöntem bütün 30 istasyonun `numpy.default_rng(20261129)` ile tek permütasyonunu kullanır. 27 istasyon duyarlılığında dışlanan kimlikler bu listeden çıkarılır. Rastgele sıralama koşullar arasında yeniden çekilmez ve en iyi tohum aranmaz.

## Ortak değerlendirme ve birimler

Seçilen listelerin hepsi aynı özgün beş dakikalık test hizmeti ve boş kapasitesiyle değerlendirilir. Seçili istasyonun onarımı 30, diğerlerininki 120 dakikadır. Referans durum hiçbir istasyonun hızlı onarım önceliği almaması, yani bütün onarımların 120 dakika sürmesidir. Alternatif aktarım kuralı referans ve yöntemlerde aynıdır.

Raporlanan değerler:

- Seçilen üç istasyon ve eğitim skorları.
- Bütün senaryolardaki önlenen hizmet kaybı toplamı (cihaz-saat).
- Tek bir eşit olasılıklı kesinti senaryosu başına beklenen önlenen kayıp (toplam / senaryo sayısı).
- İyileşme oranı (önlenen toplam / hızlı onarım olmayan referans toplamı).

Senaryo toplamları, örtüşen alternatif olayların muhasebe toplamıdır; 14 günde gerçekten kaybedilen veya korunan fiziksel hizmet değildir. Referans kayıp sıfırsa iyileşme oranı tanımsız bırakılır. 30/27 karşılaştırmasında olay sayısı değiştiği için hem senaryo başına değer hem ortak 27 arızalanan istasyondaki eşlenmiş toplamlar verilir. Bu kontrol gerçek istasyon durumunu teşhis etmez.

## Negatif kontroller ve sınır etkisi

Aktarım yokken ve bütün döngüsel başlangıçlar eşit ağırlıklıyken her hizmet aralığı tam 18 kez sayılır. Bu durumda skor `18 × toplam hizmet / aralık sayısı` olur. Toplulaştırma toplamı koruduğundan üç çözünürlük aynı skor ve sıralamayı vermelidir. Döngüsel kapatma yalnız cebirsel negatif kontrolde kullanılır; gerçek pilot olayları başa sarılmaz.

Sonlu ve başa sarılmayan 14 günlük pencerede her aralık aynı sayıda olayda yer almaz. Gerçek başlangıçların kapsama ağırlıkları `w[t]` hesaplanır. Aktarımsız sonlu skor `sum(w[t] × x_r[t]) / başlangıç sayısı` ile bağımsız olarak doğrulanır. Çözünürlük farkı, `sum(w[t] × (x_r[t]-x_5[t])) / başlangıç sayısı` ile açıklanmalıdır. Bu fark veri ayrıntısının genel yararı olarak sunulmaz. rho = 0 iken mesafe değişiminin sonucu değiştirmediği de kontrol edilir.

Kısa yoğunluklar için yalnız eğitimde saat içi yoğunlaşma ve toplulaştırmanın hizmet profiline etkisi hesaplanır. rho ve başlangıç saati karşılaştırmaları, eşzamanlı alternatif kapasite ile kesinti zamanının etkisini ayrı koşullarda gösterir. Bu inceleme nedensel saha kanıtı değildir.

## Belirsizlik ve yorum sınırı

Örtüşen beş dakikalık pencereler bağımsız deney tekrarları sayılmaz. Sonuçlar önce kesinti başlangıç gününe göre toplanır. İki günlük ardışık bloklardan oluşan yedi blok için eşlenmiş blok bootstrap uygulanır (tohum 20261130, 5000 tekrar). Yöntem farklarının yüzde puan ve senaryo başına cihaz-saat aralıkları keşif amaçlı verilir. Yedi blokla elde edilen aralıklar genel üstünlük veya eşdeğerlik ispatı değildir. Günlerin bağımsızlığı garanti edilmez. Değerlendirme dönemi yılbaşı tatilini içerir; sonuçlar tüm yıla genellenmez.

## Tekrar üretme ve teslim

`config/p3_pilot.json` bütün sabitleri içerir. Ham dosyaların doğrulaması, protokol ve yapılandırma hash değerleri, tohumlar, dışlamalar, seçilen istasyonlar, günlük sonuçlar, negatif kontroller ve çalışma ortamı kaydedilir. `python run.py` mevcut P1–P2 ve 14 kontrol testini korur. `python run_p3.py` sınırlı P3'ü ayrı çalıştırır. GitHub Actions dosyası depo kökünde yer alır; gerçek başarılı Actions bağlantısı ve commit ancak GitHub çalışması tamamlanınca raporlanır.
