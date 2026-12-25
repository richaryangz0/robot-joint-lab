function p = wk_params()
% 商家表值、假设及仿真条件分列。电流幅值采用相峰值。
p.Rll_Ohm=8.53; p.Lll_mH=1.9; p.pairs=11; % L 原图 Mh，暂作 mH
p.Jrotor=7.6e-6; % 76 g cm²
p.Jdisc=1.66648385833e-6;  % A01，暂按密度 2700 kg/m³
p.Joutput=1e-3;  % 输出端负载惯量占位 kg m²
p.KtPeak=0.20; % 情景 A 假定每相峰值安培的转矩常数
p.ratio=12; p.eff=0.8; p.goal=30; p.bus=12; p.Icmd=0.5;
p.load1=0.80; p.load2=1.00; p.dt=25e-6;
end
