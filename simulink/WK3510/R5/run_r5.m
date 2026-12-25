function run_r5
p=fileparts(mfilename('fullpath'));
prev=pwd; restore=onCleanup(@() cd(prev)); cd(p);
model='WK3510_R5_Guard';
a=wk5_guard_mex([2048;2048;1619;0;0;1;1;1;0;0;zeros(5,1)]);
assert(a(12)==1 && a(7)==0);
disp('MEX_OK')
if bdIsLoaded(model)
    assert(strcmp(get_param(model,'Dirty'),'off'),'Save user changes first.');
    close_system(model,0);
end
load_system('simulink');
new_system(model);
set_param(model,'Solver','FixedStepDiscrete','SolverType','Fixed-step','FixedStep','0.00005',...
    'StopTime','0.011','ReturnWorkspaceOutputs','on','Location',[100 120 1220 715],...
    'InitFcn','addpath(fileparts(get_param(bdroot,''FileName'')));');
b=@(lib,name,pos) add_block(['simulink/' lib],[model '/' name],'Position',pos);
wire=@(f,t) add_line(model,f,t,'autorouting','on');
b('Sources/Digital Clock','Time',[35 185 90 215]);
set_param([model '/Time'],'SampleTime','0.00005');
func(model,'Test inputs',[140 153 290 247],fileread('stimulus.m'));
src=strjoin({'function [signals,state] = guard(u,z)',...
    'coder.extrinsic(''wk5_guard_mex'');',...
    'v=zeros(12,1);',...
    'v=wk5_guard_mex([u(:);z(:)]);',...
    'signals=v(1:7);',...
    'state=v(8:12);',...
    'end'},newline);
func(model,'C firmware',[410 148 585 252],src);
b('Discrete/Unit Delay','State',[424 352 552 397]);
set_param([model '/State'],'Orientation','left','SampleTime','0.00005','InitialCondition','zeros(5,1)');
b('Sinks/To Workspace','Trace',[769 106 915 140]);
set_param([model '/Trace'],'VariableName','guard_trace','SaveFormat','Array','MaxDataPoints','inf');
b('Signal Routing/Demux','Outputs',[690 180 697 390]);
set_param([model '/Outputs'],'Outputs','7');
b('Sinks/Scope','Scope',[882 180 938 390]);
set_param([model '/Scope'],'NumInputPorts','7');
wire('Time/1','Test inputs/1');wire('Test inputs/1','C firmware/1');
wire('State/1','C firmware/2');wire('C firmware/2','State/1');
wire('C firmware/1','Trace/1');wire('C firmware/1','Outputs/1');
labels={'Iu_A','Iv_A','Iw_A','VM_V','Iq_cmd_A','ARM_req','Fault_bits'};
for n=1:7
    ln=wire(['Outputs/' num2str(n)],['Scope/' num2str(n)]);
    set_param(ln,'Name',labels{n});
end
note(model,[34 25],'WK3510   /   R5      三相电流与故障锁存     ·     20 kHz 软件在环',16);
note(model,[35 68],'输入为合成 ADC 与许可状态。C 固件每 50 微秒运行一次，右侧 Scope 查看波形。',11);
note(model,[34 464],'1.50 ms    W 相过流          4.50 ms    母线过压          7.25 ms    硬件故障          10.00 ms    撤销许可',11);
note(model,[34 503],'断开输出后须先撤销 ARM，再单独复位，最后重新请求。模型不产生 PWM，也不连接实物。',10);
set_param(model,'ZoomFactor','FitSystem');
save_system(model,fullfile(p,[model '.slx']));
verify_r5;
close_system(model,0);
end
function func(m,n,pos,body)
add_block('simulink/User-Defined Functions/MATLAB Function',[m '/' n],'Position',pos);
chart=find(sfroot,'-isa','Stateflow.EMChart','Path',[m '/' n]);
chart.Script=body;
end
function note(m,xy,t,sz)
a=Simulink.Annotation(m,t); a.Position=xy; a.FontSize=sz; a.ForegroundColor='blue';
end

