function wk_extra(folder)
% 静态包络与参数灵敏度。唯一变化的条件应从 CSV 列名读取。
p=wk_params();
K=[.2,.2/sqrt(2),1.5*60/(2*pi*sqrt(3)*80)];
speeds=(0:.25:45)'; out=[]; grid=[];
for k=1:3
    p.KtPeak=K(k);
    for n=9:16
        op=wk_operating(p,n,.8,1,speeds);
        a=op.envelope_Nm./(.8*n*K(k));
        b=(speeds.*op.envelope_Nm*pi/30/.8+1.5*p.Rll_Ohm/2*a.^2)/p.bus;
        out=[out; k*ones(size(speeds)), n*ones(size(speeds)),speeds,op.envelope_Nm,a,b]; %#ok<AGROW>
    end
    for eta=[.70 .75 .80 .85 .90 .95]
        n=(7:.001:25)';
        op=wk_operating(p,n,eta,1,30);
        [peak,i]=max(op.envelope_Nm);
        ix=n(op.within);
        if isempty(ix),lo=NaN;hi=NaN;else,lo=min(ix);hi=max(ix);end
        grid=[grid;k eta n(i) peak lo hi]; %#ok<AGROW>
    end
end
writetable(array2table(out,'VariableNames',{'Scenario','Ratio','Output_rpm','MaxOutput_Nm','PhasePeakAtMax_A','IdealDCAtMax_A'}),fullfile(folder,'speed_envelope.csv'));
writetable(array2table(grid,'VariableNames',{'Scenario','Eta','BestRatioOnGrid','MaxTorqueAt30_Nm','RatioMin1Nm','RatioMax1Nm'}),fullfile(folder,'fine_grid.csv'));
% 速度超过空载极限时，包络置零，不能认为可稳住空载。
assert(all(out(:,5)<=p.Icmd+1e-8));
assert(abs(grid(3,4)-.915)<.02);
end
