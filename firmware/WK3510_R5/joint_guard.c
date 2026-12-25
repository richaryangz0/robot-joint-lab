#include "joint_guard.h"
#include <math.h>

/* Draft for 20 kHz. Calibration, timeouts, reset/permission qualification
   and the actual power-stage state machine belong to the platform layer. */
static float current(uint16_t raw) {
    return ((float)raw - 2047.5f) * (3.3f / (4095.0f * 2.5f));
}
WkOutput wk_guard(WkState *s, const WkInput *u) {
    WkOutput o = {0};
    uint8_t bad = 0;
    const uint8_t arm_edge = u->arm == 1 && !s->prev_arm;
    const uint8_t clear_edge = u->reset == 1 && !s->prev_reset;
    o.iu = current(u->adc_u);
    o.iv = current(u->adc_v);
    o.iw = -o.iu - o.iv;
    o.vm = (float)u->adc_bus * (3.3f * 9.2f / 4095.0f);
    if (u->fresh != 1 || u->adc_u > 4095 || u->adc_v > 4095 ||
        u->adc_bus > 4095 || !isfinite(u->rpm) || !isfinite(u->iq_request)
        || u->arm > 1 || u->reset > 1) bad |= WK_DATA;
    if (fabsf(o.iu) >= 0.45f || fabsf(o.iv) >= 0.45f || fabsf(o.iw) >= 0.45f) bad |= WK_OC;
    if (o.vm < 10.5f || o.vm > 13.2f) bad |= WK_BUS;
    if (fabsf(u->rpm) >= 330.0f) bad |= WK_SPEED;
    if (u->fault_n != 1) bad |= WK_HW;
    if (u->permit != 1) bad |= WK_PERMIT;
    s->latched |= bad;
    /* On boot a held ARM is ignored. Reset and arm require separate edges. */
    if (!u->arm && !bad && clear_edge) s->latched = 0;
    if (s->latched || u->reset || !u->arm) s->armed = 0;
    else if (s->ready && arm_edge) s->armed = 1;
    s->ready = !u->arm && !u->reset && !s->latched;
    s->prev_arm = u->arm;
    s->prev_reset = u->reset;
    o.faults = s->latched;
    o.arm_request = s->armed;
    if (s->armed) {
        float iq = u->iq_request;
        o.iq_limited = iq > 0.25f ? 0.25f : iq < -0.25f ? -0.25f : iq;
    }
    return o;
}
