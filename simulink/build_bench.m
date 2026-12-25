function file = build_bench(outputDir)
% 从源码生成独立的 Simulink 文件。用新文件夹重建，保留手动修改。
src = fileparts(mfilename('fullpath'));
if nargin == 0, outputDir = fullfile(src,'built'); end
if ~isfolder(outputDir), mkdir(outputDir); end
m = 'JointBench';
file = fullfile(outputDir,[m '.slx']);
assert(~isfile(file),'已有 JointBench.slx，请换一个空的输出文件夹。');
assert(~bdIsLoaded(m),'请先保存并关闭已打开的 JointBench。');
load_system('simulink');
new_system(m);
cleanup = onCleanup(@() close_system(m,0)); %#ok<NASGU>
set_param(m,'SolverType','Fixed-step','Solver','FixedStepDiscrete', ...
    'FixedStep','dt','StopTime','3','ReturnWorkspaceOutputs','on', ...
    'SaveTime','off','SaveOutput','off','SignalLogging','off', ...
    'ZoomFactor','FitSystem','Location',[60 70 1440 850]);
% 所有参数保存在 SLX 模型工作区，不依赖 base workspace 或启动脚本。
ws = get_param(m,'ModelWorkspace');
params = struct('R',2,'L',0.002,'pairs',2,'psi',0.020,'Jm',1e-5, ...
    'Jo',1e-3,'eta',0.8,'B',2e-6,'dt',1e-4);
fields=fieldnames(params);
for k=1:numel(fields)
    ws.assignin(fields{k},params.(fields{k}));
end
teal='[0.81 0.94 0.91]'; amber='[1 0.92 0.76]';
blue='[0.85 0.92 0.99]'; grey='[0.93 0.95 0.96]';
note(28,12,'关节测功台    /    01    带载稳速试验',17);
note(28,52,'双击橙色块修改设定。点击运行，再双击右侧示波器查看曲线。默认第 1 秒加载，仿真 3 秒。',11);
note(28,85,'输入与限值',12);
note(312,85,'01   转速控制',12);
note(580,85,'02   电流控制与电压限制',12);
note(858,85,'03   电机、减速器与制动器',12);
note(1195,85,'04   输出读数',12);
% Constant blocks have explicit sample times so even an isolated input is discrete.
constant('Target_rpm','30',[35 130 121 163],amber);
constant('Ratio','45',[35 208 121 241],amber);
constant('Limit_A','0.50',[35 286 121 319],amber);
constant('Bus_V','12',[35 365 121 398],amber);
block('Sources/Step','Brake_Nm',[35 443 121 476],amber, ...
    'Time','1','Before','0','After','1','SampleTime','dt');
constant('Parameters','[R L pairs psi Jm Jo eta B dt]',[30 528 249 565],grey);
send('Ratio','N',149,224);
send('Bus_V','Vdc',149,381);
send('Brake_Nm','Load',149,459);
send('Parameters','P',274,546);
chart('speed_loop','Speed_PI',[319 128 485 368],teal);
chart('current_loop','Current_PI',[599 134 762 326],teal);
chart('motor_bench','PMSM_Bench',[876 128 1052 368],blue);
connect('Target_rpm/1','Speed_PI/1');
take('N','Speed_PI',2);
connect('Limit_A/1','Speed_PI/3');
take('X','Speed_PI',4); take('P','Speed_PI',5);
connect('Speed_PI/1','Current_PI/1','iq_ref');
take('Vdc','Current_PI',2); take('X','Current_PI',3); take('P','Current_PI',4);
connect('Current_PI/1','PMSM_Bench/1','vdq');
take('Load','PMSM_Bench',2); take('N','PMSM_Bench',3);
take('X','PMSM_Bench',4); take('P','PMSM_Bench',5);
block('Discrete/Unit Delay','State',[1100 128 1148 174],grey, ...
    'SampleTime','dt','InitialCondition','[0;0;0]');
connect('PMSM_Bench/1','State/1');
send('State','X',1170,151);
send('Speed_PI','Ref',505,outY('Speed_PI',2),2);
send('Current_PI','U',783,outY('Current_PI',2),2);
labels={'RPM','Torque','Current','Power'};
names={'Speed_rpm','Actual_brake_Nm','Current_A','Motor_W'};
for i=1:4
    y=outY('PMSM_Bench',i+1);
    send('PMSM_Bench',labels{i},1071,y,i+1);
    block('Sinks/Display',names{i},[1200 y-13 1325 y+13],grey,'Format','short');
    connect(['PMSM_Bench/' num2str(i+1)],[names{i} '/1']);
end
note(443,413,'05   示波器与数据',12);
scope('Speed_trace',504,468,{'Ref','RPM'});
scope('Current_trace',729,468,{'Current'});
scope('Voltage_usage',961,468,{'U'});
block('Signal Routing/Mux','LogSignals',[1196 434 1201 634],grey,'Inputs','7','ShowName','off');
keys={'Ref','RPM','Torque','Current','U','Power','X'};
for i=1:numel(keys), take(keys{i},'LogSignals',i); end
block('Sinks/To Workspace','Log',[1224 512 1336 556],grey, ...
    'VariableName','bench','SaveFormat','Timeseries','MaxDataPoints','inf','Decimation','1');
connect('LogSignals/1','Log/1');
note(28,614,'建议先改 Ratio：30 / 45 / 50。比较速度曲线和制动转矩，注意触及电流或电压上限的时刻。',11);
note(28,649,'X = [id, iq, 电机角速度]     U = 电压利用率（1 为满幅）     Motor_W 为电机端有功功率，未计驱动损耗。',10);
note(28,679,'仅作参数筛选    ·    理想位置反馈、平均电压、刚性传动    ·    不含开关、回差、温升与硬件保护',10);
set_param(m,'ZoomFactor','FitSystem');
save_system(m,file);
    function block(path,name,position,color,varargin)
        add_block(['simulink/' path],[m '/' name],'Position',position, ...
            'BackgroundColor',color,'FontSize',10,varargin{:});
    end
    function constant(name,val,position,color)
        block('Sources/Constant',name,position,color,'Value',val,'SampleTime','dt');
    end
    function chart(source,name,position,color)
        block('User-Defined Functions/MATLAB Function',name,position,color);
        ch = find(sfroot,'-isa','Stateflow.EMChart','Path',[m '/' name]);
        ch.Script=fileread(fullfile(src,[source '.m']),'Encoding','UTF-8');
        set_param([m '/' name],'Position',position);
    end
    function connect(a,b,label)
        h=add_line(m,a,b,'autorouting','on');
        if nargin>2, set_param(h,'Name',label); end
    end
    function y=outY(name,port)
        ph=get_param([m '/' name],'PortHandles');
        pos=get_param(ph.Outport(port),'Position');
        y=pos(2);
    end
    function send(source,key,x,y,idx)
        if nargin<5, idx=1; end
        name=['Send_' key];
        block('Signal Routing/Goto',name,[x y-10 x+50 y+10],grey, ...
            'GotoTag',key,'ShowName','off');
        connect([source '/' num2str(idx)],[name '/1']);
    end
    function take(key,dest,port)
        ph=get_param([m '/' dest],'PortHandles');
        pos=get_param(ph.Inport(port),'Position');
        x=pos(1); y=pos(2);
        name=[dest '_read_' key];
        block('Signal Routing/From',name,[x-81 y-10 x-21 y+10],grey, ...
            'GotoTag',key,'ShowName','off');
        connect([name '/1'],[dest '/' num2str(port)]);
    end
    function scope(name,x,y,signals)
        block('Sinks/Scope',name,[x y x+68 y+68],blue,'NumInputPorts',num2str(numel(signals)));
        for j=1:numel(signals), take(signals{j},name,j); end
    end
    function note(x,y,label,sizePt)
        a=Simulink.Annotation(m,label);
        a.FontSize=sizePt;
        a.ForegroundColor='[0.07 0.30 0.32]';
        a.Position=[x y];
    end
end
