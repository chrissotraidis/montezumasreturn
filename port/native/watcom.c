#include "watcom.h"
#include "intrinsics.h"

// Watcom's helper calls over inline constants, then pops the inner return
// address into EDI and returns to its original caller. That inner return
// slot is a data pointer; it is never executed as a call continuation.
void montezuma_watcom_decimal_table(X86 *c) {
    uint32_t sp = c->r[R_ESP];
    wr32(sp - 4, 0x004cda0cu);
    c->r[R_EDI] = 0x004cda0cu;
    c->eip = rd32(sp);
    c->r[R_ESP] = sp + 4;
    recomp_return(c);
}


// Watcom enters longjmp by JMP after pushing its jmp_buf and result;
// there is no additional guest return address at this entry point.
extern void raw_004c8875(X86 *c);
void montezuma_watcom_longjmp(X86 *c) {
    uint32_t buf = rd32(c->r[R_ESP]);
    raw_004c8875(c);
    recomp_watcom_longjmp_resume(c, buf);
}
