#pragma once
#include "veins/modules/application/ieee80211p/DemoBaseApplLayer.h"
#include "OtogarMesaj_m.h"
#include "Veri.h"

namespace veins_otogar {

// Arac: 0,5 s arayla BSM yayini (802.11p, Veins), DENM alimi ve tepkisi (yavaslama).
class AracApp : public veins::DemoBaseApplLayer {
public:
    void initialize(int stage) override;
    void finish() override;
protected:
    void handleSelfMsg(omnetpp::cMessage* msg) override;
    void onWSM(veins::BaseFrame1609_4* wsm) override;
    omnetpp::cMessage* zamanlayici = nullptr;
    std::string kimlik;
    double menzil = 300, tutma = 10, denmHiz = 3.0, normalHiz = 16.7;
    omnetpp::simtime_t uyariBitis = 0;
    bool rotaDegisti = false, yavas = false;
    veins::Coord rsu;
};

}
