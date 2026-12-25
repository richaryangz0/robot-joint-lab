function verify_r5
p=fileparts(mfilename('fullpath'));
prev=pwd; restore=onCleanup(@() cd(prev)); cd(p);
s=sim('WK3510_R5_Guard');
y=s.guard_trace;
disp('Checking saved model and compiled C output ...');
if isequal(size(y),[7 1 221]) || isequal(size(y),[7 221])
    y=reshape(y,7,[]).';
end
assert(isequal(size(y),[221 7]));
k=(0:220)';
run=(k>=10 & k<30)|(k>=75 & k<90)|(k>=130 & k<145)|(k>=185 & k<200);
fault=(k>=30 & k<60)+2*(k>=90 & k<115)+16*(k>=145 & k<170)+32*(k>=200);
assert(all(y(:,6)==run) && all(y(:,7)==fault));
assert(max(abs(y(:,5)-0.25*run))<1e-6);
assert(max(abs(y(:,1)+y(:,2)+y(:,3)))<1e-6);
assert(abs(y(31,3)+0.48)<0.001 && abs(y(91,4)-14)<0.005);
T=array2table([k/20 y],'VariableNames',{'ms','Iu_A','Iv_A','Iw_A','VM_V','Iq_A','ARM_request','Fault_bits'});
writetable(T,'R5_trace.csv');
f=figure('Visible','off','Color','white','Position',[20 20 1120 760]);
tiledlayout(4,1,'TileSpacing','compact','Padding','compact');
nexttile; stairs(k/20,y(:,1:3),'LineWidth',1.6); ylabel('A'); grid on; legend('U','V','W','Location','northeast','Orientation','horizontal');
title('WK3510    /    R5      |      20 kHz     ·     C firmware in Simulink     ·     synthetic inputs');
nexttile; stairs(k/20,y(:,4),'LineWidth',1.6); yline(13.2,'--'); ylabel('VM  (V)'); grid on;
nexttile; stairs(k/20,y(:,[5,6]),'LineWidth',1.6); ylabel('Iq (A)  /  ARM'); grid on; legend('Iq','ARM','Location','northeast','Orientation','horizontal'); ylim([-0.1 1.1]);
nexttile; [~,rank]=ismember(y(:,7),[0 1 2 16 32]);
stairs(k/20,rank-1,'LineWidth',1.6);ylim([-0.3 4.3]);yticks(0:4);
yticklabels({'Clear','1   Current','2   Bus','16   HW','32   Permit'});
ylabel('Fault'); xlabel('Time  (ms)'); grid on;
for ax=findall(f,'type','axes')', xlim(ax,[0 11]); end
exportgraphics(f,'R5_trace.png','Resolution',135);close(f);
disp('R5_PASS 221 samples including W overcurrent, bus, nFAULT and PERMIT')
end
