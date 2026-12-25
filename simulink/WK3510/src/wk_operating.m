function r=wk_operating(p,n,eta,loadNm,targetRPM)
% 与时间仿真独立的稳态计算。id=0、相峰值 convention，无弱磁。
% 同时检查指令、电压、母线功率预算。所有输出支持隐式扩展。
we=p.pairs.*n.*targetRPM*(pi/30);
K=p.KtPeak; R=p.Rll_Ohm/2; L=p.Lll_mH/2000;
psi=K/(1.5*p.pairs); cap=p.Icmd;
iq=loadNm./(n.*eta.*K);
vlimit=p.bus/sqrt(3);
vabs=hypot(we.*L.*iq,R.*iq+we.*psi);
r.rpm_motor=n.*targetRPM;
r.need_Apeak=iq;
r.need_Vpeak=vabs;
r.need_pct=100*vabs/vlimit;
r.cu_W=1.5*R*iq.^2;
r.dc_A=(loadNm.*targetRPM*pi/30./eta+r.cu_W)/p.bus;
% 在给定速度求电压椭圆与 id=0 轴交点
a=R*R+(we.*L).^2; b=2*R*we.*psi; c=(we.*psi).^2-vlimit^2;
imax=max(0,(-b+sqrt(max(0,b.^2-4*a.*c)))./(2*a));
r.envelope_Nm=min(cap,imax).*K.*n.*eta;
r.within=(iq<=cap+1e-9)&(vabs<=vlimit+1e-9)&(r.dc_A<=0.5+1e-9);
end
