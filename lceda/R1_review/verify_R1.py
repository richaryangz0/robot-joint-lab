"""R1 snapshot check. Reads the saved local PCB, BOM and exported netlist captures."""
from pathlib import Path
import json,csv,math
here=Path(__file__).resolve().parent
root=here.parent
def readfn(name):
 return json.loads((here/name).read_text(encoding='utf-8-sig'))
def table(label):
 return list(csv.reader((root/('WK3510_R1_'+label+'.csv')).read_text(encoding='utf-8-sig').splitlines()))[1:]
s=readfn('schematicR1.json');p=readfn('pcbR1.json')
f={r[1]:r[3] for r in table('器件清单')}
expect={(r[2],r[3]):r[5] if r[5]!='NC' else '' for r in table('引脚连接')}
assert len(p)==len(s)==len(f)==82 and len(expect)==312
schem={(ref,n):v for ref,pins in s.items() for n,v in pins.items()}
actual={(ref,n):v for ref,row in p.items() for n,v in row[1]}
assert expect==schem
assert all(actual[k]==v for k,v in expect.items())
assert all(p[r][0]==f[r] and f[r] for r in f)
assert p['U9'][2:]==[0,0,2] and p['J7'][4]==1
assert [actual['U1',k] for k in ['33','34','45','46']]==['USB_DM','USB_DP','CAN_RX','CAN_TX']
assert actual['D1','1']=='VM' and actual['D1','2']=='GND'
assert actual['U4','29']=='GND' and actual['R13','2']=='MOTOR_U' and actual['R14','2']=='MOTOR_V'
assert actual['J7','A6']==actual['J7','B6']=='USB_DP' and actual['J7','A7']==actual['J7','B7']=='USB_DM'
assert actual['J7','A4B9']==actual['J7','B4A9']=='VBUS_PC'
via_names={'e'+str(i) for i in range(96,104)}
extra=set(actual)-set(expect)
assert extra=={('U4',n) for n in via_names} and all(actual[k]=='GND' for k in extra)
via=set();holes=[];outline=[];refs={};bindings={};static={};locations={}
for line in (root/'WK3510_R1/pcb/WK3510_Main.epcb2').read_text(encoding='utf-8-sig').splitlines():
 if not line.strip():continue
 a,b=[json.loads(i) for i in line.strip().removesuffix('|').split('||',1)]
 if a['type']=='DOCHEAD':d=b['docType'];id=b['uuid']
 if d=='FOOTPRINT' and a['type']=='VIA' and a['id'] in via_names:via.add((id,a['id']))
 if d!='PCB':continue
 if a['type']=='ATTR' and b['key']=='Designator':refs[b['parentId']]=b['value']
 if a['type']=='ATTR' and b['key']=='Footprint':bindings[b['parentId']]=b['value']
 if a['type']=='PAD_NET':
  _,host,n,k=json.loads(a['id']);static[host,n]=b['padNet']
 if a['type']=='COMPONENT':locations[a['id']]=[b['x'],b['y'],b['layerId']]
 if a['type']=='PAD' and not b['plated']:holes.append(b)
 if a['type']=='POLY' and b['layerId']==11 and b['polyType']=='BOARD_OUTLINE':outline.append(b['path'])
assert { (refs[k],n):v for (k,n),v in static.items()}==actual
assert {refs[k]:v for k,v in locations.items()}['U9']==[0,0,2]
ic=next(k for k,r in refs.items() if r=='U4')
assert all((bindings[ic],n) in via for n in via_names)
assert len(holes)==4 and all(abs(math.hypot(a['centerX'],a['centerY'])*.0254-23)<1e-4 and abs(a['hole']['width']*.0254-3.4)<1e-4 for a in holes)
assert len(outline)==1 and outline[0].count('ARC')==4 and abs(outline[0][0]*.0254-28)<1e-4
print('R1: 82 footprints, 312 matching schematic pins, 8 extra DRV8313 GND VIAs. U9 bottom at origin. 56 mm outline, 4 NPTH on 46 mm PCD.')

