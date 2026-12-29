#pragma once
#include "veins/modules/application/ieee80211p/DemoBaseApplLayer.h"
#include "OtogarMesaj_m.h"
#include "Veri.h"
#include <set>

namespace veins_otogar {

// Sabit saldirgan dugum (park halindeki arac / yol kenari cihaz). rol: sybil, replay, ddos
class SaldirganApp : public veins::DemoBaseApplLayer {
public:
    void initialize(int stage) override;
    void finish() override;
protected:
    void handleSelfMsg(omnetpp::cMessage* msg) override;
    void onWSM(veins::BaseFrame1609_4* wsm) override;
    omnetpp::cMessage* t = nullptr;
    std::string rol, senaryo, kimlik;
    bool aktif = false;
    size_t sira = 0;
    double atkBas = 0, atkBit = 0, aralik = 0.1;
    // replay icin kaydedilen DENM
    bool kayitVar = false;
    omnetpp::simtime_t kOlay; double kGecerlilik = 0;
    std::vector<veins::Coord> hayaletXY;
    // sumo-gui'de hayalet araclari gosterme (yalniz cizim, trafige katilmaz)
    bool ciz = false;
    std::set<size_t> cizilen;
    void hayaletCiz(size_t i);
    void hayaletSil();
};

}
