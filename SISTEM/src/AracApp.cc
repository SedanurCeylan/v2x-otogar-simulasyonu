#include "AracApp.h"
#include "veins/modules/mobility/traci/TraCIScenarioManager.h"

using namespace omnetpp;
using namespace veins;

namespace veins_otogar {

Define_Module(AracApp);

void AracApp::initialize(int stage)
{
    DemoBaseApplLayer::initialize(stage);
    if (stage == 0) {
        Veri::al().yukle(par("veriDosyasi").stdstringValue());
        menzil = par("menzil").doubleValue();
        tutma = par("denmTutma").doubleValue();
        kimlik = mobility->getExternalId();
        auto* bag = TraCIScenarioManagerAccess().get()->getConnection();
        rsu = bag->traci2omnet(TraCICoord(Veri::al().rsuX, Veri::al().rsuY));
        zamanlayici = new cMessage("bsm");
        scheduleAt(simTime() + uniform(0, par("bsmAralik").doubleValue()), zamanlayici);
    }
}

void AracApp::finish()
{
    DemoBaseApplLayer::finish();
    Veri::al().uyarili.erase(kimlik);
}

void AracApp::handleSelfMsg(cMessage* msg)
{
    if (msg != zamanlayici) { DemoBaseApplLayer::handleSelfMsg(msg); return; }
    Veri& V = Veri::al();
    auto* m = new OtogarMesaj("BSM");
    populateWSM(m);
    m->setTip(0);
    m->setGonderen(kimlik.c_str());
    std::string yol = mobility->getRoadId();
    m->setYol(yol.c_str());
    double d = curPosition.distance(rsu);
    if (d <= menzil && V.kenar.count(yol)) m->setSeritPoz(traciVehicle->getLanePosition());
    m->setPx(curPosition.x); m->setPy(curPosition.y);
    m->setHiz(mobility->getSpeed());
    m->setUretim(simTime());
    m->setMenzilde(d <= menzil);
    m->setSinif(0);
    if (d <= menzil) V.sayac["mesru_gonderilen"]++;
    sendDown(m);

    // DENM tepkisi: tehlike kenarinda tavsiye hiz
    bool aktif = simTime() < uyariBitis;
    bool kenarda = aktif && V.denmKenar.count(yol);
    if (kenarda != yavas) {
        traciVehicle->setMaxSpeed(kenarda ? denmHiz : normalHiz);
        if (kenarda) V.sayac["hiz_komutu"]++;
        yavas = kenarda;
    }
    if (!aktif) V.uyarili.erase(kimlik);
    scheduleAt(simTime() + par("bsmAralik").doubleValue(), zamanlayici);
}

void AracApp::onWSM(BaseFrame1609_4* wsm)
{
    auto* m = dynamic_cast<OtogarMesaj*>(wsm);
    if (!m || m->getTip() != 1) return;   // araclar diger araclarin BSM'lerini isleme almaz
    Veri& V = Veri::al();
    V.sayac["denm_kabul"]++;
    uyariBitis = simTime() + tutma;
    V.uyarili[kimlik] = uyariBitis;
    if (m->getSinif()==3) V.denmKabulEden.insert(kimlik);
}

}
