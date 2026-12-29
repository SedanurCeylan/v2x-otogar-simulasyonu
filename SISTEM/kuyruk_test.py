import xml.etree.ElementTree as E,subprocess,tempfile
from pathlib import Path
net=E.parse('otogar.net.xml')
tls=net.find('tlLogic')
tls[0].set('duration','90')
routes=E.parse('rotalar.rou.xml')
cars=E.Element('routes')
for i in range(5):
 for k in 'DB':
  code=k+('l' if i==1 else 's')
  v=E.SubElement(cars,'vehicle',id=k+str(i),depart=str(i*4))
  v.append(routes.find(f"flow[@id='{code}']/route"))
with tempfile.TemporaryDirectory() as d:
 net.write(Path(d)/'ag.xml')
 E.ElementTree(cars).write(Path(d)/'arac.xml')
 subprocess.run(['sumo','-n','ag.xml','-r','arac.xml','--step-length','0.2','-e','81','--fcd-output','iz.xml','--no-step-log'],cwd=d,check=True)
 v=E.parse(Path(d)/'iz.xml').getroot()[-1]
 for a in v:print(a.get('id'),a.get('lane'),a.get('pos'),a.get('speed'),a.get('x'),a.get('y'))
import os,math
rows={x.get('id'):x for x in v}
for k,edge,indices in [('D','1525542980#0',[1,2]),('B','443238636#1',[1,2])]:
 q=[rows[k+str(i)] for i in range(5)]
 assert all(float(x.get('speed'))<.1 for x in q)
 assert [x.get('lane') for x in q[:2]]==[f'{edge}_{i}' for i in indices]
 assert not any(x.get('lane').startswith(edge+'_') for x in q[2:])
 assert all(len(net.findall(f"edge[@id='{x.get('lane').rsplit('_',1)[0]}']/lane"))==1 or x.get('lane') in ('D_tek_1','B_tek_1') or x.get('lane').startswith(':') for x in q[2:])  # yan kollar: arkada tek sira serit 1, serit 0 serbest sag donus
 def distance(a,b):
  return math.hypot(*(float(a.get(j))-float(b.get(j)) for j in ['x','y']))
 assert 2.5<distance(*q[:2])<3.6 and all(distance(a,b)>5 for a,b in zip(q[1:],q[2:]))  # 5 m araç boyu: üst üste binme yok (yeni düz cepte 3. araç cep girişinde ~5,8 m)
for edge,count in [('1481716074#14',4),('1481716073#6',3)]:
 cs=net.findall(f"connection[@from='{edge}']")
 assert len(set(c.get('fromLane') for c in cs if c.get('tl')))==3
 assert len(net.findall(f"edge[@id='{edge}']/lane"))==count
 assert all((c.get('tl') is None)==(count==4 and c.get('fromLane')=='0' and c.get('dir')=='r') for c in cs)
E.ElementTree(v).write('kuyruk_konum.xml')
if os.getenv('KUYRUK_GUI'):
 with tempfile.TemporaryDirectory() as d:
  net.write(Path(d)/'ag.xml')
  E.ElementTree(cars).write(Path(d)/'arac.xml')
  path=Path('kuyruk_sumo.png').resolve()
  (Path(d)/'kamera.xml').write_text(f'<viewsettings><scheme name="sunum"><background backgroundColor="240,242,238"/><vehicles vehicleQuality="2" vehicle_exaggeration="1"/></scheme><viewport zoom="810" x="319" y="353"/><snapshot time="80" file="{path}"/></viewsettings>')
  subprocess.run(['sumo-gui','-n','ag.xml','-r','arac.xml','--step-length','0.2','-e','81','--gui-settings-file','kamera.xml','--start','--quit-on-end','--no-step-log'],cwd=d,check=True,timeout=40)
