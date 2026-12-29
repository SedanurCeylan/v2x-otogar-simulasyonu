"""20 kosumun ana tablosu, eslesik tohum farklari, oncesi/sirasi/sonrasi, zamana bagli hiz ve kuyruk, toparlanma suresi."""
import json, pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
r = Path('KARSILASTIRMA'); t = pd.read_csv(r/'kosumlar.csv')
AD = ['normal', 'sybil', 'ddos', 'replay']; TR = {'normal': 'Saldırısız', 'sybil': 'Sybil', 'ddos': 'DDoS', 'replay': 'Replay'}
RENK = {'normal': '#167d80', 'sybil': '#6366ac', 'ddos': '#ce6848', 'replay': '#bb8a28'}
OL = [('gecikme_s', 'Araç başına zaman kaybı (s)'), ('bekleme_s', 'Araç başına bekleme (s)'), ('sure_s', 'Yolculuk süresi (s)'),
      ('kayip_yuzde', 'Meşru mesaj kaybı (%)'), ('kuyruk', 'Duran araç (dört kolun son 200 m’si)'), ('hiz_ms', 'Ortalama hız (m/s)')]
DON = {'Önce': '0–10. dk', 'Deney': '10–20. dk (saldırı)', 'Sonra': '20–30. dk'}
# 1) ana tablo: ortalama ± std ve eslesik tohum farki
out = ['# Ana sonuçlar • yeni kavşak (v15), talep ×2,3, 5 eşleşik tohum\n',
       'Tohumlar dört senaryoda eşleşik: aynı tohum aynı araç girişlerini üretir (s1 ile s5 her senaryoda aynı). Fark = saldırılı − aynı tohumlu saldırısız; fark sütunu 5 tohumun ortalama ± std değeridir.\n']
for d in ['Deney', 'Önce', 'Sonra']:
    v = t[t.donem == d].set_index(['senaryo', 'tohum'])
    out.append(f'\n## {DON[d]}\n\n| Ölçüt | Saldırısız | Sybil | DDoS | Replay |\n|---|---|---|---|---|')
    for k, ad in OL:
        h = [f"{v.loc['normal'][k].mean():.2f} ± {v.loc['normal'][k].std():.2f}"]
        for a in AD[1:]:
            f = v.loc[a][k] - v.loc['normal'][k]
            h.append(f"{v.loc[a][k].mean():.2f} ± {v.loc[a][k].std():.2f} (fark {f.mean():+.2f} ± {f.std():.2f})")
        out.append(f'| {ad} | ' + ' | '.join(h) + ' |')
# 2) zaman serisi ve toparlanma
def seri(a):
    S = []
    for i in range(1, 6):
        l = json.loads(Path(f'../0{AD.index(a)+1}_{a.upper()}/SONUCLAR/s{i}/log_{a}.json').read_text())['log']
        S.append(pd.DataFrame({'t': [x['t'] for x in l], 'hiz': [3.6*x['hiz'] for x in l], 'kuyruk': [sum(x['bekleyen'].values()) for x in l]}).set_index('t'))
    return S
Z = {a: seri(a) for a in AD}
roll = {a: [s.rolling(60, min_periods=1).mean() for s in Z[a]] for a in AD}
nm = pd.concat([x.kuyruk for x in roll['normal']], axis=1)
ust = nm.mean(axis=1) + 2*nm.std(axis=1)
out.append('\n## Toparlanma süresi\n\nTanım: saldırı 1200. saniyede bitince, o tohumun 60 s kayan ortalama kuyruğu saldırısız 5 tohumun aynı andaki ortalama + 2 std değerinin altına inip en az 60 s orada kaldığı ilk an. 1800. saniyeye kadar olmazsa "30. dakikaya kadar toparlanmadı".\n')
for a in AD[1:]:
    ss = []
    for i, x in enumerate(roll[a], 1):
        alt = (x.kuyruk <= ust).loc[1201:1800]; bul = None
        for tt in alt.index:
            w = alt.loc[tt:tt+59]
            if len(w) == 60 and w.all(): bul = tt - 1200; break
        ss.append(f's{i}: ' + (f'{bul:.0f} s' if bul is not None else 'toparlanmadı'))
    out.append(f'- {TR[a]}: ' + ', '.join(ss))
(r/'ana_sonuclar.md').write_text('\n'.join(out) + '\n')
# grafik 1: 10-20. dk ana olcutler
f, axs = plt.subplots(2, 3, figsize=(13, 7), layout='constrained')
q = t[t.donem == 'Deney'].groupby('senaryo')
for ax, (k, ad) in zip(axs.flat, OL):
    m, s = q[k].mean()[AD], q[k].std()[AD]
    ax.bar([TR[a] for a in AD], m, yerr=s, capsize=4, color=[RENK[a] for a in AD], width=.62)
    for j, a in enumerate(AD): ax.text(j, m[a] + s[a] + max(m)*.02, f'{m[a]:.1f}', ha='center', fontsize=10)
    ax.set_title(ad, fontsize=12); ax.spines[['top', 'right']].set_visible(False); ax.set_ylim(0, max(m+s)*1.18)
f.suptitle('Saldırı sırasında (10–20. dk) • 5 eşleşik tohum, ortalama ± std • Veins 5.3.1 + OMNeT++ 6.1 + SUMO 1.26', fontsize=12)
f.savefig(r/'ana_sonuc.png', dpi=160); plt.close(f)
# grafik 2: once / sirasi / sonrasi
f, axs = plt.subplots(1, 4, figsize=(15, 4.4), layout='constrained')
for ax, (k, ad) in zip(axs, [OL[0], OL[1], OL[3], OL[4]]):
    for j, a in enumerate(AD):
        g = t[t.senaryo == a].groupby('donem')[k]; m = g.mean()[list(DON)]; s = g.std()[list(DON)]
        ax.bar(np.arange(3) + (j-1.5)*.2, m, .19, yerr=s, capsize=2, color=RENK[a], label=TR[a])
    ax.set_xticks(range(3), ['Önce\n0–10. dk', 'Saldırı\n10–20. dk', 'Sonra\n20–30. dk']); ax.set_title(ad, fontsize=11); ax.spines[['top', 'right']].set_visible(False)
axs[0].legend(frameon=False, fontsize=9)
f.suptitle('Saldırı öncesi, sırası ve sonrası • 5 tohum ortalama ± std', fontsize=12)
f.savefig(r/'once_sirasi_sonrasi.png', dpi=160); plt.close(f)
# grafik 3: zamana bagli hiz ve kuyruk
f, axs = plt.subplots(2, 1, figsize=(12, 6.6), sharex=True, layout='constrained')
for ax, k, ad in zip(axs, ['hiz', 'kuyruk'], ['Ortalama hız (km/sa)', 'Duran araç (dört kolun son 200 m’si)']):
    ax.axvspan(10, 20, color='#ffbd59', alpha=.18)
    for a in AD:
        m = pd.concat([x[k] for x in roll[a]], axis=1).mean(axis=1)
        ax.plot(m.index/60, m, lw=1.8, color=RENK[a], label=TR[a])
    ax.set_ylabel(ad); ax.grid(alpha=.2); ax.spines[['top', 'right']].set_visible(False)
axs[0].legend(ncol=4, frameon=False, loc='lower left'); axs[1].set_xlabel('Simülasyon zamanı (dk) • turuncu bant: saldırı (10–20. dk) • 60 s kayan ortalama, 5 tohum ortalaması')
axs[0].set_xlim(1, 30)
f.savefig(r/'zaman_hiz_kuyruk.png', dpi=160); plt.close(f)
print((r/'ana_sonuclar.md').read_text())
