# GitHub elle yükleme ve teslim kontrolü

Tam proje paketini GitHub’a yüklemek için [depo kökündeki README](../../README.md) içindeki üç adım izlenmelidir. Dosya sayısı sınırı nedeniyle kod ve veriler, hesap çıktıları, ardından kök dosyaları ayrı yüklenir. Bütün adımlar aynı dalda tamamlanır.

## Yükleme sonrasında

1. Kök `README.md` ile `urbanev_p1_p2` klasörü yan yana bulunmalıdır. Depo içinde ek bir `Tez` üst klasörü oluşturulmamalıdır.
2. İş akışı **`.github/workflows/reproduce.yml`** yolunda bulunmalıdır.
3. Eski **`urbanev_p1_p2/.github/workflows/reproduce.yml`** dosyası hâlâ varsa yalnız bu dosya GitHub’dan silinmelidir. Yeni dosya yüklemek eski konumdakini silmez.
4. `urbanev_p1_p2/data/raw` altında 30 istasyon dosyası, `data/metadata` altında beş kaynak dosyası bulunmalıdır.
5. `urbanev_p1_p2/reference/p1p2` ve `reference/p3` klasörlerinde ayrı ayrı 10 referans dosyası bulunmalıdır.
6. **Actions → Reproduce UrbanEV pilot** altında bütün yüklemeler tamamlandıktan sonraki son commit’e ait çalışma açılmalıdır.

## Beklenen iş sonuçları

- `p1-p2`: veri doğrulama, P2 hesabı, 14 test ve 10 referans karşılaştırması başarılı.
- `p3`: ilk işin ardından 14 ek test, sınırlı P3 hesabı ve 10 referans karşılaştırması başarılı.
- `p1-p2-evidence` ve `p3-evidence` adlı çalışma çıktıları indirilebilir.

İşler başlamazsa önce depo kökündeki dosya yolu ve Actions sayfasındaki durum kontrol edilir. İşler başarısızsa ilgili adımın hata kaydı incelenir; yalnız yerel testlerin başarılı olması uzak çalışmanın tamamlandığı anlamına gelmez.

## Danışmana iletilecek kanıt

İki iş de başarılı olduğunda çalışma sayfasının gerçek bağlantısı ile aynı çalışmanın tam commit kimliği kopyalanmalıdır. Önceki P1–P2 commit kimliği yeni P3 tesliminin kimliği olarak kullanılmamalıdır.

Doğrulama tamamlandıktan sonra kullanılabilecek cümle:

“GitHub Actions üzerinde P1–P2 hesapları ve 14 kontrol testi, P3’ün 14 ek testi ve her iki aşamanın referans sonuç karşılaştırmaları başarıyla tamamlandı. Başarılı iş akışı bağlantısı ve aynı çalışmanın commit kimliği aşağıda paylaşılmıştır.”

Bu cümlenin altına gerçek URL ve tam commit kimliği eklenir. Bu dosya başarılı bir uzak çalışmanın gerçekleştiğini iddia etmez; yükleme ve doğrulama adımlarını açıklar.
