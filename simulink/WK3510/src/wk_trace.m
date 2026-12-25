function [t,d]=wk_trace(out)
% Simulink Mux 含列向量，记录可能为 12×1×T 或 T×12。
s=out.wkLog; t=s.Time(:); d=squeeze(s.Data);
if size(d,2)==numel(t), d=d.'; end
assert(isequal(size(d),[numel(t),12]) && all(isfinite(d),'all'));
% ref, rpm, requested brake, actual brake, phase peak, ideal DC,
% voltage %, electromagnetic torque, copper W, id, iq, motor rad/s
assert(all(diff(t)>0) && max(d(:,7))<=100+1e-7 && min(d(:,7))>=0);
assert(min(d(:,2))>=-1e-6 && max(abs(d(:,4))-d(:,3))<1e-6);
end
