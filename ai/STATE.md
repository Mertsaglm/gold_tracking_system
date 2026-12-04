# Mevcut durum

## Revizyon paketi — 2026-12-04

- 3 Aralık kesitinde makbuz sisteminin olduğu sekiz seansın **0/8**'i tam. Son 20 seans 0/20. [Sağlık PR #5](https://github.com/Mertsaglm/gold_tracking_system/pull/5) workflow envanter sözleşmesiyle eşitlendi.
- [Kapanış #3](https://github.com/Mertsaglm/gold_tracking_system/pull/3) 23.02 ilk deneme. Açık rapor günüyle gece/sabah telafi planı var. Dış tetikleyici ve yetkisi doğrulanmayı bekliyor. [Altın zamanlama ve makas PR #6](https://github.com/Mertsaglm/gold_tracking_system/pull/6) ayrı ve varsayılanı kapalı.
- Yerel birleşik doğrulama, üretim tabanı `3d48a30`. Altın 1.103 Python, 11 atlama, 13 panel testi, build ve 129 bağlantı geçti. [Ayrı deney PR'ı](https://github.com/Mertsaglm/gold_tracking_system/pull/6).
- Yayın ve ilk üç seansın canlı kabulü açık. [Kabul, kapasite ve tetikleme planı](../docs/ISLETIM-2026-11-18.md).

## Son doğrulanmış üretim kesiti — 2026-12-03

- 21.47 İstanbul görünümü 1/1 geçerli GRAM referans fiyatı ve 2 Aralık teorik analiz tarihi taşıyor. 23.33'teki telafi makbuzu eksik. [3 Aralık çevrimi](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/47197049148)
- 6 Kasım–3 Aralık takvimli 20 seansta tam SQL, bağlı mühürlü defter ve tam kapanış makbuzu birlikte **0/20**. Teorik kaynak günü SQL'de 20/20 mevcut. Son beş seansta 172/172 geçerli fiyatlı çevrim var. Eski katı ölçümde 139/172. Fark 33 kez eski veri engeli koduna düşen banka makası.
- Ortak T0 27 Kasım. Beş aktif defter her biri 50.000 TL ilk ve 5.000 TL Aralık katkısını kaydetti. Dört çekirdek kolun ilk dolumu 27 Kasım 10.16 İstanbul. Kontrol kolunda dolum 0. 3 Aralık'ta pasif −%6,09, kalan çekirdek kollar −%4,87 katkı hariç getiri. Beş seans üstünlük kararı için yetersiz.
- [Kapanış PR #3](https://github.com/Mertsaglm/gold_tracking_system/pull/3) 12 hedefli yerel testle incelemede. Bu paket için yayın ve ilk canlı tam kapanış açık.

## Devir kontrolü — 2026-11-26

26 Kasım 13.25 İstanbul kesitinde üretim arşivleri, kotasyonlar ve defterler doğrulandı.
İnceleme dalının doküman CI'ı iki depoda geçti. Araştırma paketi ve işletim düzeltmeleri 25 Kasım main yayın paketinde. İlk yeni kodlu canlı finansal çevrim ayrı doğrulanır.
Araştırma inceleme dalına gönderildi. [İlk paket `da41461`](https://github.com/Mertsaglm/gold_tracking_system/commit/da414615e5f0f3a7f41559663e6c0928874a1fa3).
Üretim kaynağı `main`. Canlı kabul ayrıca ölçülür.

| Konu | Son doğrulanmış durum |
|---|---|
| BIST üretimi | 26 Kasım 13.18 V2 33/33, analiz ve çekirdek SQL 25 Kasım. Tarihli BIST30 ve uygun giriş kotasyonu 30/30. [Üretim çevrimi](https://github.com/Mertsaglm/bist-analiz/actions/runs/45799662675) |
| Altın üretimi | 26 Kasım 13.16 V2 1/1, analiz ve GC=F teorik SQL 25 Kasım. GRAM çekirdeğinde geçerli giriş kotasyonu. [Üretim çevrimi](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45799662442) |
| Ortak T0 | 27 Kasım iki config için ortak seans. 26 Kasım kesitinde aday defterleri 0/0, bütçeler 50.000/5.000 TL, aktif defter zincirleri doğrulandı. Başlangıçta BIST 26 Kasım, altın 25 Kasım kaynak kapanışını ve aynı seansın geçerli çekirdek kotasyonlarını bekler. İlk katkı ve ilk dolum teyidi açık. [Sözleşme](../docs/PORTFOY-DENEYI-2026-10-01.md) |
| Araştırma | Bağımsız momentum 25 Kasım'da başladı. 30/30 sıra, 50.000 TL katkı, 5 strateji ve 30 pasif dolum. 22 Aralık vadesi korunuyor. [İlk gün görünümü](https://github.com/Mertsaglm/bist-analiz/blob/044e14fd12286ee0d94328d5ba16fbd5a228fe10/data/advisor/latest.json) |
| Tahmin araştırması | Ayrı 5/20/60 seans CPU koşusu tamamlandı. Altında sıfır getiri MAE'de üç ufukta önde. Kotasyon replay'inde ilk uygun kol 48.563,34 TL, dar makası bekleyen kol 48.330,93 TL. [Kanıt](../docs/TAHMIN-DENETIMI-2026-11-25.md) |
| 26 Kasım tarihsel sınama | 25 Kasım kapanışı, 2.647 GC=F teorik gram günü. 59 olgun 20 seans tahmininde genişleyen Ridge MAE 5,36, sıfır 5,54 puan. Eş 340.000 TL katkıyla %3 ve %4 makas senaryolarında tüm aktif kollar pasifin altında. [Yerel ölçüm özeti](#26-kasım-tarihsel-ölçüm) |
| Ek denetim | 24 Kasım gündüzü %4 çekirdek sınırı 32/32. Gün içi deneyde 36 eş dolum, 22 farklı saat. 25 Kasım 01.28 arşiv işi CSV'yi güncelledi; SQL/defter aynı. Sözleşme düzeltmesi main yayın paketinde. [Kanıt](../docs/TAHMIN-DENETIMI-2026-11-25.md) |
| Yerel paket | Momentum/pasif hisse ve nakit payı, haftalık ortalama ve gün sayısı, stop ve stres ölçümleri. BIST OHLC reddinde dört ham değer. 25 Kasım main yayın paketinde. Her depoda 5 hedefli test, BIST'te 30 fiyat/telafi testi, 39 ortak modül eş. |
| Veri İzleme | Vercel canlı dosyası doğrulandı. Parolalı oturum, altın otomatik gün sonu makbuzu ve yeni haftalık teslim açık. |
| Kapasite | 24 Kasım aktif artifact: BIST 9 / 496 MB, altın 32 / 6,21 GB. Git defterleri 66,6 / 8,0 MB. BIST örnek günlük koşusu 4 dk 36 sn, V2 telafisi 3 dk 28 sn, CI toplamı 3 dk 48 sn. Hesap faturalama erişimi yok; kalan kota bilinmiyor. |

ARCLK ve SELEC, V1 canlı evreni, V2 izleme evreni ve BIST30 dışında.
Aynı Yahoo istemcisinin sonraki okuması iki barı da doğruladı. Üretimde
reddedilen ilk ham değerler olmadığından kök neden doğrulanmadı.

[BIST V2](https://github.com/Mertsaglm/bist-analiz/actions/runs/45464353034) ·
[BIST CI](https://github.com/Mertsaglm/bist-analiz/actions/runs/45464429266) ·
[Altın çevrimi](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45463521929) ·
[Altın telafisi](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45464093885) ·
[Altın günlük raporu](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45464140195) ·
[Mühürlü momentum](https://github.com/Mertsaglm/bist-analiz/blob/7e19f7e3c369fd9c961f1258fac5efd750e68ca9/reports/champion-challenger-2026-11-24/bist-momentum-forward.json)

Önceki çalışma ve ölçümler [24 Kasım denetiminde](../docs/DENETIM-2026-11-24.md),
[portföy deneyinde](../docs/PORTFOY-DENEYI-2026-10-01.md) ve
[işletim rehberinde](../docs/ISLETIM-2026-11-18.md).

## Açık bulgular ve kanıt sınırı

- 20 Kasım: BIST 8/9 işlem çevrimi, kapanış Telegram 286 dışa aktarımla
  eşleşti. 21.54 AGHOL veri uyarısı gerçek. Altında 33/33 fiyatlı çevrim var,
  sonuncusu 18.26. Geciken işler hafta sonu sebebiyle atlandı, kapanış yok.
- 24 Kasım: 1.189 giriş kararı. 573 makas, 572 fırsat/filtre, 44 veri
  engeli. Son GRAM fiyatı geçerli, makas %3 sınırının üstünde. Olgunlaşan
  17 varsayımsal fırsat koşulu alımı nakdi geçmedi. Makas grubunda vade açık.
- Altın 2026-11-17 sabah kaynak kimliği hatası, ardından toparlanma doğrulandı;
  başarısız yanıtın gövdesi yok, kök neden DOĞRULANMADI. Kontrol gevşetilmedi.
- Altın dış tetikleyicide 14:45–15:58 UTC boşluğu; nöbetçi doğru alarm üretti.
  Dış scheduler arızasının nedeni DOĞRULANMADI; cron zaman garantisi yok.
- BIST 16 Kasım gecikmesi son SQL'de 73/73 ile toparlandı; ilk eksikliğin
  nedeni DOĞRULANMADI. Ekim kota engeli bugünkü koşulara taşınmaz.
- Arşivde 61 eski USDTRY OHLC ihlali; bağımsız kaynak olmadan onarılmadı.
- BIST data/advisor uzak Git ağacı 3.349.042.744 byte; geçmiş silinmedi.
- İki canlı model approved=false, tamamlanmış strateji roundtrip 0.
  Offline sıralama başarısı net portföy üstünlüğü değildir; otomatik T0 yok.
- 25 Kasım yerel paketinde 1.049 test geçti, 14 atlandı. 39 ortak modül eş.

## 26 Kasım tarihsel ölçüm

26 Kasım takip sınaması, 25 Kasım kapanışlı aynı 59 tarihte ana Ridge'in
ağırlıksız ayarını ve 126 seans yarı ömrünü ayırdı. Ana Ridge MAE 5,36,
ağırlıklı karşılığı 6,69. T0 ons/kur özellikli Ridge 5,98 eş ağırlık ve
6,77 ağırlıklı. İki makas senaryosunda pasif önde. 14.31 İstanbul canlı
makbuzunda ortak T0 beklemede ve 0 hesap. [Fiyatlı çevrim](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45811243780)

Üretim SQL'i 25 Kasım. 26 Kasım 14.01 İstanbul fiyatlı çevrimin makbuzu
olay zincirindeki kotasyonla eşleşti. Ortak T0 27 Kasım, makbuzda 0 hesap.
1 Ekim–26 Kasım arasında 40 İstanbul tarihinde 1.291 sıralı GRAM
banka alış/satış gözlemi var. [Kaynak commit](https://github.com/Mertsaglm/gold_tracking_system/commit/43e998531920a109181de4f3dbc62df2303649f5) ·
[Çevrim](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/45806612222)

2022-01-04–2026-11-25, eş 340.000 TL katkı ve teorik fiyatla %3/%4
makas. Pasif 1.205.099/1.193.522 TL, SMA50 1.141.164/1.122.807 TL,
genişleyen Ridge 1.061.034/1.020.709 TL. Birleşik protokol, çalıştırılabilir
kod ve günlük makbuzlar BIST deposunun 26 Kasım tarihsel sınama paketinde.
Bu ölçümden model terfisi veya canlı varsayım değişikliği çıkmadı.

## Sıradaki 3 İş

1. Kapanış ve sağlık PR'ları için birleşik test ve yayın onayı. DoD: İlk üç gerçek seansta tarihli kabul ve kuyruk ölçümü kaydedilir.
2. Onaylı tarihte izole sanal deneyin ilk geçerli ortak gözlemi. DoD: Eş katkı ve sözleşme hash'iyle ayrı defter teyidi.
3. Vadesi gelen Aralık mühürleri ve kapanış tetikleme incelemesi. DoD: Sonuç veya terminal eksik makbuzu ve doğrulanmış zamanlayıcı bilgisi.


## TAKVİM

| Tarih | İş | Kim | Durum |
|---|---|:--:|---|
| 2026-11-20 | İlk günlük Telegram canlı kabulü | 🤖 | BIST geçti, altın eksik |
| 2026-11-25 | GC=F roll, bağımsız prim/FRED kapsamı | 🤖 | Bekliyor |

## SENDE KALANLAR

- 24 Kasım: Mert önceki paket için commit, push ve üretim yayınına onay verdi.
  25 Kasım tahmin araştırması inceleme dalında izlenir. Ortak T0 ve altın V2 kapanış kabulü açık.
- 2026-11-19: Mert yayın onayı verdi. Üretim `98ce9fa` ile güncellendi.
  19 Kasım yeni işletim dönemi başlangıç kesiti. Eski defterler korunuyor.
- 👤 Mert yayın onayını 2026-11-18 tarihinde verdi.

## Backlog

- D-01 BIMAS tarihsel düzeltme, erken Ekim telafi kayıpları ve kaynak
  revizyonları önceki kayıtta açık; yeni denetim bunları kapatmıyor.
- Geçmiş üyelik, banka kotasyonu/emir sırası, kişisel tarife/MKK, temettü
  ödeme günü ve revizyon geçmişli TÜFE sınırları devam ediyor.
- 2027 tahmini takvim resmi kaynakla doğrulanmalı.
- Ayrıntılı önceki kayıt: `ai/archive/STATE-2026-11-17-before-audit.md`.
- Bu deponun işletim ve kabul rehberi `docs/ISLETIM-2026-11-18.md`.
