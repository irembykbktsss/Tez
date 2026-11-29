# P3 sınırlı pilot sonuç raporu

29 Kasım 2026  |  Eğitim 10–23 Aralık 2022  |  Değerlendirme 24 Aralık 2022–6 Ocak 2023

Pilot, zamansal çözünürlüğün katkısının koşula bağlı olduğunu göstermektedir. Aktarım olmayan ve başlangıçların eşit ağırlıklı olduğu koşulda üç çözünürlük aynı istasyonları seçmiştir. Eşzamanlı alternatif kapasite hesaba katıldığında bazı koşullarda 5 dakikalık veri daha yüksek hizmet kazanımı sağlamıştır. Bununla birlikte ana senaryodaki büyük farkın bir bölümü eşit skorların çözülme kuralına bağlıdır.

## Kapsam ve teslim durumu

30 istasyon, üç hızlı onarım önceliği, 120/30 dakikalık onarım, 1/2/3 km mesafe ve ρ = 0/0,5/1 aktarım payı kullanılmıştır. Üç başlangıç rejimi ve sıfır süreli üç istasyonu dışlayan ek örneklemle 54 koşul, altı yöntem için çalıştırılmıştır. Bu koşullar bağımsız istatistiksel tekrar değildir. P4–P5 kapsamı genişletilmemiştir.

P1–P2 yeniden üretimi ve sınırlı P3, GitHub'daki `9fcb05fd649234d5d0014ea357defdc27781cc4d` commit'i için başarıyla doğrulanmıştır. Kök iş akışı doğru konumdadır ve eski alt klasör iş akışı kaldırılmıştır. [Başarılı GitHub Actions çalışmasında](https://github.com/irembykbktsss/Tez/actions/runs/46308640370) hem `p1-p2` hem `p3` işi tamamlanmış; toplam 28 kontrol testi ile 20 referans dosyası karşılaştırması başarılı olmuştur. `p1-p2-evidence` ve `p3-evidence` sonuç arşivleri oluşturulmuştur. Protokol, seçilen istasyon listeleri ve sonuç dosyaları depoda bulunmaktadır.

## Ana koşuldaki sonuçlar

Ana koşul 30 istasyon, 2 km, ρ = 1 ve bütün geçerli başlangıçların eşit ağırlıklı olmasıdır. 4.009 başlangıç × 30 istasyon = 120.270 alternatif senaryo vardır. Hızlı onarımsız referans kayıp toplamı 7.136,50 cihaz-saattir.

| Yöntem | Seçilen istasyonlar | Önlenen toplam¹ | Kesinti başına¹ | İyileşme |
| --- | --- | --- | --- | --- |
| Günlük | 1001, 1002, 1003 | 0,00 | 0,00000 | %0,00 |
| Saatlik | 1001, 1002, 1003 | 0,00 | 0,00000 | %0,00 |
| 5 dakikalık | 1035, 1014, 1001 | 5.350,50 | 0,04449 | %74,97 |
| Toplam kullanım | 1037, 1035, 1022 | 4.024,50 | 0,03346 | %56,39 |
| Cihaz sayısı | 1037, 1035, 1013 | 4.024,50 | 0,03346 | %56,39 |
| Sabit rastgele | 1060, 1003, 1088 | 0,00 | 0,00000 | %0,00 |

¹ Birim cihaz-saattir. “Toplam”, birbirine alternatif senaryoların muhasebe toplamıdır; 14 gün boyunca gerçekten korunmuş hizmet değildir. Kesinti başına değer bu toplamın senaryo sayısına bölümüdür. İyileşme aynı koşulun hızlı onarımsız referansına göredir.

Günlük ve saatlik modelde bütün eğitim skorları sıfırdır. Bu nedenle ilk üç kimlik seçilmiştir. 5 dakikalık modelde yalnız iki istasyonun skoru pozitiftir. Ana tablodaki %0–%74,97 farkı, tek başına çözünürlüğün saf etkisi olarak yorumlanamaz.

## Koşullar değiştiğinde elde edilen sonuçlar

Aşağıdaki oranlar ana 30 istasyon ve tüm saatler rejimi içindir. Her satırda bütün yöntemler aynı referans kayıp ve aynı kesinti listesiyle karşılaştırılmıştır.

| Mesafe km | Aktarım ρ | Günlük | Saatlik | 5 dakika | 5 dk eksi saatlik puan |
| --- | --- | --- | --- | --- | --- |
| 1 | 0,0 | %35,23 | %35,23 | %35,23 | 0,00 |
| 1 | 0,5 | %54,29 | %54,29 | %54,29 | 0,00 |
| 1 | 1,0 | %58,72 | %58,72 | %58,72 | 0,00 |
| 2 | 0,0 | %35,23 | %35,23 | %35,23 | 0,00 |
| 2 | 0,5 | %68,58 | %68,58 | %75,04 | 6,47 |
| 2 | 1,0 | %0,00 | %0,00 | %74,97 | 74,97 |
| 3 | 0,0 | %35,23 | %35,23 | %35,23 | 0,00 |
| 3 | 0,5 | %68,58 | %68,58 | %75,04 | 6,47 |
| 3 | 1,0 | %0,00 | %0,00 | %74,97 | 74,97 |

2 km ve ρ = 0,5 koşulunda 5 dakikalık yöntemin iyileşmesi %75,04, günlük ve saatlik yöntemlerin %68,58’dir. Aradaki 6,47 yüzde puan farkın iki günlük bloklarla elde edilen keşif amaçlı %95 aralığı 4,52–8,95 puandır. Bu sonuç, varsayılan aktarım modeline ve kısa değerlendirme dönemine bağlıdır.

## Kesinti başlangıç saatinin etkisi

| 2 km ve aktarım yok | Günlük | Saatlik | 5 dakika |
| --- | --- | --- | --- |
| Bütün geçerli saatler | %35,23 | %35,23 | %35,23 |
| 08.00–10.00 | %32,80 | %31,16 | %31,16 |
| 17.00–19.00 | %36,06 | %36,06 | %36,06 |

08.00–10.00 koşulunda günlük seçim %32,80, saatlik ve 5 dakikalık seçim %31,16 iyileşme sağlamıştır. Dolayısıyla daha ayrıntılı verinin her koşulda daha iyi sonuç vermesi gözlenmemiştir. Saat dilimleri önceden belirlenmiş senaryo varsayımlarıdır; ölçülmüş arıza sıklıkları değildir.

Toplam 54 koşulun 30’unda saatlik ve 5 dakikalık yöntem aynı performansı vermiştir. Bu sayı yalnız betimleyicidir; koşulların çoğu aynı kayıtları paylaştığından bağımsız kanıt sayısı olarak kullanılamaz.

## Eşit skor kuralı için ek inceleme

İlk sonuçlar görüldükten sonra tek bir ek kontrol uygulanmıştır: eşit skorda eğitim dönemi toplam kullanımı yüksek olan istasyon öne alınmıştır. Test değerleri seçimde kullanılmamış, ana sonuçlar değiştirilmemiştir. Bu kontrol sonradan eklenmiştir ve doğrulayıcı analiz sayılmamıştır.

| Ek eşitlik kuralı | Seçilen istasyonlar | Önlenen toplam¹ | İyileşme |
| --- | --- | --- | --- |
| Günlük | 1037, 1035, 1022 | 4.024,50 | %56,39 |
| Saatlik | 1037, 1035, 1022 | 4.024,50 | %56,39 |
| 5 dakikalık | 1035, 1014, 1037 | 5.350,50 | %74,97 |

Bu ek kuralda ana koşulun günlük/saatlik iyileşmesi %56,39’a yükselmiş; 5 dakikalık iyileşmesi %74,97 kalmıştır. Aradaki fark 18,58 yüzde puandır. Böylece ana farkın bir bölümünün keyfî kimlik sırasından kaynaklandığı görülmektedir. Sonuç, “ince veri daima gereklidir” şeklinde genellenemez.

## Sıfır süreli istasyonların duyarlılığı

1063, 1068 ve 1088 ana analizde korunmuştur. Ek analizde bu istasyonlar hem arızalanabilir örneklemden hem alternatif kapasite ağından çıkarılmıştır. Ortak 27 istasyonun aynı kesintileri karşılaştırıldığında rastgele olmayan bütün yöntemlerin önlenen kayıp toplamı değişmemiştir. Rastgele seçimde 1088 yerine 1052 girdiği için bazı koşullar değişmiştir; bu, seçilen listenin değişimidir.

Bu kontrol, sıfır sürenin gerçek kullanılmama mı yoksa veri yorumundan mı kaynaklandığını belirlemez. 30 ve 27 istasyon için olay sayısı farklıdır; yalnız senaryo başına oran değişimini veri kalitesi etkisi saymak doğru değildir.

## Negatif kontroller

| Kontrol | Gözlenen sonuç |
| --- | --- |
| Aktarımsız döngüsel eşit başlangıç | Üç çözünürlükte skor ve tam sıralama eşit; en büyük hata 3,57 × 10⁻¹³ |
| Gerçek sonlu dönem sınırı | Tam sıralama aynı; skor farkı en çok 0,03690 cihaz-saat. Fark, pencere kapsama ağırlıklarıyla açıklanıyor. |
| Sınır etkisi denklemi | En büyük doğrulama hatası 3,96 × 10⁻¹³; tolerans 10⁻⁹ cihaz-saat |
| ρ sıfırken mesafe değişimi | 1, 2 ve 3 km sonuçları değişmiyor |

Döngüsel kapatma yalnız negatif kontroldedir. Ampirik değerlendirmede dönem sonu başa sarılmamıştır. Örtüşen 5 dakikalık başlangıçlar bağımsız tekrar kabul edilmemiştir.

## Yeniden üretilebilirlik ve danışman maddeleri

| İstenen çıktı | Durum ve kanıt |
| --- | --- |
| P1 verisi ve üç sıfır süreli istasyon | Mevcut 30 istasyon korunarak P1–P2 yeniden çalıştırıldı. Ayrı 27 istasyon duyarlılığı kaydedildi. |
| Matematiksel model ve negatif kontrol | Önlenebilir 30–120 dakika kaybı, kapasite sınırı ve sınır etkisi tanımlandı; kontroller geçti. |
| GitHub Actions klasör düzeltmesi | Tamamlandı. Kök `.github/workflows/reproduce.yml` kullanılıyor; iki iş de `urbanev_p1_p2` içinde çalışıyor. Eski iç iş akışı kaldırıldı. |
| Gerçek GitHub çalışma bağlantısı | [Çalışma 46308640370](https://github.com/irembykbktsss/Tez/actions/runs/46308640370) başarılı; commit `9fcb05fd649234d5d0014ea357defdc27781cc4d`. |
| Kısa protokol ve sınırlı pilot | Parametreler, tohumlar, dışlamalar ve seçim listeleri kaydedildi. 54 koşul × 6 yöntem çalıştırıldı. |
| Temel karşılaştırmalar ve rapor | Toplam kullanım, cihaz sayısı ve sabit rastgele referanslar; gün bloklu karşılaştırmalar ve Excel sunuldu. |

Önceden üretilmiş çıktılar bulunmayan ayrı bir klasörde dört komut tamamlanmıştır: run.py, verify_reference.py p1p2, run_p3.py ve verify_reference.py p3. P1–P2’nin 14 testi ile P3’ün 14 ek testi başarılıdır. Her aşamanın 10 referans dosyası yeniden hesaplanan çıktılarla eşleşmiştir. Yerel doğrulamaya ek olarak, yukarıda bağlantısı verilen GitHub Actions çalışması da aynı yeniden üretim adımlarını başarıyla tamamlamıştır.

Önceki Linux doğrulamasına ek olarak, GitHub'a yüklenen P3 çalışma kaydı Windows 11 / Python 3.12.10 ortamını göstermektedir. GitHub'dan indirilen güncel kod, üretilmiş çıktılar silinerek ayrı bir Linux klasöründe yeniden çalıştırılmıştır. P1–P2'nin 14 testi, P3'ün 14 testi ve toplam 20 referans dosyası karşılaştırması başarılıdır. Ortam bilgileri ve satır sonları işletim sistemleri arasında farklı olabilir; bilimsel sonuçların eşleşmesi ayrı doğrulanmıştır.

## Sonuçların sınırları ve sonraki karar

duration gerçek kullanıcı enerji ihtiyacını değil, türetilmiş hizmeti gösterir. Gerçek arıza olasılığı, onarım süresi, kullanıcı tercihi ve alternatif istasyona gidiş süresi gözlenmemiştir. 120/30 dakika, eşit kesinti ağırlıkları, kapasite payı ve anlık aktarım pilot varsayımlarıdır. Zaman etiketinin aralık başlangıcı olduğu kabul edilmiştir.

30 istasyonluk alt ağ, çevredeki bütün gerçek alternatifleri içermez. Değerlendirme 14 gün ve yılbaşı tatiliyle sınırlıdır. Yedi iki günlük bloktan elde edilen aralıklar model belirsizliğini kapsamaz; çoklu karşılaştırma düzeltmesi veya eşdeğerlik testi yapılmamıştır.

Öneri, tez katkısını “5 dakikalık veri her zaman daha iyidir” iddiasına dayandırmamaktır. Bu pilot, aktarım kapasitesinin eşzamanlılığı ve kesinti saatinin çözünürlük ihtiyacını değiştirebildiğine ilişkin sınırlı kanıt sunmaktadır. Eşit skor kuralının etkisi ayrıca önemlidir. P4–P5 kapsamı, bu bulgular ve uzak yeniden üretim kaydı danışman tarafından değerlendirildikten sonra belirlenmelidir.

Veri: UrbanEV, https://doi.org/10.5061/dryad.np5hqc04z. Depo: https://github.com/irembykbktsss/Tez. GitHub Actions üzerinde doğrulanan P3 commit'i `9fcb05fd649234d5d0014ea357defdc27781cc4d`'dir; başarılı çalışma kimliği `46308640370`'dir. Sayısal kaynaklar outputs/p3 altındaki CSV ve JSON dosyalarıdır.
