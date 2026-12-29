import xml.etree.ElementTree as E,math
r=E.parse('otogar.net.xml')
edges={e.get('id'):float(e[0].get('length')) for e in r.findall('edge')}
con=r.findall('connection')
def uzat(i,geri):
 a,b=('to','from') if geri else ('from','to')
 yol=[i]
 while sum(edges[k] for k in yol)<(145 if geri else 65):
  z=[c.get(b) for c in con if c.get(a)==yol[-1] and c.get('dir')=='s' and not c.get(b).startswith(':') and c.get(b) not in yol]
  if not z:break
  yol.append(z[0])
 return yol
f=open('otogar_veri.txt','w')
print('RSU 320.28 352.05\nFAZ A K G\nFAZ B D B\nTLS GS_Otogar',*[p.get('state') for p in r.findall('tlLogic/phase') if set(p.get('state'))!={'r'}],file=f)
routes=E.Element('routes')
E.SubElement(routes,'vType',id='oto',maxSpeed='16.7')
ids=[]
for j,(i,k) in enumerate(zip(['1481716074#14','1481716073#6','1525542980#0','443238636#1'],'KGDB')):
 yol=uzat(i,True)
 print(k,yol,[edges[x] for x in yol])
 d=0
 for x in yol:
  print('KOL',k,x,d,edges[x],file=f)
  d+=edges[x]
 if not j:
  print('DENM',*yol,file=f)
  for m in range(14):print('HAYALET',f'h{m}',i,edges[i]-8*m-5,310-m,370+8*m,file=f)
 for c in con:
  if c.get('from')!=i:continue
  a=k+c.get('dir')
  if a in ids:continue
  ids.append(a)
  E.SubElement(routes,'flow',id=a,type='oto',begin='0',end='3600',period=str((20 if j<2 else 30) if a.endswith('s') else 80),departLane='best').append(E.Element('route',edges=' '.join(yol[::-1]+uzat(c.get('to'),False))))
 # 160. Cadde sağ dönüşü: cebin 0. şeridinden ışıksız serbest sağ dönüş (yukarıdaki genel döngü 'Dr' akışını üretir).
 # 108. Cadde sağ dönüşü: cebin 0. şeridinden ışıksız serbest sağ dönüş (genel döngü 'Br' akışını üretir).
print('KAVSAK_AKIM',*ids,file=f)
E.indent(routes)
E.ElementTree(routes).write('rotalar.rou.xml')
with open('konumlar.ini','w') as g:
 for j in range(-1,12):
  for a,v in zip('xyz',(345.28,414.9,6) if j<0 else (345.28+45*math.cos(j*0.52),414.9+45*math.sin(j*0.52),1.5)):
   print('*.'+('rsu' if j<0 else f'saldirgan[{j}]')+'.mobility.'+a,'=',v,file=g)
