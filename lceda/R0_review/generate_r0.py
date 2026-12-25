"""Generate a clean *new* local folder-based EasyEDA Pro draft. Run in an empty output directory."""
import json, time, csv, uuid, collections, datetime, pathlib, sys
root=pathlib.Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=False)
def js(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'))
def uid(s):return uuid.uuid5(uuid.NAMESPACE_URL,'robotjointlab-wk3510-r0:'+str(s)).hex[:16]
t=int(time.time()*1000)
ds=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
client=uid('local')
profile=dict(boards={},schematics={},sheets={},pcbs={},panels={},blockSymbols={},owner={'uuid':''},simSchematics={},simulations={})
index=dict(name=root.name,owner_uuid='',creator_uuid='',created_at=ds,updated_at=ds,modifier_uuid='',content='',archive=False,cbb_project=0,thumb='',ticket=1,g_ticket=1,boards=[],block_symbol_attrs_groups={},default_sheet='',branch_uuid='',pcb_count=0,format='folder',profile=profile,config=dict(defaultSheet='',settings={}))
def save(path,txt):path.write_text(txt,encoding='utf-8',newline='\n')
class Doc:
 def __init__(self,kind,key,**meta):
  self.key=key
  self.rows=[js(dict(type='DOCHEAD'))+'||'+js(dict(docType=kind,client=client,uuid=key,updateTime=t,version=str(t),editVersion='2.3.0',user={}))+'|']
  self.put('META',meta,'META')
 def put(self,kind,props,id=None):
  id=id or uid(self.key+':'+str(len(self.rows)))
  if kind in ('PIN','LINE','POLY','RECT','ATTR','COMPONENT','TEXT'):props['yAxisDirection']='up'
  self.rows.append(js(dict(type=kind,ticket=len(self.rows)+1,id=id))+'||'+js(props)+'|')
  return id
 def __str__(self):return '\n'.join(self.rows)+'\n'
 def attr(self,parent,key,value,show=False,x=None,y=None,align='LEFT_BOTTOM',size=8,**ext):
  self.put('ATTR',dict(zIndex=len(self.rows),parentId=parent,key=key,value=value,keyVisible=False,valueVisible=show,x=x,y=y,rotation=0,color=None,fillColor=None,fontFamily=None,fontSize=size,strikeout=False,underline=False,italic=False,fontWeight=False,align=align,**ext))
def sch(name,board):
 global folder,sid,bid,schname
 schname=name
 bid=uid(board);sid=uid(name);folder=root/'sch'/name;folder.mkdir(parents=True)
 profile['boards'][bid]=dict(uuid=bid,title=board,zIndex=len(profile['boards'])+1)
 profile['schematics'][sid]=dict(uuid=sid,name=name,board=bid,source='',version=str(t),updateTime=t)
 save(folder/(name+'.ecfg'),str(Doc('SCH',sid,title=name,source='',board=bid,zIndex=None)))
parts=[];pinlog=[];nmap=collections.defaultdict(list)
def page(name,i,label,sub,w=1240,h=790):
 global p,book,filename,pagename
 pagename=name
 pid=uid(name)
 profile['sheets'][pid]=dict(uuid=pid,title=name,schematic_uuid=sid,zIndex=i,source='',version=str(t),updateTime=t)
 filename=folder/(name+'.esch2')
 p=Doc('SCH_PAGE',pid,title=name,schematic=sid,source='',zIndex=i);book={}
 p.put('CANVAS',dict(originX=0,originY=0),'CANVAS')
 txt(25,30,'WK3510    /    '+label,17,'#164A66',True)
 txt(w-22,29,'R0    •    原理评审稿    /    禁止投板与上电',10,'#A64229',True,'RIGHT_MIDDLE')
 txt(26,57,sub,10)
 rule(25,75,w-25)
 rule(25,h-41,w-25)
 txt(25,h-20,'ROBOT JOINT LAB     /     '+schname+'     /     '+name,9,'#164A66',True)
 txt(w-25,h-20,'同一板内同名网络相连    ·    接口按引脚号核对    ·    封装未绑定',9,'#566B7C',False,'RIGHT_MIDDLE')
def close():
 save(filename,''.join(book.values())+str(p))
def txt(x,y,v,size=9,col='#374F65',bold=False,align='LEFT_MIDDLE'):
 p.put('TEXT',dict(zIndex=len(p.rows),x=x,y=-y,rotation=0,value=v,color=col,fillColor=None,fontFamily=None,fontSize=size,strikeout=False,underline=False,italic=False,fontWeight=bold,align=align))
def head(x,y,v):txt(x,y,v,12,'#087967',True)
def poly(doc,pts,col=None,width=1,**kw):
 doc.put('POLY',dict(zIndex=len(doc.rows),locked=False,points=[dict(x=x,y=y) for x,y in pts],closed=False,strokeColor=col,strokeStyle='SOLID',fillColor=None,strokeWidth=width,fillStyle='NONE',**kw))
def rule(x,y,x2):poly(p,[(x,-y),(x2,-y)],'#628E9D',1)
def wire(x,y,sg,net,L=82):
 w=p.put('WIRE',dict(zIndex=len(p.rows)))
 xe=x+sg*L
 p.put('LINE',dict(fillColor=None,fillStyle=None,strokeColor=None,strokeStyle=None,strokeWidth=None,startX=x,startY=y,endX=xe,endY=y,lineGroup=w))
 p.attr(w,'NET',net,True,xe,y+2,'LEFT_BOTTOM' if sg<0 else 'RIGHT_BOTTOM',8)
def part(ref,name,package,x,y,l,r=(),half=90,mode='',pitch=20):
 # 'y' is the first pin row measured downwards.
 assert ref not in [a[1] for a in parts],ref
 parts.append([pagename,ref,name,package])
 compact=bool(mode)
 a=list(l);b=list(r)
 count=max(len(a),len(b))
 bottom=-(count-1)*pitch
 symkey=js([[(str(no),label) for no,label,net in a+b],len(a),mode,half,pitch,ref[0]])
 sk=uid('sym'+symkey);dk=uid('dev'+symkey+name+package);pid='pid'+sk[3:]
 s=Doc('SYMBOL',sk,title='WK_'+sk,description='R0 review only',tags=[],docType=2,source='')
 s.put('CANVAS',dict(originX=0,originY=0),'CANVAS')
 hh=(9 if mode=="C" else 5) if compact else 12
 s.put('PART',dict(BBOX=[-half,bottom-hh,half,hh],title=''),pid)
 if mode=='C':
  for i in (-1,1):poly(s,[(i*half,-9),(i*half,9)],width=2,partId=pid)
 elif mode=='D':
  poly(s,[(-half,0),(-5,0),(-5,-7),(5,0),(-5,7),(-5,0)],partId=pid)
  poly(s,[(7,-7),(5,-5),(5,5),(3,7)],partId=pid)
  poly(s,[(5,0),(half,0)],partId=pid)
 else:
  s.put('RECT',dict(partId=pid,locked=False,zIndex=1,dotX1=-half,dotY1=bottom-hh,dotX2=half,dotY2=hh,radiusX=0,radiusY=0,rotation=0,strokeColor=None,strokeStyle='SOLID',fillColor=None,strokeWidth=1,fillStyle='NONE'))
  if mode in ('JP','F'):poly(s,[(-half,0),(half,0)],partId=pid)
 sympins=[]
 for sg,entries in [(-1,a),(1,b)]:
  for j,(no,label,net) in enumerate(entries):
   X=sg*(half+(17 if mode=='C' else 10));Y=-j*pitch
   pin=s.put('PIN',dict(partId=pid,locked=False,zIndex=len(s.rows),display=True,x=X,y=Y,length=abs(X)-half,rotation=0 if sg<0 else 180,color=None,pinShape='NONE'))
   for key,val in [('Pin Name',label),('Pin Number',str(no)),('Pin Type','Undefined')]:
    visible=not compact and key!='Pin Type'
    xx=sg*(half-6) if key=='Pin Name' else sg*(half+6)
    yy=Y if key=='Pin Name' else Y+2
    align=('LEFT_MIDDLE' if sg<0 else 'RIGHT_MIDDLE') if key=='Pin Name' else 'CENTER_BOTTOM'
    s.attr(pin,key,val,visible,xx if visible else None,yy if visible else None,align,8 if key=='Pin Name' else 6.5,partId=pid,version='2.0')
   sympins.append((X,Y,sg,net))
   pinlog.append([schname,pagename,ref,str(no),label,net or 'NC'])
   if net:nmap[schname,net].append(ref+'.'+str(no))
 s.attr('','Name','WK_'+sk,partId=pid)
 s.attr('','Designator',ref[0]+'?',partId=pid)
 dev=Doc('DEVICE',dk,title=name,tags=[],source='',images=[],attributes={'Symbol':sk,'Designator':ref[0]+'?','Name':name,'Value':name,'Manufacturer Part':name,'Review package':package,'Add into BOM':'yes','Convert to PCB':'yes'})
 book[sk]=str(s);book[dk]=str(dev)
 attrs=dict(Footprints='[]',Devices='[]',DeviceName=js(dict(uuid=dk,name=name,source='')),FootprintName=None,pinClass={},differentialPairClass={},Symbols='[]')
 c=p.put('COMPONENT',dict(partId=pid,x=x,y=-y,rotation=0,isMirror=False,attrs=attrs,zIndex=len(p.rows)))
 for key,val in [('Symbol',sk),('Device',dk),('Unique ID','gge'+uid(ref))]:p.attr(c,key,val)
 p.attr(c,'Designator',ref,True,x,-y+hh+6,'CENTER_BOTTOM',9)
 p.attr(c,'Name',name,True,x,-y+bottom-hh-6,'CENTER_TOP',8.5)
 for X,Y,sg,net in sympins:
  if net:wire(x+X,-y+Y,sg,net,70 if compact else (90 if half<=75 else 80))
def two(ref,val,x,y,a,b,pkg='0603'):
 k='JP' if ref.startswith('JP') else ref[0]
 part(ref,val,pkg,x,y,[(1,'1',a)],[(2,'2',b)],half=3 if k=='C' else 10,mode=k)
def cap(no,val,x,y,u='3V3',v='GND',pkg='0603'):two('C'+str(no),val,x,y,u,v,pkg)
def res(no,val,x,y,u,v,pkg='0603'):two('R'+str(no),val,x,y,u,v,pkg)
def con(ref,title,x,y,signals):
 part(ref,title,'接口待定',x,y,[(j+1,label,net) for j,(label,net) in enumerate(signals)],half=55)
def pins(spec):
 return [(n,l,v if v!='-' else '') for n,l,v in (t.split() for t in spec.split(';'))]

sch('Drive','WK3510_Main')
page('01_MCU_CAN',1,'01     主控、时钟与 CAN','单片机直焊  /  STM32G431CBT6  ·  逻辑电源从 J1 单独输入 5 V  ·  SWD 的 VTREF 只用于电平参考  ·  不接入电机电源',1280,885)
head(34,105,'A    控制与反馈分配')
part('U1','STM32G431CBT6','LQFP48',245,170,pins(
'1 VBAT 3V3;24 VDD 3V3;36 VDD 3V3;48 VDD 3V3;23 VSS GND;35 VSS GND;47 VSS GND;19 VSSA GND;20 VREF+ A3V3;21 VDDA A3V3;5 PF0/OSC_IN HSE;6 PF1/OSC_OUT -;7 PG10/NRST NRST;45 PB8/BOOT0 BOOT0;37 PA13/SWDIO SWDIO;38 PA14/SWCLK SWCLK;2 PC13 -;3 PC14 -;4 PC15 -;11 PA3 -;16 PB0 -;17 PB1 -;18 PB2 -;22 PB10 -'),pins(
'30 PA8/TIM1_CH1 PWM_U;31 PA9/TIM1_CH2 PWM_V;32 PA10/TIM1_CH3 PWM_W;26 PB12/BKIN nFAULT;27 PB13 ARM;28 PB14 nSLEEP;29 PB15 nRESET;8 PA0/ADC1_IN1 IU_ADC;9 PA1/ADC2_IN2 IV_ADC;10 PA2/ADC1_IN3 VM_ADC;12 PA4/CS ENC_CS;13 PA5/SPI1_SCK ENC_CLK;14 PA6/SPI1_MISO ENC_MISO;15 PA7/SPI1_MOSI ENC_MOSI;34 PA12/FDCAN_TX CAN_TX;33 PA11/FDCAN_RX CAN_RX;25 PB11 PERMIT;39 PA15 -;40 PB3 -;41 PB4 -;42 PB5 -;43 PB6 -;44 PB7 -;46 PB9 -'),half=110)
txt(34,692,'PA0、PA1  同步采样相电流      PA2  慢速读母线')
txt(34,715,'PB12  低有效刹车输入，固件禁止自动恢复')
txt(34,738,'PB11  只读取外部许可，不驱动该网络')
txt(34,761,'PB3 / PB4 / PB5  留作扩展评估，未连接')
txt(34,800,'空脚为预留或 NC，封装映射前逐脚复核。',9,'#A64229')
head(490,105,'B    外供逻辑电源与调试')
con('J1','LOGIC IN',665,165,[('5V IN','5V_IN'),('RETURN','GND')])
part('U2','TLV75533PDBVR','SOT23-5',670,265,pins('1 IN 5V_IN;3 EN 5V_IN;2 GND GND'),pins('5 OUT 3V3;4 NC -'),half=55)
cap(1,'4.7u / 10V',590,375,'5V_IN',pkg='0805')
cap(2,'4.7u / 10V',815,375,pkg='0805')
for i in range(3):cap(3+i,'100n / VDD'+str([24,36,48][i]),590,435+i*54)
res(1,'0R / AVDD',815,435,'3V3','A3V3')
for i,val in enumerate(['100n / VDDA','1u / VDDA','100n / VREF','1u / VREF']):cap(6+i,val,815,489+54*i,'A3V3')
cap(10,'4.7u / 10V',590,597,pkg='0805')
cap(11,'100n',590,651,'NRST')
res(2,'10k',590,705,'BOOT0','GND')
con('J2','SWD / 1.27 mm',800,730,[('VTREF','3V3'),('SWDIO','SWDIO'),('SWCLK','SWCLK'),('NRST','NRST'),('GND','GND')])
head(942,105,'C    CAN 与外部时钟')
part('U3','TCAN332D','SOIC8',1090,165,pins('1 TXD CAN_TX;4 RXD CAN_RX;3 VCC 3V3;2 GND GND'),pins('7 CANH CAN_H;6 CANL CAN_L;5 NC -;8 NC -'),half=60)
cap(12,'100n',1090,295)
res(3,'10k',1090,350,'CAN_TX','3V3')
two('JP1','TERM / 默认断开',1090,405,'CAN_H','TERM','1x2 jumper')
res(4,'120R 1% 0.25W',1090,460,'TERM','CAN_L','1206')
con('J3','CAN / 非隔离',1090,525,[('CANH','CAN_H'),('CANL','CAN_L'),('GND','GND')])
txt(941,618,'仅总线两端装跳帽。未画总线浪涌保护。',8.8)
part('Y1','8 MHz / 3V3 XO','有源晶振 4P 待核 OE',1090,680,pins('1 OE 3V3;2 GND GND'),pins('3 OUT XO;4 VDD 3V3'),half=60)
cap(13,'100n',1090,760)
res(5,'33R',1090,815,'XO','HSE')
close()

page('02_Drive',2,'02     三相桥与关断链','12 V 台架母线  /  逻辑与功率共地  ·  外部许可与 MCU 的 ARM 同时有效才允许导通  ·  外部保护尚未设计完成  ·  不得短接许可',1260,865)
head(35,103,'A    三相集成功率桥')
part('U4','DRV8313PWPR','HTSSOP28 PWP + EP',230,165,pins(
'27 IN1 PWM_U;25 IN2 PWM_V;23 IN3 PWM_W;26 EN1 BR_EN;24 EN2 BR_EN;22 EN3 BR_EN;17 nSLEEP nSLEEP;16 nRESET nRESET;18 nFAULT nFAULT;19 nCOMPO GND;12 COMPP GND;13 COMPN GND;21 NC -;1 CPL CPL;2 CPH CPH'),pins(
'4 VM VM;11 VM VM;3 VCP VCP;15 V3P3 DRV_3V3;5 OUT1 PH_U;8 OUT2 PH_V;9 OUT3 MOTOR_W;6 PGND1 GND;7 PGND2 GND;10 PGND3 GND;14 GND GND;20 GND GND;28 GND GND;29 EP/GND GND'),half=95)
txt(35,493,'裸露焊盘用 29 表示，须与实选封装编号一致。')
txt(35,515,'PGND、EP 和逻辑地同网，布局限制大电流回流路径。')
txt(35,537,'U、V 经第 03 页采样电阻后接电机，W 直接接出。')
cap(14,'10n / 50V',220,594,'CPL','CPH')
cap(15,'100n / 25V',220,650,'VCP','VM')
cap(16,'470n / 10V',220,706,'DRV_3V3')
txt(35,760,'DRV_3V3 仅给 U4 内部使用，禁止与 MCU 供电短接。',9,'#A64229')
head(462,103,'B    直流母线与输出')
con('J4','VM IN / +12 V',635,165,[('VIN','VIN12'),('RETURN','GND')])
two('F1','熔断器 / 规格待核',635,253,'VIN12','VM','待定')
two('D1','SMBJ15A  A → K',635,309,'GND','VM','SMB / 1=A 2=K 待核')
cap(17,'220u / 35V  左正',635,365,'VM',pkg='有极性 1=正')
cap(18,'100n / 50V  VM4',635,421,'VM')
cap(19,'100n / 50V  VM11',635,477,'VM')
res(6,'4.7k / 0.25W',635,533,'VM','GND','1206')
con('J5','WK3510 / UVW',635,615,[('U','MOTOR_U'),('V','MOTOR_V'),('W','MOTOR_W')])
txt(460,716,'端子只接三根电机线，电机无直流电源端。')
txt(460,738,'D1 只处理瞬态，未设计持续回灌吸收和反接保护。',9,'#A64229')
txt(460,760,'母线电容、熔断器和接插件均须复核。',9,'#A64229')
head(862,103,'C    使能与故障')
part('U5','SN74LVC1G08DBVR','SOT23-5',1050,165,pins('1 A ARM;2 B PERMIT;3 GND GND'),pins('4 Y ARM_OK;5 VCC 3V3'),half=60)
part('U6','SN74LVC1G08DBVR','SOT23-5',1050,285,pins('1 A ARM_OK;2 B nFAULT;3 GND GND'),pins('4 Y BR_EN;5 VCC 3V3'),half=60)
for j,net in enumerate(['ARM','PERMIT','BR_EN','nSLEEP','nRESET','nFAULT']):
 res(7+j,'10k',1050,386+55*j,net,'3V3' if net=='nFAULT' else 'GND')
cap(20,'100n / U5',1050,716)
cap(21,'100n / U6',1050,771)
txt(35,803,'BR_EN = ARM AND PERMIT AND nFAULT     /     PERMIT 来自 J6     /     组合门不锁存，外部须锁存故障并手动复位，MCU 也须撤销 ARM。',10,'#A64229',True)
close()
page('03_Sense_SPI',3,'03     电流、母线采样与磁编接口','相内采样  /  正方向从桥流向电机  ·  IU_RAW、IV_RAW 在 0 A 时理想为 1.65 V  ·  J6 外部保护与 J7 轴端磁编为不同接口',1260,850)
for j,(letter,x) in enumerate([('U',220),('V',630)]):
 head(x-175,106,('A' if not j else 'B')+'    '+letter+' 相电流  /  INA240A2')
 plus='PH_'+letter;minus='MOTOR_'+letter;raw='I'+letter+'_RAW';adc='I'+letter+'_ADC'
 res(13+j,'50mR 1% 1W',x,166,plus,minus,'2512 Kelvin 引线')
 part('U'+str(7+j),'INA240A2D','SOIC8 / D',x,245,pins('8 IN+ '+plus+';1 IN- '+minus+';7 REF1 3V3;3 REF2 GND'),pins('5 OUT '+raw+';6 VS 3V3;2 GND GND;4 NC -'),half=75)
 cap(22+j,'100n',x,373)
 res(15+j,'47R',x,430,raw,adc)
 cap(24+j,'1n / C0G',x,487,adc)
 txt(x-175,535,'50 V/V × 0.050 Ω = 2.50 V/A    ·    ±0.50 A → 0.40 至 2.90 V')
 txt(x-175,557,'两根采样线分别从分流电阻焊盘内侧引出。')
head(45,610,'C    直流母线取样')
res(17,'56k 0.1%',220,665,'VM','VM_ADC')
res(18,'10k 0.1%',220,720,'VM_ADC','GND')
cap(26,'1n / C0G',220,775,'VM_ADC')
head(455,610,'D    外部许可与关断反馈')
con('J6','INTERLOCK / 3V3',630,663,[('GND','GND'),('IU MON','IU_MON'),('IV MON','IV_MON'),('PERMIT','PERMIT')])
res(19,'1k',525,780,'IU_RAW','IU_MON')
res(20,'1k',760,780,'IV_RAW','IV_MON')
head(870,106,'E    轴端磁编  /  SPI1')
con('J7','ENCODER → J8',1050,170,[('3V3','3V3'),('GND','GND'),('CSn','MAG_CS'),('CLK','MAG_CLK'),('MISO','ENC_MISO'),('MOSI','MAG_MOSI')])
res(21,'33R',1050,345,'ENC_CS','MAG_CS')
res(22,'33R',1050,402,'ENC_CLK','MAG_CLK')
res(23,'33R',1050,459,'ENC_MOSI','MAG_MOSI')
res(24,'10k',1050,516,'MAG_CS','3V3')
txt(870,570,'线束按针号直连 J8，MISO 在小板源端串阻。')
txt(870,594,'J6 许可为外部 3.3 V 高有效，开路下拉。')
txt(870,618,'需验证外部比较、锁存、急停和复位。',9,'#A64229')
txt(870,642,'0.50 A 仅为仿真指令限值，不能替代硬件保护。',9,'#A64229')
txt(870,685,'VM_ADC = VM / 6.6，12 V 时约 1.82 V。')
txt(870,709,'逻辑掉电时需评估 ADC 反灌和过压。',9,'#A64229')
txt(870,733,'采样窗、滤波和零漂待实测。')
close()

sch('Encoder','WK3510_Sensor')
page('04_Mag',1,'04     轴端磁编小板','独立小板  /  轴端沿直径充磁的两极磁铁  ·  传感器固定于静止端盖中心  ·  线束按 J7 与 J8 的 1 至 6 脚直连',1080,640)
head(35,115,'A    来自主板 J7')
con('J8','ENCODER → J7',200,197,[('3V3','S_3V3'),('GND','S_GND'),('CSn','S_CS'),('CLK','S_CLK'),('MISO','S_MISO'),('MOSI','S_MOSI')])
head(373,115,'B    AS5047P  /  3.3 V 模式')
part('U9','AS5047P-ATSM','TSSOP14',550,197,pins('1 CSn S_CS;2 CLK S_CLK;3 MISO S_DO;4 MOSI S_MOSI;5 TEST S_GND;11 VDD S_3V3;12 VDD3V S_3V3'),pins('13 GND S_GND;6 B -;7 A -;8 W/PWM -;9 V -;10 U -;14 I/PWM -'),half=75)
head(815,115,'C    去耦与返回数据')
cap(27,'100n',925,190,'S_3V3','S_GND')
cap(28,'1u',925,248,'S_3V3','S_GND')
res(25,'33R',925,306,'S_DO','S_MISO')
res(26,'10k',925,364,'S_CS','S_3V3')
res(27,'47k',925,422,'S_CLK','S_GND')
res(28,'47k',925,480,'S_MOSI','S_GND')
txt(35,399,'输出轴重复定位须在减速器输出端另行测量。电机端传感器用于换相和电机速度反馈。',10,'#087967',True)
txt(35,440,'磁铁跟随电机轴旋转，不能把外转子的 22 个磁极当作单圈角度磁铁。')
txt(35,469,'先核对旋转轴线、磁铁偏心、轴向间距和外部漏磁，再画小板外形与安装孔。')
txt(35,498,'14 bit 对应每个码约 0.022° 机械角。上电后还要标定旋向、极对数和电角零点。')
txt(35,545,'物理连接器、焊盘和安装公差尚未冻结。SPI 线长与时钟须联调验证。',10,'#A64229')
close()
for (board,net),nodes in nmap.items():assert len(nodes)>1,(board,net,nodes)
save(root/(root.name+'.eprj3'),json.dumps(index,ensure_ascii=False,indent=2))
for name,title,rows in [('WK3510_R0_器件清单',['图页','位号','型号或标称值','封装提议（未绑定）'],parts),('WK3510_R0_引脚连接',['原理图','图页','位号','引脚','功能','网络'],pinlog)]:
 with open(root.parent/(name+'.csv'),'x',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(title);w.writerows(rows)
print(len(parts),'parts',len(pinlog),'pins',len(nmap),'nets',[(q['title'],q['uuid']) for q in profile['sheets'].values()])

