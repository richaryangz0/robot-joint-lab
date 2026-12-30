#ifndef WK_CAPTURE_GUARD_H
#define WK_CAPTURE_GUARD_H
#include "joint_guard.h"
/* Optional R5C2 adapter. The platform must atomically take a sticky flag
 * snapshot, AND preserve any later edge for the next call. No GPIO effects.
 * Valid bits: WK_HW = nFAULT went low; WK_PERMIT = PERMIT went low.
 * The source of these flags is a separate, unqualified platform interface.
 * The enable output is a request; the caller cannot infer actual RUN_Q. */
WkOutput wk_guard_captured(WkState *s, const WkInput *sample, uint8_t captured);
#endif
