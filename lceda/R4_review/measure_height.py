import csv,json,zipfile,math,sys
from pathlib import Path
root=Path(__file__).resolve().parent
def measure(model):
 with zipfile.ZipFile(model) as z:
  text=z.read(next(n for n in z.namelist() if n.endswith('.obj'))).decode('utf8')
 pos=json.loads((root/'pos.json').read_text(encoding='utf8'))
 vertices=[tuple(map(float,line.split()[1:4])) for line in text.splitlines() if line.startswith('v ')]
 assert 27.8<max(v[0] for v in vertices)<28.2
 print('Z min / max (mm)',min(q[2] for q in vertices),max(q[2] for q in vertices))
 # Local sample windows over bodies, not a complete model identity or tolerance analysis.
 result=[]
 for r,hw,hh in [('H1',4.6,3.42),('H2',2.55,2.6),('H3',2.55,2.6),('SW3',3.2,1.28),('J4',4,4.65),('J5',5.03,4.55),('J6',3.05,2.7),('J7',4.8,5.2),('J10',3.18,4.29),('C17',3.35,3.35),('C45',3.35,3.35),('L1',3.75,3.5),('D2',3.3,1.95),('U9',2.6,3.7)]:
  x,y,deg,side=pos[r]
  c=math.cos(math.radians(deg));s=math.sin(math.radians(deg))
  vals=[z if side==1 else -z-1.6 for a,b,z in vertices if abs((a-x)*c+(b-y)*s)<=hw and abs((b-y)*c-(a-x)*s)<=hh]
  result.append((r,side,round(max(vals),3) if vals and max(vals)>.04 else 'N/A',hw,hh))
 print('sample windows',result)
 return result
if __name__=='__main__':
 out=measure(sys.argv[1])
 if len(sys.argv)>2:
  with open(sys.argv[2],'w',encoding='utf-8-sig',newline='') as target:
   writer=csv.writer(target);writer.writerow(['位号','板面 1正面 2背面','窗口最高点 mm','窗口半宽 mm','窗口半长 mm']);writer.writerows(out)
