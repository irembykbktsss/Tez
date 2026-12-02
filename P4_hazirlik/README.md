# P4 hazırlık dosyaları

Bu paket 2 Aralık 2026 tarihli bilimsel hazırlıktır. P4/P5 deneyi çalıştırmaz ve P3 dosyalarını değiştirmez.

## Yapılan kontroller

- Mevcut P3 sonuçlarında mutlak fark ve istasyon katkıları yeniden toplandı; model/simülasyon yeniden çalıştırılmadı.
- Mevcut statik koordinatlar ve cihaz envanteriyle komşuluk ve sağlayıcı uygunluğu incelendi.
- Üç yeni mekânsal aday, yalnız statik bilgilerle oluşturuldu. Yeni kullanım serileri yüklenmedi.
- Jensen eşitsizliğinin bu modeldeki açılımı, eşitlik koşulları ve karşı örnekleri rasyonel sayılarla kontrol edildi.
- Kaynak proje dosyalarının değişmediği SHA-256 özetleriyle denetlendi.

## Yeniden hesaplama

Python 3.12 ve standart kütüphane yeterlidir. Ek paket kurmak gerekmez. Aşağıdaki komutlar terminalde `P4_hazirlik` klasörünün içindeyken çalıştırılır. `Tez` klasörü mevcut P3 projesinin bulunduğu depo köküdür. Kodlar ağdan indirme yapmaz ve yeni ham kullanım serilerini işlemez. Eski proje dosyaları yalnız bütünlük özeti için bayt olarak okunur; analiz mevcut sonuç CSV’leri ve statik bilgiler üzerinden yapılır. Yeni kanıtlar ayrı klasöre yazılır.

```bash
python audit_existing.py --repo "C:/projeler/Tez" --out evidence_reproduced
python math_checks.py --out evidence_reproduced/math_checks.json
```

`--repo` yolunu kendi bilgisayarınızdaki depo konumuyla değiştirin. Denetim için yerel Git ve depo metaverisi gerekir. ZIP olarak alınmış ve `.git` içermeyen kopya bu komut için yeterli değildir. Kaynak kopya burada d6879eb commit'idir; 9fcb05f başarılı P3 sürümüyle bilimsel kod/veri/sonuçları aynıdır. Dokümantasyon değiştiğinde genel dosya özetleri değişebilir; bilimsel tabloların yeniden üretimi ayrı değerlendirilmelidir.

## Kanıt dosyaları

| Dosya | Anlamı |
| --- | --- |
| evidence/p3_absolute_comparisons.csv | Mevcut P3'ün güçlü referanslara göre mutlak ve göreli farkı. |
| evidence/p3_station_attribution.csv | Farkın hangi istasyon seçiminden geldiği. |
| evidence/p3_static_neighbors.csv | 1014/1035 çevresindeki kaynak envanter kayıtları ve geometrik uzaklıkları. |
| evidence/p3_static_neighbor_summary.csv | Pilot içi/dışı ve statik uyumlu sağlayıcı sayıları. |
| evidence/provider_static_eligibility.csv | Her envanter kaydının AC sağlayıcı olarak statik kabul/dışlama gerekçesi. |
| evidence/p4_candidate_regions_metadata_only.csv | Yeni bölgelerin öneri düzeyindeki 90 arıza adayı. |
| evidence/p4_region_summary_metadata_only.csv | Statik aday ve sağlayıcı havuzu büyüklükleri; dinamik kaliteyi göstermez. |
| evidence/math_checks.json | Sentetik matematik kontrolleri; saha veya P4 sonucu değildir. |
| evidence/source_hashes.json | Salt okunur denetlenen proje dosyalarının SHA-256 değerleri. |
| evidence/audit_summary.json | İncelemenin kapsamı, kaynak commit ve yapılmayan işlemler. |
| evidence/exposure_and_sources.json | Kaynak bağlantıları, önceki inceleme bilgisi ve açık anlamsal sorular. |

Ek sağlayıcıların nominal cihaz sayısı, kullanılabilir boş kapasite değildir. `slow_idle` serileri doğrulanmadan performans sonucu üretilemez. 1014'ün avantajının geniş ağda yok olacağı bu paketten çıkarılamaz. Koordinat sistemine ilişkin kaynak çelişkisi ve zaman etiketi anlamı henüz çözülmemiştir.

Kaynak istasyon metaverisi UrbanEV, CC0-1.0'dır: https://doi.org/10.5061/dryad.np5hqc04z . Veri kümesine atıf korunmalıdır. Bu hazırlık kodu için ayrı bir yazılım lisansı seçilmemiştir.
