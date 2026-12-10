# Mevcut durum

## Kapanış telafisi — 2026-12-10

- 9 Aralık 23.55 TSİ'ye sarkan iş, 23.30 gözlem sonunu geçti. Koşunun SQL'i 8 Aralık'ta bitiyordu. 10 Aralık main kopyasında 9 Aralık GC=F kapanışı 3.801,80 USD, USD/TRY 51,0468 ve teorik gram 6.239,49 TL. 9 Aralık defterinde kapanış değerlemesi ve tam Telegram makbuzu bulunmadı. [Gece koşusu](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/48402994107/job/148657513339) · [Sonraki SQL kesiti](https://github.com/Mertsaglm/gold_tracking_system/commit/ea0b0887dd1ca15763596eb54da7b03a3a2d0b17)
- Yerelde 07.00 yedeği, rapor seansının ons/kur/teorik gram SQL'ini ve mühürlü banka GRAM kotasyonunu doğrular. Gerçek SQL/defter kopyasında yalnız bir eksik deneme makbuzu oluştu. 12.180 mühürlü olay korundu ve yeni dolum oluşmadı. Tam kanıtlı test verisinde tekrar dahil tek tam makbuz doğrulandı. Yayın ve ilk canlı tam makbuz açık. [İzole regresyon](../tests/test_gold_closing.py) · [SQL tazelik testi](../tests/test_advisor_refresh.py)
- 7–9 Aralık kabulü BIST **0/3**, altın **0/3**. İki piyasanın 2/3 yayın eşiği açık. Sağlık PR'ları ve sıraya bağlı deney yayınları bekliyor. [BIST sağlık #8](https://github.com/Mertsaglm/bist-analiz/pull/8) · [Altın sağlık #5](https://github.com/Mertsaglm/gold_tracking_system/pull/5)
- 7 ve 9 Aralık kapanışlarında Telegram API makbuzu yoktu. 8 Aralık'ın daha sonra gelen makbuzu kapanış kabulünü karşılamadı. [7 Aralık koşusu](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/47987903486/job/147212736480) · [8 Aralık #449](https://github.com/Mertsaglm/gold_tracking_system/commit/02cec97ea9bb1f54cc51bb90557dbbd3163e27ca) · [9 Aralık raporu](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/48401544371/job/148652334216)
- Yerel doğrulama, 10 Aralık. BIST 1.607, üretim SQL'i kurulan ana dal tabanlı telafi kopyasında 1.612 Python testi geçti. Altın yerel serisinde 1.094 geçti, 14 atlandı. İki projede 39 ortak modül eş.
- 27 Kasım ortak T0 mevcut. Bu iş deney açılışı veya canlı hesap değişikliği içermedi. [BIST T0 kanıtı](https://github.com/Mertsaglm/bist-analiz/blob/ba0794ef888b655b789ca7494b90ebde94be0e66/data/advisor/latest.json) · [Altın T0 kanıtı](https://github.com/Mertsaglm/gold_tracking_system/blob/f8c510673be0af4ae5d0578186881f2c7246fb0f/data/advisor/latest.json)

## 5 Aralık 2026 · Kontrollü yayın

- BIST #7, #9, #10 ve #6, altın #4 ve #3 üretimde. Bu deponun [kapanış yayını `a53c077`](https://github.com/Mertsaglm/gold_tracking_system/commit/a53c07717c7eb3237a2c038c60b5211abb70a56d) ve [ana dal CI'ı](https://github.com/Mertsaglm/gold_tracking_system/actions/runs/47434698246) doğrulandı.
- 4 Aralık üretim kapsülleriyle iki piyasada beşer T0 sözleşmesi ve BIST momentum defteri geçici kopyalarda oynatıldı. Sözleşmeler, önekler ve tekrar koşusunun defter karmaları korundu.
- [Sağlık #5](https://github.com/Mertsaglm/gold_tracking_system/pull/5) 7–9 Aralık canlı kapanış gözlemlerinden sonra ele alınır. [Bağımsız deney #6](https://github.com/Mertsaglm/gold_tracking_system/pull/6) 5 Aralık’ta açılış onayını aldı. Onay dosyası bu PR’da. Yayın sırası canlı kabul → sağlık → deney. İlk uygun deney tarihi 10 Aralık.
- Dış çağrı için yakın zamanda kullanılan sınırlı bir GitHub anahtarı bulundu. 16 Aralık'ta sona eriyor. Çağıran servis ve anahtarın depo yetkileri doğrulanmadı. 1–4 Aralık Actions depolaması 616,5 GB-saat, brüt 0,21 USD ve net 0 USD. [İşletim ve kabul kaydı](../docs/ISLETIM-2026-11-18.md).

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

26 Kasım tarihli karşılaştırmalar ve yayın kanıtları [devir arşivinde](archive/STATE-2026-11-26-devir.md).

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

[Revizyon devri ve açık görevler](../docs/ISLETIM-2026-11-18.md#5-aralık-2026--revizyon-devri).

## Sıradaki 3 İş

1. Kapanış telafisi için yayın onayını ve iki piyasanın canlı kabulünü takip et. DoD: Piyasa başına üç seanstan en az ikisinde aynı gün SQL, mühür ve tam Telegram API makbuzu. Telafi dolumu ve mükerrer tam makbuz sıfır.
2. Sağlık PR'larını kapanış kabulünden sonra ele al. DoD: İlk üç otomatik işin kuyruk gecikmesi kayıtlı. Dış tetikleyici ve 16 Aralık anahtar devamlılığı doğrulandı.
3. Sıradaki bağımsız deneyleri yayın koşulları sağlandığında izle. DoD: Her deney için ilk iki koşunun kayıtları, ayrı defterler ve vade çıktısı eşleşiyor.

## TAKVİM

| Tarih | İş | Kim | Durum |
|---|---|:--:|---|
| 2026-11-20 | İlk günlük Telegram canlı kabulü | 🤖 | BIST geçti, altın eksik |
| 2026-11-25 | GC=F roll, bağımsız prim/FRED kapsamı | 🤖 | Bekliyor |
| 2026-12-07–09 | Kapanış yayınının üç seanslık kabulü | 🤖 | Bekliyor |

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
