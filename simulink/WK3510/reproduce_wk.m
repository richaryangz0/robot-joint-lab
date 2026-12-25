% 可选复核入口。直接双击 WK3510_Bench.slx 即可运行默认模拟。
% 重建和批量验证时按“运行”，新文件将保存到独立的临时目录，原件保持不变。
function folder=reproduce_wk()
here=fileparts(mfilename('fullpath')); src=fullfile(here,'src');
initial=pwd; previousPath=path;
guard=onCleanup(@() restore(initial,previousPath)); %#ok<NASGU>
addpath(src);
folder=tempname; mkdir(folder); cd(folder);
f=build_wk(folder); dest=fullfile(folder,'results'); mkdir(dest);
wk_extra(dest); run_cases(f,dest); wk_compare(f,dest);
disp(folder)
end
function restore(initial,previousPath)
cd(initial); path(previousPath);
end
