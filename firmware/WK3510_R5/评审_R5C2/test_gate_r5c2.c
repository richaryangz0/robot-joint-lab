/* WK3510 R5C2: host-only, settled logic, no registers or real time.
 * U5: TI SN74LVC1G97 table 7-1, C=nFAULT, B=0, A=PERMIT.
 * U19: non-inverting Schmitt buffer. U18: 1G74, nPRE=D=1.
 * U6: 1G08. BR_EN is the net at the three EN pins, not motor torque.
 * Events that release nCLR while CLK rises have unspecified order. They are
 * deliberately kept outside the pass count. Test both orders separately.
 */
#include "capture_guard.h"
#include <assert.h>
#include <stdio.h>

#ifdef NDEBUG
#error Assertions must remain active in this host test
#endif

typedef struct { unsigned q, clock, clear_ok, en; } Gate;
static unsigned checks;
#define REQUIRE(x) do { assert(x); ++checks; } while(0)

static unsigned u5(unsigned permit, unsigned nf) {
    /* With B strapped low, the selected input is B when C=0, A when C=1. */
    return nf ? permit : 0u;
}
static Gate settle(Gate before, unsigned arm, unsigned permit, unsigned nf) {
    Gate after = before;
    after.clear_ok = u5(permit,nf);
    after.clock = arm;
    if (!after.clear_ok) after.q = 0;
    else if (after.clock && !before.clock) after.q = 1;
    after.en = after.q && after.clock;
    return after;
}
static void transitions(void) {
    unsigned n = 0, skipped = 0;
    for (unsigned key=0; key<64; ++key) {
        unsigned q=key&1u, clk=(key>>1)&1u, ok=(key>>2)&1u;
        unsigned arm=(key>>3)&1u, permit=(key>>4)&1u, nf=key>>5;
        Gate old={q,clk,ok,q&&clk};
        if (q && !ok) continue; /* impossible settled pair after effective CLR */
        if (!ok && permit && nf && !clk && arm) { ++skipped; continue; }
        Gate g=settle(old,arm,permit,nf);
        ++n;
        REQUIRE(g.clear_ok==(permit&&nf));
        REQUIRE(!g.en || (arm && nf && permit));
        if (!permit || !nf) REQUIRE(!g.q && !g.en);
        else if (!clk && arm) REQUIRE(g.q && g.en);
        else REQUIRE(g.q==q);
        REQUIRE(g.en==(arm && g.q));
    }
    REQUIRE(n==47 && skipped==1);
    fprintf(stderr,"Settled transitions %u, excluded release/clock coincidence %u\n",n,skipped);
}
static void race(void) {
    Gate a={0};
    Gate clk_first=settle(settle(a,1,0,1),1,1,1);
    Gate clr_first=settle(settle(a,0,1,1),1,1,1);
    REQUIRE(!clk_first.en);
    REQUIRE(clr_first.en);
    /* Before a known clear, the powered-up Q cannot be assumed low. */
    Gate unknown0={0,1,1,0},unknown1={1,1,1,1};
    REQUIRE(!settle(unknown0,1,1,1).en && settle(unknown1,1,1,1).en);
    for (unsigned q=0;q<2;++q) {
        Gate g={q,0,1,0};
        REQUIRE(!settle(g,0,1,1).en);
        REQUIRE(!settle(g,0,0,1).q);
    }
}
static unsigned step, use_events, reported_pending;
static void report(unsigned kind, const char *what, unsigned sampled, WkInput u, WkOutput o, Gate g) {
    printf("%s,%u,%s,%u,%s,%u,%u,%u,%u,%u,%u,%u,%u,%u,%u\n",
        use_events?"captured":"sampled_only",reported_pending,kind?"PERMIT":"nFAULT",step++,what,sampled,(unsigned)u.arm,
        (unsigned)u.reset,(unsigned)u.permit,(unsigned)u.fault_n,
        (unsigned)o.faults,(unsigned)o.arm_request,g.clear_ok,g.q,g.en);
}
static void scenario(unsigned kind) {
    step=0;
    WkState state={0};
    WkInput u={2048,2047,1619,200,0.20f,1,1,1,1,0};
    WkOutput o={0}; Gate g={0};
    unsigned char *line=kind ? &u.permit : &u.fault_n;
    uint8_t pending=0;
    unsigned mask=kind ? WK_PERMIT : WK_HW;
#define EVENT(label,sample) do { \
        if (use_events && !sample && !*line) pending |= (uint8_t)mask; \
        reported_pending=pending; \
        if (sample) { \
            o=use_events ? wk_guard_captured(&state,&u,pending) : wk_guard(&state,&u); \
            pending=0; \
        } \
        g=settle(g,o.arm_request,u.permit,u.fault_n); \
        report(kind,label,sample,u,o,g); \
    } while(0)
    EVENT("boot_request_held",1); REQUIRE(!o.arm_request && !g.en);
    u.arm=0; EVENT("idle",1); REQUIRE(!g.en);
    u.arm=1; EVENT("start",1); REQUIRE(o.arm_request && g.en);
    *line=0; EVENT("between_ticks_trip",0); REQUIRE(!g.q && !g.en && o.arm_request);
    *line=1; EVENT("between_ticks_recover",0); REQUIRE(!g.en && o.arm_request);
    EVENT("sample_after_missed_pulse",1); REQUIRE(!g.en && o.arm_request==!use_events && o.faults==(use_events?mask:0u));
    u.arm=0; EVENT("lower_after_pulse",1); REQUIRE(!g.en && !o.arm_request);
    u.arm=1; EVENT("new_request_after_pulse",1); REQUIRE(g.en==!use_events && o.faults==(use_events?mask:0u));
    /* For the captured case prove a separate reset and re-arm cycle. */
    if (use_events) {
        u.arm=0; u.reset=1; EVENT("pulse_clear",1); REQUIRE(!g.en && !o.faults);
        u.reset=0; EVENT("pulse_neutral",1); REQUIRE(!g.en);
        u.arm=1; EVENT("pulse_reauthorize",1); REQUIRE(g.en && !o.faults);
    }
    *line=0; EVENT("sampled_trip",1); REQUIRE(!g.en && !o.arm_request && o.faults==mask);
    *line=1; EVENT("recover_held",1); REQUIRE(!g.en && o.faults==mask);
    u.reset=1; EVENT("reset_with_arm",1); REQUIRE(!g.en && o.faults==mask);
    u.arm=0; EVENT("reset_still_held",1); REQUIRE(!g.en && o.faults==mask);
    u.reset=0; EVENT("release",1); REQUIRE(!g.en && o.faults==mask);
    u.reset=1; EVENT("clear_separate_edge",1); REQUIRE(!g.en && !o.faults);
    u.reset=0; EVENT("neutral",1); REQUIRE(!g.en);
    u.arm=1; EVENT("reauthorize",1); REQUIRE(g.en && o.arm_request);
    u.arm=0; EVENT("disarm",1); REQUIRE(!g.en && g.q);
    *line=0; EVENT("final_clear",0); REQUIRE(!g.q && !g.en);
#undef EVENT
}
int main(void) {
    transitions();
    race();
    puts("strategy,pending_at_event,line,event,action,sampled,arm_cmd,reset_cmd,permit,fault_n,sw_faults,PB1,CLEAR_OK,RUN_Q,BR_EN");
    scenario(0);scenario(1);
    use_events=1;
    scenario(0);scenario(1);
    for (unsigned flags=0;flags<256;flags++) {
        WkInput u={2048,2047,1619,200,0.2f,1,1,1,0,0};
        WkState x={0};
        WkOutput o=wk_guard_captured(&x,&u,0);
        u.arm=1;
        o=wk_guard_captured(&x,&u,(uint8_t)flags);
        unsigned legal=WK_HW | WK_PERMIT;
        unsigned need=(flags&legal) | ((flags&~legal) ? WK_DATA : 0u);
        REQUIRE(o.faults==need && o.arm_request==(flags==0));
        REQUIRE(u.fault_n==1 && u.permit==1 && u.fresh==1);
        u.arm=0; u.reset=1;
        o=wk_guard_captured(&x,&u,(uint8_t)flags);
        REQUIRE(!o.arm_request && o.faults==need);
        o=wk_guard_captured(&x,&u,0);
        REQUIRE(!o.arm_request && o.faults==need);
    }
    fprintf(stderr,"R5C2 gate PASS %u checks; 78 recorded events.\n",checks);
    return 0;
}
