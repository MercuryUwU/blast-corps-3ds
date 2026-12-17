// Blast Corps on the Nintendo 3DS (rt64-3ds): the motion-blur trail renders the
// scene into a 120x90 image with a graphics task of its own and lays it back
// over the frame. rt64-3ds draws no off-screen images (render to texture off),
// so the trail would sample memory nobody drew. Built only with -DBC_3DS.
#ifdef BC_3DS
#include "patches.h"
#include <PR/gbi.h>

extern u8 D_hd_code_8036D178;
extern s32 D_hd_code_8036D180;
extern s32 D_hd_code_8036D17C;

// The trail's own task (slot 2): not submitted, so the game waits for nothing.
RECOMP_PATCH void func_hd_code_80279778(s32 arg0, s32 arg1, s32 arg2, s32 arg3, s32 arg4, s32 arg5, s32 arg6, s32 arg7,
                                        s32 arg8, s32 arg9) {
}

// The trail's draws: only its fade state runs on (as the original's first lines).
RECOMP_PATCH void func_hd_code_80279EE8(Gfx** gfx, s32* arg1, u8 arg2) {
    switch (D_hd_code_8036D178) {
        case 1:
            D_hd_code_8036D180++;
            if (D_hd_code_8036D180 == D_hd_code_8036D17C) {
                D_hd_code_8036D178 = 3;
            }
            break;
        case 2:
            D_hd_code_8036D180--;
            if (D_hd_code_8036D180 == 0) {
                D_hd_code_8036D178 = 0;
            }
            break;
    }
}
#endif
