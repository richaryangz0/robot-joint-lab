"""Normalized air-gap space harmonics. No motor CAD or FEA data are used."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from pathlib import Path
font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
bold=FontProperties(fname='C:/Windows/Fonts/msyhbd.ttc')
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'figure.facecolor':'#fafbf9'})
navy='#132f41';blue='#185fa3';orange='#c4541c';muted='#465d6a';grid='#cfdde1'
fig=plt.figure(figsize=(10.6,5.65),dpi=155)
def ft(x,y,s,c=navy,fs=11,b=False):
 fig.text(x,y,s,color=c,fontproperties=bold if b else font,fontsize=fs)
ft(.052,.925,'把 WK3510 的气隙沿圆周剪开展平',fs=17,b=True)
ft(.729,.934,'11 对极    /    同一时刻的空间分布',muted,10)
ft(.053,.841,'一整圈有 11 次起伏',blue,12,True)
ft(.285,.843,'向外和向内的磁密平均为零，磁钢附近仍有磁场。',muted,10.5)
p=11; pitch=360/p
def panel(y,h,x0,x1,xt,labels):
 a=fig.add_axes([.092,y,.852,h]);a.set_facecolor('#fafbf9')
 a.set_xlim(x0,x1);a.set_ylim(-1.23,1.23)
 for s in a.spines.values():s.set_visible(False)
 a.set_yticks([-1,0,1],labels=['向内','0','向外'])
 a.set_xticks(xt,labels=labels)
 a.tick_params(axis='both',length=0,pad=7,labelsize=9.5,colors=muted)
 a.axhline(0,color='#92aab5',lw=.8);a.grid(axis='x',lw=.7,color=grid)
 return a
a=panel(.585,.21,0,360,[0,pitch,90,180,270,360],['0°','32.73°','90°','180°','270°','360°'])
x=np.linspace(0,360,2641);w=np.cos(np.deg2rad(p*x))
a.axvspan(0,pitch,facecolor='#fce7c4',alpha=.95)
a.plot(x,w,c=blue,lw=1.75);a.fill_between(x,w,0,color=blue,alpha=.065)
ft(.052,.428,'放大第一对磁极',navy,12,True)
ft(.26,.43,'转子永磁场',blue,11,True);ft(.41,.43,'定子电流产生的场',orange,11,True)
ft(.637,.432,'示例取两波相差 90° 电角度',muted,10.5)
x=np.linspace(0,pitch,241);a=panel(.145,.227,0,pitch,np.linspace(0,pitch,5),['0°','8.18°','16.36°','24.55°','32.73°'])
w=np.cos(np.deg2rad(p*x));f=np.sin(np.deg2rad(p*x))
a.plot(x,w,c=blue,lw=2.25);a.plot(x,f,c=orange,lw=2.25,linestyle=(0,(5,2)))
for xx,c in [(0,blue),(pitch/4,orange)]:a.scatter([xx],[1],s=40,facecolor=c,edgecolor='white',lw=1.2,zorder=5,clip_on=False)
ft(.054,.025,'横轴是沿圆周的位置角（机械角），不是时间。纵轴分别按各自峰值归一化，只画正弦基波，未做电磁有限元计算。',muted,9.25)
fig.savefig(Path(__file__).with_name('WK3510_airgap.png'))
assert np.isclose(np.trapezoid(w,x),0,atol=1e-8) if hasattr(np,'trapezoid') else abs(w[:-1].mean())<1e-8

