function [iqCmd,rpmRef] = wk_speed(goal,N,cap,x,p)
% 转速 PI。输出轴转速指令逐渐上升，限幅约束 q 轴电流指令（A 峰值）。
% x = [id; iq; omega_m]。p = [Rll, Lll_mH, polePairs, KtPeak, Jr, Jdisc, Jload, dt]。
persistent sumI ref
if isempty(ref)
    ref=0; sumI=0;
end
assert(goal>=0 && goal<=80 && N>=1 && N<=40 && cap>=0 && cap<=1);
dt=p(8); Kt=p(4); J=p(5)+p(6)+p(7)/(N*N);
assert(Kt>0 && J>0);
ref=ref+max(-60*dt,min(goal-ref,60*dt));
rpmRef=ref;
err=ref*N*pi/30-x(3);
wn=55; zeta=0.95;
kp=2*zeta*wn*J/Kt;
ki=wn^2*J/Kt;
raw=kp*err+sumI;
iqCmd=min(cap,max(-cap,raw));
if (raw-iqCmd)*err<=0
    sumI=min(cap,max(-cap,sumI+ki*dt*err));
end
end
