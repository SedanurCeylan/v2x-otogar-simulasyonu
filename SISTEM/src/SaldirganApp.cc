#include "SaldirganApp.h"
#include "veins/modules/mobility/traci/TraCIScenarioManager.h"

using namespace omnetpp;
using namespace veins;

namespace veins_otogar {

Define_Module(SaldirganApp);

void SaldirganApp::initialize(int stage)
{
    DemoBaseApplLayer::initialize(stage);
    if (stage != 0) return;
    Veri::al().yukle(par("veriDosyasi").stdstringValue());
    rol = par("rol").stdstringValue();
    senaryo = par("senaryo").stdstringValue();
    atkBas = par("atkBas").doubleValue();
    atkBit = par("atkBit").doubleValue();
    kimlik = std::string("saldirgan_") + std::to_string(getParentModule()->getIndex());
    aktif = rol == senaryo;
    ciz = par("hayaletCiz").boolValue();
    if (!aktif) return;
    if (rol == "sybil") aralik = par("bsmAralik").doubleValue() / Veri::al().hayalet.size();   // hayaletler araliga yayilir
    else if (rol == "ddos") aralik = 1.0 / par("ddosHiz").doubleValue();
    else aralik = par("replayAralik").doubleValue();
    t = new cMessage("saldiri");
    scheduleAt(atkBas + uniform(0, std::min(aralik, 0.01)), t);
}

void SaldirganApp::finish()
{
    DemoBaseApplLayer::finish();
    if (t) cancelAndDelete(t);
    t = nullptr;
}

void SaldirganApp::onWSM(BaseFrame1609_4* wsm)
{
    auto* m = dynamic_cast<OtogarMesaj*>(wsm);
    if (!aktif || rol != "replay" || !m || m->getTip() != 1 || m->getSinif() != 0 || kayitVar) return;
    // gecerli (imzali) DENM'i kaydet
    kayitVar = true; kOlay = m->getOlayZamani(); kGecerlilik = m->getGecerlilik();
}

void SaldirganApp::handleSelfMsg(cMessage* msg)
{
    if (msg != t) { DemoBaseApplLayer::handleSelfMsg(msg); return; }
    if (simTime() >= atkBit) { hayaletSil(); return; }
    Veri& V = Veri::al();
    if (rol == "sybil") {
        if (hayaletXY.empty()) {
            auto* bag = TraCIScenarioManagerAccess().get()->getConnection();
            for (auto& h : V.hayalet) hayaletXY.push_back(bag->traci2omnet(TraCICoord(h.x, h.y)));
        }
        {
            size_t i = sira++ % V.hayalet.size();
            auto* m = new OtogarMesaj("SYBIL");
            populateWSM(m);
            m->setTip(0); m->setGonderen(V.hayalet[i].id.c_str()); m->setYol(V.hayalet[i].yol.c_str());
            m->setSeritPoz(V.hayalet[i].poz); m->setPx(hayaletXY[i].x); m->setPy(hayaletXY[i].y);
            m->setHiz(0); m->setUretim(simTime()); m->setMenzilde(true); m->setSinif(1);
            V.sayac["sahte_gonderilen"]++;
            sendDown(m);
            if (ciz && cizilen.insert(i).second) hayaletCiz(i);
        }
    }
    else if (rol == "ddos") {
        auto* m = new OtogarMesaj("DDOS");
        populateWSM(m);
        m->setTip(0); m->setGonderen(kimlik.c_str()); m->setYol(""); m->setUretim(simTime());
        m->setMenzilde(true); m->setSinif(2);
        V.sayac["sahte_gonderilen"]++;
        sendDown(m);
    }
    else if (rol == "replay" && kayitVar) {
        auto* m = new OtogarMesaj("REPLAY");
        populateWSM(m);
        m->setTip(1); m->setGonderen("rsu"); m->setUretim(simTime()); m->setSinif(3);
        m->setOlayZamani(kOlay); m->setGecerlilik(kGecerlilik);
        V.sayac["sahte_gonderilen"]++;
        sendDown(m);
    }
    scheduleAt(simTime() + aralik, t);
}

// Sybil mesajinin iddia ettigi konum (yol + poz) sumo-gui'de kirmizi arac kutusu olarak cizilir.
// Mesaj seridi soylemedigi icin kutular kuzey girisinin isikli 3 seridine sirayla dagitilir.
// Poligon yalniz gorseldir: SUMO'da arac degildir, trafigi ve sonuclari etkilemez.
void SaldirganApp::hayaletCiz(size_t i)
{
    auto& h = Veri::al().hayalet[i];
    auto* ci = TraCIScenarioManagerAccess().get()->getCommandInterface();
    std::vector<Coord> sh;
    for (auto& c : ci->lane(h.yol + "_" + std::to_string(1 + i % 3)).getShape()) sh.push_back(c);
    double kalan = h.poz; Coord p = sh.back(), d(1, 0, 0);
    for (size_t k = 1; k < sh.size(); k++) {
        Coord a = sh[k - 1], b = sh[k]; double L = a.distance(b);
        if (L <= 0) continue;
        d = (b - a) / L;
        if (kalan <= L) { p = a + d * kalan; break; }
        kalan -= L;
    }
    Coord n(-d.y, d.x, 0);
    std::list<Coord> kutu = {p + d * 2.25 + n * 0.9, p + d * 2.25 - n * 0.9, p - d * 2.25 - n * 0.9, p - d * 2.25 + n * 0.9};
    ci->addPolygon("hayalet_" + h.id, "hayalet arac (yolda yok)", TraCIColor(230, 30, 30, 255), true, 20, kutu);
}

void SaldirganApp::hayaletSil()
{
    if (cizilen.empty()) return;
    auto* ci = TraCIScenarioManagerAccess().get()->getCommandInterface();
    for (size_t i : cizilen) ci->polygon("hayalet_" + Veri::al().hayalet[i].id).remove(20);
    cizilen.clear();
}

}
