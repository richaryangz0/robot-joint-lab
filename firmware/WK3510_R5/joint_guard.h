#ifndef WK_JOINT_GUARD_H
#define WK_JOINT_GUARD_H
#include <stdint.h>
enum { WK_OC=1, WK_BUS=2, WK_SPEED=4, WK_DATA=8, WK_HW=16, WK_PERMIT=32 };
typedef struct {
    uint16_t adc_u, adc_v, adc_bus;             /* PA0, PA1, PA2, 12 bit */
    float rpm, iq_request;                      /* motor shaft rpm, A peak */
    uint8_t permit, fault_n, fresh, arm, reset; /* sampled levels or commands */
} WkInput;
typedef struct {
    uint8_t latched, armed, prev_arm, prev_reset, ready;
} WkState;
typedef struct {
    float iu, iv, iw, vm, iq_limited;
    uint8_t arm_request, faults;
} WkOutput;
/* Initialize state to zero. No register or GPIO side effects. */
WkOutput wk_guard(WkState *state, const WkInput *u);
#endif
