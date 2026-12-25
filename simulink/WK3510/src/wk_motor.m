function [next,rpm,brake,amps,dcA,te,cu] = wk_motor(v,loadNm,N,eta,Vbus,x,p)
% 等效星形、幅值不变 dq 表贴式 PMSM。平均值逆变器、刚性减速、被动制动。
% 负载反射含常数效率，惯量按理想刚性传动折算，不含空载或电驱损失。
assert(eta>0 && eta<=1 && N>0 && Vbus>0 && loadNm>=0 && loadNm<=3);
R=p(1)/2; L=p(2)*0.001/2; pairs=p(3); Kt=p(4);
psi=Kt/(1.5*pairs); J=p(5)+p(6)+p(7)/N^2; dt=p(8);
id=x(1); iq=x(2); w=x(3); we=pairs*w;
did=(v(1)-R*id+we*L*iq)/L;
diq=(v(2)-R*iq-we*(L*id+psi))/L;
te=Kt*iq;
% 制动器仅消耗动能，速度到零时反力不超过可用转矩，绝不驱动反转。
wFree=w+dt*te/J;
dW=dt*loadNm/(N*eta*J);
wNew=sign(wFree)*max(0,abs(wFree)-dW);
brake=(wFree-wNew)*J/dt*N*eta;
next=[id+dt*did; iq+dt*diq; wNew];
rpm=w*30/(pi*N);
amps=hypot(id,iq);               % 正弦相电流峰值包络，不是电源读数
dcA=1.5*(id*v(1)+iq*v(2))/Vbus; % 理想逆变器母线平均电流，未模拟电源限流
cu=1.5*R*amps^2;                 % 铜损 W，没有温度模型
end
