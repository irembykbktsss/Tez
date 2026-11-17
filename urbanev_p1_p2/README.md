# UrbanEV P1 ve P2 pilot çalışması

16 Kasım 2026. Pilot çalışma **10 Aralık 2022–6 Ocak 2023** kayıtlarını kapsamaktadır. Bu paket yalnız P1 veri doğrulaması, P2 matematiksel tanımı ve kontrol testlerini içerir. P3–P5 kesinti/onarım performans deneyleri çalıştırılmaz.

## İncelenen dönem ve örneklem

- Eğitim: 10–23 Aralık 2022, 14 tam gün.
- Ayrılmış değerlendirme: 24 Aralık 2022–6 Ocak 2023, 14 tam gün.
- Örneklem 30 istasyon ve 432 cihaz içerir. Bütün cihazlar 7 kW AC'dir.
- İstasyonlar, statik dosyaları eşleşen 1.085 aday arasından 1001 istasyonuna geometrik olarak en yakın 30 aday olarak seçilmiştir. Kullanım miktarı bu seçimin ölçütü değildir.

Dönem, 30 istasyonun tamamında veri kalite koşullarını sağlayan 14 tam eğitim günü ve sonraki 14 tam değerlendirme günü bulunması esas alınarak seçilmiştir. Yöntem performansı veya öncelik listeleri bu kararda kullanılmamıştır. Bu pencerenin bütün yılı veya bugünkü Shenzhen ağını temsil ettiği ileri sürülmez.

## P1 sonuçları ve kurallar

Beklenen 241.920 zaman damgasının tamamı mevcuttur. Temel alan boşluğu, yinelenen zaman damgası, 5 dakika ızgarası dışında kayıt veya uygulanan diğer sayısal kontrollerde uygunsuzluk görülmemiştir. 840 istasyon-günün tamamı geçerlidir. Tarih ve istasyon dışlanmamıştır. Eğitim panelinde 120.960 kayıt vardır.

Bir gün için 288 benzersiz kayıt, sonlu temel alanlar, negatif/kesirli olmayan cihaz sayıları, busy+idle ile statik cihaz sayısının eşitliği, cihaz alt türlerinin uyumu, fiziksel süre sınırları, 7 kW enerji-süre ilişkisi ve hizmet ile boş kapasitenin toplam cihaz-zaman bütçesini aşmaması kontrol edilir. İstasyonun eğitimde en az 10 geçerli günü bulunması koşulu uygulanır. Ortak gün kuralı bütün yöntemler için aynıdır. Değer doldurma, kırpma, otomatik sıfıra çevirme veya kayıt silerek toplamı düzeltme yapılmaz.

Değerlendirme döneminin verileri kalite kontrolünden geçirilmiştir; öncelik seçimi ve performans hesabında kullanılmamıştır. Sonraki aşamada seçim yalnız eğitim verisinden yapılmalıdır.

### Sıfır süreli kayıtların yorumu

1063, 1068 ve 1088 numaralı istasyonlarda duration bütün 28 gün boyunca kayıtlı sıfırdır. 1068 ve 1088'de 8.064 aralığın tamamında busy pozitiftir. Bu bilgi boş gözlem değildir; ancak gerçek talep yokluğu, aktif şarj veya cihazların çalışır durumda olduğu sonucunu vermez. Durum kaydının saha nedeni doğrulanmamıştır. İstasyonlar düşük kullanım nedeniyle örneklemden çıkarılmamıştır. Ayrıntılar `outputs/observation_flags.csv` dosyasındadır.

## Yeniden üretme

Python 3.12 ile paketin kök dizininde:

```bash
python -m venv .venv
```

Windows'ta `.venv\Scripts\activate`, Linux/macOS'ta `source .venv/bin/activate` ile ortam etkinleştirildikten sonra:

```bash
python -m pip install -r requirements.txt
python run.py
```

`run.py` veri örneklerinin SHA-256 değerlerini doğrular, P1/P2 sonuçlarını yeniden üretir ve 14 kontrol testini çalıştırır. Veri pakete dahildir; yeniden indirmek gerekmez. Yerel yeniden üretme başarılıdır. GitHub deposu belirtilmediğinden yükleme yapılmamıştır. `.github/workflows/reproduce.yml` aktarım sonrasında aynı komutları çalıştırmak için hazırdır; GitHub Actions çalışması henüz doğrulanmamıştır.

## VS Code ile Windows üzerinde çalıştırma

Python 3.12 kurulu olmalıdır. ZIP dosyasını çıkardıktan sonra VS Code ile `run.py` ve `requirements.txt` dosyalarının bulunduğu `urbanev_p1_p2` klasörünü açın. Terminal türü PowerShell iken komutları sırayla çalıştırın:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python.exe run.py
```

Bu komutlar sanal ortamı etkinleştirmeden doğrudan ortamın Python yorumlayıcısını kullanır. İlk paket kurulumu internet bağlantısı gerektirir; normal analizde veri pakete dahil olduğu için yeniden veri indirilmez. Python eklentisi ile editörden çalıştırılacaksa `Python: Select Interpreter` komutundan `.venv` ortamı seçilmelidir. Asıl giriş dosyası `run.py` dosyasıdır.

Başarılı çalışmada 14 test için `OK` ve `P1 and P2 reproduced. P3-P5 are not run by this package.` mesajı görülür. Hesaplanan CSV/JSON dosyaları `outputs/` altında oluşur. Word ve Excel belgeleri bu komutla yeniden oluşturulmaz; rapordaki sayısal sonuçların kaynakları üretilir.

Python 3.12.14, numpy 2.3.5 ve pandas 2.2.3 ile Linux üzerinde paketin ayrı kopyasında, hesaplama çıktıları bulunmadan `run.py` çalıştırılmıştır. 14 test geçmiş; yeniden üretilen 10 CSV/JSON hesaplama dosyası teslim edilen karşılıklarıyla eşleşmiştir. Ortama ve test süresine göre değişen günlük ve ortam bilgisi dosyaları birebir eşleşme kapsamına alınmamıştır.

Paylaşılan Windows çalıştırma kayıtları da incelenmiştir: Windows 11, Python 3.12.10, pandas 2.2.3 ve numpy 2.3.5 ortamında 14 test başarıyla tamamlanmıştır. Günlükteki P1 ve P2 özetlerinin bütün alanları referans sonuçlarla eşleşmektedir. Windows doğrulaması bu günlük ve ortam dosyasına dayanır; Windows üzerinde üretilen bütün CSV dosyalarının ayrı ayrı karşılaştırıldığı anlamına gelmez. Kanıt dosyaları `verification/windows/run_log.txt`, `verification/windows/environment.json` ve karşılaştırma özeti `verification/windows/summary_check.json` içindedir. Bu kayıtlar yerel Windows çalıştırmasına aittir; GitHub üzerinde çalıştırma doğrulaması henüz yapılmamıştır.

## GitHub üzerinden yeniden üretilebilirlik

Depo kökünde `run.py`, `requirements.txt`, `src/`, `tests/`, `data/`, `README.md`, `.gitattributes` ve `.github/workflows/reproduce.yml` bulunmalıdır. ZIP dosyasını tek başına yüklemek yerine proje içeriği yüklenmelidir. `.github` klasörü fazladan bir üst proje klasörünün altında bırakılmamalıdır.

İş akışı push, pull request veya elle başlatma ile Python 3.12 ortamını kurup `python run.py` çalıştıracak biçimde hazırlanmıştır. Paket henüz bir GitHub deposuna yüklenmemiştir ve GitHub Actions üzerinde başarılı çalıştırma kaydı bulunmamaktadır. GitHub üzerinden yeniden üretilebilirlik koşulunun tamamlanması için depo bağlantısı, kullanılan commit ve başarılı iş akışı çalışması paylaşılmalıdır. Depo indirildikten sonra yukarıdaki komutlar yerel olarak da kullanılabilir.

`.gitattributes`, CSV dosyalarında otomatik satır sonu dönüşümünü kapatır. Böylece Git'in Windows/Linux satır sonu dönüşümü, kaynak dosyalarının SHA-256 kontrolünü değiştirmez. Veri dosyaları yeniden kaydedilerek veya Excel'den dışa aktarılarak değiştirilmemelidir; değişiklik yapılırsa doğrulama bunu bildirir.

### Parametrelerin bulunduğu yerler

| Bilgi veya parametre | Dosya | Bu aşamadaki kullanım |
| --- | --- | --- |
| Kaynak, pilot tarihleri, istasyon listesi ve veri özet değerleri | `data/metadata/manifest.json`, `pilot_stations.csv` | Kaynak takibi ve örneklem tanımı |
| Veri edinimi, 30 istasyonun seçim kuralı ve tarih aralığı | `fetch_data.py` | İsteğe bağlı kaynak indirme ve hazırlama |
| Eğitim/test sınırları ve en az 10 geçerli eğitim günü koşulu | `src/validate_p1.py` | P1 doğrulaması ve eğitim paneli |
| Eğitim dönemi sınır kontrolü | `src/control_p2.py` | Test verisinin P2 toplam kontrolüne karışmasını önleme |
| 5, 60 ve 1440 dakikalık temsil; 120/30 dakikalık onarım; kapasite payı | `src/model.py`, `tests/test_model.py` | Matematiksel işlevler ve küçük kontrol testleri |
| k=3, 2 km komşuluk ve kapasite payı 1 | README ve Word raporu | P3–P5 için öneri; henüz gerçek veri deneyini çalıştıran ayarlar değil |

Bu paket, tanımlanmış P1–P2 pilotunu aynı girdilerle yeniden üretir. Farklı istasyon veya tarih aralığı için tek bir genel ayar dosyası henüz yoktur; ilgili kod, metadata ve kontrollerin birlikte güncellenmesi gerekir. Tam parametrik P3–P5 deney altyapısı bu paketin kapsamına dahil değildir. `outputs/static_selection_audit.csv` veri edinim adımının kaydıdır; normal `run.py` çalışması ağ erişimi yaparak istasyon seçimini tekrarlamaz.

VS Code ortam yönetimi: https://code.visualstudio.com/docs/python/environments
Python sanal ortam açıklaması: https://docs.python.org/3.12/library/venv.html

## Kaynak ve dosyalar

Kaynak: UrbanEV, https://doi.org/10.5061/dryad.np5hqc04z ; yazar deposu: https://github.com/IntelligentSystemsLab/UrbanEV . Yazar arşivinden yalnız seçili istasyon üyeleri alınmış, CRC32/boyut ve tam dosya SHA-256 kontrolleri yapılmıştır. İncelenen dönemin kayıtları, doğrulanmış ham dosyalardan değerler değiştirilmeden çıkarılmıştır. `data/raw/` 28 günlük dönemi ve iki komşu sınır kaydını içerir. Sınır kayıtları eğitim veya değerlendirme toplamına dahil edilmez.

`fetch_data.py` isteğe bağlı olarak aynı tarih kapsamını yazar arşivinden yeniden çıkarır. Kaynak değişmişse manifest ve istasyon listesi önceki sürümle karşılaştırılmalıdır. Normal yeniden üretmede bu komutu çalıştırmak gerekmez.

- `data/metadata/manifest.json`: incelenen tarihler, kaynak ve örnek hash değerleri, dönem seçim ölçütü.
- `outputs/static_selection_audit.csv`: ilk coğrafi adaylık ve örneklem gerekçeleri.
- `outputs/station_quality.csv`: 30 istasyonun kontrol sonuçları.
- `outputs/station_day_audit.csv`: 840 istasyon-gün kararı.
- `outputs/date_inclusion_audit.csv`: ortak eğitim/değerlendirme günleri.
- `outputs/row_exclusions.csv`: yalnız sütun başlıkları içerir; incelenen dönemde dışlanan kayıt yoktur.
- `outputs/observation_flags.csv`: üç istasyondaki sıfır süre gözlemlerinin açıklaması.
- `outputs/training_panel.csv`: yalnız 10–23 Aralık eğitim kayıtları.
- `outputs/aggregation_control.csv`: toplam kullanım ve sıralama değişmezlik kontrolü.
- `outputs/synthetic_timing_example.csv`: açıklayıcı yapay örnek; UrbanEV deney sonucu değildir.
- `outputs/run_log.txt`: son yeniden üretme ve test günlüğü.

Word ve Excel, bu çıktıların okunabilir sunumlarıdır. Analizin yeniden üretimi bunların yeniden biçimlendirilmesine bağlı değildir.

## P2 matematiksel öneri

Beş dakikalık aralık süresi Δ=1/12 saattir. `x[i,t]=duration[i,t]`, `a[i,t]=idle[i,t]×Δ` cihaz-saat birimindedir. Günlük/saatlik temsiller, her tam bloğun toplamının blok içindeki 5 dakikalık aralıklara eşit dağıtılmasıyla oluşturulur. Günlükte 288, saatlikte 12, ham temsilde 1 aralık vardır. Böylece toplamlar korunur; yalnız zaman içindeki dağılımın ayrıntısı değişir.

`N[i]` aynı örneklemde, istasyon i dışındaki önceden belirlenen mesafe sınırını sağlayan alternatifler olsun. `rho` boş kapasitenin aktarım için kullanılabilen ortak payıdır. İlk model tek istasyonun arızalandığı senaryolar içindir. Aynı anda, bölünebilir hizmet aktarılır; ileri saate erteleme, kuyruk, gerçek araç hareketi ve ekip rotası modellenmez.

Bir aralıktaki telafi edilemeyen hizmet:

`e_r[i,t] = max(0, x_r[i,t] - rho * sum(a_r[j,t] for j in N[i]))`

Onarım süresi τ dakika olduğunda toplam kayıp:

`L_r(i,s,τ) = sum(e_r[i,s+q] for q in range(τ/5))`

Öncelik skoru, eğitimdeki ortak başlangıç kümesi Ω üzerinde normal ve hızlı onarımın kayıp farkının ortalamasıdır:

`S_r(i) = mean(L_r(i,s,120) - L_r(i,s,30) for s in Ω)`

Bu fark yalnız kesintinin 30-120. dakikaları arasındaki önlenebilen kaybı içerir. İlk 30 dakika için kayıp devam eder. Koruma etkinliği=1 parametresi kullanılmaz.

Ω, normal onarım penceresinin tamamı ortak geçerli eğitim kayıtları içinde kalan 5 dakikalık başlangıçlardan oluşur. Aynı başlangıçlar bütün istasyonlarda/çözünürlüklerde eşit ağırlık alır. Gün sınırı aşılırsa sonraki gerçek günün kaydı gerekir; veri döngüsel olarak başa sarılmaz. İstasyonların arıza olasılıkları da eşit varsayılır. Bunlar eşit ağırlıklı başlangıç ve istasyon olasılığı varsayımlarıdır; gerçek arıza dağılımı değildir. Uçlardaki farklı zaman ağırlıkları ve olası 5 dakikalık zaman etiketi kayması P3 tasarımında açıkça incelenmelidir.

En büyük skora sahip sabit k istasyon seçilir; eşitlik 10 ondalıkta skor, ardından küçük station_id ile çözülür. P2 örnek girdileri k=3, normal=120, hızlı=30, R=2.000 m ve rho=1 olabilir. Bunlar gözlem değil, danışman onayına sunulan başlangıç varsayımlarıdır. R=0 veya rho=0 aktarım olmayan karşılaştırmayı verir. P2 bu girdilerle gerçek veri performans deneyi çalıştırmaz.

Birden çok istasyon aynı anda arızalanacaksa tek-istasyon formülündeki kapasite her arıza için yeniden kullanılamaz. Aktarım değişkenleri için her alıcı j ve aralık t'de `sum_i f[i,j,t] <= rho*a[j,t]`, her kaynak i için `sum_j f[i,j,t] <= x[i,t]` ve `f>=0` kısıtları gerekir. Bu genişletme P3 kapsamındadır.

## P2 kontrol sonuçları ve yorum sınırı

30 istasyonun ortak 14 eğitim günündeki toplam türetilmiş hizmeti 25.065,58 cihaz-saattir. Yalnız toplam kullanıma göre tam sıralama üç çözünürlükte de aynıdır. Değerler bir cihazın 5 dakikalık hizmet birimine dönüştürüldüğünde eşitlik tamdır; doğrudan ondalıklı toplamada en büyük fark 4,5×10^-13 saattir ve sayısal yuvarlamadır.

Zaman ayrıntısı, kesinti penceresiyle örtüşen hizmet ve aynı anda bulunabilen alternatif kapasite üzerinden skoru değiştirebilir. Alternatif kapasite ve hizmet farklı zamanlarda bulunuyorsa toplulaştırma bunları yanlış biçimde eşzamanlı gösterebilir. Sabit profillerde veya doğrusal kayıp, aktarım yokluğu ve eşit zaman ağırlıkları altında sonuçların aynı kalması beklenir. 14 küçük test, bu eşitlikleri, 30 dakikada kalan kaybı, eksik/sıfır ayrımını ve kapasite sınırlarını doğrular. Beş dakikalık seçimin gerçek veride daha iyi olduğu henüz sınanmamıştır.

## Ölçüm ve model sınırlılıkları

`duration` durum kayıtlarından türetilmiş toplu hizmet vekilidir; `volume` bu süre ve cihaz gücünden hesaplanmış enerji vekilidir. Bireysel istenen enerji, kullanıcı sayısı, gerçek arıza ve gerçek onarım zamanı ölçülmez. Kaynak, zaman damgasının aralık başını mı sonunu mu gösterdiğini kesinleştirmediğinden ilk muhasebe kuralında `[t,t+5 dakika)` kabulü önerilir; bu saha doğrulaması değildir. P3 öncesinde bu seçim ve ortak ±5 dakika kaydırma duyarlılığı ele alınmalıdır.

Yerel ağ sınırı dışındaki alternatifler gözlenmez. Bu nedenle ileride hesaplanacak hizmet kaybı yalnız tanımlanan 30 istasyonlu kapalı pilot ağ için geçerlidir. Gerçek kullanıcı mağduriyeti, enerji yoksulluğu veya gerçekleşmiş bakım getirisi olarak yorumlanamaz.

## Lisans ve kaynak gösterimi

UrbanEV veri kaynağı ve yazar deposu CC0 1.0 belirtir: https://creativecommons.org/publicdomain/zero/1.0/ . Bilimsel kaynak gösterimi korunmalıdır. Kod için ayrıca bir açık kaynak lisansı seçilmemiştir. Yazar makalesi: Li, H. ve ark. (2025), Scientific Data 12, 523, https://doi.org/10.1038/s41597-025-04874-4 .
