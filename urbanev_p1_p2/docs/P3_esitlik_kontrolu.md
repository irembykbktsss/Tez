# P3 eşit skor duyarlılık kontrolü

29 Kasım 2026. Bu ek kontrol, ilk P3 çalışmasında ana koşulun günlük ve saatlik eğitim skorlarının bütün istasyonlarda sıfır olduğunun görülmesi üzerine eklenmiştir. Önceden belirlenmiş ana analiz ve küçük kimlikle eşitlik çözme kuralı değiştirilmemiştir. Bu dosya sonuç görüldükten sonra eklenmiş bir yöntem duyarlılığıdır; ilk protokolün önceden planlanmış parçası değildir.

Amaç, skor eşitliğinde istasyon kimliğinin belirleyici olmasının karar kalitesi farkını ne ölçüde etkilediğini göstermektir. Yeni bir optimizasyon yöntemi veya en iyi eşitlik kuralı araması yapılmaz.

Her 54 koşulda üç çözünürlük için şu tek ek kural uygulanır: skor 10 ondalıkta eşitse, eğitim dönemi toplam cihaz-saat değeri yüksek istasyon önce gelir; eşitlik sürerse küçük istasyon kimliği kullanılır. Bütün seçimler yine yalnız eğitim verisinden yapılır ve test verisi yüklenmeden ayrı bir dosyaya yazılır. İstasyon sayısı, bütçe, test başlangıçları, onarım süresi ve aktarım kuralları değişmez.

Eşitlik grubu büyüklüğü, pozitif skorlu istasyon sayısı, ana ve ek kuralın seçtiği listeler, aynı test olaylarındaki önlenen kayıp ve iyileşme oranı birlikte raporlanır. Bu sonradan eklenen kontrol doğrulayıcı kanıt veya bağımsız yeni değerlendirme dönemi olarak sunulmaz. Sonuçların bir bölümünün bilgi çözünürlüğü yerine eşitlik çözme tercihine bağlı olabileceği açıkça belirtilir.
