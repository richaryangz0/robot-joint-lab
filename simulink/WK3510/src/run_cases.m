function run_cases(model,outDir)
% 直接运行已保存的 SLX。修改只在临时仿真会话中生效，不保存 SLX。
assert(~bdIsLoaded('WK3510_Bench'),'请关闭同名模型后再批量运行。');
if ~isfolder(outDir),mkdir(outDir);end
m='WK3510_Bench'; load_system(model);
cleanup=onCleanup(@() closeLocal(m)); %#ok<NASGU>
p=wk_params(); par=get_param(m,'ModelWorkspace');
for key=fieldnames(p)'
    assert(isequal(p.(key{1}),par.getVariable(key{1})),'模型与参数源不一致');
end
S={'A_peak','B_rms','C_Kv'}; K=[.2,.2/sqrt(2),1.5*60/(2*pi*sqrt(3)*80)];
ratios=9:16; efficiencies=[.70 .75 .80 .85 .90 .95];
M=[]; pts=[]; default=[]; Jcase=[0 p.Jdisc 4.845147514e-6];
set_param(m,'FastRestart','on');
for s=1:3
    q=p; q.KtPeak=K(s);
    for N=ratios
        for eta=efficiencies
            r=wk_operating(q,N,eta,1,30);
            M(end+1,:)=[s N eta r.rpm_motor r.need_Apeak r.need_pct r.dc_A r.cu_W r.envelope_Nm r.within]; %#ok<AGROW>
        end
        % 真实 SLX 时间积分。在主情景做全网格，另两情景在 80% 运行。
        if s==1, vals=efficiencies; else, vals=.80; end
        for eta=vals
            [t,d]=runOne(m,q,N,eta);
            z=mean(d(t>=2.90,:),1);
            mid=mean(d(t>=1.90 & t<2,:),1);
            r=wk_operating(q,N,eta,1,30);
            pts(end+1,:)=[s N eta mid(2) mid(4) z(2) z(4) z(5:9) max(d(:,5)) max(d(:,6))]; %#ok<AGROW>
            assert(abs(z(8)-q.KtPeak*z(11))<1e-7);
            assert(abs(z(2)-z(12)*30/(pi*N))<1e-7);
            if s==1 && N==12 && eta==.80
                default=[t d];
                assert(abs(mid(2)-30)<.005 && abs(mid(4)-.8)<.0001);
                assert(abs(mid(5)-.8/(12*.8*.2))<.0001);
                assert(abs(z(2))<.001 && abs(z(4)-.96)<.0001);
                assert(abs(mid(6)*q.bus-mid(9)-mid(2)*pi/30*mid(4)/eta)<1e-4);
            end
            if r.within && r.need_Apeak<.499 && r.need_pct<99.9
               assert(abs(z(2)-30)<.1 && abs(z(4)-1)<.002);
            end
        end
    end
    fprintf('Scenario %s complete. %d Simulink runs\n',S{s},size(pts,1));
end
assert(size(M,1)==144 && size(pts,1)==64 && ~isempty(default));
savecsv('steady.csv',M,{'Scenario','Ratio','Eta','MotorRPM','NeedPhasePeak_A','NeedVoltage_pct','NeedIdealDC_A','Copper_W','MaxTorque30rpm_Nm','WithinIdealBudgets'});
savecsv('transient.csv',pts,{'Scenario','Ratio','Eta','MidRPM','MidBrake_Nm','EndRPM','EndBrake_Nm','EndPhasePeak_A','EndIdealDC_A','EndVoltage_pct','EndMotor_Nm','EndCopper_W','MaxPhasePeak_A','MaxIdealDC_A'});
savecsv('trace12.csv',default,{'Time_s','Ref_rpm','Output_rpm','Request_Nm','Brake_Nm','PhasePeak_A','DC_A','Voltage_pct','Motor_Nm','Copper_W','Id_A','Iq_A','Motor_rad_s'});
X=[];
for j=1:3
    q=p;q.Jdisc=Jcase(j);
    [t,d]=runOne(m,q,12,.8);
    sel=t>=1 & t<2;
    X(end+1,:)=[j q.Jdisc min(d(sel,2)) max(d(sel,5)) t(find(t>=2 & d(:,2)<1e-4,1))-2]; %#ok<AGROW>
end
savecsv('inertia.csv',X,{'Variant','Added_kgm2','MinRPM_MidLoad','MaxPhaseMid_A','TimeToStop_s'});
set_param(m,'FastRestart','off');
% 步长减半，稳态和加载后最低转速复核
q=p; q.dt=p.dt/2;
par.assignin('dt',q.dt);
[t,d]=runOne(m,q,12,.8);
baseval=default(default(:,1)>=1 & default(:,1)<2,3);
assert(abs(min(d(t>=1 & t<2,2))-min(baseval))<.15 && abs(d(end,4)-.96)<1e-6);
fprintf('Step convergence: min rpm %.5f vs %.5f\n',min(baseval),min(d(t>=1&t<2,2)));
par.assignin('dt',p.dt);
% 时间窗示例。目标负载保持 60 秒，制动器不会在堵转后继续提供超额力矩。
set_param(m,'StopTime','62');
set_param([m '/Telemetry'],'Decimation','100');
[t,d]=runOne(m,p,12,.8);
assert(t(end)>=62-1e-7 && abs(d(end,4)-.96)<1e-5 && abs(d(end,2))<1e-7);
savecsv('hold60.csv',[t d(:,[2 3 4 5 6 7 9])],{'Time_s','Output_rpm','Request_Nm','Brake_Nm','PhasePeak_A','DC_A','Voltage_pct','Copper_W'});
fprintf('PASS. 64 short runs + 3 inertias + step check + 62 s. End %.6f rpm %.6f Nm\n',d(end,2),d(end,4));
    function savecsv(n,v,headers)
        writetable(array2table(v,'VariableNames',headers),fullfile(outDir,n));
    end
end
function [t,d]=runOne(m,q,N,eta)
set_param([m '/Ratio'],'Value',num2str(N,16));
set_param([m '/Efficiency'],'Value',num2str(eta,16));
a=[q.Rll_Ohm q.Lll_mH q.pairs q.KtPeak q.Jrotor q.Jdisc q.Joutput q.dt];
set_param([m '/Motor_data'],'Value',mat2str(a,17));
out=sim(m);
[t,d]=wk_trace(out);
end
function closeLocal(m)
if bdIsLoaded(m)
    set_param(m,'FastRestart','off');
    close_system(m,0);
end
end
