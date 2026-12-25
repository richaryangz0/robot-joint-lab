function wk_compare(model,outDir)
% 独立校验。用同一个已保存的 SLX 做正向对照，不改写任何模型或电流限制。
m='WK3510_Bench'; assert(~bdIsLoaded(m)); load_system(model);
guard=onCleanup(@() close_system(m,0)); %#ok<NASGU>
x=sim(m); [t,d]=wk_trace(x);
assert(abs(d(end,4)-.96)<1e-6 && d(end,2)<1e-7 && abs(t(end)-3)<1e-7);
set_param([m '/Ratio'],'Value','11.5');
set_param([m '/Efficiency'],'Value','0.90');
set_param([m '/Telemetry'],'Decimation','100');
set_param(m,'StopTime','63');
x=sim(m); [t,d]=wk_trace(x);
k=t>=3-1.e-7;
stats=[min(d(k,2)),max(d(k,2)),min(d(k,4)),max(d(k,4)),max(d(k,5)),max(d(k,6)),max(d(k,7))];
fprintf('11.5 @ 90 percent, t=3..63 s, rpm min/max; Nm min/max; Ipk DC pct maxima\n');
disp(stats);
assert(t(end)>=63-1.e-7 && max(abs(d(k,2)-30))<.01 && max(abs(d(k,4)-1))<.0001);
writetable(array2table([t d(:,[2 3 4 5 6 7 9])],'VariableNames',...
 {'Time_s','Output_rpm','Request_Nm','Brake_Nm','PhasePeak_A','DC_A','Voltage_pct','Copper_W'}),fullfile(outDir,'contrast60.csv'));
end
