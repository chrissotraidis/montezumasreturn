#pragma once

#include <stdint.h>

typedef struct {
    float health, air, time_left;
    uint32_t lives, score, treasure, treasure_total;
} MonteMobileHud;

#ifdef __cplusplus
extern "C" {
#endif
MonteMobileHud montezuma_mobile_hud_snapshot(void);
#ifdef __cplusplus
}
#endif

#ifdef __OBJC__
@class UIView;
void montezuma_mobile_hud_update(UIView *parent, bool visible);
void montezuma_mobile_hud_remove();
#endif
