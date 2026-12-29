import xml.etree.ElementTree as E
r=E.parse('ham.edg.xml')
for x in r.findall('edge'):
 if x.get('to')=='Otogar':
  ana=x.get('id').startswith('148171607')
  x.set('numLanes',{'1481716074#14':'4','443238636#1':'2'}.get(x.get('id'),'3'))
  x.set('speed','11.11')
  x.set('width','3.15' if ana else '3')
  for l in x.findall('lane'):x.remove(l)
r.write('ham.edg.xml')
nodes=E.parse('ham.nod.xml')
for edge,name,x,y in [('1525542980#0','D_tek',341.5,363),('443238636#1','B_tek',299.4,338.1)]:
 a=r.find(f"edge[@id='{edge}']")
 E.SubElement(nodes.getroot(),'node',id=name,x=str(x),y=str(y),type='priority',radius='0.1')
 E.SubElement(r.getroot(),'edge',{'id':name,'from':a.get('from'),'to':name,'speed':'11.11','numLanes':'1','width':'3','spreadType':'center','priority':a.get('priority')})
 a.set('from',name)
 a.set('shape',f'{x},{y} '+('336.02,362.99 326.28,362.00' if name=='D_tek' else '305.27,339.78 314.23,342.34'))
nodes.write('ham.nod.xml')
r.write('ham.edg.xml')
