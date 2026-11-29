# Link 16 Simulator — Gün Sonu Özeti

**Tarih:** 29 Kasım 2026  
**Çalışma dalı:** `feature/level-0-implementation`

## Bugün ne yaptık?

- Geliştirme hedefini SISO-STD-002-2021'e göre yalnızca TSA Level 0 olarak belirledik.
- Eski uygulama yapısının temizlenmesiyle oluşan değişiklikler bu dalda duruyor. Yeni kodu adım adım ekledik.
- `Terminal`, `JMessage`, `SignalMessage` ve `TransmitterParameters` modellerini ekledik.
- Terminal mode değerlerini ve NPG/NET sınırlarını temsil ettik. Transmitter değerleri TSA `0`, Fine Synchronization `3`, Network Synchronization ID `0` olarak oluşturuluyor.
- `matches_network`, Signal Message ile terminalin hem NPG hem NET değerini karşılaştırıyor.
- `run_level0_simulation`, her JMessage için bir SignalMessage kurup eşleşen terminalleri listeliyor.
- JSON yapılandırma okuyucusu ve örnek senaryo ekledik.
- Tkinter arayüzü ekledik. Arayüz terminal ve mesaj ekliyor, JSON açıyor ve NPG/NET eşleşmesini gösteriyor. `python main.py` grafik arayüzü, `python main.py --console` terminal görünümünü açıyor.
- Transmitter alanlarını sonuç ekranında göstermeye başladık.

## Simülatör şu an ne yapıyor?

- Kullanıcı terminal adı, NPG, NET, Primary Mode ve Secondary Mode değerlerini belirleyebiliyor.
- Kullanıcı bir terminali gönderen seçip pozitif bir J-word sayısı girebiliyor.
- J-word sayısı soyut bir boyut girdisi. Gerçek J mesajı alanları veya bitleri üretilmiyor.
- Her JMessage için tek bir SignalMessage oluşturuluyor.
- NPG ve NET değişiklikleri eşleşen terminaller listesini değiştirebiliyor.
- J-word sayısı ve mode değerleri şu an yalnızca saklanıp gösteriliyor; eşleşme, gecikme veya iletim başarısı hesabını etkilemiyor.
- Eşleşen terminaller listesi göndereni de içeriyor. Bu, mesajın alındığı anlamına gelmiyor.

## Tasarım kararları

- Hedef TSA Level 0.
- İlk prototipte DIS taşıma kabuğu uygulanmıyor. Bu nedenle mevcut kod SISO standardıyla tam uyumlu veya başka DIS simülatörleriyle birlikte çalışabilir değil.
- Her SignalMessage tek JMessage taşıyor; çoklu J mesajı paketleme daha sonra ele alınacak.
- İlk sürümde J-word sayısı kullanıcı girdisi; bu, gerçek J-Series mesaj kodlaması değil.
- Mode varsayılanları JTIDS Unit Participant (`2`) ve None (`0`).
- TSA 0 transmitter temsilinde TSA=`0`, Synchronization State=`3`, Network Synchronization ID=`0`.
- Başlık değerleri uygulama içi nesnelerde mevcut; henüz DIS PDU biçiminde serileştirilmiyor.

## Eksikler

- Gerçek J-Series mesaj türü ve türüne özel alanlar yok.
- J-word bit kodlaması, parity ve padding üretimi yok.
- Packing formatı ve birden fazla J mesajını aynı SignalMessage içine koyma yok.
- Signal ve Transmitter DIS PDU serileştirme/taşıma yok.
- Başarılı fiziksel iletim, gecikme, hata, zamanlama, slot veya throughput modeli yok. TSA 0 hedefinde detaylı TDMA ve throughput metering kapsam dışı; ancak mevcut eşleşme kontrolü de radyo başarısı ölçmüyor.
- Primary/Secondary Mode değerleri davranış oluşturmuyor; transmitter parametrelerinde temsil edilip gösteriliyor.

## Yarın nereden devam edeceğiz?

1. Önce ilk desteklenecek gerçek J-Series mesaj türünü belirleyip alanlarını yetkili kaynakla doğrulayacağız. `J3.2 Air Track` aday olarak konuşuldu; bit konumları doğrulanmadan kodlanmayacak.
2. Yerel `data/link16-schema.json` yalnızca yardımcı kaynak olarak kullanılacak. Dosyanın kendisi bazı J3.2 bit konumlarının eksik/düşük güvenli olduğunu ve MIL-STD-6016'nın yerine geçmediğini söylüyor.
3. Doğrulanmış mesaj türü için alan modeli ve J-word kodlamasını ekleyeceğiz.
4. Sonra packing ve DIS PDU eksiklerini ayrı ayrı değerlendireceğiz. DIS'i eklemek, daha önce taşıma kabuğunu kapsam dışında bırakma kararımızı değiştirmek anlamına gelir.

## Çalışma durumu

- Kod ve GUI eklendi; bu oturumda test çalıştırılmadı ve GUI başlatılmadı.
- `.venv/` ve `data/link16-schema.json` korunuyor; şemada değişiklik yapılmadı.
- Çalışma dalı `feature/level-0-implementation`; GitHub remote'u `origin`.
