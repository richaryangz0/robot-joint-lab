function [iqRef, rampRPM] = speed_loop(goalRPM, ratio, maxA, state, par)
% 转速环。先把目标变成斜坡，再根据电机转速误差调节转矩电流。
% state = [id; iq; motor_rad_s]，par 的顺序见模型中的参数块。
persistent integral ramp
if isempty(integral)
    integral = 0;
    ramp = 0;
end
assert(ratio >= 1 && ratio <= 100 && maxA >= 0 && maxA <= 1);
assert(goalRPM >= 0 && goalRPM <= 60);
J = par(5) + par(6)/ratio^2;
Kt = 1.5 * par(3) * par(4);
dt = par(9);
wn = 50;              % 设计用自然角频率 rad/s
zeta = 0.95;
kp = 2*zeta*wn*J/Kt;
ki = wn^2*J/Kt;
ramp = ramp + min(max(goalRPM-ramp, -60*dt), 60*dt);
rampRPM = ramp;
err = ramp*pi/30*ratio - state(3);
request = kp*err + integral;
iqRef = min(max(request,-maxA),maxA);
% 积分限幅，允许误差将控制器带出饱和区。
if (request-iqRef)*err <= 0
    integral = min(max(integral + dt*ki*err,-maxA), maxA);
end
end
