# Web Lead Automation — Roadmap

Bu roadmap'in amacı **olabildiğince kısa sürede kullanılabilir bir MVP çıkarıp gerçek müşteri aramaya başlamaktır**.

Ana prensip:

> Gelir üretmeyen veya ilk müşteriyi bulmayı geciktiren özellik MVP sonrasına bırakılır.

---

## MVP Tanımı

MVP tamamlandığında uygulama:

1. Kullanıcının seçtiği bölge ve sektörde işletmeleri bulacak.
2. Web sitesi olmayan işletmeleri ayıklayacak.
3. Lead'leri puanlayıp sıralayacak.
4. Lead durumlarını local CRM'de tutacak.
5. Seçilen bir lead için AI destekli kişiselleştirilmiş demo web sitesi üretecek.
6. Demo siteyi kullanıcıya önizletecek ve paylaşılabilir hale getirecek.
7. Lead'e özel kısa satış mesajı hazırlayacak.
8. Kullanıcının günlük olarak müşteri aramaya başlayabileceği basit bir arayüz sunacak.

Bunlar çalıştığında **MVP geliştirmesi durdurulacak ve ürün gerçek hayatta test edilmeye başlanacak.**

---

# Phase 0 — Foundation

## M0.1 — Proje iskeleti

- [x] Python proje yapısını oluştur
- [x] `pyproject.toml`
- [x] `.gitignore`
- [x] `.env.example`
- [x] Temel config yönetimi
- [x] Logging altyapısı
- [x] Test altyapısı

**Çıkış kriteri:**

Proje temiz ortamda kurulabiliyor ve test komutu çalışıyor.

---

# Phase 1 — Lead Finder

## M1.1 — Google Places istemcisi

- [x] Google Places API (New) entegrasyonu
- [x] Text Search desteği
- [x] Bölge + sektör sorgusu
- [x] Gerekli minimum field'ları çek
- [x] Timeout ve temel hata yönetimi
- [x] API anahtarını environment üzerinden al

Örnek sorgular:

```text
kuaför Gemlik Bursa
oto servis Gemlik Bursa
güzellik merkezi Bursa
emlak ofisi Nilüfer Bursa
```

## M1.2 — Website filtresi

- [x] Website bilgisi bulunan işletmeleri tespit et
- [x] Website bulunmayan işletmeleri ayrı listele
- [x] Eksik / belirsiz website durumunu güvenli şekilde işle

## M1.3 — Lead scoring v1

- [x] 0–100 arası skor
- [x] Website yokluğu
- [x] Telefon varlığı
- [x] Yorum sayısı
- [x] Rating
- [x] İşletme türü
- [x] Skor nedenlerini kullanıcıya göster

**Çıkış kriteri:**

Terminal/test katmanından gerçek bir bölge + sektör sorgusu yapıldığında, web sitesi olmayan işletmeler skorlanmış şekilde dönebiliyor.

---

# Phase 2 — Minimal CRM

## M2.1 — SQLite veri katmanı

- [x] SQLite database oluştur
- [x] Lead kaydı
- [x] Harici işletme kimliği ile duplicate kontrolü
- [x] Lead status
- [x] Kullanıcı notu
- [x] Created / updated timestamp

İlk durumlar:

```text
NEW
CONTACTED
INTERESTED
WON
LOST
```

## M2.2 — Lead geçmişi

- [x] Daha önce görülen işletmeyi işaretle
- [x] Daha önce iletişime geçilen lead'i göster
- [x] WON / LOST lead'leri yeni arama sonuçlarından ayırt et

**Çıkış kriteri:**

Uygulama kapatılıp yeniden açıldığında satış pipeline bilgileri kaybolmuyor.

---

# Phase 3 — Kullanılabilir Dashboard

## M3.1 — Streamlit arayüz

- [x] Bölge input'u
- [x] Sektör input'u / preset seçenekleri
- [x] `Lead Ara` butonu
- [x] Sonuç tablosu
- [x] Lead score sıralaması
- [x] Website durumu
- [x] Telefon varlığı
- [x] Rating / yorum bilgisi

## M3.2 — Lead detay ekranı

- [x] Lead detaylarını göster
- [x] Score açıklaması
- [x] CRM status değiştir
- [x] Not ekle
- [x] Google Maps / işletme kaynağına gitmek için bağlantı

## M3.3 — Hızlı filtreler

- [x] Sadece website olmayanlar
- [x] Minimum skor
- [x] Sadece telefon numarası olanlar
- [x] CRM status filtresi

**Çıkış kriteri:**

Kullanıcı kod veya terminal kullanmadan uygulamayı açıp günlük lead listesi oluşturabiliyor.

---

# Phase 4 — AI Website Demo Creation Automation

Bu faz MVP'nin satış tarafındaki temel fark yaratıcı özelliğidir.

Amaç, seçilen yüksek potansiyelli bir lead için **dakikalar içinde müşteriye gösterilebilir kişiselleştirilmiş tek sayfalık demo web sitesi** üretmektir.

MVP'de AI'ın her müşteri için sıfırdan serbest biçimde uygulama kodu yazması hedeflenmez. Daha hızlı, ucuz ve güvenilir bir yaklaşım kullanılacak:

```text
Lead verisi
   ↓
AI içerik + marka önerisi
   ↓
Test edilmiş demo template
   ↓
Kişiselleştirilmiş statik site
   ↓
Preview / paylaşılabilir demo
```

## M4.1 — Demo template foundation

İlk MVP için **tek güçlü ve sektörler arası kullanılabilir landing page template** yeterlidir.

- [x] Responsive tek sayfalık demo template
- [x] Hero alanı
- [x] Hizmetler
- [x] Hakkında
- [x] Güven / sosyal kanıt alanı
- [x] İletişim
- [x] WhatsApp CTA
- [x] Telefon CTA
- [x] Maps / adres alanı
- [x] Mobil uyumluluk
- [x] Demo olduğunu belirten uygun preview işareti

İlk satışlardan sonra gerekirse ayrı sektör template'leri eklenir:

- Kuaför / berber
- Güzellik merkezi
- Oto servis
- Klinik
- Emlak
- Genel kurumsal

## M4.2 — AI içerik üretimi

- [x] LLM API entegrasyonu
- [x] İşletme adı ve sektöründen hero başlığı üret
- [x] Kısa işletme tanıtımı üret
- [x] Hizmet başlıkları ve açıklamaları üret
- [x] CTA metinleri üret
- [x] SEO title / description taslağı üret
- [x] Sektöre uygun ton belirle
- [x] Halüsinasyonları azaltmak için bilinmeyen gerçekleri uydurmama kuralı
- [x] Üretilen içeriği kullanıcıya düzenlet

AI yalnızca bilinen işletme verisini ve güvenli genel sektör bilgisini kullanmalı. İşletmenin sahip olmadığı hizmetler, ödüller, müşteri sayıları veya doğrulanmamış iddialar gerçekmiş gibi yazılmamalıdır.

## M4.3 — Görsel ve tema kişiselleştirme

- [x] Sektöre göre tema / stil preset'i seç
- [x] Renk paleti önerisi
- [x] İşletme adı / logo alanı
- [x] Demo için güvenli placeholder veya lisansı uygun görsel desteği
- [x] İzinsiz işletme fotoğraflarını kalıcı olarak kopyalamama

MVP için özel AI görsel üretimi zorunlu değildir; satış dönüşümüne etkisi kanıtlanırsa daha sonra eklenir.

## M4.4 — Demo oluşturma pipeline'ı

Dashboard üzerinden:

```text
Lead seç
↓
Demo Oluştur
↓
AI içerikleri üret
↓
Template'i doldur
↓
Dosyaları oluştur
↓
Preview aç
```

- [x] `Demo Oluştur` aksiyonu
- [x] Lead başına ayrı demo slug / klasör
- [x] Tekrar üretme desteği
- [x] Kullanıcı düzenlemelerini koruyabilecek basit yapı
- [x] Oluşturma hatalarını anlaşılır göster

## M4.5 — Preview ve paylaşım

- [x] Local preview
- [x] Tek tık / tek komutla preview oluşturma
- [x] En az bir paylaşılabilir preview deployment yöntemi
- [x] Demo linkini CRM kaydına bağla
- [x] Eski / kaybedilmiş lead demolarını temizleme yolu

**Çıkış kriteri:**

Dashboard'da bir lead seçilip `Demo Oluştur` denildiğinde, işletme adı/sektörü/iletişim bilgileriyle kişiselleştirilmiş profesyonel tek sayfalık bir demo hazırlanıyor ve kullanıcı müşteriye gösterebileceği bir preview elde ediyor.

Hedef operasyon süresi:

> Bir lead için ilk demo hazırlama: **5 dakikanın altında insan müdahalesi**.

---

# Phase 5 — Outreach Assistant

Bu aşamada **otomatik spam gönderimi yapılmayacak**. Sistem kullanıcıya hızlı iletişim kurması için yardımcı olacak.

## M5.1 — Satış mesajı üretimi

- [x] İşletme adına özel WhatsApp metni
- [x] Hazırlanan demo linkini mesaja ekleme seçeneği
- [x] Kısa telefon görüşmesi açılışı
- [x] Alternatif mesaj şablonları
- [x] Mesajı tek tıkla kopyalama

Örnek yaklaşım:

```text
Merhaba, işletmenizi internette incelerken mevcut bir web sitenize rastlamadım.
İşletmeniz için nasıl görünebileceğini göstermek amacıyla kısa bir demo hazırladım...
```

Mesajların yanıltıcı, saldırgan veya işletme adına içerik yayınlanmış izlenimi vermemesine dikkat edilecek.

## M5.2 — İletişim takibi

- [x] `CONTACTED` durumuna hızlı geçiş
- [x] Son iletişim tarihi
- [x] Kısa görüşme notu
- [x] Takip edilmesi gereken lead'leri göster

## M5.3 — Oturumdan bağımsız CRM

- [x] SQLite kayıtlarından bağımsız CRM sayfası
- [x] İşletme adı ve CRM durumu filtreleri
- [x] CRM notu, durum, son görüşme, takip tarihi ve demo erişimi
- [x] Outreach Assistant için mevcut CRM kayıtlarından seçim
- [x] Dashboard'da CRM durumu değişikliklerini yeniden yükleme
- [x] Kullanıcı ortamında yenileme / yeniden başlatma kabulü (26 Aralık 2026, 12/12 PASS)

Saha bulguları ve regresyon kapsamı: [MVP kabul kaydı](docs/MVP_ACCEPTANCE_2026-12-25.md).

**Çıkış kriteri:**

Kullanıcı bir lead bulduktan sonra demo linki dahil kişiselleştirilmiş satış metnini birkaç saniye içinde alıp iletişime geçebiliyor.

---

# MVP STOP POINT

Aşağıdaki uçtan uca senaryo çalıştığında **yeni özellik geliştirmeyi geçici olarak durdur:**

```text
Uygulamayı aç
↓
Gemlik + Kuaför seç
↓
Lead Ara
↓
Web sitesi olmayan işletmeleri gör
↓
Score'a göre sırala
↓
Yüksek skorlu bir lead aç
↓
Demo Oluştur
↓
AI tarafından kişiselleştirilmiş demo siteyi kontrol et
↓
Paylaşılabilir demo linkini al
↓
Demo linkli satış mesajını kopyala
↓
İşletmeyle iletişime geç
↓
CRM durumunu CONTACTED yap
```

**Durum (26 Aralık 2026):** M5.3 teknik kabulü 12/12 PASS, 153/153 otomatik test başarılı; PR #19 main'e birleştirildi. Gerçek ücretli satış ve dönüşüm doğrulaması henüz yapılmadı. Yeni özelliklerden önce kontrollü saha pilotu.

Bu noktadan sonra amaç:

- Her gün gerçek lead'ler bulmak
- En iyi lead'ler için hızlı demo üretmek
- İşletmeleri aramak / mesaj atmak
- Demo ile yapılan satışın dönüşüm oranını ölçmek
- Hangi sektörlerin daha iyi cevap verdiğini görmek
- İlk ücretli müşteriyi kazanmak

**İlk gerçek kullanım verisi gelmeden büyük mimari değişiklik yapılmamalıdır.**

---

# Phase 6 — Automation & MCP

Manuel / yarı otomatik sürecin gerçekten çalıştığı kanıtlandıktan sonra otomasyon artırılır.

## M6.1 — MCP server

Planlanan tool'lar:

```text
search_business_leads
get_business_lead
list_tracked_leads
update_lead_status
generate_website_demo
generate_outreach_message
```

## M6.2 — Günlük otomasyon

- [ ] Sektör / bölge tarama planları
- [ ] Duplicate engelleme
- [ ] Yeni yüksek skorlu lead raporu
- [ ] Günlük satış listesi
- [ ] Demo oluşturmaya uygun lead önerileri

## Demo Engine V2 — görsel satış kalitesi (M6.3 öncesi pilot)

- [x] Kuaför/berber için opt-in, farklı yerleşimli Editorial ve Studio tasarımları
- [x] AI üretimi temsili görsel, görünür açıklama, self-contained HTML
- [x] Müşteri odaklı AI metin yönergesi; doğrulanmamış iddiaları önleme
- [x] V1 manifest uyumluluğu ve yerel otomatik regresyon
- [x] V2.3 Windows local masaüstü/mobil görsel kabul (bc48e2a CI başarılı)
- [x] V2.4 doğrulanmış hizmetlere özel, temsili kart görselleri ve iletişim düzeni; yerel kabul
- [ ] Bütünleşik son aday CI ve PR onayı
- [x] V2.5 iki bağımsız fotoğraf seti, isteğe bağlı temsili ilham galerisi; yerel kabul
- [ ] Diğer sektörlere genişleme; demo varyantı bazında gerçek satış dönüşümü ölçümü

Bkz. [pilot geliştirme ve QA kaydı](docs/DEMO_ENGINE_V2_PILOT.md).

## M6.3 — Demo automation v2

- [ ] Yüksek skorlu lead'ler için demo hazırlama kuyruğu
- [ ] Birden fazla sektör template'i
- [ ] AI görsel üretimi gerektiğinde entegrasyon
- [ ] Otomatik preview deployment
- [ ] Demo kalite kontrolleri

## M6.4 — Follow-up önerileri

- [ ] İletişimden sonra belirli süre geçen lead'leri bul
- [ ] Takip mesajı taslağı üret
- [ ] Kullanıcı onayı olmadan mesaj gönderme

---

# Phase 7 — Revenue Expansion

Gerçek müşteriler geldikten sonra değerlendirilecek.

- [ ] Bakım / hosting aboneliği takibi
- [ ] Domain yenileme hatırlatmaları
- [ ] Upsell fırsatları
- [ ] SEO paketi
- [ ] Google Business optimizasyonu
- [ ] Randevu sistemi
- [ ] Çoklu dil
- [ ] Aylık bakım paketleri

---

# MVP Sonrasına Bilerek Ertelenen Teknik Konular

Aşağıdakiler ihtiyaç ortaya çıkmadan geliştirilmemelidir:

- PostgreSQL migration
- FastAPI backend
- Next.js / React dashboard
- Docker / Kubernetes
- Gelişmiş cloud altyapısı
- User authentication
- RBAC
- Multi-tenancy
- Queue sistemi
- Redis
- Event-driven architecture
- Mikroservisler
- Gelişmiş observability
- Mobil uygulama
- Çoklu AI provider orchestration
- Tam otonom outreach

Bunlar kötü fikirler değildir; **ilk müşteriyi kazanmadan önce yanlış önceliktir.**
Not: MVP'deki paylaşılabilir demo için gereken minimum deployment çözümü bu ertelemenin dışındadır.

---

# Önerilen İlk Hedef Sektörler

İlk test için küçük bir sektör havuzu kullanılmalı:

1. Kuaför / berber
2. Güzellik merkezi
3. Oto servis
4. Emlak ofisi
5. Nakliyat firması
6. Düğün salonu / organizasyon
7. Yerel yapı / tadilat işletmeleri

Başlangıç bölgesi:

```text
Gemlik → Bursa → yakın ilçeler
```

Önce dar bölgede demo, satış mesajı ve teklif doğrulanacak; sonra ölçeklenecek.

---

# Takip Edilecek Basit Metrikler

İlk aşamada yalnızca gelirle ilişkili metrikler tutulmalı:

- Bulunan lead sayısı
- Website olmayan lead sayısı
- Demo oluşturulan lead sayısı
- İletişime geçilen lead sayısı
- Cevap veren lead sayısı
- Demo görüntüleme / geri dönüş sayısı (ölçülebiliyorsa)
- Görüşme sayısı
- Teklif sayısı
- WON sayısı
- Satış tutarı

Örnek funnel:

```text
100 lead
  ↓
40 uygun lead
  ↓
15 demo
  ↓
15 iletişim
  ↓
5 cevap
  ↓
2 görüşme
  ↓
1 satış
```

Gerçek oranlar ölçüldükçe lead scoring, demo yaklaşımı ve sektör seçimi buna göre güncellenecektir.

---

# Definition of Done — MVP

MVP ancak aşağıdakilerin tamamı sağlandığında bitmiş sayılır:

- [ ] Temiz kurulum başarılı
- [ ] Google Places gerçek sorgusu başarılı
- [ ] Website filtresi çalışıyor
- [ ] Lead scoring çalışıyor
- [ ] Duplicate kontrolü çalışıyor
- [ ] SQLite CRM çalışıyor
- [ ] Streamlit dashboard kullanılabilir
- [ ] Lead status ve notlar kalıcı
- [ ] AI ile lead'e özel demo içerikleri üretilebiliyor
- [ ] Demo template otomatik doldurulabiliyor
- [ ] Demo preview çalışıyor
- [ ] Paylaşılabilir demo linki üretilebiliyor
- [ ] Demo linkli outreach mesajı üretilebiliyor
- [ ] Temel testler yeşil
- [ ] README kurulum adımları doğrulanmış
- [ ] Gerçek bir günlük lead listesi üretildi
- [ ] En az bir gerçek lead için uçtan uca demo üretildi

Sonrasında geliştirme durdurulur ve saha testi başlar.
