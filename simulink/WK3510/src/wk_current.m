function [v,percent] = wk_current(iqCmd,Vbus,x,p)
% 电流 PI。假定 id 指令为 0，理想位置，平均逆变器，线性区电压限制。
persistent intD intQ
if isempty(intD)
    intD=0; intQ=0;
end
R=p(1)/2; L=p(2)*0.001/2; pairs=p(3); flux=p(4)/(1.5*pairs); dt=p(8);
assert(Vbus>0 && Vbus<=24 && dt>0 && R>0 && L>0 && pairs>=1 && dt*R/L<0.5);
id=x(1); iq=x(2); we=pairs*x(3);
bw=1500;
kp=bw*L; ki=bw*R;
ed=-id; eq=iqCmd-iq;
d=kp*ed+intD-we*L*iq;
q=kp*eq+intQ+we*(L*id+flux);
limit=Vbus/sqrt(3);
vd=min(limit,max(-limit,d));
qlim=sqrt(max(limit*limit-vd*vd,0));
vq=min(qlim,max(-qlim,q));
v=[vd;vq];
percent=100*hypot(vd,vq)/limit;
intD=intD+dt*(ki*ed+bw*(vd-d));
intQ=intQ+dt*(ki*eq+bw*(vq-q));
end
