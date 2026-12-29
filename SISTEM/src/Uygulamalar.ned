
import org.car2x.veins.modules.application.ieee80211p.DemoBaseApplLayer;

simple AracApp extends DemoBaseApplLayer
{
    parameters:
        @class(veins_otogar::AracApp);
        string veriDosyasi;
        double menzil @unit(m) = default(300m);
        double bsmAralik @unit(s) = default(0.5s);
        double denmTutma @unit(s) = default(10s);
}

simple RsuApp extends DemoBaseApplLayer
{
    parameters:
        @class(veins_otogar::RsuApp);
        string veriDosyasi;
        string senaryo;
        string ad;
        string cikti;
        bool kare = default(false);
        string aracRenk = default("");   // yalniz gosterim, sonucu degistirmez. "ddos": kuzeyde RSU'nun gordugu arac yesil, goremedigi gri; "replay": eski uyariya inanip yavaslayan arac mavi; digerleri duran turuncu, giden sari
        double kareBas @unit(s) = default(0s);
        string canliDosya = default("");
        double rsuMu = default(2000);
        double rsuTampon = default(1000);
        double bsmTtl @unit(s) = default(1s);
        double menzil @unit(m) = default(300m);
        double atkBas @unit(s);
        double atkBit @unit(s);
        double denmT0 @unit(s);
        double denmSure @unit(s) = default(60s);
}

simple SaldirganApp extends DemoBaseApplLayer
{
    parameters:
        @class(veins_otogar::SaldirganApp);
        string veriDosyasi;
        string rol;
        string senaryo;
        double atkBas @unit(s);
        double atkBit @unit(s);
        double bsmAralik @unit(s) = default(0.5s);
        double ddosHiz = default(1000);
        double replayAralik @unit(s) = default(5s);
        bool hayaletCiz = default(false);   // sybil: gonderilen sahte konumlari sumo-gui'de kirmizi kutu olarak ciz
}
