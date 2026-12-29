# V2X saldırılarının sinyalize kavşağa etkisi: simülasyon kodu

Isparta Uygulamalı Bilimler Üniversitesi yüksek lisans semineri için hazırlandı. Kod, Sybil, DDoS ve Replay saldırılarının Isparta Eski Otogar Kavşağı modelinde trafiğe ve haberleşmeye etkisini ölçer. Trafik SUMO'da, 802.11p haberleşmesi OMNeT++/Veins'te çalışır. İkisi TraCI ile bağlanır.

![SUMO'daki kavşak, araçsız](kavsak_aracsiz.png)

## Önce nereye bakmalı

| Dosya | İçerik |
|---|---|
| [SISTEM/src/SaldirganApp.cc](SISTEM/src/SaldirganApp.cc) | Üç saldırının kodu |
| [SISTEM/src/RsuApp.cc](SISTEM/src/RsuApp.cc) | RSU: mesajları alır, araçları sayar, ışık süresini belirler, ölçümleri yazar |
| [SISTEM/src/AracApp.cc](SISTEM/src/AracApp.cc) | Araç: konum ve hız mesajı yollar, tehlike uyarısı alınca yavaşlar |
| [SISTEM/omnetpp.ini](SISTEM/omnetpp.ini) | Radyo ayarları ve saldırı parametreleri |
| [SISTEM/kos.py](SISTEM/kos.py) | Bir senaryoyu başlatır |
| [SISTEM/analiz.py](SISTEM/analiz.py) | Ham çıktıdan ölçütleri hesaplar |
| [SISTEM/otogar.net.xml](SISTEM/otogar.net.xml) | SUMO yol ağı |
| [SISTEM/rotalar_yogun.rou.xml](SISTEM/rotalar_yogun.rou.xml) | Koşumlarda kullanılan trafik |

## Üç araç nasıl haberleşiyor

SUMO araçları hareket ettirir. Veins, OMNeT++ içinde çalışır, araçların konumunu TraCI ile 0,2 saniyede bir SUMO'dan alır ve mesajları 802.11p radyo modelinden geçirir (Sommer ve ark., 2011). RSU'nun ışık kararı ve araçların yavaşlaması yine TraCI ile SUMO'ya döner.

| Adım | Kod |
|---|---|
| OMNeT++/Veins, SUMO'yu başlatır ve bağlanır | [omnetpp.ini, 22-29. satırlar](SISTEM/omnetpp.ini#L22-L29) |
| Ağda SUMO bağlantısı, RSU, saldırganlar ve araçlar tanımlanır | [OtogarSenaryo.ned, 26-29](SISTEM/src/OtogarSenaryo.ned#L26-L29) |
| SUMO hangi yol ağını ve trafiği okuyacağını buradan öğrenir | [otogar.sumo.cfg](SISTEM/otogar.sumo.cfg) |
| Araç, konum ve hızını 802.11p mesajı olarak yollar | [AracApp.cc, 32-50](SISTEM/src/AracApp.cc#L32-L50) |
| RSU mesajları alır, araçları sayar, yeşil süreyi hesaplar | [RsuApp.cc, 59-128](SISTEM/src/RsuApp.cc#L59-L128) |
| RSU, ışığı TraCI ile SUMO'da değiştirir | [RsuApp.cc, 49-57](SISTEM/src/RsuApp.cc#L49-L57) |
| Uyarı alan araç TraCI ile SUMO'da yavaşlatılır | [AracApp.cc, 53-59](SISTEM/src/AracApp.cc#L53-L59) |
| Sybil, DDoS ve Replay mesajları üretilir | [SaldirganApp.cc, 51-84](SISTEM/src/SaldirganApp.cc#L51-L84) |

## Senaryolar

Her koşum 30 dakikadır. Saldırı 10. dakikada başlar, 20. dakikada biter. Her senaryo 5 seed ile koşuldu (seed, rastgeleliği başlatan sayıdır). Kodda ve sonuç tablolarında seed yerine "tohum" yazabilir.

- **Saldırısız:** Araçlar 0,5 saniyede bir konum ve hız mesajı yollar.
- **Sybil:** Tek düğüm 14 sahte kimlikle kuzey kolunda duran araç bildirir.
- **DDoS:** Dört düğümün her biri saniyede 520 mesaj yollar.
- **Replay:** Kaydedilen tehlike uyarısı 5 saniyede bir yeniden yayımlanır. Uyarıyı alan araç kuzey kolunda 3 m/s'ye yavaşlar.

Savunma modellenmedi.

## Sonuçlar (10-20. dakika, 5 seed ortalaması)

| Ölçüt | Saldırısız | Sybil | DDoS | Replay |
|---|---|---|---|---|
| Araç başına zaman kaybı (s) | 13,3 | 58,5 | 11,9 | 47,2 |
| Yolculuk süresi (s) | 48,6 | 93,7 | 47,1 | 96,7 |
| Duran araç sayısı | 2,9 | 16,8 | 2,4 | 11,2 |
| Meşru mesaj kaybı (%) | 2,7 | 1,9 | 74,4 | 1,8 |

DDoS mesajların çoğunu kaybettirdi ama bu modelde trafiği kötüleştirmedi. Standart sapmalar ve diğer dönemler [SONUCLAR_OZET/ana_sonuclar.md](SONUCLAR_OZET/ana_sonuclar.md), tek tek koşumlar [SONUCLAR_OZET/kosumlar.csv](SONUCLAR_OZET/kosumlar.csv) dosyasında. Kısa videolar [VIDEOLAR](VIDEOLAR) klasöründe. Ham çıktılar büyük olduğu için eklenmedi.

## Çalıştırma

Koşumlar macOS'ta (Apple Silicon) SUMO 1.26.0, OMNeT++ 6.1 ve Veins 5.3.1 ile yapıldı. Canlı pencere için XQuartz, analiz için Python ile pandas ve matplotlib gerekir. Betikler macOS'a göre yazıldı.

1. OMNeT++ ve Veins'i derleyin. İkisinin bulunduğu klasörü tanıtın: `export ARACLAR=/klasorun/yolu` (varsayılan `~/araclar`). SUMO başka yerdeyse `SUMO_HOME` da verilmelidir.
2. `cd SISTEM && bash derle.sh`
3. Canlı izlemek için: `bash baslat.sh sybil` (diğerleri: `normal`, `ddos`, `replay`)
4. 20 koşumun tamamı ve analiz için: `bash yeniden.sh`

`dogrula.py` 20 koşumla birlikte dört canlı koşumun çıktısını da ister.

## Trafik ve kavşak

- `hazirla.py` temel trafiği (`rotalar.rou.xml`) üretir. Koşumlar `rotalar_yogun.rou.xml` dosyasını kullanır: aynı 12 akım, araç aralıkları 2,3'e bölünmüş, yaklaşık 2.200 araç/saat. Bu ikinci dosyayı üreten bir betik yoktur, dosya hazır verilmiştir. Talebin nasıl seçildiği [talep_secimi.txt](SONUCLAR_OZET/talep_secimi.txt) dosyasında.
- Yol ağı OpenStreetMap verisinden `ag.sh`, `serit.py` ve `duzelt.py` ile üretilir.
- Trafik talebi, şerit sayıları ve dönüş izinleri sahada ölçülmedi. Işık süresini hesaplayan kural bu çalışmanın varsayımıdır; araç verisiyle sinyal kontrolü fikri Chen ve ark. (2018) çalışmasından gelir. Sonuçlar bu kavşak modeli, bu talep ve bu saldırı şiddetleri için geçerlidir.

## Başkalarına ait parçalar ve lisans

- Kod Veins sınıflarından türediği için GPL-2.0-or-later ile paylaşılır, metni [LICENSE](LICENSE) dosyasında. Veins depoya eklenmedi: https://veins.car2x.org
- `SISTEM/antenna.xml` Veins'ten alındı (Alexander Brummer, GPL-2.0-or-later veya CC BY-SA 4.0).
- `SISTEM/kuzey.osm` ve ondan üretilen yol ağı: © OpenStreetMap katkıcıları, ODbL 1.0, https://www.openstreetmap.org/copyright. Haritayı düzenleyenlerin kullanıcı adları dosyadan çıkarıldı.
- SUMO ve OMNeT++ depoda yoktur, kendi lisanslarıyla ayrıca kurulur.

## Kaynaklar

- Chen, Q. A., Yin, Y., Feng, Y., Mao, Z. M., & Liu, H. X. (2018). Exposing congestion attack on emerging connected vehicle based traffic signal control. NDSS 2018. https://doi.org/10.14722/ndss.2018.23222
- Lopez, P. A., Wiessner, E., Behrisch, M., Bieker-Walz, L., Erdmann, J., Flötteröd, Y.-P., Hilbrich, R., Lücken, L., Rummel, J., & Wagner, P. (2018). Microscopic traffic simulation using SUMO. IEEE ITSC 2018, 2575-2582. https://doi.org/10.1109/ITSC.2018.8569938
- Sommer, C., German, R., & Dressler, F. (2011). Bidirectionally coupled network and road traffic simulation for improved IVC analysis. IEEE Transactions on Mobile Computing, 10(1), 3-15. https://doi.org/10.1109/TMC.2010.133
- Varga, A., & Hornig, R. (2008). An overview of the OMNeT++ simulation environment. SIMUTools 2008. https://doi.org/10.4108/icst.simutools2008.3027
