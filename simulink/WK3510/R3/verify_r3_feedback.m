function verify_r3_feedback
% Verify a saved board binding and compare wrapped angles, without build or deployment.
here=fileparts(mfilename('fullpath')); prev=pwd;cd(here);c=onCleanup(@()cd(prev));
m='WK3510_R3_Feedback';
assert(~bdIsLoaded(m),'Close the model before running the independent check.')
load_system(fullfile(here,[m '.slx']));stop=onCleanup(@()close_system(m,0));
proj=stm32cube.utils.getSTM32CubeMXProject(m);
assert(isfile(proj));obj=stm32cube.iocParser(proj);mc=obj.getMicrocontrollerInfo;
d=get_param(m,'CoderTargetData');
assert(strcmp(get_param(m,'HardwareBoard'),'STM32G4xx Based'))
assert(strcmp(mc.CPN,'STM32G431CBT6') && strcmp(mc.Package,'LQFP48'))
assert(strcmp(obj.DeviceId,d.STM32CubeMX.DeviceId)&&strcmp(obj.Family,d.STM32CubeMX.Family))
assert(d.Clocking.cpuClockRateMHz==144 && obj.getSystemClockInformation()==144)
assert(strcmp(obj.getSTM32CubeFirmware(),'STM32Cube_FW_G4_V1.6.0'))
assert(strcmp(mc.Pin28,'PB0') && strcmp(mc.Pin29,'PB7'));disp(proj);disp(mc.CPN);disp(d.Clocking.cpuClockRateMHz);
[repo,ver]=stm32cube.hwsetup.stm32Tools.getSTM32CubeFirmwarePackageDetails('G4');
disp(repo);disp(ver);
assert(strcmp(ver,'1.6.0')&&isfile(fullfile(repo,'Drivers','STM32G4xx_HAL_Driver','Inc','stm32g4xx_ll_spi.h')))
for row=[30 0.12; -30 -0.12; 30 0; 0 0]'
 rpm=row(1);bias=row(2);
 test=Simulink.SimulationInput(m);
 test=test.setBlockParameter([m '/output_rpm'],'Value',num2str(rpm));
 test=test.setBlockParameter([m '/test_offset_deg'],'Value',num2str(bias));
 result=sim(test); t=result.tout(:);
 e=result.error_deg(:)-bias*(t>=.19999999);
 bound=(360/16384)*(1+1/12)+1e-7;
 assert(numel(t)==8001 && max(abs(e))<=bound)
 assert(max(abs(result.motor_travel_deg(:)-12*6*rpm*t))<360/16384+1e-7)
 assert(all(result.elec_deg(:)>=0 & result.elec_deg(:)<360));
 assert(all(result.output_deg(:)>=0 & result.output_deg(:)<360));
 fprintf('%+g rpm, step %+.3f deg, peak residual vs injected %.6f deg, limit %.6f deg\n',rpm,bias,max(abs(e)),bound);
end
disp('Offline R3 feedback PASS. No CubeMX code generation, no probe, no measured data.')
end
