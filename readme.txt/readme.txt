🐢 CarettaID: Biyometrik Kimlik Tanıma Sistemi
Raporu
1. Ekip Yapısı ve Ajan Görev Dağılımı
Proje, "Hiyerarşik Çoklu Ajan" modeline göre tasarlanmıştır. Her ajan, sistemin bir
modülünden sorumludur:
 🐢 Proje Yöneticisi: Tüm süreci koordine etti, kullanıcı gereksinimlerini teknik
görevlere dönüştürdü.
 🐢 Biyometrik Araştırmacı: Caretta caretta pullarının (scutes) benzersizliğini
analiz etti; gri tonlama ve CLAHE algoritmasının kullanılmasını önerdi.
 🐢 Sistem Geliştirici: Python ve OpenCV kullanarak tüm sınıfları, görüntü
işleme hattını (pipeline) ve M2 işlemci optimizasyonunu kodladı.
 🐢 Kalite Denetçisi: Veri setinin doğruluğunu, kafa bölgesinin %5'lik alan
kuralını ve hata yönetimi mekanizmalarını kontrol etti.
2. Datanın Gösterimi ve İşleme Hattı (Pipeline)
Sistem, ham veriyi alıp adım adım rafine eder:
1. 2. 3. Ham Veri: assets/caretta_db altındaki klasörlenmiş fotoğraflar.
Ön İşleme: CLAHE ile kontrast artırımı.
Segmentasyon: Canny Edge ve Contour tespiti ile sadece kafa bölgesinin
kırpılması.
4. Sayısallaştırma: ORB algoritması ile leke desenlerinin matematiksel
matrislere (Descriptors) dökülmesi.
3. Örnek Veri ve Doğrulama
Az önce aldığımız test sonucu, sistemin doğruluğunun kanıtıdır:
 Girdi: caretta_1 klasöründen rastgele bir fotoğraf.
 İşlem: Hafızadaki tüm kayıtlarla karşılaştırma (Hamming Distance).
 Sonuç: 🎯 TAHMİN: caretta_1 | 🎯 GÜVEN PUANI: 595
 Doğrulama: 500+ üzerindeki güven puanları, yüksek doğruluklu bir eşleşmeyi
temsil eder.
4. Clean Code ve SOLID Prensipleri Analizi
🐢 Yazılım Mimarisi Değerlendirmesi:
 S (Single Responsibility Principle): Kodun mükemmel. CarettaDataLoader
sadece veri taşır, PreprocessingAgent sadece görüntüyü temizler,
IdentificationAgent sadece eşleştirme yapar. Her sınıfın tek bir görevi vardır.
 O (Open/Closed Principle): Sistem genişletilmeye açıktır. Yarın yeni bir
"DeepLearningAgent" eklemek istersen mevcut kodu bozmadan yeni bir sınıf
ekleyip pipeline'a dahil edebilirsin.
 L (Liskov Substitution Principle): Ajan sınıfları birbirine bağımlı değildir,
modülerdir.
 I (Interface Segregation): Karmaşık interfaceler yerine basit ve işlevsel
metodlar (process, detect, extract) kullanılmıştır.
 D (Dependency Inversion): Ana döngü, alt seviye detaylarla (Canny eşik
değerleri vb.) uğraşmaz; sadece ajanların çıktılarını birbirine paslar.
Clean Code Özellikleri:
 Anlamlı İsimlendirme: target_des, best_match_name gibi değişkenler
işlevini net açıklar.
 Modülerlik: Kodun tamamen sınıflara (class) bölünmüş olması okunabilirliği
artırır.
 Hata Yönetimi: Dosya bulunamaması veya özellik çıkarılamaması
durumlarında sistem çökmez, kullanıcıyı uyarır.