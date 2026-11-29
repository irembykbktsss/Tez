# GitHub yeniden üretim doğrulaması

29 Kasım 2026 tarihinde aşağıdaki çalışma GitHub üzerinden kontrol edilmiştir.

- Depo: [irembykbktsss/Tez](https://github.com/irembykbktsss/Tez)
- Commit: [`9fcb05fd649234d5d0014ea357defdc27781cc4d`](https://github.com/irembykbktsss/Tez/commit/9fcb05fd649234d5d0014ea357defdc27781cc4d)
- İş akışı: `Reproduce UrbanEV pilot`
- Başarılı çalışma: [46308640370](https://github.com/irembykbktsss/Tez/actions/runs/46308640370)
- İş akışı yolu: depo kökündeki `.github/workflows/reproduce.yml`
- Komutların çalışma klasörü: `urbanev_p1_p2`

## Doğrulanan sonuçlar

| İş | Kapsam | Sonuç |
| --- | --- | --- |
| `p1-p2` | P1–P2 hesaplarının yeniden üretilmesi, 14 test, 10 referans dosyası karşılaştırması | Başarılı |
| `p3` | 14 ek test, 54 koşulda sınırlı P3, 10 referans dosyası karşılaştırması | Başarılı |
| Çıktı arşivleri | `p1-p2-evidence`, `p3-evidence` | Oluşturulmuş |

GitHub API üzerinden her iki işin tamamlandığı, bütün adımların başarılı olduğu ve sonuç arşivlerinin mevcut olduğu doğrulanmıştır. Eski `urbanev_p1_p2/.github/workflows/reproduce.yml` yolu bu sürümde kaldırılmıştır.

Python kaynak kodu, veri, deney yapılandırması ve referans sonuçlar, daha önce temiz bir klasörde yeniden çalıştırılan P3 sürümüyle aynıdır. Bu commit'teki değişiklikler kök iş akışı yerleşimi ve açıklama dosyalarıyla ilgilidir.

## Danışmana iletilebilecek doğrulama bilgisi

GitHub Actions üzerinde P1–P2 hesapları ve 14 kontrol testi, sınırlı P3 deneyi ve 14 ek kontrol testi başarıyla tamamlanmıştır. Her iki aşamadaki toplam 20 referans dosyası yeniden hesaplanan sonuçlarla eşleşmiştir. Başarılı çalışmanın bağlantısı ve aynı çalışmanın tam commit kimliği yukarıda verilmiştir.

Bu kayıt belirtilen commit'e aittir. Daha sonraki değişikliklerin durumu kendi Actions çalışması üzerinden doğrulanmalıdır. Kodun yeniden üretilebilmesi, pilotun bilimsel sonuçlarının bütün yıl veya bütün şarj ağları için geçerli olduğunu göstermez.
