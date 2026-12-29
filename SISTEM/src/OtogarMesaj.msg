import veins.modules.messages.BaseFrame1609_4;

namespace veins_otogar;

// BSM (tip 0) ve DENM (tip 1). "sinif" yalnizca olcum etiketidir; savunmalar bu alani KULLANMAZ.
packet OtogarMesaj extends veins::BaseFrame1609_4 {
    int tip;
    string gonderen;
    string yol;
    double seritPoz = -1;
    double px;
    double py;
    double hiz;
    omnetpp::simtime_t uretim;
    bool menzilde;
    int sinif;          // 0 mesru, 1 sybil, 2 ddos, 3 replay
    omnetpp::simtime_t olayZamani;
    double gecerlilik;
}
