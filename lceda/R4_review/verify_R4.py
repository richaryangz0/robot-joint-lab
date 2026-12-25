"""Offline snapshot check for the R4 EDA exports. No hardware access."""
from pathlib import Path
import csv,json,math
here=Path(__file__).resolve().parent
root=here.parent
def capture(n):return json.loads((here/(n+'.json')).read_text(encoding='utf-8-sig'))
def table(title):
 with open(root/('WK3510_R4_'+title+'.csv'),encoding='utf-8-sig',newline='') as f:return list(csv.reader(f))[1:]
bom={a[1]:a[3] for a in table('器件清单')}
pins={(r,n):v if v!='NC' else '' for brd,pg,r,n,label,v in table('引脚连接')}
assert len(bom)==128 and len(pins)==470
models={r[0]:r for r in table('三维模型')}
allpins={};sheets={};places={}
for i,name in enumerate(['Main','Output']):
 sch=capture('sch'+str(i)); pcb=capture('board'+str(i))
 post=pcb
 assert len(sch)==[121,7][i] and set(pcb)==set(sch)==set(post)
 assert not set(sheets).intersection(sch)
 sheets.update(sch);places.update(post)
 for ref,row in pcb.items():
  assert row[0] and row[0]==bom[ref]
  assert row[6]['uuid'].split('|')[0]==models[ref][3] and row[6]['name']==models[ref][2],ref
 actual={(r,n):v for r,row in post.items() for n,v in row[1]}
 assert not set(actual).intersection(allpins)
 allpins.update(actual)
 refs={};netlog={};holes=[];poly=[];vias=set();pkg={};loc={};footprints=set()
 for line in (root/'WK3510_R4'/'pcb'/('WK3510_'+name+'.epcb2')).read_text(encoding='utf-8-sig').splitlines():
  if not line.strip():continue
  a,b=[json.loads(q) for q in line.strip().removesuffix('|').split('||',1)]
  if a['type']=='DOCHEAD':
   doc=b['docType'];key=b['uuid']
   if doc=='FOOTPRINT':footprints.add(key)
  if doc=='FOOTPRINT' and a['type']=='VIA':vias.add((key,a['id']))
  if doc!='PCB':continue
  if a['type']=='ATTR' and b['key']=='Designator':refs[b['parentId']]=b['value']
  if a['type']=='ATTR' and b['key']=='Footprint':pkg[b['parentId']]=b['value']
  if a['type']=='PAD_NET':
   _,host,n,k=json.loads(a['id']);netlog[host,n]=b['padNet']
  if a['type']=='COMPONENT':loc[a['id']]=[b['x'],b['y'],b['layerId']]
  if a['type']=='PAD' and not b['plated']:holes.append(b)
  if a['type']=='POLY' and b['layerId']==11 and b['polyType']=='BOARD_OUTLINE':poly.append(b['path'])
 assert len(poly)==1 and set(refs.values())==set(sch) and set(pkg.values())<=footprints
 assert {(refs[k],n):v for (k,n),v in netlog.items()}==actual
 assert all(all(abs(x-y)<1e-6 for x,y in zip(post[refs[k]][2:5],v)) for k,v in loc.items())
 if not i:
  assert len(holes)==4 and all(abs(math.hypot(h['centerX'],h['centerY'])*.0254-23)<1e-4 and abs(h['hole']['width']*.0254-3.4)<1e-4 for h in holes)
  assert poly[0].count('ARC')==4 and abs(poly[0][0]*.0254-28)<1e-4
  u4=next(k for k,r in refs.items() if r=='U4')
  via_names={'e'+str(k) for k in range(96,104)}
  assert all((pkg[u4],n) in vias and actual['U4',n]=='GND' for n in via_names)
 else:
  assert len(holes)==2 and all(abs(abs(h['centerX'])*.0254-7.5)<1e-4 and h['centerY']==0 and abs(h['hole']['width']*.0254-2.2)<1e-4 for h in holes)
  assert poly[0].count('L')==1 and abs(poly[0][0]*.0254+10)<1e-4 and abs(poly[0][1]*.0254+7.5)<1e-4
 print(name,len(sch),'devices',len(holes),'NPTH, outline OK')
assert pins=={(r,n):v for r,obj in sheets.items() for n,v in obj.items()}
assert all(allpins[k]==v for k,v in pins.items()) and set(allpins)-set(pins)=={('U4',n) for n in via_names}
assert places['U9'][2:5]==[0,0,2]
for ref,y,rot in [('J7',-23.45,0),('J8',22.6,180),('U11',5.25,0),('J9',-2.7,0)]:
 x,yy,layer,angle=places[ref][2:6]
 assert abs(x*.0254-(1.76 if ref=='J7' else 0))<.0001 and abs(yy*.0254-y)<0.0001 and layer==1 and angle==rot
def net(ref,n):return allpins[ref,str(n)]
for n,(a,b) in enumerate(zip('3V3 GND F_CLK GND F_CS O_MISO GND F_MOSI GND 3V3'.split(),'S_3V3 S_GND S_CLK S_GND S_CS S_MISO S_GND S_MOSI S_GND S_3V3'.split()),1):
 assert net('J8',n)==a and net('J9',11-n)==b
for m,r,j,s in [(40,'R34',3,12),(42,'R35',8,4),(43,'R36',5,5)]:
 assert net('U1',m)==net(r,1) and net(r,2)==net('J8',j) and net('J9',11-j)==net('U11',s)
assert net('U1',41)==net('J8',6) and net('J9',5)==net('R37',2) and net('R37',1)==net('U11',7)
assert net('U11',14)=='' and net('U11',13)=='S_3V3' and all(net('U11',n)=='S_GND' for n in (8,10,15,17))
assert [net('U1',k) for k in (33,34,26,27)]==['USB_DM','USB_DP','CAN_RX','CAN_TX']
ioc=(root.parent/'simulink/WK3510/R4/WK3510_R4.ioc').read_text(encoding='utf8')
d=dict(s.split('=',1) for s in ioc.splitlines() if '=' in s)
assert d['Mcu.CPN']=='STM32G474CET6' and d['Mcu.Package']=='LQFP48'
for brd,pg,ref,n,func,v in table('引脚连接'):
 if ref!='U1' or v in ('GND','3V3','A3V3','NRST','NC'):continue
 tag=func.split('/')[0]; p={'PB8':'PB8-BOOT0','PF0':'PF0-OSC_IN','PF1':'PF1-OSC_OUT'}.get(tag,tag)
 assert d[p+'.GPIO_Label']==v,(p,n,v)
 if '/SPI' in func:assert d[p+'.Signal']==func.split('/')[1]
for p in 'PA8 PA9 PA10 PB1 PB14 PB15 PA4 PB6 PB0'.split():
 assert d[p+'.Signal']=='GPIO_Output' and d[p+'.PinState']==('GPIO_PIN_SET' if p in ('PA4','PB6','PB0') else 'GPIO_PIN_RESET')
print('128 footprints / 470 schematic pins / 8 U4 GND via records. FPC 10/10 and pin labels vs IOC match. No connectivity or manufacturing sign-off.')


ide=(root.parent/'firmware/WK3510_R4/CubeIDE/motor_control/motor_control.ioc').read_text(encoding='utf8')
di=dict(s.split('=',1) for s in ide.splitlines() if '=' in s)
for k,v in d.items():
 if not k.startswith(('ProjectManager.','MxDb.','MxCube.','File.')):assert di[k]==v,k
def check(ref,seq):
 assert [net(ref,n) for n in range(1,len(seq)+1)]==seq,(ref,seq)
check('U2',['5V_SYS','GND','5V_SYS','','3V3'])
check('U12',['VIN_F','VIN_F','UV_SET','','OV_SET','EF_MODE','','EF_RTN','GND','','EF_LIM','EF_SS','','','VM','VM','EF_RTN'])
check('U13',['GND','BUCK_SW','VM','FB5','','BST'])
check('U14',['GND','5V_SYS','BUCK5','PRI','BUCK5','VBUS_PC','5V_SYS',''])
check('U3',['CAN_TX','GND','3V3','CAN_RX','','CAN_L','CAN_H',''])
check('Y1',['XT_IN','GND','XT_OUT','GND'])
check('H1',['3V3','SWDIO','SWCLK','GND'])
for r in ['H2','H3']:check(r,['CAN_H','CAN_L','GND','',''])
check('LED1',['GND','LED_PWR'])
check('LED2',['LED_APP','LED_N'])
check('SW3',['CAN_H','TERM'])
check('R4',['TERM','CAN_L'])
check('SW2',['NRST','GND'])
check('R2',['BOOT0','GND'])
check('R3',['CAN_TX','3V3'])
assert not {'SW1','R41','R42','C34','J3','JP1','U15'} & set(places)
assert not {'RX_OE','CAN_RAW','KEY_BOOT'} & set(allpins.values())
def exact(name,ends):
 ns={r+'.'+str(n) for (r,n),v in allpins.items() if v==name}
 assert ns==set(ends.split()), (name,ns)
exact('BOOT0','U1.45 R2.1')
exact('CAN_RX','U1.26 U3.4')
exact('CAN_TX','U1.27 U3.1 R3.1')
exact('CAN_H','H2.1 H3.1 U3.7 SW3.1')
exact('TERM','SW3.2 R4.1')
exact('CAN_L','H2.2 H3.2 U3.6 R4.2')
assert net('U1',22)==net('U4',18)==net('U6',2)=='nFAULT'
assert net('U1',17)==net('U5',1)=='ARM'
assert not net('U1',44) and not net('U1',46)
assert all(d[p+'.Signal']=='GPIO_Input' for p in ['PB8-BOOT0','PB10','PB12','PB13'])
for r in ('C17','C45'):check(r,['VM','GND'])
for ref,(x,y,deg,side) in capture('pos').items():
 a,b,s,f=places[ref][2:6]
 assert abs(x-a*.0254)<.0001 and abs(y-b*.0254)<.0001 and side==s and abs(math.remainder(deg-f,360))<.001,ref
assert {r[1]:r[4] for r in table('器件清单')}['U1']=='STM32G474CET6'
assert net('J7','A4B9')==net('J7','B4A9')==net('U14',6)=='VBUS_PC'
assert net('F1',2)==net('U12',1) and net('U12',15)==net('U4',4)==net('U13',3)
assert len(set(v[3] for v in models.values()))==34
print('34 library models. Power, reset, LED, SWD, CAN and both IOC profiles agree with R4 GPIO draft. Exact CAN, BOOT0, location and safety signal net checks passed. No live MCU test.')

drc_numbers=[]
for i in (0,1):
 tree=capture('drc'+str(i))
 if isinstance(tree,dict):tree=[tree]
 items=[item for group in tree for branch in group['list'] for item in branch['list']]
 assert {item['errorType'] for item in items}=={'Connection Error'}
 drc_numbers.append(len(items))
assert drc_numbers==[388,29]
errors=[rec for file in capture('format').values() for rec in file['problems'] if rec['severity']=='error']
assert len(errors)==8 and {json.loads(rec['id'])[2] for rec in errors}==via_names
print('Native DRC unresolved connection records (main/output):',drc_numbers,'; unresolved format references:',len(errors))
