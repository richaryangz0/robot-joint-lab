function u = stimulus(t)
% 50 us per tick. Values are synthetic sensor samples, not motor physics.
k = round(t*20000);
iu=0.08; iv=-0.04; vm=12; rpm=200; req=0.35;
permit=1; fault_n=1; fresh=1; arm=1; reset=0;
if k<10 || (k>=55 && k<75) || (k>=110 && k<130) || (k>=165 && k<185)
    arm=0;
end
if k==60 || k==115 || k==170
    reset=1;
end
if k>=30 && k<35
    iu=0.24; iv=0.24;  % W = -0.48 A, U and V below threshold
elseif k>=90 && k<95
    vm=14;
elseif k>=145 && k<150
    fault_n=0;
elseif k>=200
    permit=0;
end
u = [round((1.65+2.5*iu)*4095/3.3);round((1.65+2.5*iv)*4095/3.3); ...
    round(vm*4095/(3.3*9.2));rpm;req;permit;fault_n;fresh;arm;reset];
end
