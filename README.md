# UrbanEV P1 P2 ve sınırlı P3 pilotu

Bu proje, şarj kullanım verisinin günlük, saatlik ve 5 dakikalık çözünürlüğünün hızlı onarım önceliği verilen istasyonları ve önlenen hizmet kaybını hangi koşullarda değiştirdiğini inceler. P1 veri doğrulamasını, P2 matematiksel kontrollerini ve sınırlı P3 deneyini içerir.

Ana örneklem 30 istasyondur. Eğitim dönemi **10–23 Aralık 2022**, değerlendirme dönemi **24 Aralık 2022–6 Ocak 2023** olarak sabittir. Ana ölçüt önlenen şarj hizmeti kaybıdır ve birimi cihaz-saattir.

## GitHub Actions ile yeniden üretim

İş akışı depo kökündeki `.github/workflows/reproduce.yml` dosyasında tanımlıdır. `push`, `pull_request` ve elle başlatma desteklenir. Hesaplamalar `urbanev_p1_p2` çalışma klasöründe yürütülür; mevcut hesaplama çıktıları temizlenerek yeniden üretilir.

| İş | Doğrulanan kapsam |
| --- | --- |
| `p1-p2` | P1–P2 hesapları, 14 kontrol testi ve 10 referans dosyası karşılaştırması |
| `p3` | İlk işin ardından 14 ek test, sınırlı P3 deneyi ve 10 referans dosyası karşılaştırması |

**Doğrulanmış çalışma:** [GitHub Actions — başarılı](https://github.com/irembykbktsss/Tez/actions/runs/46308640370). Bu çalışma `9fcb05fd649234d5d0014ea357defdc27781cc4d` commit'ine aittir; `p1-p2` ve `p3` işleri başarıyla tamamlanmıştır. `p1-p2-evidence` ve `p3-evidence` adlı sonuç arşivleri çalışma sayfasında bulunmaktadır.

Bu kayıt belirtilen sürümün yeniden üretim kanıtıdır. Sonraki değişiklikler için ilgili commit'in Actions sonucu ayrıca kontrol edilir. Ayrıntılar [GitHub doğrulama kaydında](urbanev_p1_p2/docs/GitHub_teslim_kontrolu.md) verilmiştir.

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
- [GitHub doğrulama kaydı](urbanev_p1_p2/docs/GitHub_teslim_kontrolu.md)
