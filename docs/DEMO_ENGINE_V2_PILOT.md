# Demo Engine V2 — kuaför/berber pilotu

Tarih: 2026-12-26. Başlangıç: teknik MVP kabul edildi (153 test).
Amaç: gerçek potansiyel müşteriye gönderilen demonun görsel kalitesini, güvenini ve satışa uygunluğunu artırmak. Dönüşüm henüz ölçülmedi.

## V1 görsel inceleme bulguları

- Fotoğraf yerine tekrarlanan işletme adı ve boş görsel panel; mor genel tema.
- Satıcıya hitap eden üretim/teknik metinler, gereksiz kart numaraları ve geniş boşluklar.
- Sabit demo etiketi CTA alanına yaklaşabiliyor; hosting rozeti harici bir unsur.
- İletişim ve iç navigasyon daha önce kullanıcı tarafından kabul edildi. Bu işlevler korunmalı.
- Gerçek işletme fotoğrafı, hizmetleri veya doğrulanmamış satış vaatleri kopyalanmamalı.

## Pilot kapsamı ve kararlar

- Klasik düzen varsayılan ve geri dönüş yolu; mevcut kayıtlar otomatik değiştirilmez.
- Bakım & Stil teması altında iki ayrı V2 kompozisyonu: koyu Editorial (yan yana hero, kartlar), açık Studio (ortalanmış hero, geniş fotoğraf, liste düzeni). Renkler sabittir.
- Tek özgün AI temsili saç bakım fotoğrafı; 1200×800 WebP, ~78 KiB; işyeri/çalışan fotoğrafı değildir. Görsel altı açıklama görünür. HTML içine gömülür, yayıncının tek dosyalı yapısı korunur.
- V2'de kalıcı demo uyarısı normal belge akışındadır; dekoratif numaralar, teknik filler ve eksik iletişim alanı placeholder'ları kaldırıldı.
- Responsive CSS, klavye focus ve reduced-motion; gerçek tarayıcı görsel kabulü bekliyor.
- CTA güvenli hedef çözümlemesi ve escaped HTML korunur; telefon numarasından WhatsApp türetilmez. AI içerik promptu müşteri odaklı, yalnızca doğrulanmış gerçeklere bağlı; eski taslaklar otomatik yeniden yazılmaz.
- Manifest v1'e opsiyonel layout alanı eklendi. Eski manifest classic kabul edilir. Bilinmeyen layout ve uyumsuz tema reddedilir.
- Netlify yayınlama ve CRM şeması değişmedi. Tüm çıktı dizini yayınlandığından izole QA klasörü kullanılması gerekir. Bu aşamada gerçek demo yayınlanmadı.

## Kontroller

- Python 3.12 ortamında 158 pytest başarılı (153 mevcut + 5 yeni test sonucu).
- Yeni testler: 2 varyantın manifest roundtrip, gerçek gömülü WebP, noindex, CTA ve anchor; eski manifest; geçersiz layout ile dosyayı koruma; HTML escaping ve eksik iletişim.
- İki sentetik HTML üretildi (~112 KiB). Tarayıcı görsel testi çalıştırılamadı: sistem Chromium launcher'ı mevcut, çalıştırılabilir Chromium binary yok; Playwright indirme adresi HTTP 403 döndürdü. Ekran görüntüsü/mobil taşma testi PASS olarak sayılmadı.
- Gerçek AI API isteği ve Netlify yayınlama yapılmadı; CI ve kullanıcı local kabul bekliyor.

## Local kabul (yayınlamadan)

1. İzole demo çıktı dizini, test CRM veritabanı ve mevcut test çalışma akışını kullan; gerçek demo dizinine yazma. Netlify publish/cleanup yapma.
2. Kuaför/berber lead'ini seç, gerekirse yeniden AI metni üret; metnin müşteriye hitap ettiğini ve belirtilmeyen hizmet/iddia içermediğini kontrol et.
3. Bakım & Stil > Editorial seç; oluştur ve local preview aç. Görsel ve temsili açıklama, monogram, kontrast, masaüstü ve dar ekran kontrolü.
4. Studio ile tekrarla; kompozisyon değişmeli. 320–390 px genişlikte yatay taşma olmamalı.
5. Hizmetler/Hakkımızda/İletişim iframe içinde kaydırmalı; telefon, konum geçerli hedeflere yönelmeli. WhatsApp yalnız doğrulanmış numarayla görünmeli.
6. Uygulamayı yeniden aç, seçilen layout ve içerik korunmalı. Classic seçerek V1'e geri dönülebilmeli.
7. Görsel kabul ve CI sonrası ayrı yayın kararı ver. Mevcut hub'ı izinsiz yayınlama.

## Sonraki dilim

Hizmetlere özel görsel setleri (yalnız doğrulanmış hizmetler; temsili etiket), galeri,
daha fazla sektör ve görsel çeşitlilik. Saha satış pilotu ile cevap/görüşme/satış oranlarını
ölçmeden V2'nin ticari başarısı doğrulanmış sayılmaz.

## 26 Aralık — V2.3 / V2.4 Windows yerel kabul

- V2.3, PR 20 bc48e2a: 158/158 yerel test, CI 51983942772 başarılı. Gerçek Edge 1440/390/320 CSS px, 9/9 yatay taşma yok ve 27/27 iframe navigasyonu. V1'de mevcut demo rozeti örtüşmesi, V2'de metin ağırlıklı kartlar ve iletişim boşluğu tespit edildi.
- V2.4: yeni özgün AI temsili fotoğraf seti (saç kesimi, sakal bakımı, fön), üç panelli tek 1050×700 WebP, 62.424 bayt. Görseller gerçek işletmeye ait değildir. Tek gömülü varlık, ağ isteği/artı bağımlılık yok. Başlık ve operatörün doğruladığı hizmet arasındaki tam normalize kategori eşlemesi zorunlu; AI açıklaması, sektör veya doğrulanmamış hizmetten fotoğraf türetilmez. Tekrarlanan kategori bir fotoğraf, bilinmeyen kart metin olarak kalır. Her fotoğrafın yanında temsili açıklama.
- Doğrulanmış hizmetler isteğe bağlı manifest alanında korunur; eski manifest boş liste kabul edilir. V1 HTML düzeni değişmedi. İki V2 şablonunda iletişim alanı iki sütun, mobilde tek sütun; sabit hızlı iletişim için alt güvenli boşluk bırakılır.
- Monster izole sentetik kabul: 163/163 pytest (Python 3.13.7), smoke test, gerçek Streamlit UI'da üretme/yeniden açma/filtreyi boşaltıp yeniden oluşturma/V1'e dönüş, paket içeriğinde iki WebP ve ZIP bütünlüğü PASS. İlk offline wheel denemesinde mevcut venv'de setuptools eksik; QA dizininde cache'den ayrı setuptools/wheel ile başarı. Ana çalışma ortamı değiştirilmedi.
- Gerçek Edge: üç tasarım × 1440/390/320 px, 9/9 taşma yok; 27/27 iframe anchor hedef görünür. Mobilde iletişim paneli hızlı iletişim çubuğunun üstünde erişilebilir. İki V2'de doğru üç farklı görsel, açıklamalar ve iletişim düzeni görsel olarak incelendi. HTML <250 KB; telefon/harita hedefleri korunuyor, doğrulanmamış WhatsApp yok.
- Aday sentetik; müşteri verisine, gerçek CRM ve demo dizinine dokunulmadı. Netlify/AI/Places çağrısı, merge ve deploy yapılmadı. Açık PR'a skip-ci commit; son toplu CI ve kullanıcı onayı bekleniyor. V2.5: alternatif fotoğraf setleri ve isteğe bağlı galeri; satış başarısı henüz ölçülmedi.

## 26 Aralık — V2.5 fotoğraf seti ve ilham galerisi

- Editorial / Studio'dan bağımsız **Sıcak (varsayılan)** ve **Atölye** hero seçenekleri. Yeni AI üretimi özgün dört panelli 1104×736 WebP 79.226 bayt: alternatif aydınlık stüdyo hero ve üç farklı ilham görseli. Her görsel temsili; işletme fotoğrafı/portföyü/ürün/hizmet örneği değildir. Hizmet kartlarının V2.4 doğrulanmış kategori kuralı değişmedi.
- Galeri varsayılan kapalı, operatör seçerse üç görsel ve menü bağlantısı; kapalıyken bölüm ve bağlantı yok. Görseller tek gömülü varlık olarak paylaşılır. İki yeni isteğe bağlı manifest alanı; eski taslaklar Sıcak/kapalı. Classic'e dönüşte Sıcak/kapalı; Classic'te V2 tercihi ve geçersiz değer reddedilir. Var olan demo, operatör yeniden üretmedikçe değişmez.
- 174/174 yerel pytest (Python 3.13.7); iki eski testin HTML body özelliği beklentisi varsayılan Sıcak ile güncellendi. Gerçek Streamlit AppTest galeri açık/kapalı, set değişimi, kaydetme-yeni oturum, Classic geri dönüş PASS. Smoke, offline wheel ve üç WebP/HTML paket bütünlüğü PASS. 8 kombinasyon üretildi; en büyük tüm görselli Sıcak+galeri örneği 306.683 bayt, Atölye+galeri 201.084 bayt.
- Gerçek Edge: iki layout × iki set (galeri açık) × 1440/390/320 px = 12/12 taşma yok, 48/48 iframe menü hedefi görünür; dış sayfa kaymadı. Her fotoğraf panelinin pozisyonu ve kaynak varlığı doğrulandı. Studio/Atölye geniş hero aşırı büyümemesi için 860 px ile sınırlanıp üç genişlikte tekrar kabul edildi. Masaüstü/mobil görseller incelendi. Mobil galeri uzun olduğundan varsayılan kapalı kalması tercih edildi.
- Gerçek CRM/demo dizini, AI/Places/Netlify ve main değişmedi; yeni CI, merge ve deployment yok. Sıradaki V2.6 diğer sektörler veya önce mevcut kuaför/berber pilotunu gerçek doğrulanmış bilgiyle değerlendirme. Öneri: satışa başlamadan en az birkaç gerçek işletmeye özel, yayımlanmamış demo ile kullanıcı kabulü; gerçek dönüşüm verisi olmadan başarı iddiası yok.
