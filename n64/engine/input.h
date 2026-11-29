// Player actions, shared by the controller and recording replays.
#pragma once
#include <stdint.h>
#include <stdbool.h>

enum {
    ACT_FORWARD = 1 << 0, ACT_BACK = 1 << 1, ACT_LEFT = 1 << 2, ACT_RIGHT = 1 << 3,
    ACT_JUMP = 1 << 4, ACT_PUNCH = 1 << 5, ACT_KICK = 1 << 6,
    ACT_GLANCE_UP = 1 << 7, ACT_GLANCE_DOWN = 1 << 8,
    ACT_SLIDE_LEFT = 1 << 9, ACT_SLIDE_RIGHT = 1 << 10, ACT_GLANCE_LOCK = 1 << 11,
};

typedef struct {
    uint16_t held;      // ACT_* bits
    float move, turn;   // analog -1..1 (forward, right); digital actions set +-1
    float dt;           // seconds for this tick
} input_t;

// Replace directional button bits with the state of the physical stick.
static inline void input_apply_stick(input_t *out, int8_t stick_x, int8_t stick_y) {
    uint16_t held = out->held & ~(ACT_FORWARD | ACT_BACK | ACT_LEFT | ACT_RIGHT);
    float move = stick_y / 80.0f, turn = stick_x / 80.0f;
    if (move > 1) move = 1;
    if (move < -1) move = -1;
    if (turn > 1) turn = 1;
    if (turn < -1) turn = -1;
    if (move > 0.25f) held |= ACT_FORWARD;
    if (move < -0.25f) held |= ACT_BACK;
    if (turn < -0.25f) held |= ACT_LEFT;
    if (turn > 0.25f) held |= ACT_RIGHT;
    out->move = move;
    out->turn = turn;
    out->held = held;
}

typedef struct {
    const uint8_t *data;
    uint32_t ticks, next;
} replay_t;

bool replay_open(replay_t *replay, const char *path);
// Fills the next tick; returns false when the recording has ended.
bool replay_next(replay_t *replay, input_t *out);
// Controller port 1 mapped to the same actions.
void input_from_controller(input_t *out, float dt);
