#pragma once
#include <map>
#include <set>
#include <string>
#include <vector>
#include <omnetpp.h>
#include "veins/base/utils/Coord.h"

namespace veins_otogar {

struct KolKenar { std::string kol; double ofset; double uzunluk; };
struct Hayalet { std::string id, yol; double poz, x, y; };
struct Tls { std::string id, Ag, Ay, Bg, By; };

// Senaryo geometrisi (hazirla.py ciktisi) ve kosum boyunca paylasilan sayaclar.
class Veri {
public:
    static Veri& al();
    void yukle(const std::string& dosya);
    bool yuklendi = false;
    double rsuX = 0, rsuY = 0;                       // SUMO koordinati
    std::map<std::string, KolKenar> kenar;           // kenar -> kol
    std::map<std::string, std::vector<std::string>> faz;
    std::vector<Tls> tls;
    std::vector<Hayalet> hayalet;
    std::vector<std::pair<double, double>> ddos;
    std::set<std::string> denmKenar;
    std::set<std::string> kavsakAkim;
    // olcum
    std::map<std::string, long> sayac;
    std::map<std::string, omnetpp::simtime_t> uyarili;   // arac -> uyari bitisi
    std::set<std::string> denmKabulEden;
    double mesafeKol(const std::string& yol, double poz, std::string& kol) const;
};

}
