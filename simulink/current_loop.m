function [vdq, useV] = current_loop(iqRef, dcV, state, par)
% 平均电压模型。d 轴电流目标为零，q 轴指令来自速度环。
% 解耦和反电动势前馈，电压矢量达到上限时优先保留 d 轴分量。
persistent zd zq
if isempty(zd)
    zd = 0;
    zq = 0;
end
assert(dcV > 0 && dcV <= 24);
R = par(1); L = par(2); flux = par(4); dt = par(9);
id = state(1); iq = state(2); we = par(3)*state(3);
wc = 1200;            % 电流环设计带宽 rad/s
kp = wc*L;
ki = wc*R;
ed = -id;
eq = iqRef - iq;
ud = kp*ed + zd - we*L*iq;
uq = kp*eq + zq + we*(flux + L*id);
vMax = dcV/sqrt(3);
vd = min(max(ud,-vMax),vMax);
qMax = sqrt(max(0,vMax^2 - vd^2));
vq = min(max(uq,-qMax),qMax);
vdq = [vd; vq];
useV = hypot(vd,vq)/vMax;
% 饱和差回算，只影响下一步的积分状态。
zd = zd + dt*(ki*ed + wc*(vd-ud));
zq = zq + dt*(ki*eq + wc*(vq-uq));
end
