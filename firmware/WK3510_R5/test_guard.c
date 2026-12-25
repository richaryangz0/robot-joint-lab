#include "joint_guard.h"
#include <assert.h>
#include <stdio.h>
#include <math.h>
static unsigned checks;
#define CHECK(a) do {assert(a);checks++;} while(0)
static WkInput normal(void) {
    WkInput u={2048,2047,1619,200,0.4f,1,1,1,0,0};
    return u;
}
static void injection(WkInput f,uint8_t fault){
    WkInput u=normal();
    WkState s={0};
    WkOutput y=wk_guard(&s,&u);
    CHECK(!y.arm_request && !y.faults);
    u.arm=1;
    y=wk_guard(&s,&u);
    CHECK(y.arm_request && y.iq_limited==0.25f);
    f.arm=1;
    y=wk_guard(&s,&f);
    CHECK(!y.arm_request && !y.iq_limited && y.faults==fault);
    y=wk_guard(&s,&u);
    CHECK(!y.arm_request && y.faults==fault);
    u.reset=1;
    CHECK(wk_guard(&s,&u).faults==fault);
    u.arm=0;
    CHECK(wk_guard(&s,&u).faults==fault);
    u.reset=0;wk_guard(&s,&u);
    u.reset=1;
    CHECK(!wk_guard(&s,&u).faults);
    u.arm=1;u.reset=0;
    CHECK(!wk_guard(&s,&u).arm_request);
    u.arm=0;wk_guard(&s,&u);
    u.arm=1;u.iq_request=-1.0f;
    CHECK(wk_guard(&s,&u).iq_limited==-0.25f);
}
int main(void) {
    WkState s={0}; WkInput f=normal(); f.arm=1;
    CHECK(!wk_guard(&s,&f).arm_request);
    CHECK(!wk_guard(&s,&f).arm_request);
    f=normal(); f.adc_u=3500;injection(f,WK_OC);
    f=normal(); f.adc_u=595;injection(f,WK_OC);
    f=normal(); f.adc_v=3500;injection(f,WK_OC);
    f=normal(); f.adc_v=595;injection(f,WK_OC);
    f=normal(); f.adc_u=f.adc_v=2790;injection(f,WK_OC);
    f=normal(); f.adc_u=f.adc_v=1305;injection(f,WK_OC);
    f=normal(); f.adc_bus=1800;injection(f,WK_BUS);
    f=normal(); f.adc_bus=1350;injection(f,WK_BUS);
    f=normal(); f.rpm=330;injection(f,WK_SPEED);
    f=normal(); f.rpm=-330;injection(f,WK_SPEED);
    f=normal(); f.rpm=NAN;injection(f,WK_DATA);
    f=normal(); f.iq_request=INFINITY;injection(f,WK_DATA);
    f=normal(); f.permit=0;injection(f,WK_PERMIT);
    f=normal(); f.fault_n=0;injection(f,WK_HW);
    f=normal(); f.fresh=0;injection(f,WK_DATA);
    f=normal(); f.adc_u=4096;injection(f,WK_DATA|WK_OC);
    f=normal(); f.permit=0;f.fault_n=0;injection(f,WK_HW|WK_PERMIT);
    printf("Guard PASS %u checks, 17 injections\n",checks);
    return 0;
}
