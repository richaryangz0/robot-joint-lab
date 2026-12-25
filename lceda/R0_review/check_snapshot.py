"""Compare archived JLCEDA pin readbacks with the R0 CSV. For edits, re-export both boards before checking."""
import json,csv,pathlib
z=pathlib.Path(__file__).resolve().parent
def check(base,f,sch):
 expected={}
 for s,pg,ref,n,fun,net in list(csv.reader(open(base/'WK3510_R0_引脚连接.csv',encoding='utf-8-sig')))[1:]:
  if s==sch: expected[ref,n]='' if net=='NC' else net
 d=json.loads((z/(f+'.json')).read_text(encoding="utf-8-sig"))
 observed={(r,n):v for r,ps in d.items() for n,v in ps.items()}
 mismatch=[(k,expected.get(k),observed.get(k)) for k in sorted(set(expected)|set(observed)) if expected.get(k)!=observed.get(k)]
 assert not mismatch,mismatch
 print(sch,len(d),len(expected),len(observed),len(mismatch),mismatch[:6])
 return d
d=check(z.parent,'dr_final','Drive');m=check(z.parent,'mag_final','Encoder')
for c,expected in [('U1',{8:'IU_ADC',9:'IV_ADC',10:'VM_ADC',26:'nFAULT',30:'PWM_U',31:'PWM_V',32:'PWM_W',33:'CAN_RX',34:'CAN_TX'}),('U4',{4:'VM',11:'VM',5:'PH_U',8:'PH_V',9:'MOTOR_W',29:'GND',12:'GND',13:'GND',19:'GND',26:'BR_EN',24:'BR_EN',22:'BR_EN'}), ('U7',{8:'PH_U',1:'MOTOR_U',5:'IU_RAW',7:'3V3',3:'GND'}),('U8',{8:'PH_V',1:'MOTOR_V',5:'IV_RAW',7:'3V3',3:'GND'}),('J5',{1:'MOTOR_U',2:'MOTOR_V',3:'MOTOR_W'}),('JP1',{1:'CAN_H',2:'TERM'}),('R4',{1:'TERM',2:'CAN_L'})]:
 for no,v in expected.items():assert d[c][str(no)]==v
for n,v,w in zip("123456",['3V3','GND','MAG_CS','MAG_CLK','ENC_MISO','MAG_MOSI'],['S_3V3','S_GND','S_CS','S_CLK','S_MISO','S_MOSI']):assert d['J7'][n]==v and m['J8'][n]==w
import collections
for name,board in [('Drive',d),('Encoder',m)]:
 nets=collections.Counter(v for group in board.values() for v in group.values() if v)
 print(name,len(nets),sum(nets.values()),min(nets.values()),'active pins and min')
 assert min(nets.values())>=2
print('3V3,VM', (1.65-.5*.05*50,1.65+.5*.05*50),12/6.6)

