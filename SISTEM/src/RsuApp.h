#pragma once
#include <deque>
#include <fstream>
#include "veins/modules/application/ieee80211p/DemoBaseApplLayer.h"
#include "veins/modules/mobility/traci/TraCIScenarioManager.h"
#include "OtogarMesaj_m.h"
#include "Veri.h"

namespace veins_otogar {

// RSU: 802.11p'den gelen BSM'leri imza dogrulama kuyruguna alir (kapasite VARSAYIM),
// kollardaki talebi sayar, arac verisiyle uyarlamali sinyal kontrolu yapar (sure kurali VARSAYIM), gercek olay DENM'ini yayinlar,
// ve kosumun tum olcumlerini (ozet/log/kare JSON) yazar.
class RsuApp : public veins::DemoBaseApplLayer {
public:
    void initialize(int stage) override;
    void finish() override;
protected:
    struct Bekleyen { omnetpp::simtime_t bitis; std::string gonderen, yol; double poz, px, py; omnetpp::simtime_t uretim; int sinif; bool menzilde; };
    struct Kayit { std::string kol; double d; omnetpp::simtime_t t; double px, py; };
    void handleSelfMsg(omnetpp::cMessage* msg) override;
    void onWSM(veins::BaseFrame1609_4* wsm) override;
    void kontrol();
    void olcum();
    void sinyalUygula(const std::string& f, bool sari);
    std::string sayacJson();

    omnetpp::cMessage* kontrolT = nullptr;
    omnetpp::cMessage* olcumT = nullptr;
    omnetpp::cMessage* denmT = nullptr;
    std::string senaryo, ad, cikti;
    bool kare = false, aracRenk = false;
    std::string renkModu;
    double mu = 2000, tampon = 1000, ttl = 1, algiMesafe = 200, menzil = 300;
    double gMin = 8, gMax = 50, sariSure = 3, saniyeArac = 2;
    double atkBas = 0, atkBit = 0, denmT0 = 0, denmSure = 60, kareBas = 0;
    omnetpp::simtime_t sonBitis = 0;
    std::deque<Bekleyen> kuyruk;
    std::map<std::string, Kayit> tablo;
    std::map<std::string, int> algilanan;
    std::string faz = "A";
    bool sari = false, kirmizi = false;
    omnetpp::simtime_t fazBitis = 12;
    std::vector<double> gecikme, snGecikme, macGecikme;
    std::set<std::string> kavsakKullanici;
    std::ofstream logF, kareF, canliF;
    bool ilkLog = true, ilkKare = true;
    veins::Coord rsu;
    veins::TraCIScenarioManager* yonetici = nullptr;
    std::string fazJson;
};

}
