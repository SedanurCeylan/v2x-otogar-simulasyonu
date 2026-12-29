#include "RsuApp.h"
#include <sstream>
#include <iomanip>
#include "veins/modules/mobility/traci/TraCIMobility.h"

using namespace omnetpp;
using namespace veins;

namespace veins_otogar {

Define_Module(RsuApp);

static std::string akimAdi(const std::string& id) { return id.substr(0, id.find('.')); }

void RsuApp::initialize(int stage)
{
    DemoBaseApplLayer::initialize(stage);
    if (stage != 0) return;
    Veri::al().yukle(par("veriDosyasi").stdstringValue());
    senaryo = par("senaryo").stdstringValue();
    ad = par("ad").stdstringValue();
    cikti = par("cikti").stdstringValue();
    kare = par("kare").boolValue();
    renkModu = par("aracRenk").stdstringValue();
    aracRenk = !renkModu.empty();
    kareBas = par("kareBas").doubleValue();
    mu = par("rsuMu").doubleValue();
    tampon = par("rsuTampon").doubleValue();
    ttl = par("bsmTtl").doubleValue();
    menzil = par("menzil").doubleValue();
    atkBas = par("atkBas").doubleValue();
    atkBit = par("atkBit").doubleValue();
    denmT0 = par("denmT0").doubleValue();
    denmSure = par("denmSure").doubleValue();
    yonetici = TraCIScenarioManagerAccess().get();
    kontrolT = new cMessage("kontrol");
    olcumT = new cMessage("olcum");
    denmT = new cMessage("denm");
    scheduleAt(0.15, kontrolT);
    scheduleAt(1.0, olcumT);
    scheduleAt(denmT0, denmT);
    logF.open(cikti + "/log_" + ad + ".json");
    logF << "{\"log\": [";
    if (kare) { kareF.open(cikti + "/kare_" + ad + ".json"); kareF << "["; }
    std::string canli = par("canliDosya").stdstringValue();
    if (!canli.empty()) canliF.open(canli);
}

void RsuApp::sinyalUygula(const std::string& f, bool s)
{
    for (auto& t : Veri::al().tls) {
        const std::string& st = f == "A" ? (s ? t.Ay : t.Ag) : (s ? t.By : t.Bg);
        yonetici->getCommandInterface()->trafficlight(t.id).setState(st);
        if (yonetici->getCommandInterface()->trafficlight(t.id).getCurrentState()!=st) throw cRuntimeError("TraCI sinyal uyusmazligi");
        Veri::al().sayac["sinyal_dogrulandi"]++;
    }
}

void RsuApp::onWSM(BaseFrame1609_4* wsm)
{
    auto* m = dynamic_cast<OtogarMesaj*>(wsm);
    if (!m || m->getTip() != 0) return;
    Veri& V = Veri::al();
    bool mesru = m->getSinif() == 0;
    std::string k = mesru ? "mesru" : "sahte";
    if (mesru && m->getMenzilde()) {
        V.sayac["mesru_alinan"]++;
        macGecikme.push_back((simTime() - m->getUretim()).dbl());
    }
    if (!mesru) V.sayac["sahte_alinan"]++;
    // imza dogrulama kuyrugu: FIFO, sabit hizmet suresi 1/mu, tampon (VARSAYIM)
    double q = std::max(0.0, (sonBitis - simTime()).dbl()) * mu;
    if (q >= tampon) {
        if (mesru && !m->getMenzilde()) return;
        V.sayac[k + "_kuyruk_kayip"]++;
        return;
    }
    sonBitis = std::max(simTime(), sonBitis) + 1.0 / mu;
    kuyruk.push_back({sonBitis, m->getGonderen(), m->getYol(), m->getSeritPoz(), m->getPx(), m->getPy(), m->getUretim(), m->getSinif(), m->getMenzilde()});
}

void RsuApp::kontrol()
{
    Veri& V = Veri::al();
    simtime_t t = simTime();
    // dogrulamasi biten mesajlar
    while (!kuyruk.empty() && kuyruk.front().bitis <= t) {
        Bekleyen b = kuyruk.front(); kuyruk.pop_front();
        bool mesru = b.sinif == 0;
        double yas = (b.bitis - b.uretim).dbl();
        if (yas > ttl) { if (!mesru || b.menzilde) V.sayac[mesru ? "mesru_bayat" : "sahte_bayat"]++; continue; }
        if (mesru && b.menzilde) {
            V.sayac["mesru_islenen"]++;
            gecikme.push_back(yas);
            snGecikme.push_back(yas);
        }
        if (!mesru) V.sayac["sahte_islenen"]++;
        std::string kol;
        double d = V.mesafeKol(b.yol, b.poz, kol);
        if (kol.empty()) continue;
        tablo[b.gonderen] = {kol, d, b.uretim, b.px, b.py};
    }
    for (auto it = tablo.begin(); it != tablo.end();) {
        if ((t - it->second.t).dbl() > ttl) it = tablo.erase(it); else ++it;
    }
    algilanan.clear();
    for (auto& r : tablo) {
        if (r.second.d > algiMesafe) continue;
        algilanan[r.second.kol]++;
    }
    // Uyarlamali sinyal kontrolu: sure kurali bu calismanin varsayimi; arac verisiyle sinyal fikri Chen ve ark. (2018)
    if (yonetici->isConnected() && t >= fazBitis) {
        if (!sari) { sinyalUygula(faz, true); sari = true; fazBitis = t + sariSure; }
        else if (!kirmizi) {
            for (auto& l : V.tls) yonetici->getCommandInterface()->trafficlight(l.id).setState(std::string(l.Ag.size(), 114));
            kirmizi=true; fazBitis=t+1;
        }
        else {
            faz = faz == "A" ? "B" : "A";
            int n = 0;
            for (auto& k : V.faz[faz]) n = std::max(n, algilanan[k]);
            double g = std::min(gMax, std::max(gMin, 4.0 + saniyeArac * n));
            sinyalUygula(faz, false);
            kirmizi=false; sari = false; fazBitis = t + g;
            std::ostringstream s; s << (fazJson.empty() ? "" : ", ") << "{\"t\": " << t.dbl() << ", \"faz\": \"" << faz << "\", \"yesil\": " << g << "}";
            fazJson += s.str();
        }
    }
}

std::string RsuApp::sayacJson()
{
    std::ostringstream s; s << "{"; bool ilk = true;
    for (auto& k : Veri::al().sayac) { s << (ilk ? "" : ", ") << "\"" << k.first << "\": " << k.second; ilk = false; }
    s << "}"; return s.str();
}

void RsuApp::olcum()
{
    Veri& V = Veri::al();
    simtime_t t = simTime();
    std::map<std::string, int> gercek, bekleyen;
    int renkGoren = 0, renkGormeyen = 0, renkGormeyen100 = 0, renkYavas = 0;   // yalniz gosterim renkleri (canli.jsonl)
    double hizT = 0; int n = 0;
    std::ostringstream kr;
    bool kareAl = kare && t.dbl() >= kareBas;
    bool ilkA = true;
    auto* ci = yonetici->getCommandInterface();
    for (auto& h : yonetici->getManagedHosts()) {
        auto* mob = TraCIMobilityAccess().get(h.second);
        std::string yol = mob->getRoadId();
        double v = mob->getSpeed();
        Coord p = mob->getPositionAt(t);
        bool renklendi = false;
        if (V.kenar.count(yol)) {
            std::string kol;
            double d = V.mesafeKol(yol, ci->vehicle(h.first).getLanePosition(), kol);
            if (d <= algiMesafe) { gercek[kol]++; if (v < 0.5) bekleyen[kol]++; }
            if (renkModu == "ddos" && kol == "K" && d <= algiMesafe) {
                auto k = tablo.find(h.first);
                bool goruyor = k != tablo.end() && k->second.d <= algiMesafe;
                ci->vehicle(h.first).setColor(goruyor ? TraCIColor(40, 200, 60, 255) : TraCIColor(150, 150, 150, 255));
                (goruyor ? renkGoren : renkGormeyen)++;
                if (d <= 100 && !goruyor) renkGormeyen100++;
                renklendi = true;
            }
        }
        if (renkModu == "replay") {
            auto u = V.uyarili.find(h.first);
            if (u != V.uyarili.end() && u->second > t && V.denmKenar.count(yol)) {   // AracApp ile ayni kosul: gercekten yavaslatilan
                renkYavas++; ci->vehicle(h.first).setColor(TraCIColor(40, 110, 255, 255)); renklendi = true; }
        }
        if (aracRenk && !renklendi) ci->vehicle(h.first).setColor(v < 0.5 ? TraCIColor(255, 120, 0, 255) : TraCIColor(255, 220, 0, 255));
        bool kav = V.kavsakAkim.count(akimAdi(h.first)) > 0;
        if (kav) kavsakKullanici.insert(h.first);
        double dr = p.distance(rsu);
        if (kav && dr <= menzil) { hizT += v; n++; }
        if ((kareAl || canliF.is_open()) && dr < 330) {
            TraCICoord tc = yonetici->getConnection()->omnet2traci(p);
            auto u = V.uyarili.find(h.first);
            bool uy = u != V.uyarili.end() && u->second > t;
            kr << (ilkA ? "" : ", ") << "[" << std::fixed << std::setprecision(1) << tc.x << ", " << tc.y << ", " << v << ", " << (uy ? "true" : "false") << "]";
            ilkA = false;
        }
    }
    int uyarili = 0;
    for (auto& u : V.uyarili) if (u.second > t) uyarili++;
    auto js = [](std::map<std::string, int>& m) { std::ostringstream s; s << "{"; bool i = true; for (auto& k : m) { s << (i ? "" : ", ") << "\"" << k.first << "\": " << k.second; i = false; } s << "}"; return s.str(); };
    double q = std::max(0.0, (sonBitis - t).dbl()) * mu;
    std::ostringstream s;
    s << std::setprecision(10);
    s << "{\"t\": " << t.dbl() << ", \"hiz\": ";
    if (n) s << hizT / n; else s << "null";
    s << ", \"n\": " << n << ", \"gercek\": " << js(gercek) << ", \"bekleyen\": " << js(bekleyen) << ", \"algilanan\": " << js(algilanan)
      << ", \"kuyruk\": " << q << ", \"faz\": \"" << faz << "\", \"sari\": " << (sari ? "true" : "false") << ", \"uyarili\": " << uyarili << ", \"gecikme_ms\": ";
    if (!snGecikme.empty()) { double a = 0; for (double g : snGecikme) a += g; s << 1000 * a / snGecikme.size(); } else s << "null";
    s << ", \"sayac\": " << sayacJson() << "}";
    snGecikme.clear();
    logF << (ilkLog ? "" : ",\n") << s.str(); ilkLog = false;
    std::string kareS = "{\"t\": " + std::to_string(t.dbl()) + ", \"faz\": \"" + faz + "\", \"sari\": " + (sari ? "true" : "false") + ", \"araclar\": [" + kr.str() + "], \"kuyruk\": " + std::to_string(q) + "}";
    if (kareAl) { kareF << (ilkKare ? "" : ",\n") << kareS; ilkKare = false; }
    if (canliF.is_open()) { canliF << "{\"olcum\": " << s.str() << ", \"kare\": " << kareS << ", \"renk\": {\"goren\": " << renkGoren << ", \"gormeyen\": " << renkGormeyen << ", \"gormeyen100\": " << renkGormeyen100 << ", \"yavas\": " << renkYavas << "}}\n"; canliF.flush(); }
}

void RsuApp::handleSelfMsg(cMessage* msg)
{
    if (msg == kontrolT) {
        if (rsu.x == 0 && yonetici->isConnected())
            rsu = yonetici->getConnection()->traci2omnet(TraCICoord(Veri::al().rsuX, Veri::al().rsuY));
        kontrol();
        scheduleAt(simTime() + 0.1, kontrolT);
    }
    else if (msg == olcumT) {
        if (yonetici->isConnected()) olcum();
        scheduleAt(simTime() + 1.0, olcumT);
    }
    else if (msg == denmT) {
        // gercek olay: RSU, gecerlilik suresi boyunca DENM'i saniyede bir tekrarlar (tum senaryolarda ayni)
        if (simTime() < denmT0 + denmSure) {
            auto* m = new OtogarMesaj("DENM");
            populateWSM(m);
            m->setTip(1); m->setGonderen("rsu"); m->setUretim(simTime()); m->setSinif(0);
            m->setOlayZamani(denmT0); m->setGecerlilik(denmSure);
            Veri::al().sayac["denm_gercek_gonderilen"]++;
            sendDown(m);
            scheduleAt(simTime() + 1.0, denmT);
        }
    }
    else DemoBaseApplLayer::handleSelfMsg(msg);
}

void RsuApp::finish()
{
    DemoBaseApplLayer::finish();
    cancelAndDelete(kontrolT); cancelAndDelete(olcumT); cancelAndDelete(denmT);
    kontrolT = olcumT = denmT = nullptr;
    Veri& V = Veri::al();
    logF << "], \"faz\": [" << fazJson << "]}"; logF.close();
    if (kare) { kareF << "]"; kareF.close(); }
    auto ort = [](std::vector<double>& v) { double a = 0; for (double x : v) a += x; return v.empty() ? -1.0 : 1000 * a / v.size(); };
    std::ofstream o(cikti + "/ozet_" + ad + ".json");
    o << std::setprecision(10);
    o << "{\"ad\": \"" << ad << "\", \"senaryo\": \"" << senaryo << "\""
      << ", \"arac\": \"Veins 5.3.1 + OMNeT++ 6.1 (IEEE 802.11p)\""
      << ", \"sayac\": " << sayacJson()
      << ", \"ort_gecikme_ms\": " << ort(gecikme) << ", \"ort_mac_gecikme_ms\": " << ort(macGecikme)
      << ", \"denm_kabul_eden_arac\": " << V.denmKabulEden.size()
      << ", \"rsu\": [" << V.rsuX << ", " << V.rsuY << "]"
      << ", \"parametre\": {\"RSU_MU\": " << mu << ", \"RSU_BUF\": " << tampon << ", \"ATK\": [" << atkBas << ", " << atkBit << "], \"DENM_T0\": " << denmT0 << ", \"DENM_SURE\": " << denmSure << "}"
      << ", \"kavsak_kullanici\": [";
    bool i = true;
    for (auto& k : kavsakKullanici) { o << (i ? "" : ", ") << "\"" << k << "\""; i = false; }
    o << "]}";
    if (canliF.is_open()) { canliF << "{\"bitti\": true}\n"; canliF.close(); }
}

}
