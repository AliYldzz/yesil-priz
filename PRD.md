# Ürün Gereksinim Dokümanı (PRD): Yeşil Priz (Hackathon Final Sürümü)

## 1. Yönetici Özeti (Executive Summary)
**Yeşil Priz**, tüketicilerin elektrikli araçlarını (EA), akıllı telefonlarını ve bilgisayarlarını ulusal şebekede yenilenebilir enerjinin en yüksek, karbon yoğunluğunun ise en düşük olduğu saatlerde şarj etmelerini sağlayan akıllı bir zamanlama asistanıdır. 

Hackathon demosu kapsamında ürün; EPİAŞ Şeffaflık Platformu'ndan canlı veri çekerek (GÖP ve KGUP) çalışan çok sayfalı (Multi-Page) bir mobil arayüz üzerinden anlık şebeke durumunu görselleştirir, algoritmik bir zamanlama (smart scheduling) sunar ve kullanıcıyı "Dinamik Sürdürülebilirlik Puanı" ile ödüllendirerek B2B (Demand Response) gelir modeline zemin hazırlar.

---

## 2. Hedef Kitle ve Cihaz Kapsamı
* **🚗 Elektrikli Araç (EA) Sahipleri (Araba):** Yüksek batarya kapasitesi (60 kWh) ve esnek şarj saatleri (4 saatlik şarj süresi) ile ana optimizasyon ve etki kitlesi. Zamanlama onayı başına **+100 Puan** kazandırır.
* **💻 Bilgisayar Kullanıcıları (Laptop):** Günlük çalışma rutinlerinde şebekeyi optimize eden kitle (0.1 kWh kapasite, 2 saatlik şarj süresi). Zamanlama onayı başına **+30 Puan** kazandırır.
* **📱 Akıllı Telefon Sahipleri (Telefon):** Gecelik şarj alışkanlığı olan kitlesel kullanıcı grubu (0.015 kWh kapasite, 1 saatlik şarj süresi). Zamanlama onayı başına **+15 Puan** kazandırır.

---

## 3. Değer Önerisi ve Temel Konseptler
1. **Çevresel Etki (Maksimum Yenilenebilir Payı):** Ortalama emisyon oranını baz alarak karbon ayak izini minimize etme.
2. **Ekonomik Fayda (Üç Zamanlı Tarife ve GÖP):** Türkiye'deki saatlik piyasa takas fiyatları (PTF) modele entegre edilmiştir. Sistem, kullanıcıyı hem çevresel hem ekonomik olarak ödüllendirir.
3. **Gerçek Veri Entegrasyonu:** EPİAŞ API'leri kullanılarak "teorik" değil, Türkiye'nin "şu anki" gerçek şebeke verileriyle çalışılır.

---

## 4. Kullanıcı Deneyimi ve Arayüz (Zero-Click Vizyonu)
Uygulama, eski nesil form doldurma mantığından çıkıp **"Proaktif Asistan"** mantığıyla çalışır.
* **Akıllı Planlama:** Kullanıcı uygulamayı açtığı milisaniyede algoritma çalışır. Herhangi bir "Hesapla" butonuna basmadan en iyi saat, önlenen karbon miktarı ve maddi tasarruf ekranda belirir.
* **Akıllı UX (Zarar Önleme Psikolojisi):** Eğer kullanıcı halihazırda günün en ucuz ve yeşil saatindeyse (örn: öğlen 11:00), sistem "0 TL Tasarruf" gösterip motivasyon kırmak yerine; akşamki puant (zirve) saatine göre **"Önlenen Ekstra Maliyet"** metriklerini göstererek kullanıcıya her zaman kârda olduğunu hissettirir.
* **Mobil Uyumluluk & Tasarım:** 480px genişlik sınırına sahip, Streamlit'in tüm varsayılan öğelerinin (kenar çubuğu, hamburger menüsü, footer) gizlendiği premium cam tasarımı (glassmorphism) ve şebekenin yeşillik durumuna göre renk değiştiren arka plan gradyanı (`apply_grid_pulse_css`).

---

## 5. Uygulanan Teknik Özellikler ve Mimari (MVP Kapsamı)

### A. Canlı EPİAŞ API & Hata Toleransı
- **`eptr2` Kütüphanesi Entegrasyonu:** Gün Öncesi Piyasası fiyatlarını (PTF) ve Kesinleşmiş Günlük Üretim Planı (KGUP) verilerini canlı çeker.
- **Hata Toleransı (Fallback):** EPİAŞ API'sinin yanıt vermediği veya yetkilendirmenin başarısız olduğu durumlarda uygulama simüle edilmiş gerçekçi mock verilere düşer.
- **Canlı Veri Göstergesi:** Ekranın en üstünde verilerin EPİAŞ API'sinden mi yoksa çevrimdışı simülasyondan mı çekildiğini gösteren yeşil/kehribar canlı bağlantı badge'i bulunur.
- **Veri Önbellekleme:** Canlı veriler 60 saniye boyunca `st.cache_data` ile önbelleğe alınarak gereksiz API istekleri önlenir.

### B. Hassas Birim Gösterimi (Micro-Metrics Formatting)
- Telefon şarjı gibi küçük tüketimlerde karbon tasarrufunun `0.0 kg` veya maddi kazancın `0.00 ₺` görünmesini engellemek için dinamik formatlayıcılar geliştirilmiştir:
  - Karbon miktarı 100 gramın altındaysa otomatik olarak Gram (`g`), üstündeyse Kilogram (`kg`) olarak gösterilir.
  - Maliyet kazancı 1 TL'nin altındaysa Kuruş (`Kr`), üstündeyse Türk Lirası (`₺`) olarak gösterilir.

### C. Kötüye Kullanım / Spam Engelleme (Device Cooldown System)
- Kullanıcıların puan kazanmak için onay butonuna ardı ardına basarak kahve ödüllerini saniyeler içinde suistimal etmesini engellemek amacıyla **günlük cihaz onay sınırları** uygulanmıştır:
  - **Telefon:** Günde en fazla **2 hak** (kullanıcının gün içinde telefonunu iki kez şarj edebileceği varsayımıyla).
  - **Araba ve Laptop:** Günde en fazla **1 hak**.
- **URL Serileştirme:** Alt menü butonları sayfayı tamamen yenilediği için (hard reload), kilitlenen cihazların durumları URL sorgu parametrelerindeki `sc` değişkenine JSON olarak serileştirilir. Sayfa yenilendiğinde durum URL'den geri yüklenir.
- **Görsel Kilit & Kalan Hak Bilgisi:** Sınır aşıldığında onay butonu pasifleşir (`🔒 Bugün İçin Zamanlandı`) ve altında uyarı uyarısı gösterilir. Sınır aşılmadığında ise butonun altında kaç hak kaldığı dinamik olarak yazılır (örn: *"Bu cihaz için bugün 1 şarj hakkınız kaldı"*).

### D. Tahmin Motoru & Uygulama İçi Bildirim Merkezi (Bell Inbox)
- **Tarihsel Veri Analizi:** Son 7 günün fiyat ve üretim verilerini çekip saatlik bazda şebeke baseline ortalamasını çıkaran `get_historical_average()` fonksiyonu geliştirilmiştir.
- **Tahmin Algoritması:** Bugünün canlı planını son 7 günün ortalamalarıyla kıyaslar ve 3 farklı proaktif bildirim üretir:
  1. **Yeşil Şarj Fırsatı:** Bugünün en temiz saati tarihsel ortalamadan temizse yeşil bir bildirim üretir (Örn: *"Bugün saat 13:00'te şebeke ortalamaya göre %12 daha temiz!"*).
  2. **Yüksek Maliyet Uyarısı:** Akşam puant saatlerindeki fiyat zirvelerini tespit ederek tasarruf önerileri sunar.
  3. **Ödül Hedefi Hatırlatıcısı:** Ödül hedeflerine kalan puanlar için kullanıcıyı teşvik eder.
- **🔔 Bildirim Zili:** Ekranın sağ üst köşesine okunmamış bildirim durumunu gösteren kırmızı noktalı (`🔔 🔴`) buton eklenmiştir. Tıklandığında üstten açılan özel renk kodlu bildirim kartları kutusu görünür.

### E. Alt Bölüm Tebrik Bildirimi (Bottom Toast)
- Streamlit'in mobil görünümü bozan ekran dışı toast pencereleri yerine; yeşil zamanlama onaylandığında alt menünün hemen üzerinde, mobil viewport sınırları içinde beliren özel kutlamalı inline tebrik bannerı (`🎉 Tebrikler! X Puan kazandınız.`) tasarlanmıştır.

### F. Simülasyon Sıfırlama Mekanizması
- Geliştiricilerin ve jürinin sistemi baştan test edebilmesi için Ödül Mağazası'nın en altına `🔄 Simülasyonu Sıfırla` butonu eklenmiştir. Tek tıkla tüm puanları, geçmiş şarj loglarını ve cihaz kilitlerini temizleyerek URL parametrelerini sıfırlar.

---

## 6. Güvenlik Sıkılaştırması (Security Hardening)
1. **Kimlik Bilgisi Koruması:** EPİAŞ API kullanıcı adı ve şifresi `.env` üzerinden yönetilir. `.env` dosyası ve API oturum önbelleğini tutan `.eptr2-tgt` dosyası Git takibinden çıkartılmıştır ([.gitignore](file:///c:/Users/06aly/OneDrive/Desktop/YeşilPriz/.gitignore)).
2. **XSS (HTML/Script Enjeksiyonu) Koruması:** URL sorgu parametrelerinden (`s`, `c`, `m`, `h`, `sc`) okunarak ekrana HTML formatında yansıtılan tüm veriler `app.py` üzerinde sıkı bir girdi doğrulamasından (beyaz liste kontrolü, tip dönüşümü ve karakter arındırma) geçirilir. URL'e yazılan hiçbir script kodu uygulamada çalıştırılamaz.

---

## 7. Gelir Modeli (Business Model) ve "Partner Ödülleri"
Yeşil Priz, son kullanıcıdan para istemez (Ücretsizdir).
* **Gelir Modeli (B2B Demand Response - Talep Tarafı Katılımı):** Akşam saatlerindeki (Puant) aşırı yüklenmeyi, kullanıcıları oyunlaştırma ile gece saatlerine kaydırarak önleriz. Trafoları rahatlattığımız için Enerji Dağıtım Şirketlerinden (Enerjisa, CK vb.) komisyon/hizmet bedeli alırız.
* **Ödül Ekosistemi:** Kullanıcıların kazandığı dinamik "Yeşil Puanlar", Profil sayfasında gerçek hayattaki ödüllere (Ücretsiz Kahve (1750 Puan), Getir ₺50 İndirimi (800 Puan), Fatura İndirimi (5000 Puan)) dönüşür. Puan eşikleri geçildikçe kilitler görsel bir animasyonla dinamik olarak açılır.

---

## 8. Jüri Savunma Notları ve Sıkça Sorulan Sorular (SSS)

> **Soru:** En iyi saat 11:00 diyorsun ama "Önlenen Karbon/Maliyet" gösteriyorsun. Neden "Tasarruf" demiyorsun?
> **Cevap:** Çünkü kullanıcı zaten günün en iyi saatindeyken (11:00) ile (11:00) arasındaki tasarruf farkı matematiksel olarak 0'dır. Kullanıcı ekranda 0 gördüğünde uygulamanın işe yaramadığını düşünür. Biz de Silicon Valley ürün standartlarındaki UX hilesini kullandık: Kullanıcıya akşamki pahalı (puant) tarifede şarj etseydi ne kadar zarar edecektiğini ("Önlenen Maliyet" olarak) göstererek psikolojik ödül mekanizmasını canlı tutuyoruz.

> **Soru:** Uygulama "Şarjı 03:00'e Ertele" diyor ama cihazın fişi takılı. Uygulama elektriği fiziksel olarak nasıl kesecek?
> **Cevap:** Harika bir soru! MVP (Demo) aşamasında olduğumuz için şimdilik kullanıcıyı "Lütfen cihazınızın zamanlayıcısını 03:00'e kurun" diye yönlendiriyoruz. Ancak Faz 2 (Gelecek Vizyonu) planımızda Apple HomeKit, Google Home ve Wi-Fi destekli Akıllı Priz (Smart Plug) entegrasyonlarımız var. Bu sayede işlem tamamen otomatik (Zero-Touch) gerçekleşecek. Bu uyarı metnini halihazırda onay butonumuzun içine bile entegre ettik.

> **Soru:** Herkese aynı Yeşil Puanı mı veriyorsunuz? İnsanlar neden bu puanı toplasın?
> **Cevap:** Hayır, algoritmamız tamamen dinamiktir. Elektrikli aracını erteleyip şebekeye büyük katkı sağlayan kişi 100 puan alırken, telefon şarj eden 15 puan alır. İnsanların bunu yapma sebebi ise kurguladığımız "B2B Partner Ödülleri" modelidir. Profil sekmesinde görüldüğü üzere, bu karbon tasarrufları doğrudan ücretsiz kahveye veya fatura indirimine dönüşmektedir. Parayı enerjiyi dengelediğimiz için kurumlardan alıyor, kullanıcıyı ise ödülle motive ediyoruz.