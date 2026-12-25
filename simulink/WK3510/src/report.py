"""从 MATLAB/Simulink 导出的结果表重建四页中文报告。Python 3.12, numpy, matplotlib。"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
import sys
root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/'results'
read=lambda name: np.loadtxt(folder/(name+'.csv'),delimiter=',',skiprows=1,ndmin=2)
trace=read("trace12")
chron=read("hold60")
pos=read("contrast60")
window=pos[pos[:,0]>=3-1.e-7]
assert len(window)==24001 and np.max(np.abs(window[:,1]-30))<.01 and np.max(np.abs(window[:,3]-1))<.0001
assert abs(window[:,6].max()-99.303)<.01
data=read("steady")
actual=read("transient")
grid=read("fine_grid")
env=read("speed_envelope")
j=read('inertia')
assert trace.shape==(12001,13) and data.shape==(144,10) and len(actual)==64
assert abs(chron[-1,0]-62)<1e-7 and abs(chron[-1,1])<1e-6
assert np.isclose(grid[2,1],.80)
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
bold=FontProperties(fname='C:/Windows/Fonts/msyhbd.ttc')
plt.rcParams.update({'pdf.fonttype':42,'axes.unicode_minus':False})
ink='#142f44';gray='#455e6d';line='#dce5e9';teal='#00796e';blue='#2864af';orange='#bd5026'
def txt(x,y,s,size=10,c=ink,b=False,ha='left'):
    fig.text(x,y,s,color=c,fontproperties=bold if b else font,fontsize=size,ha=ha,va='center',linespacing=1.6)
def box(x,y,w,h,c):
    fig.add_artist(Rectangle((x,y),w,h,transform=fig.transFigure,fc=c,ec='none',zorder=-1))
def page(i,label,title,subtitle):
    global fig
    fig=plt.figure(figsize=(8.27,11.69),dpi=125,facecolor='white')
    txt(.068,.95,'WK3510    /    磁片版    ·    '+label,10,teal,True)
    txt(.93,.95,'SIMULINK   R2025b      /      0'+str(i),9,gray,True,'right')
    box(.068,.930,.864,.002,teal)
    txt(.068,.893,title,19,ink,True)
    txt(.068,.851,subtitle,10,gray)
    box(.068,.056,.864,.001,line)
    txt(.068,.035,'机器人关节测功台   /   模型 v1      ·      仅供方案筛选，未进行实物测量或热验证',8.7,gray)
    txt(.93,.035,str(i)+'  /  4',9,teal,True,'right')
def ax(y,h,x=.118,w=.779):
    a=fig.add_axes([x,y,w,h])
    a.grid(axis='y',lw=.65,color=line)
    a.spines[['right','top','left']].set_visible(False)
    a.spines['bottom'].set_color(line)
    a.tick_params(axis='both',length=0,labelsize=8.5,colors=gray,pad=5)
    a.set_axisbelow(True)
    return a
def table(y,heads,rows,widths,height=.043):
    for i,row in enumerate([heads]+rows):
        box(.068,y-height*.5-i*height,.864,height,ink if i==0 else ('#edf3f6' if i%2==1 else '#f8fafb'))
        for k,s in enumerate(row):
            txt(.068+sum(widths[:k])+.012,y-height*i,s,9.1,'white' if i==0 else (teal if k==0 else ink),k==0 or i==0)
def finish(pdf):
    pdf.savefig(fig)
    plt.close(fig)
def row(N,eta=.8,S=1):
    return actual[(actual[:,0]==S)&(actual[:,1]==N)&np.isclose(actual[:,2],eta)][0]
def single(N,eta=.8,S=1):
    return data[(data[:,0]==S)&(data[:,1]==N)&np.isclose(data[:,2],eta)][0]
with PdfPages(root/'WK3510_仿真结果与读图.pdf',metadata={'Title':'WK3510 关节仿真与读图','Author':'Robot Joint Lab'}) as pdf:
    page(1,'时间仿真','12∶1 在 1 N·m 下停转，先别锁定减速比','默认情景 A    /    12 V 母线    ·    0.50 A 相峰值指令上限    ·    80% 传动效率    ·    输出目标 30 rpm')
    t=trace[:,0]
    txt(.068,.798,'01    输出转速  /  rpm',11,ink,True)
    txt(.93,.798,'虚线为目标，实线为输出轴',9,teal,False,'right')
    a=ax(.625,.145)
    a.plot(t,trace[:,2],c=teal,lw=1.9)
    a.plot(t,trace[:,1],c=gray,lw=1.2,ls=(0,(4,4)))
    a.set(ylim=(-1,35),yticks=[0,10,20,30])
    for x in [1,2]:a.axvline(x,color=orange,lw=.8,ls=':')
    a.set(xlim=(0,3),xticks=np.arange(0,3.01,.5))
    txt(.068,.565,'02    电流  /  A',11,ink,True)
    txt(.93,.565,'橙色为相峰值包络，蓝色为理想母线平均电流',9,gray,False,'right')
    a=ax(.395,.142)
    a.plot(t,trace[:,5],c=orange,lw=1.8);a.plot(t,trace[:,6],c=blue,lw=1.8)
    a.set(xlim=(0,3),xticks=np.arange(0,3.01,.5),ylim=(-.08,.58),yticks=[0,.15,.3,.5])
    for x in [1,2]:a.axvline(x,color=orange,lw=.8,ls=':')
    txt(.93,.353,'时间 / s',9,gray,False,'right')
    rows=[]
    for name,ts in [('空载起转',.95),('加载 0.80',1.95),('加载 1.00',2.95)]:
        d=trace[np.argmin(abs(t-ts))]
        rows.append([name,f'{d[2]:.2f}',f'{d[4]:.2f}',f'{d[5]+1.e-8:.3f}',f'{d[6]+1.e-8:.3f}',f'{d[7]:.1f}%'])
    table(.312,['阶段 / N·m','输出 rpm','制动 N·m','相峰值 A','母线 A','电压利用率'],rows,[.17,.13,.15,.14,.12,.154],.038)
    txt(.068,.148,'转速为零时仍有电流，0.96 N·m 是模型静止时的反力矩。此时输出功率为零。',10,ink,True)
    txt(.068,.104,'1 秒加载后转速先跌落再恢复。2 秒起要求 1 N·m，约 0.13 秒后停转。另一次把负载保持到\n第 62 秒的仿真仍未达到目标。制动器不会反推轴，模型也没有计算绕组温度。',9.6,gray)
    finish(pdf)
    page(2,'稳态计算与时间仿真','减速比加大，电流需求下降，电压需求上升','情景 A    /    效率 80%    ·    下图为理想电压和相电流约束内的转矩上限，未计热限制和空载损耗。')
    txt(.068,.797,'输出转矩上限  /  N·m',11,ink,True)
    a=ax(.566,.204)
    for n,c in [(10,'#8e9ba3'),(11,teal),(12,blue),(13,orange),(15,'#875599')]:
        E=env[(env[:,0]==1)&(env[:,1]==n)]
        a.plot(E[:,2],E[:,3],lw=1.8,c=c,label=f'{n}:1')
    a.scatter([30],[1],marker='x',s=65,lw=2,c=ink,zorder=4)
    a.axvline(30,c=ink,ls=':',lw=.8)
    a.set(xlim=(0,45),ylim=(-.04,1.44),yticks=[0,.3,.6,.9,1.2])
    a.legend(ncol=5,loc='upper left',fontsize=8.4,frameon=False)
    txt(.93,.523,'输出转速 / rpm     × 为目标工作点',9,gray,False,'right')
    txt(.068,.476,'要维持 1 N·m 和 30 rpm，需要多少电流、电压？',11,ink,True)
    rows=[]
    for n in [10,11,12,13,14,15]:
        r=single(n); z=row(n)
        rows.append([f'{n}∶1',f'{r[4]:.3f}',f'{r[5]:.1f}%',f'{r[8]:.3f}',f'{z[5]:.2f}'])
    table(.432,['减速比','所需相峰值 A','所需电压占比','30 rpm 上限 N·m','仿真末速 rpm'],rows,[.113,.176,.178,.222,.175],.0355)
    txt(.068,.169,'前四列是稳态公式，末列是 1 N·m 制动请求下的 Simulink 结果。电压占比超过 100% 即不可达。',8.9,gray)
    txt(.068,.127,f'按 0.001 步长扫描，约 {grid[2,2]:.2f}∶1 时理论上限最高，约 {grid[2,3]:.3f} N·m，仍低于 1 N·m。',10,teal,True)
    txt(.068,.092,'模型中的 12∶1 若把效率改为 90%，末速约 29.55 rpm。达到 95% 时虽可维持目标，电压余量仍很小。',8.9,gray)
    finish(pdf)
    page(3,'假设与复现','怎样在 Simulink 里读懂第一条曲线','双击 WK3510_Bench.slx，点「运行」。打开下方 Speed_rpm 看转速，打开 Currents_A 看电流。')
    txt(.068,.798,'先只改一个数',11,teal,True)
    txt(.068,.744,'双击左侧橙色 Ratio，把值从 ratio 改成 13，再点运行。最后一秒看 Voltage_pct 是否到 100%。\n想看效率影响，把 Ratio 恢复为 ratio，单独把 Efficiency 改为 0.90。默认值是 eff。\n要恢复原工况，可不保存修改直接重新打开。默认运行不需要执行命令或安装电机控制工具箱。',9.5,gray)
    txt(.068,.653,'同一张参数表，三种互斥的解释',11,teal,True)
    txt(.068,.608,'原图有额定 0.53 A 和堵转 0.8 A，未注明母线、相峰值或相有效值。下表为 12∶1、效率 80%\n下的敏感性分析。三行都用相峰值 0.50 A 指令上限，不代表实物的三种运行模式。',9.5,gray)
    rows=[]
    for k,s,kt in [(1,'A   Kt 按相峰值',.20),(2,'B   Kt 按相有效值',.20/np.sqrt(2)),(3,'C   由 Kv 估算',1.5*60/(2*np.pi*np.sqrt(3)*80))]:
        r=single(12,.8,k)
        rows.append([s,f'{kt:.4f}',f'{r[4]:.3f}',f'{r[8]:.3f}'])
    table(.541,['推算口径','Kt  /  N·m 每峰值安','目标所需峰值 A','30 rpm 上限 N·m'],rows,[.22,.238,.193,.21],.043)
    txt(.068,.354,'C 假定 80 rpm/V 按直流母线空载转速定义，并用理想正弦调制极限近似。若原表使用母线电流，\n不能用固定倍数换成相电流。需要反电动势、转矩与相电流实测才能定标。',9.5,gray)
    txt(.068,.282,'先确认参数，再决定加工',11,teal,True)
    txt(.068,.216,'•  相间电阻 8.53 Ω。相间电感原单位写 Mh，暂按 1.9 mH。按平衡、非凸极等效星形处理，\n    模型每相用 4.265 Ω、0.95 mH。相间电测条件和接法仍待确认。\n•  转子惯量按目录 76 g·cm²。端盘与轴按 A01 几何、均匀密度 2700 kg/m³ 暂估，材料未定。\n•  12 V 电源未模拟硬限流。模型不含电流采样误差、开关纹波、热、齿隙、弹性及位置环。',9.4,gray)
    box(.068,.073,.864,.065,'#eaf5f3')
    txt(.085,.105,'保留可换减速器接口。先核实电流、反电动势和效率，避免把仿真假设写入加工图。',9.7,teal,True)
    finish(pdf)
    page(4,'机械接口决策','先保留可换接口，别把 11.5∶1 定成加工尺寸','补充对照    /    同一份 Simulink 模型，仍用 12 V 与 0.50 A 峰值指令上限。只改速比和假设效率。')
    txt(.068,.797,'为什么选这组条件做对照？',11,teal,True)
    txt(.068,.734,'按 80% 效率扫描时，三种解释都达不到 1 N·m、30 rpm。把效率提高到 90%，情景 A 出现\n一段很窄的可行区间。取其中的 11.5∶1，先给 1 秒加载恢复，再检查随后整整 60 秒。',9.6,gray)
    a=ax(.500,.165)
    for tr,c,label in [(chron,orange,'12:1   /   80%'),(pos,teal,'11.5:1   /   90%')]:
        a.plot(tr[:,0],tr[:,1],color=c,label=label,lw=2.1)
    a.set(xlim=(1.92,2.34),ylim=(-1,36),yticks=[0,10,20,30])
    a.legend(loc='center right',fontsize=9,frameon=False)
    txt(.068,.685,'输出转速 / rpm',9,ink,True)
    txt(.93,.459,'时间 / s     ·     放大第 2 秒负载变化处',9,gray,False,'right')
    txt(.068,.408,'对照组在第 3 到 63 秒的 24 001 个记录点中，转速保持约 30 rpm，制动转矩约 1 N·m。',10,ink,True)
    txt(.068,.36,'相峰值约 0.483 A，理想母线电流约 0.415 A，电压利用率达 99.3%。约 0.7% 的电压余量\n很容易被绕组热态电阻、驱动压降或供电波动吃掉。90% 也只是传动效率假设。',9.6,gray)
    txt(.068,.29,'独立复核  /  为什么单改速比不够',11,teal,True)
    txt(.068,.212,'目标输出机械功率 = 1 × 30 × 2π / 60 ≈ 3.142 W。\n在模型假设下，电机机械功率 ≤ 1.5 × I × (12 / √3 − 4.265 × I)。\nI 为相峰值，0 到 0.50 A 内上式递增。代入 0.50 A，得到约 3.597 W 的乐观上限。\n因此所需效率至少约为 3.142 / 3.597 = 87.3%。达到这个效率也未必能满足工作点。',9.6,gray)
    box(.068,.073,.864,.065,'#eaf5f3')
    txt(.085,.105,'上述结果只说明模型中的可行性。确认电机常数与减速器实际损失后，再确定齿数。',9.7,teal,True)
    finish(pdf)
print('PDF ready',root)
