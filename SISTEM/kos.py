import os,sys,subprocess,json,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).parent)
adlar=['normal','sybil','ddos','replay']
bas,bit,son=600,1200,1800
def kos(a,i,gui=False):
 d=Path(os.getenv('KOK','..'))/f'{adlar.index(a)+1:02}_{a.upper()}'/'SONUCLAR'/('canli_'+str(int(time.time())) if gui else f's{i}')
 d.mkdir(parents=True,exist_ok=True)
 k=['./out/clang-release/otogar','-u','Cmdenv','-n','src:'+os.environ['V']+'/src/veins','-f','omnetpp.ini',f'--seed-set={i}',f'--*.manager.seed={i}',f'--sim-time-limit={son}s',f'--result-dir={d}',f'--output-scalar-file={d}/radyo.sca',f'--*.rsu.appl.ad="{a}"',f'--*.rsu.appl.cikti="{d}"','--*.rsu.appl.kare=true','--*.rsu.appl.denmT0=300s']
 for m in ['rsu','saldirgan[*]']:
  k.extend([f'--*.{m}.appl.senaryo="{a}"',f'--*.{m}.appl.atkBas={bas}s',f'--*.{m}.appl.atkBit={bit}s'])
 extra=''
 if gui or os.getenv('HAYALET')=='1':k.append('--*.saldirgan[*].appl.hayaletCiz=true')   # sybil sahte konumlari sumo-gui'de kirmizi kutu (yalniz cizim)
 rota=f" --route-files {os.environ['ROTA']}" if os.getenv('ROTA') else ''
 if gui:
  k+=[f'--*.rsu.appl.canliDosya="{d}/canli.jsonl"']
  k+=['--*.manager.command="sumo-gui"']
  times=[500,850,1400]
  if os.getenv('KAYIT'):   # kayit: saldiri suresince saniyede bir kare, PENCERE araliklarinda (orn. 700-760,900-950) her adimda (0,2 s)
   times=set(range(600,1200))
   for w in filter(None,os.getenv('PENCERE','').split(',')):
    a0,b0=map(int,w.split('-')); times|={round(a0+j*0.2,1) for j in range(int((b0-a0)*5)+1)}
   times=sorted(times)
  vz,vx,vy=(os.getenv('GORUS') or '600,320.28,352.05').split(',')   # kadraj: zoom,x,y
  renk=os.getenv('RENK') or ('ddos' if a=='ddos' else 'replay' if a=='replay' else 'hiz')   # yalniz gosterim renkleri (sonucu degistirmez)
  if renk:k.append(f'--*.rsu.appl.aracRenk="{renk}"')
  xml=Path('gorunum.xml').read_text().replace('ARACLAR',('<vehicles vehicleMode="0" vehicleQuality="2" vehicle_exaggeration="1.6"/>' if renk else '<vehicles vehicleMode="8" vehicleQuality="2" vehicle_exaggeration="1.6"><colorScheme name="by speed" interpolated="0"><entry color="255,120,0" threshold="0.00"/><entry color="255,220,0" threshold="0.5"/></colorScheme></vehicles>')).replace('VZOOM',vz).replace('VX',vx).replace('VY',vy).replace('DELAY',os.getenv('GECIKME','20')).replace('SNAPS',''.join(f'<snapshot file="{d.resolve()}/k{round(10*t):05d}.png" time="{t}"/>' for t in times))
  (d/'ekran.xml').write_text(xml)
  extra=f' --start --quit-on-end --window-size 1400,800 --gui-settings-file {d}/ekran.xml' 
 k+=[f'--*.manager.commandLine="$command --remote-port $port --seed $seed --configuration-file $configFile --end {son+2} --tripinfo-output {d}/yol.xml{rota}{extra}"']
 (d/'komut.json').write_text(json.dumps(k,indent=1))
 with open(d/'omnet.log','w') as f:
  proc=subprocess.Popen(k,stdout=f,stderr=subprocess.STDOUT)
  if gui:
   live=d/'canli.jsonl'
   while proc.poll() is None:
    time.sleep(.35)
    if not live.exists():continue
    with live.open('rb') as fd:
     fd.seek(max(0,live.stat().st_size-16000))
     lines=fd.read().splitlines()
    if len(lines)<2:continue
    try: row=json.loads(lines[-2])['olcum']
    except (KeyError,ValueError):continue
    t=row['t']; c=row['sayac']
    durum='Referans' if a=='normal' else ('Saldırı aktif' if bas<=t<bit else 'Saldırı öncesi' if t<bas else 'Saldırı sonrası')
    loss=100*(1-c.get('mesru_alinan',0)/max(1,c.get('mesru_gonderilen',0)))
    print(f"\r{a.upper()} {t:4.0f} s | {durum:16} | Gerçek {sum(row['gercek'].values()):2} | RSU {sum(row['algilanan'].values()):2} | Birikimli kayıp %{loss:4.1f}",end='',flush=True)
  if proc.wait():raise RuntimeError(f"Koşum tamamlanmadı. Ayrıntı {d}/omnet.log")
 print(a,i,'tamam',flush=True)
 return d
if __name__=='__main__':
 if sys.argv[1]=='seri':
  with ThreadPoolExecutor(5) as p:list(p.map(lambda x:kos(*x),[(a,i) for a in ['ddos','normal','sybil','replay'] for i in range(1,6)]))
 else:
  d=kos(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 1,len(sys.argv)==2)
  if len(sys.argv)==2:subprocess.run([sys.executable,'analiz.py',str(d)],check=True)
