/* Stateless adapter. The delay block owns the entire firmware state. */
#include "mex.h"
#include "joint_guard.h"
#include <math.h>
#ifdef __GNUC__
__declspec(dllexport)
#endif
void mexFunction(int nlhs, mxArray **plhs, int nrhs, const mxArray **prhs) {
    if (nlhs != 1 || nrhs != 1 || !mxIsDouble(prhs[0]) || mxIsComplex(prhs[0]) ||
        mxIsSparse(prhs[0]) || mxGetNumberOfElements(prhs[0]) != 15)
        mexErrMsgIdAndTxt("wk5:shape","Expected a real dense vector of 15 doubles.");
    const double *x = mxGetPr(prhs[0]);
    for (int i=0;i<15;i++) {
        if (i==3 || i==4) continue;
        double top=i<3 ? 65535.0 : i==10 ? 255.0 : 1.0;
        if (!isfinite(x[i]) || x[i]<0 || x[i]>top || (double)(uint16_t)x[i] != x[i])
            mexErrMsgIdAndTxt("wk5:range","Invalid ADC code, state or flag.");
    }
    WkInput u={(uint16_t)x[0],(uint16_t)x[1],(uint16_t)x[2],(float)x[3],(float)x[4],
        (uint8_t)x[5],(uint8_t)x[6],(uint8_t)x[7],(uint8_t)x[8],(uint8_t)x[9]};
    WkState z={(uint8_t)x[10],(uint8_t)x[11],(uint8_t)x[12],(uint8_t)x[13],(uint8_t)x[14]};
    WkOutput o=wk_guard(&z,&u);
    plhs[0]=mxCreateDoubleMatrix(12,1,mxREAL);
    double *y=mxGetPr(plhs[0]);
    y[0]=o.iu; y[1]=o.iv; y[2]=o.iw; y[3]=o.vm; y[4]=o.iq_limited;
    y[5]=o.arm_request; y[6]=o.faults; y[7]=z.latched; y[8]=z.armed;
    y[9]=z.prev_arm; y[10]=z.prev_reset; y[11]=z.ready;
}
