# LESSONS.md — Dersler ve Anti-Pattern'ler

> Geçmiş hatalardan çıkan dersler. Usta bunları bilir ve aynı çukura ikinci
> kez düşülmesine izin vermez. `/ders <olay>` komutuyla yeni ders eklenir.
> Bu dosya projeler arası taşınır — dersler birikir.
>
> ⚠️ **NUMARA UZAYI ORTAKTIR.** Bu dosya ile projenin kökündeki `ai/LESSONS.md`
> **aynı L-NNN numaralarını paylaşır**; buradaki sürüm genelleştirilmiş,
> oradaki proje ayrıntılıdır. Yeni ders eklerken **iki dosyadaki en büyük
> numaraya** bak (bkz. `DECISIONS.md` #003).

---

## L-034 — 2026-12-10 — Geciken kapanış aynı seansın kanıtını gerektirir

Bir fiyatlı iş kapanış penceresini aşarsa, sonraki güne ait kotasyonla
önceki seansın açığı kapatılamaz. Gecikmiş teslimde rapor seansını sabitle.
Tam makbuzu ancak aynı güne ait kaynak kapanışı, mühürlü değerleme ve
bildirim servisinin teslim kimliği bulunduğunda kaydet.

## L-033 — 2026-11-26 — Kod özeti ayar değişikliğini yakalamaz

Tekrarlanabilir deneylerde davranışı belirleyen ayarları sonuçtan önce
mühürle. Birden fazla defter yazan çevrimde sözleşmeleri yazıma başlamadan
önce birlikte doğrula. Kaynak takvimi ile işlem takvimini ayrı tut.

## L-030 — 2026-11-19 — Karar makbuzu kapanış raporu değildir

Gün içi durum tekrar etmese bile gün sonu raporu ayrı kimlikle teslim
edilmeli. Gerçekleşen işlemleri olay defterinden say ve Telegram makbuzunu
yeniden denemelerde kullanılabilecek şekilde sakla.

## L-028 — 2026-10-29 — Tam replay ve operasyon yedeği farklı kapsamlardır

Tekrar edilen defter/kod büyümeyi katlar. Ortak mühürlü parçalar eski kapsülleri
bozmadan saklanabilir; okuyucular ve yedekleme birlikte sınanmalıdır. Operasyon
yedeği kapsülleri dışarıda bırakıyorsa kapsamı açıkça etiketlenmeli, tam geçmiş
seçeneği ve eski kanıt korunmalıdır. Daha küçük ZIP, tek başına tam kurtarma
kanıtı değildir; manifest, muhasebe ve eski/yeni replay davranışı ayrı sınanır.

## L-027 — 2026-10-28 — Maliyet engeli veri arızası değildir

**Olay:** Geçerli GRAM kotasyonu geniş makas nedeniyle alımı durdurdu;
`advisor/service.py:323` bütün veri bekleme kararlarını aynı kümeye koyunca
`advisor/watchdog.py:76` maliyet engelini veri arızasına çevirdi. Ekim aktif
defterinin 59 engelli kararının 57'si makas, 2'si kaynak yokluğuydu. Gerçek
arşiv kopyasıyla alarm tekrarlandı: `docs/HATA-DENETIMI-2026-10-28.md`.

**Ders:** Karar kapısı ile işletim alarmı ayrı sınıf kodları taşımalı; gerçek
veri hatası görünür kalırken normal işlem maliyeti alarm gürültüsü üretmemeli.
Alım eşiği ve koruyucu çıkış gevşetilmez. 2026-10-29: yerel düzeltme ve tetikleyici testleri geçti; üretim yayını bekliyor.

---

## L-026 — Üretici doğru olsa da tüketici güncel olmayabilir

Günlük iş yarım fiyat barını doğru dışlayabilir; ertesi sabah karar verici
önceki tam barı çekmiyorsa eski veriyle işlem açabilir. Tüketici beklediği
tam tarihi zorlamalı, geçici kopyada tamamlamalı ve hata halinde eski arşivi
bozmadan yeni işlemi kapatmalıdır. Açık koruyucu çıkışlar sürmelidir.

---

## L-025 — Son durumun doğruluğunu bağımsız veriyle sınama

Eski makbuz iyileşmenin teslimi değildir. Son fiyat başka günün gerçekleşmesi değildir.
Beklenen evreni gözlenen satırlardan türetme; öğrenmenin vadesini sonradan değiştirme.
Eksik veri başarısızlığı görünür kalsın. Korumayı eski hatayı geri koyarak da sına.

---

## L-024 — Zamanlayıcı ayarı çalışma kanıtı değildir

Nominal sıklık yerine gerçek başlangıç, bitiş ve arşiv teslim aralığını ölç.
Kurulu olmayan runner dosyası çalışan otomasyon diye belgelenemez.

---

## L-023 — Koruyucu çıkışın kapısını ayrı sına

Eski analiz yeni alımı engelleyebilir; güvenilir güncel fiyatla mevcut stop
çalışmaya devam etmelidir. Testi eski hatayı geri koyarak da sına.

---

## L-022 — Karar, muhasebe ve teslimi uçtan uca sına

Bir kararın doğru olması, miktarın bütçeye sığdığını veya kaydın kullanıcıya teslim
edildiğini göstermez. Al → tekrar → yeniden başlat → sat → katkı zincirini davranışla
sına. Katkıyı getiri sayma. Ekrandaki kırpılmış veriyle performansı yeniden başlatma.
Retry döngüsünün son denemesi başarısızsa süreç mutlaka hata vermeli.

---

## L-021 — Zamanlanmış bir işin GÜNÜ, başladığı an değildir

**Olay.** Rapor arşivinde iki gün eksikti ve hiçbir hata fırlamamıştı: bir
günün raporu hiç oluşmadı, bir diğerininki ertesi günün adıyla yazılıp o günün
gerçek koşusu tarafından ÜZERİNE YAZILDI (kalıcı kayıp). Aynı kaymadan
Pazartesiye bağlı bir iş bir hafta hiç koşmadı ve bir günün kaydı hiç yazılmadı.

**Sebep.** "Bu koşu hangi gün için?" sorusunun cevabı işin BAŞLADIĞI andan
okunuyordu. Zamanlayıcılar gecikir (GitHub Actions cron'unda ölçüldü: nominal
15 dakikalık iş gerçekte 1-3,5 saatlik ritim, günlük işte 8,5 saate varan
gecikme). Gecikme yerel gece yarısını aştığında iş kendini **ertesi günün
işi** sanır ve gün etiketine bağlı ne varsa (dosya adı, haftanın günü, veri
kesim günü) hep birlikte kayar.

**Neden testler görmedi.** Testler "zamanlama saati doğru mu?" diye soruyordu.
Sorulması gereken *"iş o saatte mi koştu?"* idi — ve onun cevabı bizde değil.

**Kural.** Zamanlanmış bir iş için "bugün" diye bir şey yoktur; **slot**
vardır. Gün, kaçırılmamış son slottan hesaplanır; slot saati config'te durur ve
workflow'daki cron'a **testle** bağlanır ki ikiz değer sessizce ayrışmasın.
`date.today()` / `local_today()` işin ne zaman başladığını doğru söyler —
hangi iş olduğunu değil. İkisi nominal saatte çakışır, gecikmede ayrışır ve
tam o anda hiçbir alarm çalmaz.

**Bonus kural.** Geriye dönük "boşluğu doldurma" cazip gelir; ölçüm üreten bir
sisteme geç yazılan kaydı "canlı" diye işaretlemek karnenin ölçtüğü şeyi bozar.
Boşluk bırakılıp açık iş olarak yazılmalı.

---

## L-020 — Bir arızayı düzeltirken ölçümün VAR OLMA ŞARTINI yok etme

**Olay:** Bir fark metriği (piyasa fiyatı ile teorik fiyat arasındaki sapma)
bozulmuştu, çünkü teorik bacak yanlış enstrümandan besleniyordu. Düzeltme
"iki bacak da AYNI kaynaktan, AYNI zaman damgasıyla gelsin" oldu ve tüm
belirtiler geçti: değer makul aralığa döndü, yanlış alarmlar durdu, oynaklık
çöktü. Herkes bunu başarı saydı.

Oysa o metrik **tanım gereği iki BAĞIMSIZ fiyatın farkıydı.** Sağlayıcı zaten
piyasa fiyatını kendi diğer alanlarından türetiyordu; iki bacağı aynı yere
bağlamak, paylarındaki ortak terimi cebirsel olarak **sadeleştirdi**. Metrik
artık piyasayı değil sağlayıcının kendi sabit çarpanını ölçüyordu — günlerce
aynı değeri verdi, bir gün varyansı **tam sıfır** çıktı.

**Anti-pattern:** *"Sayı düzeldi → düzeltme çalıştı."* Varyansın çökmesi iki
şeyin işareti olabilir: **gürültü gitti** ya da **ölçüm gitti**. Bunları ayıran
soru "sayı makul mü?" değildir.

**Doğru refleks — bir veri kaynağını değiştirmeden önce sor:**
> **"Bu metriğin var olabilmesi için hangi iki şeyin bağımsız olması gerekiyor?
> Değişiklikten sonra hâlâ bağımsızlar mı?"**

**Kalıcı koruma:** Bağımsızlık varsayımını **üretim verisi üzerinde** ölçen bir
nöbetçi kur (iki serinin oranı bir sabite çöküyor mu?), kimliğe düşen kayıtları
silme — **işaretle ve ölçüm dışına al**, ve durumu kullanıcının her gün gördüğü
yere bas.

**İkinci ders:** Bu sınıfı **sentetik test yakalayamaz.** Test fixture'larında
iki seri bağımsız kurulduğu için kimlik hiç oluşmaz; koruma testi *vacuous*
geçer. Fixture'ı rejimli kur ve nöbetçiyi ayrıca **gerçek üretim verisine karşı
iki yönlü** doğrula: bozuk dönemde ateşlemeli, sağlam dönemde ateşlememeli.

**Üçüncü ders:** İki bağımsız denetçi aynı olguyu **zıt** okuyabilir (biri
"düzeltme çalıştı", öbürü "metrik öldü"). Konsensüs aramak yanlış cevabı
verebilir; ayıran şey ikisinin öngörüsünü **ayırt eden bir ölçüm koşmaktır**.

---

## L-019 — Döngüsel test, kaynağın altındaki enstrümanın değişmesini göremez

**Olay:** Sistemin çekirdek metriği, bir fiyat sağlayıcısından gelen "sürekli"
görünen bir seriye dayanıyordu. Sağlayıcı, sembolü değiştirmeden **altındaki
enstrümanı değiştirdi** (vadeli bir kontratın vadesi doldu, kotasyon bir sonraki
vadeye atladı). İki enstrüman arasındaki taşıma maliyeti farkı metriğe doğrudan
girdi ve metrik haftalarca sabit bir hatayla ölçüldü. **Kod değişmedi, kaynak
değişti.** Bu arada eşik-tabanlı bir alarm günlerce boşuna ateşledi.

**Neden yüzlerce test yakalamadı — hepsi DÖNGÜSELDİ:**

```
beklenen = formul(girdi_a, girdi_b)
assert kayitli_sonuc == beklenen
```

Bu, **aritmetiğin doğru yapıldığını** doğrular; girdinin doğru şeyi ölçtüğünü
değil. Girdi yanlış kaynaktan gelse test yine yeşildir. Türetilmiş bir büyüklüğü
kendi girdileriyle sınamak ölçüm değil **totolojidir**.

**İşin acısı:** bağımsız tanık zaten sistemin içindeydi — başka bir kaynak aynı
büyüklüğü ayrıca veriyordu ve bir test onu ayrıştırmayı bile biliyordu. Kimse
iki ucu birbirine bağlamamıştı.

**Ders:** Dış dünyadan gelen her seri için iki soru sorulur:

> 1. *"Bu sayının doğruluğunu, onu üreten kaynaktan **bağımsız** neyle sınıyorum?"*
> 2. *"Bu sembol sabit bir şeyi mi gösteriyor, yoksa altındaki değişebilir mi?"*

Birincinin cevabı yoksa seri denetimsizdir. İkincisi özellikle vadeli kontratlar,
endeksler, "sürekli" seriler ve birleşik göstergeler için kritiktir: **ticker aynı
kalır, gösterdiği şey değişir.**

**Kurallar:**
- Çekirdek bir metriği besleyen seri, **ikinci bir kaynağa karşı** çapraz
  kontrol edilmeden üretime alınmaz; kontrol bir test olarak kilitlenir.
- Tercihen aynı büyüklüğün iki bacağı **tek kaynaktan ve tek zaman damgasından**
  alınır — kaynaklar arası zaman kayması da böylece ölür.
- Bilinen-yanlış bir kaynağa **sessiz yedek** konmaz: yanlış bir değer,
  değersizlikten kötüdür. Veri yoksa kayıt "geçersiz" işaretlenir.
- Bir seri geçmişe dönük kirlendiyse **ham arşiv düzeltilmez** (uydurma olur);
  kirli aralık işaretlenip türev hesaplardan düşülür.

**Anti-pattern:** tek kaynaktan gelen bir seriyi yalnız kendi içindeki
aritmetikle test etmek.

---

## L-018 — Teslim yolunu test etmiyorsan sistem konuşmadan "çalışır"

**Olay:** Otonom bir sistem raporunu her gün teslim etmeye devam ederken, uyarı
kanalı 13 gün boyunca tamamen ölüydü. 125 zamanlanmış koşu bu hatayı verdi ve
**hepsi yeşil göründü**. Kesinti, tam da uyarıya en çok ihtiyaç duyulan
hareketli döneme denk geldi.

**Kök sebep — dört katman üst üste bindi:**
1. Mesaj metni, işaretleme moduna (HTML/Markdown) giderken **kaçırılmamış bir
   özel karakter** içeriyordu; API mesajı tümden reddetti.
2. Gönderim döngüsü tek istisnayla kırıldı → sıradaki **diğer uyarılar hiç
   denenmedi** (patlayan uyarı listede birinciydi).
3. İstisna, durum kaydına ulaşmadan dışarı çıktı → arıza hiçbir yere yazılmadı
   ve damga ilerlemediği için durum her koşumda aynen tekrarlandı.
4. CI adımındaki "hatayı yut ve devam et" bayrağı koşuyu yeşil bıraktı.

**Neden yüzlerce test yakalamadı:** testlerin hepsi **karar mantığının saf
fonksiyonlarına** bakıyordu. Mesajı ÜRETEN biçimlendiriciyi hiçbir test
görmüyordu. Karar kilitliydi, **teslim denetimsizdi**.

**Ders:** "Doğru kararı üretmek" ile "kararı teslim etmek" iki ayrı iştir.
İkincisi sessizce ölür, çünkü başarısızlığı bir **yokluk** olarak tezahür eder —
kimse bakmadıkça görünmez.

**Kurallar:**
- Dış protokole giden metinde dinamik alan **asla ham gitmez**; kaçış şablonun
  içinde olur, çağıranın nezaketine bırakılmaz.
- Toplu gönderimde her öğe **bağımsız** denenir; biri patlayınca parti ölmez.
- Durum/arıza kaydı, gönderim hatasından **sonra da** yazılmalı: arıza kaydı
  arızanın kendisine kurban edilemez.
- Gönderilemeyen mesajın "gönderildi" damgası **geri alınır**, yoksa soğuma/
  tekrar-engelleme onu kalıcı susturur.
- **Yokluk alarm üretmeli:** ardışık hata sayacı tut ve kullanıcının GÖRDÜĞÜ
  yere bas. Arızayı önlemek yetmez, görünür kılmak gerekir.
- "Hatayı yut ve devam et" kullanıyorsan hatayı **başka bir kanaldan** görünür
  kıl; yoksa o bayrak "sessizce boz" demektir.

**Ek (aynı gün, üretimde yakalandı):** Bu dersin düzeltmesi de aynı hataya düştü.
Görünürlük katmanının arıza defteri `apply_cooldown` state'i sıfırdan kurduğu için
her sessiz koşumda siliniyordu — uyarı bir koşum görünüp kayboluyordu. Yazdığım
test `saglik_guncelle`'yi DOĞRUDAN çağırıyordu, boru hattını görmüyordu; saf
fonksiyon doğru, **bağlantı** yanlıştı. Dersin kendisi kanıtladı: bir korumayı
sadece birim testiyle doğrulamak, onu doğrulamamaktır. **Testi mutlaka
üretimdeki çağrı zincirinden geçir.**

**Genel kural:** *"Sistem çalışıyor" ile "sistem konuşuyor" aynı şey değildir.
İkincisini ölçmüyorsan birincisini de bilmiyorsun.*

---

## L-017 — AÇIK olan yolu ölçmeyi unutma: riskli olana bakarken çalışan denetimsiz kalır

**Olay:** Bir karar sisteminin iki kolu vardı: biri riskli ve **kapalı**, biri
ucuz ve **açık**. Bütün doğrulama emeği kapalı kola gitmişti — onun eşiği
titizlikle ölçülüyor, her aday o eşiğe göre "geçti/geçemedi" damgası alıyordu.
Açık kolun eşiği ise daha düşüktü (aynı bilgiyi daha ucuza kullanıyordu) ve
o eşiğe göre hiçbir hüküm üretilmiyordu. Ölçüldüğünde açık kolun fiilen
kullandığı kuralın kendi başa baş noktasının **altında** olduğu çıktı.

**Neden gözden kaçtı:** Dikkat riskin büyüğüne gitmişti. Ama "küçük etki" ile
"ölçülmemiş etki" aynı şey değildir; küçük bir etki de yanlış işaretli olabilir.

**Kural:** Bir eşik/karne raporu yazarken önce sor: **"bu rapor ŞU AN AÇIK olan
yolu ölçüyor mu?"** Birden çok mod/kol varsa her biri kendi eşiğine göre ayrı
raporlanır. Tek eşikli bir tablo, diğer modun okuyucusunu yanıltır: aynı aday
bir kolda ❌ diğerinde ✅ olabilir ve tek sütunda bu bilgi kaybolur.

---

## L-016 — Mutasyon yakalanmadıysa suçlu sentetik veridir: vacuous test sessizce geçer

**Olay:** Bir bayrağı sabit `False` yapan mutasyon, onlarca testin hepsinden
geçti. İki katmanlı sebep: (1) eşik testleri elle yazılmış fixture üzerinden
çalışıyor, üreticiye hiç dokunmuyordu (L-012'nin tekrarı); (2) üreticiyi
çağıran uçtan uca test **düzgün/monoton** sentetik veri kullanıyordu ve o
veride ölçülen büyüklüklerin tamamı özdeş **0** çıkıyordu — bayrak zaten hiç
`True` olmuyordu. Test geçiyordu çünkü ölçecek bir şey yoktu.

**Ders:** Sentetik veri, korumanın tetiklendiği durumu ÜRETMİYORSA test
**vacuous** olur ve mutasyonu yakalayamaz. Düzgün seriler (sabit eğim, tek
rejim) bu tuzağın en sık kaynağıdır: gerçekte ayrışan büyüklükler orada
birbirinin aynı çıkar.

**Kural:** Bir bayrağı/eşiği test ederken **testin kendisi "kurgu gerçekten
tetikledi mi"yi assert etsin**: önce tetiklemesi gereken örnekleri say, boşsa
testi düşür ("kurgu tetikleyici üretmedi; test vacuous olurdu"). Sentetik
veriyi **rejimli** kur — en az iki farklı davranış bölgesi olsun.

---

## L-015 — Test yazmak yetmez: testin DÜŞEBİLDİĞİNİ kanıtla

**Olay:** Bir projeye yüzlerce koruma testi yazıldı ve hepsi ilk koşumda yeşil
geçti. Bu tek başına hiçbir şey kanıtlamıyordu — L-012 zaten "yeşil kalarak
yanlış güven veren test" vakasıydı. Bu yüzden korumalar tek tek, kontrollü
biçimde **bozuldu** (mutasyon): bir filtre gevşetildi, bir eşik koda gömüldü,
bir fonksiyonun parametre sırası değiştirildi, bir tablo kalıcılık listesinden
düşürüldü... Her mutasyon `try/finally` ile geri alındı ve hepsinin
yakalandığı görüldü. Ancak bundan sonra "bu testler koruyor" cümlesi ölçüme
dayandı.

**Ders:** Bir testin değeri geçmesinde değil, **doğru durumda düşmesinde**dir.
"Testi yazdım, geçiyor" ölçüm değil temennidir.

**Kural:** Kritik bir koruma testi yazdığında korumayı bilerek boz, testin
düştüğünü gör, geri al. Düşmüyorsa test yanlış şeyi ölçüyordur. Toplu mutasyon
koşumundan sonra çalışma alanının temiz kaldığını (`git status`) da doğrula.

---

## L-014 — Korumanın KAPSAMI da denetlenir: kilidi takıp kapıyı açık bırakma

**Olay:** "Bu kayıt değiştirilemez" garantisi bir veritabanı trigger'ıyla
kuruluydu ve gerçekten çalışıyordu — ama yalnız **UPDATE** için; **DELETE**
tamamen serbestti. Oysa kaydı güzelleştirmenin en kısa yolu düzeltmek değil
silmekti. Ayrıca trigger'ın koruduğu kolon listesinde, kaydın **hangi kümeye
sayıldığını** belirleyen iki kolon eksikti; tek satırlık bir UPDATE ile bir
kayıt başka bir kümeye taşınabiliyordu.

**Ders:** L-011 "koruma bağlanmamış" diyordu; bu onun kardeşi: koruma **bağlı
ama kapsamı eksik**. Kısmi koruma, tam koruma sanıldığı için daha tehlikelidir.

**Kural:** Koruma yazınca üç soruyu sor: (1) hangi **fiiller** kapalı
(oluşturma/değiştirme/silme)? (2) hangi **alanlar** kapalı — dışarıda kalan bir
alan sonucu değiştirebiliyor mu? (3) test her fiil/alan için **ayrı ayrı** mı
koşuyor? Korunan alan listesi testte de veri olarak dursun; tek örnek üzerinden
yazılmış test, listeye eklenmemiş alanı görmez.

---

## L-013 — Girdisini baştan okuyan iş, kısıtsız tabloda SAYAÇ üretir

**Olay:** Günlük bir iş, girdi dosyalarının TAMAMINI her koşumda yeniden
okuyordu (dosya bazlı artımlılık yoktu) ve yazma fonksiyonu düz `INSERT` idi.
Hedef tabloda benzersiz kısıt olmadığı için aynı gözlem her gün yeniden
yazıldı. Ölçüldüğünde: satırların yalnız ~%10'u tekildi, en eski kayıt 23
kopyaya ulaşmıştı. İki zarar birden — depo/dump her gün şişiyordu ve "kayıt
sayısı" metriği veri hacmini değil **koşum sayısını** ölçüyordu. Doğal anahtarı
PRIMARY KEY olan kardeş tablolar etkilenmemişti: kusur iş akışında değil,
tablonun tasarımındaydı.

**Ders:** "Her koşumda baştan oku" basit ve dayanıklı bir tasarımdır **ama**
yazdığı her tabloda idempotentlik şart koşar. Kısıtsız bir tabloda bu desen,
ölçüm kılığında bir koşum sayacı üretir (L-010'un veri katmanındaki hâli).

**Kural:** Bir iş girdisinin tamamını yeniden okuyorsa her hedef tablo için sor:
**"Aynı gözlem ikinci kez yazılırsa ne olur?"** Cevap "satır artar" ise ya doğal
anahtara `UNIQUE` + "varsa yoksay" koy, ya da artımlılığı kanıtla. Denetim tek
sorgu: `COUNT(*) == COUNT(DISTINCT <doğal anahtar>)`. Kısıtı sonradan eklerken
mevcut kopyaları **önce temizle** ve eski yedeklerin hâlâ yüklenebildiğini
doğrula.

---

## L-012 — Fixture üreticiden türemiyorsa test, mock'u doğrular

**Olay:** Bir test yıllardır yeşil geçiyor ve "şu dal çalışıyor" izlenimi
veriyordu. Testin elle kurduğu fixture bir alanı içeriyordu; oysa o alanı
üreten **tek** fonksiyon onu hiç üretmiyordu. Yani üretimde o dal ERİŞİLEMEZDİ
ve test bunu maskeliyordu.

**Ders:** Elle yazılmış fixture, üreticinin sözleşmesinden sapabilir; saptığı an
ona dayanan bütün testler gerçekliğini kaybeder — üstelik yeşil kalarak, yani
yanlış güven vererek.

**Kural:** Fixture'ı mümkünse **gerçek üreticinin çıktısından türet.** Mümkün
değilse bir **sözleşme testi** yaz: "üreticinin ürettiği anahtar kümesi,
tüketicinin okuduğunu kapsıyor mu?" Bir alanın üretilmemesi kasıtlıysa bunu
**kilitleyen** bir test yaz ki üretici bağlandığı gün test düşsün ve ölü dalın
kaldırılması hatırlansın.

---

## L-011 — Yazılmış ama BAĞLANMAMIŞ koruma, olmayan korumadır

**Olay:** Bir güvenlik/doğruluk garantisi hem karar kaydında hem docstring'de
"yapısal garanti" diye anlatılıyordu. Koruma kodda gerçekten yazılmıştı — ama
**parametre opsiyoneldi ve hiçbir çağıran onu geçmiyordu.** Üstelik korumasız
ikinci bir kopya vardı.

**Ders:** Opsiyonel koruma = kapalı koruma. Docstring'in "garanti" demesi
garanti etmez; garantiyi **çağrı yolu** verir. İkinci bir kopya varsa garanti
zaten yoktur.

**Kural:** Koruma yazdığında **varsayılanı güvenli yap** ve güvensiz yolu
tamamen kaldır (opsiyon bırakma). Sonra "bu korumayı atlayan bir yol var mı?"
diye `grep` at. Aynı veriyi okuyan çok sayıda tüketici varsa korumayı
tüketicilere değil **KAYNAĞA** koy — bir yazma noktasını düzeltmek, on okuma
noktasını yamamaktan hem kısa hem kalıcıdır (bkz. L-008).

---

## L-010 — Tek bir değerden başkasını üretemeyen "ölçüm" ölçüm değil, KİMLİKTİR

**Olay:** Bir sistemin dürüstlük iddiasının tamamının dayandığı karne metriği
"+0.0 puan / +0.00%" yazıyor ve gerçek bir ölçüm gibi okunuyordu. Ölçünce
görüldü ki formül, sistemin üretebildiği hüküm kümesinde **matematiksel olarak**
sabit çıkıyordu — girdi ne olursa olsun. Dahası bir kapı, açılma şartı olarak
tam bu sabit sayıyı okuyordu: kapalı kapı → tek tip hüküm → sıfır skor → kapalı
kapı. Aylar sonra bu tablodan "ölçtük, olmadı" sonucu çıkarılacaktı.

**Ders:** Bir metriğin sayı üretmesi, bilgi taşıdığı anlamına gelmez. Girdiden
bağımsız sabit çıkan bir alan **ölçüm kılığında bir kimliktir** — ve en tehlikeli
hâli budur, çünkü tabloda gerçek ölçümden ayırt edilemez.

**Kural:** Karar metriği yazarken sor: **"Bu sayının farklı çıkabilmesi için ne
olması gerekir?"** Cevabı üretemiyorsan metrik değil kimlik yazmışsındır. Somut
test: metriği uç senaryolarla besle; hepsinde aynı çıkıyorsa formül dejenere ya
da girdi kümesi eksiktir. Ölçülemez durumu **rakamla değil SEBEPLE** raporla —
"0.00" yazmak "ölçtük ve kötü çıktı" diye okunur. Ve bir kapının şartı, kapı
kapalıyken üretilemeyen bir sayıya bağlanamaz; o kapı asla açılmaz.

---

## L-009 — Türetilmiş dosya izleniyor ama kaynağı izlenmiyorsa, senkron SENİN sorumluluğun

**Olay:** Bir veritabanının metin dump'ı git'te izleniyor, binary hâli
gitignore'daydı. `git pull` dump'ı tazeledi ama binary'yi tazelemedi; sonra
dump **bayat binary'den** yeniden üretilip commit'lendi → ~1.5 günlük üretim
verisi sessizce silindi (satır sayıları geriye gitti).

**Ders:** `git status` temiz görünür, `git pull` başarılı olur, ama izlenen
türev ile izlenmeyen kaynak birbirinden ayrışmıştır. Ayrışma ancak türev
yeniden üretildiğinde ve iş işten geçtikten sonra fark edilir.

**Kural:** (1) Türevi yerelde **üretme** — üretimi otomasyona bırak. (2) Zorunluysa
önce kaynağı türevden **geri yükle**, sonra üret. (3) Türev bir commit'te
değişiyorsa **satır/kayıt sayıları azalmamalı**; azalıyorsa dur ve bak.
Kasıtlı bir küçülme varsa commit mesajında gerekçesini yaz ki denetim onu
kazadan ayırabilsin.

---

## L-008 — Yeni bir sinyal/kural bağlarken TÜM tüketicilerini bağla

**Olay:** Ölü bir alarm kuralı canlandırıldı ve bağlamı hesaplayan yere doğru
şekilde eklendi. Ama aynı değeri gösteren diğer tüketiciler (rapor, CLI, kalibrasyon
provası) güncellenmedi. Sonuç: kural tetiklendiğinde kullanıcı "eşik aşıldı"
uyarısı alacak ama **tetikleyen sayıyı hiçbir yerde göremeyecekti.**

**Ders:** Bir değer üretmek onu "bağlamak" değildir. Aynı veriyi tüketen her yol
(alarm / rapor / CLI / dışa aktarım / kalibrasyon) ayrı bir uçtur; biri unutulursa
tutarsızlık kullanıcıya ulaşır.

**Kural:** Yeni bir sinyal/metrik eklerken önce **tüketici listesini çıkar**
(`grep` ile aynı alanı kullanan tüm dosyalar), sonra hepsini bağla ya da bağlamadığını
gerekçesiyle yaz. "Kardeş" bir alan varsa (ör. aynı kapıya tabi ikinci bir z-skor)
ona da aynı muameleyi yap.

---

## L-007 — Repodaki script'lerin sessiz yan etkilerini denetle

**Olay:** Repoda duran bir yedekleme script'i sonunda `git commit && git push`
yapıyordu — kimseye sormadan. Ayrıca ürettiği 2.9 MB'lık binary dosyalar
gitignore'da olmadığı için repoya girecekti. Script hiç çalıştırılmamıştı;
"dolu silah" gibi duruyordu.

**Ders:** Bir script'in adı ne yaptığını söylemez. `backup.sh` sadece yedek
almaz — push da eder. Çalıştırılmamış olması zararsız olduğu anlamına gelmez.

**Kural:** Repoda duran her script'i **sonuna kadar oku** ve şunu sor: dışa
dönük bir şey yapıyor mu (push, deploy, mail, ödeme, silme)? Ürettiği dosyalar
gitignore'lu mu? Değilse ya kuralı ekle ya script'i temizle.

---

## L-006 — "Kullanılmıyor" ile "silinebilir" aynı şey değil

**Olay:** Üretim yolunda çağrılmayan bir modül kümesi (7/24 toplayıcı modu +
systemd birimleri) "ölü kod" gibi görünüyordu. İncelenince bunların
**ertelenmiş bir kararın** (ayrı sunucuya taşınma) hazır altyapısı olduğu ve
birbirine bağlı tek bir paket oluşturduğu görüldü — biri silinse diğerleri
anlamsız kalırdı.

**Ders:** Kullanılmayan kod üç sebepten olabilir: (a) gerçekten ölü,
(b) ertelenmiş bir kararın altyapısı, (c) elle çalıştırılan araç. Yalnız (a)
silinir. "İptal edildi" ile "ertelendi" arasındaki fark burada belirleyicidir.

**Kural:** Silmeden önce sor: "Bu neyin parçası ve hangi karar bunu doğurdu?"
Cevap bir ertelenmiş senaryoysa DOKUNMA, gerekçesini `ai/PROJECT.md` veya
`ai/DECISIONS.md`'ye yaz ki bir dahakine tekrar tartışılmasın.

---

## L-005 — `.gitignore` satır-sonu yorumu KURALI BOZAR

**Olay:** `.gitignore` düzenlenirken pattern'lerin yanına açıklama yazıldı
(`data/altin.sqlite   # binary izlenmez`). Git satır-sonu yorumu desteklemez;
yorum metni pattern'in parçası sayıldı ve **üç gizlilik kuralı sessizce
devre dışı kaldı** (kişisel profil, kişisel export, binary DB). Hata mesajı yok.

**Ders:** Sessizce bozulan koruma, hiç olmayan korumadan tehlikelidir — var
sanırsın.

**Kural:** `.gitignore`'da yorumlar **kendi satırında** olur. Düzenledikten
sonra kuralları tek tek doğrula:
`git check-ignore -q <yol> && echo korunuyor || echo AÇIK`
Aynı disiplin her "sessiz başarısız olan" config için geçerlidir.

---

## L-004 — Kural dosyaları alt klasörde çalışmaz

**Olay:** Usta sistemi bir projede alt klasöre kopyalandı. Hiçbir IDE alt
klasördeki AGENTS.md/CLAUDE.md'yi otomatik okumadığı için sistem atıl kaldı —
kimse fark etmedi, çünkü hata vermiyor, sadece sessizce devreye girmiyor.

**Ders:** Araç konvansiyonuna bağlı dosyaların (kural, config, manifest) YERİ
işlevin parçasıdır. Yanlış yerdeki doğru dosya = yok hükmünde.

**Kural:** Kural/köprü dosyalarını daima proje köküne koy. Kurduktan sonra
"gerçekten yükleniyor mu?" diye test et (ör. `/durum` yazıp STATE.md'yi okuyup
okumadığına bak) — dosyanın varlığını görmek yeterli değil.

---

## L-003 — Metrik değişince "sistem bozuldu" sanılır; taban çizgisini ölç

**Olay:** Bir sağlık metriği %16'dan %62'ye sıçradı ve "sistem düzensiz
çalışıyor" teşhisi kondu. Ölçünce ham üretim hızının hiç değişmediği, yalnızca
metriğin PAYDASININ (kalibrasyon commit'i) değiştiği görüldü.

**Ders:** Bir metrikteki sıçrama çoğu zaman sistemin değil ÖLÇÜMÜN değiştiğini
gösterir.

**Kural:** "X bozuldu" iddiasında önce ham taban çizgisini zaman serisi olarak
çıkar, sonra metrik tanımının değiştiği commit'i ara. İkisi de temizse iddia
düşer. Ayrıca iki farklı olguyu benzer kelimelerle raporlama ("kesinti" vs
"boşluk") — okuyanı yanıltır, yanlış alarm üretir.

---

## L-002 — "Elle bir kere çalıştırılan" script'ler sessizce donar

**Olay:** Bir veri tablosu yalnızca elle çalıştırılan bir backfill script'i
tarafından besleniyordu, otomatik pipeline'a bağlı değildi. 17 gün donuk kaldı;
o veriden beslenen alarmlar yanlış eşikle çalıştı ve hiçbir hata fırlamadı.

**Ders:** "Bir kere elle çalıştırdım, gerisi otomatik" varsayımı yanlıştır.
Otomatiğe bağlı olmayan üretici günün birinde sessizce durur (sessiz bozulma).

**Kural:** Yeni bir veri kaynağı/tablo eklenince sor: "Bunu kim, ne sıklıkla
güncelliyor?" Cevap "kimse / elle" ise ya otomatiğe bağla ya da STATE.md'ye
"manuel bakım gerekir" diye açıkça yaz.

---

## L-001 — Otomasyon commit atıyorsa yerel kopya eskir

**Olay:** CI (GitHub Actions) düzenli commit atan bir projede yerel checkout'a
bakılıp "sistem 3 gündür durmuş" sonucuna varıldı. Oysa uzak repo gayet güncel
işliyordu; yerel kopya 40 commit gerideydi.

**Ders:** Otomasyonun yazdığı repolarda yerel durum, üretim durumu DEĞİLDİR.

**Kural:** Sağlık denetimine daima `git fetch` + yerel/uzak fark kontrolüyle
başla (`git rev-list --count HEAD..origin/main`). Yerel veri eskiyse "sistem
durdu" deme; önce uzağa bak.

<!-- Yeni ders şablonu:

## L-NNN — Kısa başlık

**Olay:** Ne oldu?

**Ders:** Genelleştirilmiş çıkarım.

**Kural:** Usta bundan sonra somut olarak ne yapacak/soracak?
-->

## L-029 — 2026-11-17 — Karar tanısı aynı zaman kapısını kullanmalı

Kapanış değerlemesinde motor fiyat güvenilirliğini kontrol ederken tanı katmanı
tekrar işlem saati kontrolü yapıyordu; sağlam veri yanlışlıkla sorunlu görünüyordu.
`advisor/decision_trace.py` motorla aynı valuation kuralını kullanır.
`tests/test_advisor_trace_regression.py` bayat kotasyonun reddini ve dolum
üretilmemesini birlikte korur. Bu değişiklik canlı yayın kanıtı değildir.

## L-032 — 2026-11-24 — Model arızası pasif çekirdeği durdurmamalı

Kanonik proje dersinde davranış ve doğrulama kaydedildi.

## L-031 — 2026-11-21 — Geciken kapanışın ait olduğu gün saklanmalı

Kanonik proje dersinde davranış ve doğrulama kaydedildi.
