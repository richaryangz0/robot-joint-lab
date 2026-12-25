function f=build_wk(folder)
% 生成完全独立的 SLX。无回调、启动脚本或 Motor Control Blockset 依赖。
src=fileparts(mfilename('fullpath'));
if nargin<1, folder=fullfile(fileparts(src),'rebuilt'); end
if ~isfolder(folder), mkdir(folder); end
m='WK3510_Bench'; f=fullfile(folder,[m '.slx']);
assert(~isfile(f)&&~bdIsLoaded(m),'请选择空目录并先关闭同名模型。');
load_system('simulink'); new_system(m);
done=onCleanup(@() close_system(m,0)); %#ok<NASGU>
set_param(m,'SolverType','Fixed-step','Solver','FixedStepDiscrete','FixedStep','dt',...
 'StopTime','3','ReturnWorkspaceOutputs','on','SaveTime','off','SaveOutput','off',...
 'SignalLogging','off','ZoomFactor','FitSystem','Location',[40 60 1490 895]);
p=wk_params(); ws=get_param(m,'ModelWorkspace'); ns=fieldnames(p);
for k=1:numel(ns), ws.assignin(ns{k},p.(ns{k})); end
green='[0.79 0.94 0.90]'; blue='[0.84 0.91 1.00]'; grey='[0.94 0.96 0.98]';
gold='[1 0.91 0.72]'; purple='[0.92 0.88 0.99]';
note(22,10,'WK3510   /   磁片版关节测功台      ·      默认 12 V     11 对极      /      假设 A',17);
note(24,52,'默认 3 秒    |    0 ~ 1 s 起转    |    1 s 加 0.80 N·m    |    2 s 改为 1.00 N·m    |    双击下方蓝色示波器查看曲线',11);
note(24,100,'工况与限值',12); note(299,100,'01   转速环',12);note(570,100,'02   电流环',12);
note(855,100,'03   电机与制动器',12);note(1220,100,'04   瞬时读数',12);
items={'Goal_rpm','goal';'Ratio','ratio';'Peak_cmd_A','Icmd';'Bus_V','bus';'Efficiency','eff'};
for k=1:5
 y=158+(k-1)*69;
 blk('Sources/Constant',items{k,1},[30 y 126 y+30],gold,'Value',items{k,2},'SampleTime','dt');
 if k>1
   keys={'Goal','N','Cap','Vdc','Eta'};
   send(items{k,1},keys{k},148,y+15,1);
 end
end
blk('Sources/Step','Load_1',[30 511 86 548],gold,'Time','1','Before','0','After','load1','SampleTime','dt');
blk('Sources/Step','Load_2',[30 588 86 625],gold,'Time','2','Before','0','After','load2-load1','SampleTime','dt');
blk('Math Operations/Sum','SumLoad',[132 543 162 585],grey,'Inputs','++','ShowName','off');
ln('Load_1/1','SumLoad/1');ln('Load_2/1','SumLoad/2');send('SumLoad','Load',183,564,1);
blk('Sources/Constant','Motor_data',[287 452 477 485],purple,'Value',...
 '[Rll_Ohm Lll_mH pairs KtPeak Jrotor Jdisc Joutput dt]','SampleTime','dt');
send('Motor_data','Par',499,468,1);
chart('wk_speed','Speed_PI',[303 142 440 342],green);
chart('wk_current','Current_PI',[613 141 737 321],green);
chart('wk_motor','Motor_and_brake',[870 145 1055 459],blue);
ln('Goal_rpm/1','Speed_PI/1');
take('N','Speed_PI',2);take('Cap','Speed_PI',3);take('X','Speed_PI',4);take('Par','Speed_PI',5);
ln('Speed_PI/1','Current_PI/1','iq_ref');
take('Vdc','Current_PI',2);take('X','Current_PI',3);take('Par','Current_PI',4);
ln('Current_PI/1','Motor_and_brake/1','vdq');
tags={'Load','N','Eta','Vdc','X','Par'};
for k=1:numel(tags),take(tags{k},'Motor_and_brake',k+1);end
blk('Discrete/Unit Delay','State',[1106 143 1151 177],grey,'SampleTime','dt','InitialCondition','[0;0;0]','ShowName','off');
ln('Motor_and_brake/1','State/1');send('State','X',1178,162,1);
send('Speed_PI','Ref',452,outy('Speed_PI',2),2);
send('Current_PI','Volt',750,outy('Current_PI',2),2);
tags={'RPM','Brake','Ipk','Idc','Te','Cu'};
mnames={'Output_rpm','Brake_Nm','Phase_peak_A','DC_est_A','Motor_Nm','Copper_W'};
for k=1:6
 y=outy('Motor_and_brake',k+1);
 send('Motor_and_brake',tags{k},1080,y,k+1);
 blk('Sinks/Display',mnames{k},[1240 y-13 1368 y+13],grey,'Format','short');
 take(tags{k},mnames{k},1);
end
note(297,407,'参数  /  双击紫色块查看表达式',10);
note(578,363,'目标转速    30 rpm        减速比    12∶1',11);
note(578,396,'效率    80%        指令上限    0.50 A',11);
note(578,429,'以上为默认设置，实际值见橙色块。',10);
note(290,524,'05   示波器   ·   左起为转速、制动转矩、电流、电压利用率',11);
scope('Speed_rpm',337,584,{'Ref','RPM'});
scope('Load_Nm',568,584,{'Load','Brake'});
scope('Currents_A',782,584,{'Ipk','Idc'});
scope('Voltage_pct',995,584,{'Volt'});
note(267,676,'目标 / 实际',10);note(506,676,'设定 / 实际',10);note(727,676,'相峰值 / 母线',10);note(945,676,'电压利用率 %',10);
keys={'Ref','RPM','Load','Brake','Ipk','Idc','Volt','Te','Cu','X'};
blk('Signal Routing/Mux','Pack',[1228 491 1233 692],grey,'Inputs','10','ShowName','off');
for k=1:numel(keys),take(keys{k},'Pack',k);end
blk('Sinks/To Workspace','Telemetry',[1260 573 1387 615],grey,'VariableName','wkLog','SaveFormat','Timeseries',...
 'MaxDataPoints','inf','Decimation','10');
ln('Pack/1','Telemetry/1');
note(25,713,'试一试    双击 Ratio 把 ratio 改为 13，再运行。对照最后一秒的转速与电压。橙色块可改，初始值见模型工作区。',11);
note(25,750,'Ipk 是相电流峰值包络，Idc 是理想母线电流。0.50 A 仅限制转矩电流指令。模型没有电源限流、温升、开关纹波或机械回差。',10);
note(25,780,'默认假设 A    相间电感暂按 1.9 mH；Kt 暂按 0.20 N·m/A 相峰值。仿真只作选型比较，不代表实机额定能力。',10);
set_param(m,'ZoomFactor','FitSystem');
save_system(m,f);
    function blk(lib,n,b,c,varargin)
        add_block(['simulink/' lib],[m '/' n],'Position',b,'FontSize',10,'BackgroundColor',c,varargin{:});
    end
    function chart(file,n,b,c)
        blk('User-Defined Functions/MATLAB Function',n,b,c);
        ch=find(sfroot,'-isa','Stateflow.EMChart','Path',[m '/' n]);
        ch.Script=fileread(fullfile(src,[file '.m']),'Encoding','UTF-8');
        set_param([m '/' n],'Position',b);
    end
    function ln(a,b,label)
        h=add_line(m,a,b,'autorouting','on');
        if nargin==3,set_param(h,'Name',label);end
    end
    function y=outy(n,i)
        ports=get_param([m '/' n],'PortHandles'); pos=get_param(ports.Outport(i),'Position');y=pos(2);
    end
    function send(n,t,x,y,i)
        nm=['Put_' t];
        blk('Signal Routing/Goto',nm,[x y-10 x+54 y+10],grey,'GotoTag',t,'ShowName','off');
        ln([n '/' num2str(i)],[nm '/1']);
    end
    function take(t,n,i)
        ports=get_param([m '/' n],'PortHandles'); pos=get_param(ports.Inport(i),'Position');
        xy=pos(1); yy=pos(2); nm=[n '_get_' t];
        gap=20;
        if yy>564 && xy<1150, gap=39; end
        blk('Signal Routing/From',nm,[xy-57-gap yy-10 xy-gap yy+10],grey,'GotoTag',t,'ShowName','off');
        ln([nm '/1'],[n '/' num2str(i)]);
    end
    function scope(n,x,y,tagsIn)
        blk('Sinks/Scope',n,[x y x+67 y+63],blue,'NumInputPorts',num2str(numel(tagsIn)));
        cfg=get_param([m '/' n],'ScopeConfiguration');
        cfg.ShowLegend=true;
        cfg.TimeSpan='3';

        for j=1:numel(tagsIn)
            take(tagsIn{j},n,j);
            portinfo=get_param([m '/' n],'PortHandles');
            set_param(get_param(portinfo.Inport(j),'Line'),'Name',tagsIn{j});
        end
    end
    function note(x,y,s,sz)
        a=Simulink.Annotation(m,s); a.FontSize=sz; a.ForegroundColor='[0.08 0.30 0.34]';a.Position=[x y];
    end
end
