function [next, rpm, brakeNm, peakA, watts] = motor_bench(vdq, loadNm, ratio, state, par)
% 表贴式永磁电机 + 刚性传动 + 被动测功机。动力学以电机轴为参考。
% 输出为本采样时刻的物理量，next 交给外部 Unit Delay 保存。
R = par(1); L = par(2); p = par(3); flux = par(4);
J = par(5) + par(6)/ratio^2;
eta = par(7); B = par(8); dt = par(9);
assert(loadNm >= 0 && loadNm <= 2 && eta > 0 && eta <= 1);
id = state(1); iq = state(2); w = state(3);
we = p*w;
did = (vdq(1) - R*id + we*L*iq)/L;
diq = (vdq(2) - R*iq - we*(L*id + flux))/L;
torque = 1.5*p*flux*iq;
% 阻力矩始终反向，零速时按电机实际可提供的转矩静态平衡。
% 这样制动器本身不会把已停下的轴反推。eta 只作用于负载支路。
freeW = w + dt*(torque - B*w)/J;
reflected = loadNm/(eta*ratio);
reaction = min(max(freeW*J/dt,-reflected),reflected);
wNext = sign(freeW)*max(0,abs(freeW)-dt*reflected/J);
next = [id + dt*did; iq + dt*diq; wNext];
rpm = w*30/(pi*ratio);
brakeNm = reaction*ratio*eta;
peakA = hypot(id,iq);
watts = 1.5*(vdq(1)*id + vdq(2)*iq); % 电机端功率，未含逆变器损耗
end
