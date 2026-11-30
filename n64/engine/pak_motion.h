// Optional Controller Pak motion fields follow the portable snapshot.
#pragma once
#include "snapshot.h"
#include <string.h>

typedef struct {
    uint8_t strike_pose, walk_variant;
    float jump_seconds, walk_frame;
    bool walking, has_load;
    float previous_load[3];
} pak_motion_t;

static inline uint32_t pak_note_be32(const uint8_t *p) {
    return (uint32_t)p[0]<<24 | (uint32_t)p[1]<<16 | (uint32_t)p[2]<<8 | p[3];
}

// size is the validated base record length. extra counts readable footer bytes.
static inline bool pak_read_motion(const uint8_t *data,size_t size,size_t extra,pak_motion_t *motion) {
    const uint8_t *tail=data+size;
    *motion=(pak_motion_t){0};
    size_t offset=0;
    if (extra>=8 && !memcmp(tail,"MRP",3) && tail[3]>=STRIKE_TURN_LEFT &&
        tail[3]<=STRIKE_STOMP && pak_note_be32(tail+4)==snapshot_crc(data,size+4)) {
        motion->strike_pose=tail[3];
        offset=8;
    }
    tail+=offset;
    bool gait=extra>=offset+12 && !memcmp(tail,"MRW",3) && tail[3]<=GAIT_LEFT_REST;
    if (extra>=offset+12 && (!memcmp(tail,"MRJ",4) || gait) &&
        pak_note_be32(tail+8)==snapshot_crc(data,size+offset+8)) {
        uint32_t bits=pak_note_be32(tail+4);
        if ((bits&0x7f800000u)!=0x7f800000u) {
            float seconds;
            memcpy(&seconds,&bits,4);
            if (gait) {
                if (seconds>=0 && seconds<gait_frame_limit(tail[3])) {
                    motion->walk_variant=tail[3];
                    motion->walking=tail[3]<GAIT_RIGHT_REST;
                    motion->walk_frame=seconds;
                }
            } else if (seconds>0 && seconds<=JUMP_POSE_DURATION) motion->jump_seconds=seconds;
        }
    }
    // Pak files end on page boundaries. Only trust a load footer
    // bound to this generation's base CRC, even after a shorter write.
    const size_t load_offsets[]={0,8,12,20};
    for (size_t i=0;i<4;++i) {
        offset=load_offsets[i];
        if (extra<offset+8) continue;
        tail=data+size+offset;
        if (memcmp(tail,"MRF1",4) || memcmp(tail+4,data+12,4)) continue;
        if (extra<offset+24 || pak_note_be32(tail+20)!=snapshot_crc(data,size+offset+20)) {
            return false;
        }
        motion->has_load=true;
        for (int k=0;k<3;++k) {
            uint32_t bits=pak_note_be32(tail+8+4*k);
            if ((bits&0x7f800000u)==0x7f800000u) return false;
            memcpy(motion->previous_load+k,&bits,4);
        }
        break;
    }
    return true;
}

static inline void pak_apply_motion(player_t *player,const pak_motion_t *motion) {
    if (motion->has_load)
        memcpy(player->previous_load,motion->previous_load,sizeof motion->previous_load);
    // A verified footer overrides the motion in the base snapshot. A note
    // written directly by the portable codec already contains its full pose.
    if (motion->jump_seconds>0 || motion->walking || motion->walk_variant>=GAIT_RIGHT_REST) {
        player->jump_pose_seconds=motion->jump_seconds;
        player->walk_variant=motion->walk_variant;
        player->walking=motion->walking;
        player->walk_frame=motion->walk_frame;
    }
    if (motion->strike_pose && player->attack_phase && player->attack_kind &&
        (motion->strike_pose<STRIKE_AIR_KICK || player->attack_kind==ATTACK_KICK))
        player->strike_pose=motion->strike_pose;
}
