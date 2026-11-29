# UrbanEV P1 P2 ve sınırlı P3 pilotu

Bu depo, şarj hizmeti verisinin zamansal çözünürlüğünün hızlı onarım önceliğine etkisini inceleyen sınırlı pilotu içerir. P1 veri doğrulaması, P2 matematiksel kontrolleri ve danışmanın istediği P3 karşılaştırmaları tekrar üretilebilir. Tam P4–P5 çalışması yapılmamıştır.

## Veri ve kapsam

Ana örneklem 30 istasyon ve 432 adet 7 kW AC cihazdır. Eğitim dönemi 10–23 Aralık 2022, değerlendirme dönemi 24 Aralık 2022–6 Ocak 2023'tür. Ham örnek veri `data/raw/`, kaynak ve SHA-256 kayıtları `data/metadata/` içindedir. Beklenen 241.920 kayıt mevcuttur. Eksik gözlem sıfıra çevrilmez. 1063, 1068 ve 1088 ana analizde tutulur; ayrı duyarlılıkta dışlanır. `duration` türetilmiş cihaz-saat göstergesidir; gerçek enerji ihtiyacı, kullanıcı sayısı veya arıza kaydı değildir.

Yazar arşivindeki statik dosyaları eşleşen 1.085 aday arasından, 1001 istasyonuna geometrik olarak en yakın 30 istasyon seçilmiştir. Kullanım miktarı örneklem seçiminde kullanılmamıştır. `fetch_data.py` kaynak arşivden aynı sınırlı örneklemi hazırlayan isteğe bağlı adımdır. Normal tekrar üretmede veri yeniden indirilmez. `outputs/static_selection_audit.csv` bu edinim adımının kaydıdır; `run.py` kaynak arşivi tekrar taramaz. Kaynak değişirse yeni indirilen dosyalar önceki manifestle karşılaştırılmalıdır.

## Windows ve VS Code

Tam proje ZIP'ini çıkarın veya GitHub deposundan indirin. VS Code'da `Tez/urbanev_p1_p2` klasörünü açın. Bu paket ham örnek verileri de içerir; elle yükleme için Git komutları gerekmez. GitHub'a dosyaları aktarırken [depo kökündeki README](../README.md) içindeki üç yükleme adımını izleyin. Kaynak CSV'leri düzenlemeyin veya Excel'de yeniden kaydetmeyin. PowerShell'de ilk kurulum:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Her tekrar çalıştırmada aynı klasörde:

```powershell
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe verify_reference.py p1p2
.\.venv\Scripts\python.exe run_p3.py
.\.venv\Scripts\python.exe verify_reference.py p3
```

`run.py` önceki P1–P2 hesaplarını ve 14 testini çalıştırır. Son mesajındaki P3'ün çalıştırılmadığı bilgisi yalnız bu komuta aittir. P3 ayrı `run_p3.py` komutuyla çalışır ve 14 ek test içerir. Hesaplama çıktıları `outputs/` ve `outputs/p3/` içine yeniden yazılır. Önceki çalışma saklanacaksa bu klasörler önceden kopyalanmalıdır. Word ve Excel sunum dosyaları bu komutların parçası değildir; bu belgelerin dayandığı hesaplamalar yeniden üretilir.

## Linux veya macOS

Python 3.12 ile proje klasöründe:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run.py
.venv/bin/python verify_reference.py p1p2
.venv/bin/python run_p3.py
.venv/bin/python verify_reference.py p3
```

NumPy 2.3.5 ve pandas 2.2.3 sabitlenmiştir. İlk paket kurulumu internet gerektirir. Veri pakette olduğundan normal deney yeniden indirme yapmaz. P1–P2 için önceki Windows çalıştırma kayıtları `verification/windows/` içindedir. 29 Kasım 2026'da incelenen `d6879eb962513047f61e143c83f7e206f8839778` commit'inin `outputs/p3/run_metadata.json` dosyası Windows 11 / Python 3.12.10 ortamını kaydeder. GitHub'dan indirilen aynı kod, üretilmiş çıktılar silinerek ayrı bir Linux klasöründe yeniden çalıştırılmış; toplam 28 test ve 20 referans dosyası karşılaştırması başarılı olmuştur. Bu yerel doğrulamalar, GitHub Actions üzerinde başarılı çalışma kaydı yerine geçmez.

## GitHub Actions

Depo adresi: https://github.com/irembykbktsss/Tez

İş akışı dosyası **depo kökündeki** `.github/workflows/reproduce.yml` konumundadır. Komutlar `defaults.run.working-directory: urbanev_p1_p2` ile proje alt klasöründe çalışır. Paket, iç içe `.github` klasöründeki eski iş akışını içermez. Mevcut GitHub deposunda `urbanev_p1_p2/.github/workflows/reproduce.yml` varsa elle silinmelidir; dosya yüklemek eski yolu kendiliğinden kaldırmaz. `push`, `pull_request` ve elle başlatma desteklenir.

İlk iş P1–P2'yi, 14 testi ve referans karşılaştırmasını çalıştırır. Başarıdan sonra P3 işi 14 ek testi, 54 koşullu sınırlı pilotu ve referans karşılaştırmasını çalıştırır. Çıktılar Actions artifacts olarak kaydedilir. `p1-p2` ve `p3` işlerinin ikisinin de başarılı olması beklenir.

Bu paketin yerel hesapları ve kontrol testleri doğrulanmıştır. Uzak çalışma durumu, elle yükleme tamamlandıktan sonra Actions sayfasından kontrol edilir. Son commit'e ait `p1-p2` ve `p3` işleri başarılı olduğunda gerçek çalışma URL'si ile aynı çalışmanın tam commit kimliği paylaşılmalıdır. Yerel test başarısı, uzak GitHub başarı kaydının yerine geçmez. Yükleme adımları, dosya konumları ve 100 dosya sınırına uygun gruplar [ana README](../README.md) içindedir.

## Parametreler ve protokol

- `config/p3_pilot.json`: tarihler, üç istasyonluk bütçe, 120/30 dakika onarım, 1/2/3 km mesafe, 0/0.5/1 aktarım payı, dışlamalar, başlangıç saatleri ve tohumlar.
- `docs/P3_protokol.md`: sonuç hesaplanmadan önce yazılan ana protokol.
- `docs/P3_esitlik_kontrolu.md`: ilk sonuçta ortaya çıkan eşit skor durumuna ilişkin açıkça sonradan eklenmiş yöntem duyarlılığı.
- `src/model.py`: P2 temsil, tek kesinti kaybı ve öncelik skoru.
- `src/pilot_p3.py`: eğitim seçimleri, bağımsız değerlendirme, negatif kontroller ve gün bloklarıyla karşılaştırma.
- `src/validate_p1.py`: P1 kalite ve dahil etme kuralları. İlk pilotun tarih sabitleri burada korunmuştur.

P3'te üç başlangıç rejimi vardır: bütün geçerli başlangıçlar, 08.00–10.00 ve 17.00–19.00. Bu saatler gerçek arıza dağılımı veya ölçülmüş yoğun saat iddiası değildir. İki ağ kapsamı × üç mesafe × üç aktarım payı × üç başlangıç rejimi = 54 koşul; her koşulda altı yöntem değerlendirilir.

Rastgele seçim tohumu 20261129, iki günlük blok bootstrap tohumu 20261130'dur. Bootstrap 14 değerlendirme gününden oluşan yedi iki günlük blokta 5000 eşlenmiş tekrar kullanır. Örtüşen beş dakikalık senaryolar bağımsız tekrar sayılmaz.

P3 yapılandırması komut satırından verilebilir: `python run_p3.py config/p3_pilot.json`. Bu teslimin referans dosyaları yalnız teslim edilen yapılandırma içindir. Parametreler değiştirilirse referans karşılaştırmasının başarısız olması beklenir; bu durum otomatik olarak referans üzerine yazılarak gizlenmez. Farklı dönem araştırması için P1 sabitleri ve veri kapsamı da birlikte güncellenmelidir.

## Sonuçları nasıl okuyacağız

`results.csv` her koşulda günlük, saatlik, beş dakikalık, toplam kullanım, cihaz sayısı ve sabit rastgele seçim sonuçlarını içerir. Bütün kararlar yalnız eğitimden verilir; değerlendirme aynı özgün beş dakikalık test verisiyle yapılır. Hiçbir istasyona öncelik verilmeyen referansta bütün onarımlar 120 dakika sürer.

**Senaryo toplamı, 14 günde gerçekten korunmuş fiziksel hizmet değildir.** Birbirine alternatif, örtüşen hipotetik kesintiler için hesaplanan kayıpların toplamıdır. Bu nedenle senaryo başına beklenen cihaz-saat de ayrıca verilir. İyileşme oranının paydası, aynı olay listesindeki hızlı onarımsız kayıptır. Payda sıfırsa oran boş bırakılır.

Ana 30 istasyon / 2 km / rho=1 / eşit başlangıç koşulunda günlük ve saatlik skorların hepsi sıfırdır. Önceden belirlenen küçük kimlikle eşitlik çözme kuralı bu yüzden kararı belirler. Bu koşuldaki büyük fark tek başına çözünürlüğün genel üstünlüğü olarak yorumlanamaz. `tie_sensitivity.csv` eğitim toplamını ikinci ölçüt yapan ek kontrolü verir. Bir km koşullarında ve aktarım olmayan eşit başlangıç durumunda daha basit temsilin aynı seçimleri verdiği koşullar da mevcuttur. Tam yorum `docs/P3_sonuclar.md` içindedir.

## Temel çıktı dosyaları

| Dosya | Anlamı |
| --- | --- |
| `outputs/p3/selection_frozen.json` | Test verisi yüklenmeden kaydedilen ana seçimler ve protokol/config hash değerleri |
| `outputs/p3/training_scores.csv` | İstasyon başına eğitim skorları, sıra ve seçilip seçilmediği |
| `outputs/p3/results.csv` | 54 koşul ve altı yöntemin 324 sonuç satırı |
| `outputs/p3/daily_results.csv` | Başlangıç gününe göre toplulaştırılmış sonuçlar |
| `outputs/p3/paired_block_comparisons.csv` | Yedi iki günlük blokla keşif amaçlı belirsizlik aralıkları |
| `outputs/p3/negative_controls.csv` | Aktarımsız eşitlik ve sonlu pencere sınır muhasebesi |
| `outputs/p3/negative_control_summary.json` | Negatif kontrol başarıları ve toleranslar |
| `outputs/p3/tie_sensitivity.csv` | Sonradan eklenen, eğitim toplamına dayalı eşitlik kontrolü |
| `outputs/p3/zero_station_sensitivity.csv` | Ortak 27 arızalanan istasyon üzerinden ağ duyarlılığı |
| `outputs/p3/station_event_losses.csv` | Test kaybının arızalanan istasyonlara dağılımı |
| `outputs/p3/outage_start_audit.csv` | Dönem, gün ve başlangıç rejimine göre geçerli olay sayısı |
| `outputs/p3/station_scope_decisions.csv` | Dahil etme ve üç istasyonun duyarlılık amaçlı dışlanma kaydı |
| `outputs/p3/run_metadata.json` | Ortam, kod/girdi hash değerleri, tohumlar ve git durumu |
| `outputs/p3/run_log.txt` | Test ve hesaplama günlüğü |
| `reference/p1p2/`, `reference/p3/` | Yeniden hesaplanan sonuçların karşılaştırılacağı teslim referansları |

## Sınırlılıklar ve kaynak

Türetilmiş hizmet, anlık bölünebilir aktarım, kapalı yerel ağ, eşit istasyon arıza olasılığı ve geometrik mesafe varsayımları kullanılır. Kaynaktaki zaman etiketinin aralık başı/sonu yorumu kesin değildir. Yılbaşı içeren 14 gün, yıllık ve tüm şehre ait sonuçları desteklemez. Eşit skor duyarlılığı sonradan eklenmiştir; bağımsız doğrulayıcı analiz değildir. Keşif amaçlı bootstrap aralıkları pratik eşdeğerlik veya genel üstünlük kanıtı sayılmaz.

UrbanEV: https://doi.org/10.5061/dryad.np5hqc04z

Yazar deposu: https://github.com/IntelligentSystemsLab/UrbanEV

Li ve ark. (2025), Scientific Data 12, 523: https://doi.org/10.1038/s41597-025-04874-4

Veri kaynağı CC0 1.0 belirtir; bilimsel kaynak gösterimi korunmalıdır. Kod için ayrıca açık kaynak lisansı seçilmemiştir. `.gitattributes` kaynak CSV satır sonlarını korur. Ham CSV'ler Excel'de yeniden kaydedilmemelidir; bu işlem SHA-256 kontrolünü değiştirir.
