from kos import *
import pandas as pd, matplotlib.pyplot as plt,xml.etree.ElementTree as E
def oku(d):
 a=d.parent.parent.name[3:].lower()
 z=json.loads((d/f'ozet_{a}.json').read_text())
 data=json.loads((d/f'log_{a}.json').read_text())
 b,e=z['parametre']['ATK']
 df=pd.DataFrame(data['log']).set_index('t')
 if df.index.max()<son-1:raise ValueError(d)
 for c in ['gercek','algilanan','bekleyen']:
  df[c+'_K']=df[c].map(lambda x:x.get('K',0))
  df[c]=df[c].map(lambda x:sum(x.values()))
 ag=pd.DataFrame(df.pop('sayac').tolist(),index=df.index).fillna(0)
 ag=ag.diff().fillna(ag)
 ag['gecikme_ms']=df.pop('gecikme_ms')
 ag['RSU_tampon']=df.pop('kuyruk')
 ag['PDR_30s']=100*ag.mesru_alinan.rolling(30).sum()/ag.mesru_gonderilen.rolling(30).sum()
 ag.to_csv(d/'haberlesme.csv')
 df.to_csv(d/'trafik.csv')
 pd.DataFrame(data['faz']).to_csv(d/'yesil.csv',index=False)
 tr=pd.DataFrame([x.attrib for x in E.parse(d/'yol.xml').findall('tripinfo')]).set_index('id')
 tr=tr[['depart','duration','waitingTime','routeLength','timeLoss']].astype(float)
 tr.to_csv(d/'seyahat.csv')
 busy=next(float(x.split()[-1]) for x in (d/'radyo.sca').open() if 'rsu.nic.mac1609_4 totalBusyTime ' in x)
 f,axs=plt.subplots(4,1,figsize=(11,8),sharex=True,layout='constrained')
 f.suptitle(f'Isparta  /  {a.upper()}     •     {d.name}',weight='bold')
 for ax,y,label in zip(axs,[df[['gercek_K','algilanan_K']],df.bekleyen,df.hiz,ag.PDR_30s],['Kuzey • araç','Duran araç','Hız (m/s)','PDR (%)']):
  ax.axvspan(b,e,color='#ffbd59',alpha=.2)
  ax.plot(y,lw=.9);ax.set_ylabel(label);ax.grid(alpha=.2)
 axs[0].legend(['Gerçek','RSU'],loc='upper right');axs[-1].set_xlabel('Zaman (s) • gölgeli bölüm karşılaştırma aralığı')
 f.savefig(d/'zaman.png',dpi=130);plt.close(f)
 rows=[]
 for l,h,period in [(0,b,'Önce'),(b,e,'Deney'),(e,son,'Sonra'),(0,son,'Tümü')]:
  v=df.loc[l+1:h];u=ag.loc[l+1:h];t=tr[(tr.depart>=l)&(tr.depart<h)]
  tx=u.mesru_gonderilen.sum();rx=u.mesru_alinan.sum()
  rows.append(dict(senaryo=a,tohum=d.name,donem=period,hiz_ms=v.hiz.mean(),kuyruk=v.bekleyen.mean(),gercek=v.gercek.mean(),algilanan=v.algilanan.mean(),kuzey_fark=(v.algilanan_K-v.gercek_K).mean(),yesil_A_s=((v.faz=='A')&~v.sari).sum(),yesil_B_s=((v.faz=='B')&~v.sari).sum(),bekleme_s=t.waitingTime.mean(),sure_s=t.duration.mean(),uzunluk_m=t.routeLength.mean(),gecikme_s=t.timeLoss.mean(),paket=tx,alinan=rx,kayip_yuzde=100*(1-rx/tx),gecikme_ms=u.gecikme_ms.mean(),kanal_yuzde=100*busy/son if period=='Tümü' else None,tekrar_kabul=z['denm_kabul_eden_arac'] if period=='Tümü' else None,yayin=u.get('sahte_gonderilen',pd.Series(dtype=float)).sum()))
 m=rows[1]
 (d/'sonuc.txt').write_text(f"{a.upper()} • {d.name} • {b}–{e} s\nMeşru mesaj kaybı %{m['kayip_yuzde']:.2f}. Ortalama kuyruk {m['kuyruk']:.2f} araç. Tamamlanan yolculuklarda ortalama bekleme {m['bekleme_s']:.2f} s. Tüm koşumda kanal doluluğu %{busy*100/son:.2f}. Tekrarı kabul eden {z['denm_kabul_eden_arac']} farklı araç.")
 return rows
if len(sys.argv)>1:
 oku(Path(sys.argv[1]));sys.exit()
r=Path('KARSILASTIRMA');r.mkdir(exist_ok=True)
t=pd.DataFrame([x for d in sorted(Path('..').glob('0*/SONUCLAR/s[1-5]')) for x in oku(d)])
assert len(t)==80
t.to_csv(r/'kosumlar.csv',index=False)
v=t.set_index(['donem','tohum','senaryo']).stack().unstack('senaryo')
m=v.groupby(level=[0,2]).mean()
w=[]
for a in adlar:
 delta=v[a]-v.normal
 w.append(pd.DataFrame(dict(ortalama=m[a],std=v[a].groupby(level=[0,2]).std(),fark=m[a]-m.normal,mutlak=(m[a]-m.normal).abs(),yuzde=100*(m[a]-m.normal)/m.normal.replace(0,float('nan')),fark_std=delta.groupby(level=[0,2]).std())))
pd.concat(w,keys=adlar).to_csv(r/'istatistik.csv',index_label=['senaryo','donem','olcut'])
f,axs=plt.subplots(2,2,figsize=(11,7),layout='constrained')
q=t[t.donem=='Deney'].groupby('senaryo')
for ax,c,l in zip(axs.flat,['bekleme_s','kayip_yuzde','hiz_ms','yesil_A_s'],['Bekleme (s)','Meşru paket kaybı (%)','Hız (m/s)','Kuzey–güney yeşili (s)']):
 ax.bar(adlar,q[c].mean()[adlar],yerr=q[c].std()[adlar],capsize=4,color=['#167d80','#6366ac','#ce6848','#bb8a28']);ax.set_title(l)
f.suptitle('10–20. dakika   /   5 eşleştirilmiş tohum • ortalama ± standart sapma')
f.savefig(r/'karsilastirma.png',dpi=145)
with open(r/'rapor.md','w') as out:
 print('# Isparta Eski Otogar • 10–20. dakika\n\nBeş tohumun ortalaması ve örneklem standart sapması. Farklar aynı tohumdaki normal koşuma göredir.\n',file=out)
 for a in adlar:
  print('## '+a.upper(),file=out)
  for k,l in zip(['bekleme_s','sure_s','hiz_ms','kuyruk','yesil_A_s','kuzey_fark','kayip_yuzde','gecikme_ms'],['Bekleme (s)','Yolculuk (s)','Hız (m/s)','Kuyruk (araç)','K–G yeşil (s)','Kuzey algı hatası (araç)','Kayıp (%)','Gecikme (ms)']):
   x=w[adlar.index(a)].loc[('Deney',k)]
   print(f'- {l} {x.ortalama:.2f} ± {x["std"]:.2f} (Δ {x.fark:+.2f})',file=out)
  print(file=out)
 print('Sybil etkisini kuzey algı hatası ve yeşil süresi birlikte gösterir. DDoS için mesaj kaybıyla kuyruk ayrı yorumlanmalıdır. Replay sırasında hız sınırı yalnız kuzey girişinde uygulanır. Talep ve ışık süreleri deneysel olduğundan sonuçlar bu modele özgüdür. Beş eşleştirme istatistiksel anlamlılık iddiası için kullanılmadı. Yolculuklar kalkış dönemine göre gruplandı ve yalnız bitenler dahil edildi.',file=out)
