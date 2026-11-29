# UrbanEV P1 P2 ve sınırlı P3 pilotu

Bu proje, şarj kullanım verisinin günlük, saatlik ve 5 dakikalık çözünürlüğünün hızlı onarım önceliği verilen istasyonları ve önlenen hizmet kaybını hangi koşullarda değiştirdiğini inceler. P1 veri doğrulamasını, P2 matematiksel kontrollerini ve sınırlı P3 deneyini içerir.

Ana örneklem 30 istasyondur. Eğitim dönemi **10–23 Aralık 2022**, değerlendirme dönemi **24 Aralık 2022–6 Ocak 2023** olarak sabittir. Ana ölçüt önlenen şarj hizmeti kaybıdır ve birimi cihaz-saattir.

## GitHub'a elle yükleme

Bu paket tam proje dosyalarını içerir. Yama uygulama, `git clone` veya `git push` komutu gerekmez. ZIP'i bilgisayarda çıkarın. İçindeki **Tez** klasörünün içerikleri depo köküne karşılık gelir. GitHub'a ZIP dosyasını veya ayrıca bir `Tez` üst klasörünü yüklemeyin.

Hedef depo: [irembykbktsss/Tez](https://github.com/irembykbktsss/Tez)

GitHub, tarayıcıdan tek seferde en çok 100 dosya kabul ettiği için yükleme üç grupta yapılır. Aşağıdaki adımlar boyunca aynı dalda kalın. Her grupta **Add file → Upload files** seçeneğini kullanın ve dosyaları ekledikten sonra değişiklikleri kaydedin.

| Sıra | GitHub'da açık olması gereken konum | Bilgisayardan sürüklenecek içerik | Dosya sayısı |
| --- | --- | --- | --- |
| 1 | Depodaki `urbanev_p1_p2` klasörünün içi | Yerel `Tez/urbanev_p1_p2` içindeki `outputs` dışındaki bütün dosya ve klasörler | 80 |
| 2 | Yine depodaki `urbanev_p1_p2` klasörünün içi | Yerel `Tez/urbanev_p1_p2/outputs` klasörü | 36 |
| 3 | Depo kökü, yani `README.md` ile `urbanev_p1_p2` klasörünün yan yana bulunduğu sayfa | Yerel `Tez` içindeki `README.md`, `.gitattributes` ve `.github` klasörü | 3 |

İlk adımda `urbanev_p1_p2` klasörünün kendisini tekrar aynı klasörün içine sürüklemeyin; **içeriğini** yükleyin. Yükleme listesindeki yolların `urbanev_p1_p2/urbanev_p1_p2/...` biçiminde çoğalmadığını kontrol edin. `outputs` klasörü yalnız ikinci adımda yüklenir. Mevcut aynı adlı dosyalar yeni sürümleriyle güncellenir; ham veri dosyalarını düzenlemeden yükleyin.

### Eski iş akışı dosyasını kaldırma

GitHub'daki eski **`urbanev_p1_p2/.github/workflows/reproduce.yml`** dosyası hâlâ varsa dosyayı açıp **Delete file** işlemiyle silin ve değişikliği aynı dala kaydedin. Yeni dosyaları yüklemek, eski konumdaki dosyayı kendiliğinden silmez. Diğer proje dosyalarını silmek gerekmez.

Son yüklemede `.github` klasörünün de seçildiğinden emin olun. İş akışının doğru ve tek konumu **depo kökündeki `.github/workflows/reproduce.yml`** olmalıdır.

### Son yerleşimi kontrol etme

| Depodaki yol | Beklenen içerik |
| --- | --- |
| `README.md` | Bu ana açıklama ve elle yükleme adımları |
| `.gitattributes` | Satır sonu ve kaynak veri dosyası kuralları |
| `.github/workflows/reproduce.yml` | GitHub Actions iş akışı |
| `urbanev_p1_p2/run.py` | P1–P2 çalıştırıcısı |
| `urbanev_p1_p2/run_p3.py` | Sınırlı P3 çalıştırıcısı |
| `urbanev_p1_p2/data/` | 30 istasyonun ham örnek verileri ve kaynak kayıtları |
| `urbanev_p1_p2/config/p3_pilot.json` | P3 deney parametreleri ve rastgele tohumlar |
| `urbanev_p1_p2/reference/` | Yeniden hesaplanan sonuçların karşılaştırılacağı sabit dosyalar |
| `urbanev_p1_p2/outputs/` | P1–P2 ve P3 hesaplama sonuçları |
| `urbanev_p1_p2/docs/` | Protokol, sonuç raporu ve doğrulama kayıtları |

Paketin tamamı 119 dosyadır. `.git`, `.venv` ve geçici Python dosyaları pakette bulunmaz. En büyük dosya yaklaşık 10,5 MiB olup tarayıcıdan yükleme sınırının altındadır. GitHub'a tarayıcıdan yüklemede `.gitattributes` dönüşümleri uygulanmadığından dosyalar ZIP'ten çıktıkları biçimde yüklenmelidir.

## GitHub Actions sonucunu kontrol etme

Bütün dosyalar yüklendikten sonra **Actions → Reproduce UrbanEV pilot** altında son commit'e ait çalışmayı açın. İş akışı `push` ve `pull_request` olaylarında otomatik çalışır; ayrıca elle başlatmayı destekler. Başarı kontrolü bütün yüklemelerin tamamlandığı son commit için yapılmalıdır.

| İş | Beklenen sonuç |
| --- | --- |
| `p1-p2` | P1–P2 hesapları, 14 kontrol testi ve 10 referans dosyası karşılaştırması başarılı |
| `p3` | İlk işten sonra 14 ek test, sınırlı P3 ve 10 referans dosyası karşılaştırması başarılı |

İki işin de yeşil ve başarılı olması gerekir. Çalışma sayfasından **gerçek iş akışı bağlantısını** ve **aynı çalışmanın tam commit kimliğini** kopyalayın. Danışmana bu ikisini iletin. `p1-p2-evidence` ve `p3-evidence` adlı çıktılar aynı çalışma sayfasından indirilebilir.

Paket hazırlanırken yerel yeniden üretim ve kontroller başarılıdır. Bu bilgi, GitHub üzerinde başarılı çalışma yapılmış olduğu anlamına gelmez. Uzak çalışmanın durumu, yükleme sonrasında Actions sayfasından doğrulanmalıdır.

## Windows ve VS Code ile çalıştırma

VS Code'da `Tez/urbanev_p1_p2` klasörünü açın. PowerShell terminalinin de bu klasörde olduğundan emin olun. Python 3.12 kuruluysa ilk kurulum:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Ortam hazırlandıktan sonra her tekrar çalıştırmada:

```powershell
$env:PYTHONUTF8 = "1"
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe verify_reference.py p1p2
.\.venv\Scripts\python.exe run_p3.py
.\.venv\Scripts\python.exe verify_reference.py p3
```

İlk kurulum tekrar edilmek zorunda değildir. `run.py` yalnız P1–P2'yi, `run_p3.py` ayrı olarak P3'ü çalıştırır. Sonuçlar `outputs/` ve `outputs/p3/` içine yazılır. Gerekli örnek veri pakettedir; olağan yeniden çalıştırmada veri indirilmez. İlk bağımlılık kurulumu internet gerektirir.

## Deney kapsamı ve sonuçların yorumu

- Her yöntemde üç istasyona hızlı onarım önceliği verilir; normal onarım 120, hızlı onarım 30 dakikadır.
- 1/2/3 km mesafe, 0/0,5/1 aktarım payı, üç başlangıç rejimi ve 30/27 istasyon örneklemi kullanılır.
- 54 koşulda altı yöntem karşılaştırılır; `outputs/p3/results.csv` 324 satır içerir.
- İstasyon seçimi yalnız eğitim verisiyle yapılır. Test dönemi seçimde kullanılmaz.
- `duration` türetilmiş hizmet göstergesidir; gerçek kullanıcı enerji ihtiyacı, kullanıcı sayısı veya arıza kaydı değildir.
- Senaryo toplamları birbirine alternatif kesinti olaylarının toplamıdır; 14 günde gerçekleşmiş fiziksel hizmet miktarı değildir.
- Daha ayrıntılı veri her koşulda üstün değildir. Eşit skorların çözülme kuralı için sonradan eklenen kontrol ayrı raporlanmıştır.
- Tam P4–P5 kapsamına geçilmemiştir.

## Ayrıntılı belgeler

- [Proje README dosyası](urbanev_p1_p2/README.md)
- [P3 deney protokolü](urbanev_p1_p2/docs/P3_protokol.md)
- [P3 sonuç raporu](urbanev_p1_p2/docs/P3_sonuclar.md)
- [Eşit skor kontrolünün açıklaması](urbanev_p1_p2/docs/P3_esitlik_kontrolu.md)
- [GitHub teslim kontrolü](urbanev_p1_p2/docs/GitHub_teslim_kontrolu.md)

Yükleme kurallarının kaynağı: [GitHub resmî dosya yükleme belgesi](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository).
