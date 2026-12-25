function build_mex
% Rebuild with a MATLAB-supported C compiler configured by mex -setup C.
p = fileparts(mfilename('fullpath'));
src = fullfile(p,'..','..','..','firmware','WK3510_R5');
mex('-R2017b',['-I' src],fullfile(p,'wk5_guard_mex.c'),fullfile(src,'joint_guard.c'),'-outdir',p);
end
