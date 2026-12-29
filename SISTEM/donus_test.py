"""Her dönüşü tüm kontrollü bağlantılar kırmızı iken tek araçla sına."""
import xml.etree.ElementTree as E
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
ag=E.parse('otogar.net.xml')
tl=ag.find("tlLogic[@id='GS_Otogar']")
for p in tl.findall('phase'):
 p.set('duration','200')
 p.set('state','r'*len(p.get('state')))
rotalar=E.parse('rotalar.rou.xml')
ozet=[]
izler={}
with TemporaryDirectory() as tmp:
 d=Path(tmp)
 ag.write(d/'ag.xml')
 for kod,ad in [('Kr','Kuzey → 108. Cadde'),('Br','108. Cadde → Güney'),('Dr','160. Cadde → Kuzey'),('Gr','Güney → 160. Cadde')]:
  yol=rotalar.find(f"flow[@id='{kod}']/route").get('edges')
  r=E.Element('routes')
  v=E.SubElement(r,'vehicle',id=kod,depart='0',departLane='best')
  E.SubElement(v,'route',edges=yol)
  E.ElementTree(r).write(d/'rota.xml')
  subprocess.run(['sumo','-n','ag.xml','-r','rota.xml','--step-length','0.2','-e','120','--fcd-output','iz.xml','--tripinfo-output','trip.xml','--tripinfo-output.write-unfinished','--no-step-log','--time-to-teleport','-1'],cwd=d,check=True)
  t=E.parse(d/'trip.xml').find('tripinfo')
  bitti=float(t.get('arrival'))>=0
  ok=(bitti and float(t.get('waitingTime'))==0) if kod!='Gr' else (not bitti and float(t.get('waitingTime'))>30)
  izler[kod]=[(float(v.get("x")),float(v.get("y"))) for v in E.parse(d/"iz.xml").iter("vehicle")]
  iz=list(dict.fromkeys(x.get('lane').rsplit('_',1)[0] for x in E.parse(d/'iz.xml').iter('vehicle')))
  beklenen={'Br':'1481716074#18','Kr':'114689654#1','Dr':'1525542981#1','Gr':'1481716073#6'}[kod]
  ok=ok and beklenen in iz  # serbest sag donusler isiksiz baglantiyla kavsaktan gecer
  ozet.append(f'{"PASS" if ok else "FAIL"}  {ad} • varış {t.get("arrival") if bitti else "yok"} • bekleme {t.get("waitingTime")} s • iz {iz}')
print(*ozet,sep='\n')
Path('donus_test.txt').write_text('120 s boyunca ana sinyaller kırmızı. Her seferinde tek araç.\n'+'\n'.join(ozet)+'\n')
assert all(x.startswith('PASS') for x in ozet)
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
def noktalar(x):
 return [tuple(map(float,p.split(','))) for p in x.get('shape').split()]
f,ax=plt.subplots(figsize=(10,8))
f.patch.set_facecolor('#f5f4ef')
f.subplots_adjust(left=.01,right=.99,bottom=.10,top=.88)
ax.set(xlim=(260,380),ylim=(304,390),aspect='equal')
ax.axis('off')
for x in ag.findall('junction'):
 if x.get('shape') and x.get('type')!='internal':
  ax.add_patch(Polygon(noktalar(x),color='#485563',lw=0))
for e in ag.findall('edge'):
 if e.get('function')=='internal':continue
 for l in e.findall('lane'):
  x,y=zip(*noktalar(l))
  ax.plot(x,y,color='#485563',lw=19.1,solid_capstyle='butt')
  ax.plot(x,y,color='#a8b1b6',lw=.6,ls=(0,(3,5)),zorder=3)
for kod,pts in izler.items():
 c='#ff735c' if kod=='Gr' else '#52f0b0'
 ax.plot(*zip(*pts),lw=3,color=c,zorder=4)
 if kod=='Gr':
  ax.scatter(*pts[-1],color=c,s=100,zorder=5,edgecolor='white')
 else:
  i=min(range(len(pts)),key=lambda j:(pts[j][0]-{'Br':304,'Kr':304,'Dr':329}[kod])**2+(pts[j][1]-{'Br':328,'Kr':354,'Dr':365}[kod])**2)
  ax.annotate('',pts[i+1],pts[i-1],arrowprops=dict(arrowstyle='-|>',color=c,mutation_scale=25,lw=2),zorder=6)
for x,y,t in [(282,379,'KUZEY\n3 ışıklı + 1 serbest sağ'),(351,312,'GÜNEY\n3 giriş · 2 çıkış'),(359,348,'160. CADDE\n2 bekleme + sağ'),(277,346,'108. CADDE\n2 bekleme + sağ')]:
 ax.text(x,y,t,ha='center',va='center',color='#213442',weight='bold',fontsize=11,bbox=dict(fc='#f5f4ef',ec='none',pad=3),zorder=7)
f.text(.05,.94,'Eski Otogar  /  Kırmızı ışıkta sağ dönüş testi',size=19,weight='bold',color='#213442')
f.text(.05,.046,'Yeşil çizgiler serbest dönüşleri, kırmızı nokta bekleyen aracı gösterir. Dört ayrı SUMO koşumunun konum kayıtları.',size=10)
f.savefig('donus_kontrol.png',dpi=128)
