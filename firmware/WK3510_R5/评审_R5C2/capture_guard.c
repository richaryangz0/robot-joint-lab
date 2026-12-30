#include "capture_guard.h"
WkOutput wk_guard_captured(WkState *s, const WkInput *sample, uint8_t captured) {
    WkInput u = *sample;
    if (captured & (uint8_t)~(WK_HW | WK_PERMIT)) u.fresh = 0;
    if (captured & WK_HW) u.fault_n = 0;
    if (captured & WK_PERMIT) u.permit = 0;
    /* A pending edge also prohibits clearing a fault in this call. */
    return wk_guard(s, &u);
}
