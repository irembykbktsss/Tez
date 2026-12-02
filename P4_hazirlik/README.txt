P4 HAZIRLIK KODLARI

Bu klasör, kabul edilmiş P3 sonuçları üzerinden yapılan hazırlık incelemesini
ve matematik kontrollerini tekrar üretir. P4 veya P5 deneyi çalıştırmaz.
Yeni kullanım serisi indirmez ve deney parametrelerini değiştirmez.
Word ve Markdown dosyaları gerekmez. Ek Python paketi kurulmaz.

1. PROJEDEKİ YERİ

ZIP içindeki P4_hazirlik klasörünü, Tez deposunda urbanev_p1_p2 klasörünün
yanına koyun. Bu paket mevcut P3 verilerini ve sonuçlarını okur; bu nedenle
tek başına bütün Tez projesinin yerine geçmez.

Mevcut P4_hazirlik klasörünü bu yeni sürümle değiştirin. Yalnız yeni dosyaları
eskinin üzerine yüklemek, artık kullanılmayan dosyaları silmez.
GitHub'daki P4_hazirlik klasöründe şu eski dosyalar kalmışsa kaldırın:

  README.md
  build_documents.py
  native_math.py
  equation_tex.json
  requirements-documents.txt
  evidence/delivery_quality_check.json

Bu liste yalnız P4_hazirlik içindir. Depo kökündeki README.md ve
urbanev_p1_p2 dosyaları korunur. Word veya .md dosyası eklemek gerekmez.
README.txt bu paketin açıklama dosyasıdır.

2. TEK KOMUTLA ÇALIŞTIRMA

Python 3.12 ile doğrulanmıştır. VS Code'da P4_hazirlik klasörünün içinde
terminal açın ve çalıştırın:

  python run.py

Windows'ta Python başlatıcısı kullanılıyorsa karşılığı:

  py -3.12 run.py

P4_hazirlik klasörü Tez deposunun yanında değil, başka bir yerde tutuluyorsa:

  python run.py --repo "C:/projeler/Tez"

--repo yolu, urbanev_p1_p2 klasörünü içeren depo kökü olmalıdır.
Kod ve kaynak dosyalar mevcutsa Git kurulumu zorunlu değildir. Git bulunan
gerçek bir depoda commit kimliği kaydedilir. İndirilmiş depo ZIP'inde bu
bilgi yoksa source_commit null olarak kaydedilir; commit doğrulanmış sayılmaz.

3. BEKLENEN SONUÇ

  Paket butunlugu: OK (... dosya)
  P3 sonuc ve istasyon bilgileri inceleniyor...
  CSV karsilastirmasi: OK (7/7)
  Matematik kontrolleri: OK (3250 ornek)
  P3 kaynak dosyalari degismedi.
  P4/P5 deneyi calistirilmadi.
  HAZIRLIK KONTROLLERI BASARILI

Yeni çıktılar evidence_reproduced klasörüne yazılır. Çalışmayı tekrar
başlatmak için aynı komut kullanılır; eski hesapların üstüne yeni sonuçlar
yazılır. evidence içindeki teslim referansları ve P3 kaynakları korunur.
Çalışma özeti evidence_reproduced/run_summary.json dosyasındadır.
Yeni çıktılar kaynak referans dosyalarıyla uyuşmazsa kod başarılı demek
yerine farkı bildirir. Eksik P3 verisi veya yanlış depo yolu hata olarak
gösterilir; eksik veriler sıfırla doldurulmaz.

Yedi CSV'nin satırları ve sütunları karşılaştırılır. Satır sonu biçimi
sayısal fark sayılmaz. Sayısal alanlarda platforma bağlı çok küçük kayan
nokta farkları için mutlak ve göreli 1e-10 tolerans kullanılır.

4. AYRI AYRI KONTROL

  python verify_package.py
  python audit_existing.py
  python math_checks.py

Bu komutlar da Word/Markdown gerektirmez. İlk komut yalnız teslim edilen
dosyaların SHA-256 değerlerini doğrular. Diğer iki komut çıktıları varsayılan
olarak evidence_reproduced klasörüne yazar. SHA256SUMS.json yalnız bu
paketteki dosyaları listeler; kendisini ve sonradan üretilen çıktıları içermez.
Kaynak dosyalar elle değiştirilirse doğrulamanın fark bildirmesi normaldir.
Dosyaların satır sonları LF olarak tutulur; .gitattributes bunu destekler.

5. CSV DOSYALARI

  p3_absolute_comparisons.csv
    Mevcut P3'te beş dakikalık seçimin referanslara göre mutlak/göreli farkı.
  p3_station_attribution.csv
    Farkın hangi istasyonların seçilmesinden kaynaklandığı.
  p3_static_neighbors.csv
    1014 ve 1035 çevresindeki istasyonlar ve geometrik mesafeleri.
  p3_static_neighbor_summary.csv
    Pilot içindeki/dışındaki alternatif kayıtlarının özeti.
  provider_static_eligibility.csv
    AC alternatif adaylarının cihaz bilgilerine göre uygunluk gerekçeleri.
  p4_candidate_regions_metadata_only.csv
    Kullanım sonuçlarına bakılmadan önerilen üç bölgedeki 90 aday istasyon.
  p4_region_summary_metadata_only.csv
    Üç aday bölgenin konum ve cihaz bilgileri üzerinden özeti.

Bu yedi dosya evidence klasöründe birlikte bulunur. Sayısal içerikleri
kontrol edilmiştir. Paket güncellemesi yeni P4 sonucu üretmemiştir.

6. KAPSAM VE AÇIK NOKTALAR

Süre (duration), türetilmiş bir hizmet göstergesidir; bireysel enerji ihtiyacı
veya gerçek arıza kaydı değildir. Yeni alternatiflerin cihaz sayısı, o anda
boş olduklarını göstermez. Yeni istasyonların zaman serileri henüz
doğrulanmamıştır. Zaman etiketi ve koordinat sistemi yorumu açık konulardır.
P4_parametre_taslagi.json, danışman onayı bekleyen planın kaydıdır.
Deney çalıştırıcısı değildir. P3 kaynak kodları ve GitHub iş akışı bu paketle
değiştirilmez. Bu hazırlık kontrolleri mevcut Actions'a otomatik eklenmez.

Paketin kaynak tabanı: 0fe2f4099f332d6990fef017b5f33f9e8044df8b.
Bilimsel P3 başlangıç referansı: 9fcb05fd649234d5d0014ea357defdc27781cc4d.
evidence/audit_summary.json, referansların hangi kaynak üzerinde yeniden
hesaplandığını gösterir. Kaynak commit ve dosya sayısı farklı bir kopyada
değişebilir; bilimsel tablolar ayrıca karşılaştırılır.

UrbanEV metaverisi: https://doi.org/10.5061/dryad.np5hqc04z (CC0-1.0).
Veri kümesine atıf korunmalıdır. Hazırlık kodu için ayrı bir yazılım lisansı
seçilmemiştir.
