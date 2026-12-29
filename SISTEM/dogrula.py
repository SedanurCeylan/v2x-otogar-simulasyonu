from kos import *
import xml.etree.ElementTree as E
import pandas as pd
import hashlib
r=Path('KARSILASTIRMA')
ag=E.parse('otogar.net.xml')
giris={x.get('id'):len(x.findall('lane')) for x in ag.findall("edge[@to='Otogar']")}
assert sorted(giris.values())==[3,3,3,4]
flows=E.parse('rotalar.rou.xml').findall('flow')
assert len(flows)==12
sonuclar=sorted(Path('..').glob('0*/SONUCLAR'))
dirs=[d/f's{i}' for d in sonuclar for i in range(1,6)]
z=[json.loads(next(d.glob('ozet_*.json')).read_text()) for d in dirs]
m=pd.read_csv(r/'kosumlar.csv')
v=m[m.donem=='Deney'].set_index(['senaryo','tohum'])
def fark(a,k):
 return v.loc[a][k]-v.loc['normal'][k]
canli=[sorted(d.glob('canli_*'))[-1] for d in sonuclar]
def ayni(d):
 f=next(d.glob('log_*.json'))
 return f.read_bytes()==(d.parent/'s1'/f.name).read_bytes()
kontrol=[
('SUMO yolculukları',all(len(E.parse(d/'yol.xml').findall('tripinfo'))>0 for d in dirs)),
('ARM64 OMNeT++ derlemesi','arm64' in subprocess.check_output(['file','out/clang-release/otogar'],text=True) and True),
('Veins ve TraCI ile 1800 saniye',all('time limit reached -- at t=1800s' in (d/'omnet.log').read_text() for d in dirs)),
('Araç düğümleri',all('node[0].appl' in (d/'radyo.sca').read_text() for d in dirs)),
('RSU meşru alımı',all(x['sayac']['mesru_alinan']>0 for x in z)),
('Sinyal yazımı, TraCI geri okuması ve değişken süreler',all(x['sayac']['sinyal_dogrulandi']>0 for x in z) and all(pd.read_csv(d/'yesil.csv').yesil.nunique()>1 for d in dirs)),
('Sybil algı ve yeşil artışı',all(fark('sybil','kuzey_fark')>0) and all(fark('sybil','yesil_A_s')>0)),
('DDoS meşru kayıp artışı',all(fark('ddos','kayip_yuzde')>0)),
('Replay kabul, ek yavaşlama komutu ve hız azalması',all(x['denm_kabul_eden_arac']>0 and x['sayac']['hiz_komutu']>y['sayac']['hiz_komutu'] for x,y in zip(z[15:],z[:5])) and all(fark('replay','hiz_ms')<0)),
('Dört BASLAT.command, GUI, s1 ile birebir günlük eşleşmesi',len(canli)==4 and all(ayni(d) and (d/'k08500.png').exists() for d in canli)),
('Senaryo çıktıları',all(all((d/n).is_file() for n in ['trafik.csv','haberlesme.csv','zaman.png','sonuc.txt']) for d in dirs+canli)),
('Eşleştirilmiş karşılaştırma ve grafik',len(m)==80 and (r/'karsilastirma.png').stat().st_size>2000)]
subprocess.run([sys.executable, 'donus_test.py'],check=True)
kontrol.append(('Üç serbest sağ dönüş (kuzey ve iki yan kolda ışıksız şeritten) ve güneyde bir sinyalli sağ dönüş',True))
subprocess.run([sys.executable,'kuyruk_test.py'],check=True)
kontrol.append(('Kuzey 3+1, güney 3, iki yan kolda ışıkta 2 araç yan yana + serbest sağ şerit, arkada tek sıra',True))
with open(r/'testler.txt','w') as f:
 for i,(ad,ok) in enumerate(kontrol,1):print(i,'PASS' if ok else 'FAIL',ad,file=f)
 print('SUMO girişleri',giris,file=f)
 print('Saha şerit planı doğrulaması eksik. Bu testler modelin çalışmasını sınar.',file=f)
for d in canli:
 print(d,ayni(d))
files=[Path(n) for n in ['serbest2.con.xml','otogar.net.xml','otogar.sumo.cfg','rotalar.rou.xml','olay.xml','omnetpp.ini','otogar_veri.txt','out/clang-release/otogar','kos.py','analiz.py']]
(r/'surum.sha256').write_text(''.join(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+str(x)+'\n' for x in files))
