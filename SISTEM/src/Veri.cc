#include "Veri.h"
#include <fstream>
#include <sstream>

namespace veins_otogar {

Veri& Veri::al() { static Veri v; return v; }

void Veri::yukle(const std::string& dosya)
{
    if (yuklendi) return;
    std::ifstream f(dosya);
    if (!f) throw omnetpp::cRuntimeError("otogar_veri.txt okunamadi: %s", dosya.c_str());
    std::string satir;
    while (std::getline(f, satir)) {
        std::istringstream s(satir);
        std::string t; s >> t;
        if (t == "RSU") s >> rsuX >> rsuY;
        else if (t == "KOL") { std::string k, e; double o, u; s >> k >> e >> o >> u; kenar[e] = {k, o, u}; }
        else if (t == "FAZ") { std::string f2, k; s >> f2; while (s >> k) faz[f2].push_back(k); }
        else if (t == "TLS") { Tls x; s >> x.id >> x.Ag >> x.Ay >> x.Bg >> x.By; tls.push_back(x); }
        else if (t == "HAYALET") { Hayalet h; s >> h.id >> h.yol >> h.poz >> h.x >> h.y; hayalet.push_back(h); }
        else if (t == "DDOS") { double x, y; s >> x >> y; ddos.push_back({x, y}); }
        else if (t == "DENM") { std::string e; while (s >> e) denmKenar.insert(e); }
        else if (t == "KAVSAK_AKIM") { std::string a; while (s >> a) kavsakAkim.insert(a); }
    }
    yuklendi = true;
}

double Veri::mesafeKol(const std::string& yol, double poz, std::string& kol) const
{
    auto it = kenar.find(yol);
    if (it == kenar.end() || poz < 0) { kol = ""; return -1; }
    kol = it->second.kol;
    return it->second.ofset + it->second.uzunluk - poz;
}

}
