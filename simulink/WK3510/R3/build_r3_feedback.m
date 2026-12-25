function build_r3_feedback
% Run only in an empty model location. Offline signals, no peripherals connected.
here=fileparts(mfilename('fullpath'));
previous=pwd; cd(here); cleanup=onCleanup(@()cd(previous));
mdl='WK3510_R3_Feedback'; f=fullfile(here,[mdl '.slx']);
assert(~isfile(f)&&~bdIsLoaded(mdl),'Keep the existing model. Rebuild in a separate folder.')
mx='WK3510_R3.ioc'; obj=stm32cube.iocParser(fullfile(here,mx));
info=obj.getMicrocontrollerInfo(); assert(strcmp(info.CPN,'STM32G431CBT6'));
clk=obj.getSystemClockInformation(); assert(clk==144)
new_system(mdl); set_param(mdl,'SystemTargetFile','ert.tlc','HardwareBoard','STM32G4xx Based',...
 'Solver','FixedStepDiscrete','FixedStep','50e-6','StopTime','0.4','ReturnWorkspaceOutputs','on','SignalLogging','off');
d=get_param(mdl,'CoderTargetData');
d.STM32CubeMX.ProjectFile=mx; d.STM32CubeMX.DeviceId=obj.DeviceId; d.STM32CubeMX.Family=obj.Family;
d.Clocking.cpuClockRateMHz=clk; set_param(mdl,'CoderTargetData',d);
a=@(b,n,p) add_block(['simulink/' b],[mdl '/' n],'Position',p);
a('Sources/Digital Clock','t_s',[25 74 92 106]);set_param([mdl '/t_s'],'SampleTime','50e-6');
a('Sources/Constant','ratio',[25 156 92 184]);set_param([mdl '/ratio'],'Value','12');
a('Sources/Constant','output_rpm',[25 236 92 264]);set_param([mdl '/output_rpm'],'Value','30');
a('Sources/Constant','test_offset_deg',[25 316 92 344]);set_param([mdl '/test_offset_deg'],'Value','0.12');
rt=sfroot;
a('User-Defined Functions/MATLAB Function','Synthetic_samples',[189 50 370 370]);
c=rt.find('-isa','Stateflow.EMChart','Path',[mdl '/Synthetic_samples']);
c.Script=char(join([
 "function [motor,out,fresh] = samples(t,N,rpm,bias)"
 "% Calibrated 14-bit angle codes, no SPI transport or real actuator."
 "k=round(t/50e-6); fresh=mod(k,20)==0;"
 "rev=rpm*t/60; ts=floor(k/20)*0.001;"
 "motor=mod(round(16384*(0.97+N*rev)),16384);"
 "out=mod(round(16384*(0.98+rpm*ts/60+bias*(ts>=0.2)/360)),16384);"
 "end"],newline));
a('User-Defined Functions/MATLAB Function','Compare_angles',[490 50 688 370]);
c=rt.find('-isa','Stateflow.EMChart','Path',[mdl '/Compare_angles']);
c.Script=char(join([
 "function [elec,travel,outAngle,delta] = compare(motor,out,fresh,N)"
 "% Angles in degrees. Difference is relative to the first matched sample."
 "persistent prev accum out0 held"
 "if isempty(prev)"
 " prev=motor; accum=0; out0=out; held=0;"
 "end"
 "step=mod(motor-prev+8192,16384)-8192;"
 "accum=accum+step; prev=motor;"
 "travel=accum*(360/16384);"
 "elec=mod(11*motor,16384)*(360/16384);"
 "outAngle=out*(360/16384);"
 "if fresh"
 " held=mod((out-out0)*(360/16384)-travel/N+180,360)-180;"
 "end"
 "delta=held;"
 "end"],newline));
wire=@(s,t) add_line(mdl,s,t,'autorouting','on');
names={'t_s','ratio','output_rpm','test_offset_deg'};
for i=1:4,wire([names{i} '/1'],sprintf('Synthetic_samples/%d',i));end
for i=1:3,wire(sprintf('Synthetic_samples/%d',i),sprintf('Compare_angles/%d',i));end
wire('ratio/1','Compare_angles/4');
outs={'elec_deg','motor_travel_deg','output_deg','error_deg'};
for i=1:4
 y=74+80*(i-1);n=outs{i};
 a('Sinks/Display',n,[749 y 862 y+32]);
 a('Sinks/To Workspace',['log_' n],[951 y 1055 y+28]);
 set_param([mdl '/log_' n],'VariableName',n,'SaveFormat','Array')
 src=sprintf('Compare_angles/%d',i);wire(src,[n '/1']);wire(src,['log_' n '/1']);
end
a('Sinks/Scope','Error_vs_time',[752 432 811 478]);wire('Compare_angles/4','Error_vs_time/1');
an=Simulink.Annotation(mdl,'R3   |   WK3510   /   双编码器反馈     ·     仅离线合成角码     ·     无电机输出');
an.Position=[26 8]; an.FontSize=13;an.FontWeight='bold';
an=Simulink.Annotation(mdl,'电机角每 50 μs 更新，输出角每 1 ms 更新。只在同一时刻比较两个读数。');
an.Position=[25 444];an.FontSize=11;
set_param(mdl,'ZoomFactor','FitSystem');save_system(mdl,f);close_system(mdl,0);
verify_r3_feedback;
end
