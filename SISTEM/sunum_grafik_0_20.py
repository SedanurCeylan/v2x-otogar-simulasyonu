"""Sunum icin: yalniz saldiri oncesi ve sirasi (0-20. dk). Veri ozet_grafik.py ile ayni."""
import json, pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
r = Path('KARSILASTIRMA'); t = pd.read_csv(r/'kosumlar.csv')
AD = ['normal', 'sybil', 'ddos', 'replay']; TR = {'normal': 'Saldırısız', 'sybil': 'Sybil', 'ddos': 'DDoS', 'replay': 'Replay'}
RENK = {'normal': '#167d80', 'sybil': '#6366ac', 'ddos': '#ce6848', 'replay': '#bb8a28'}
OL = [('gecikme_s', 'Araç başına zaman kaybı (s)'), ('bekleme_s', 'Araç başına bekleme (s)'),
      ('kayip_yuzde', 'Meşru mesaj kaybı (%)'), ('kuyruk', 'Duran araç (dört kolun son 200 m’si)')]
DON = ['Önce', 'Deney']
f, axs = plt.subplots(1, 4, figsize=(15, 4.4), layout='constrained')
for ax, (k, ad) in zip(axs, OL):
    for j, a in enumerate(AD):
        g = t[t.senaryo == a].groupby('donem')[k]; m = g.mean()[DON]; s = g.std()[DON]
        ax.bar(np.arange(2) + (j-1.5)*.2, m, .19, yerr=s, capsize=2, color=RENK[a], label=TR[a])
    ax.set_xticks(range(2), ['Önce\n0–10. dk', 'Saldırı\n10–20. dk']); ax.set_title(ad, fontsize=11); ax.spines[['top', 'right']].set_visible(False)
axs[0].legend(frameon=False, fontsize=9)
f.suptitle('Saldırı öncesi ve sırası • 5 seed ortalama ± std', fontsize=12)
f.savefig(r/'once_sirasi_0_20.png', dpi=160); plt.close(f)
def seri(a):
    S = []
    for i in range(1, 6):
        l = json.loads(Path(f'../0{AD.index(a)+1}_{a.upper()}/SONUCLAR/s{i}/log_{a}.json').read_text())['log']
        S.append(pd.DataFrame({'t': [x['t'] for x in l], 'hiz': [3.6*x['hiz'] for x in l], 'kuyruk': [sum(x['bekleyen'].values()) for x in l]}).set_index('t'))
    return S
roll = {a: [s.rolling(60, min_periods=1).mean() for s in seri(a)] for a in AD}
f, axs = plt.subplots(2, 1, figsize=(12, 6.6), sharex=True, layout='constrained')
for ax, k, ad in zip(axs, ['hiz', 'kuyruk'], ['Ortalama hız (km/sa)', 'Duran araç (dört kolun son 200 m’si)']):
    ax.axvspan(10, 20, color='#ffbd59', alpha=.18)
    for a in AD:
        m = pd.concat([x[k] for x in roll[a]], axis=1).mean(axis=1); m = m[m.index <= 1200]
        ax.plot(m.index/60, m, lw=1.8, color=RENK[a], label=TR[a])
    ax.set_ylabel(ad); ax.grid(alpha=.2); ax.spines[['top', 'right']].set_visible(False)
axs[0].legend(ncol=4, frameon=False, loc='lower left'); axs[1].set_xlabel('Simülasyon zamanı (dk) • turuncu bant: saldırı (10–20. dk) • 60 s kayan ortalama, 5 seed ortalaması')
axs[0].set_xlim(1, 20)
f.savefig(r/'zaman_hiz_kuyruk_0_20.png', dpi=160); plt.close(f)
print('tamam')
