#include "input.h"
#include "input_n64.h"
#include <libdragon.h>
#include <string.h>

static float axis(uint16_t held, uint16_t plus, uint16_t minus) {
    return (held & plus ? 1.0f : 0.0f) - (held & minus ? 1.0f : 0.0f);
}

bool replay_open(replay_t *replay, const char *path) {
    int size = 0;
    uint8_t *data = asset_load(path, &size);
    if (!data || size < 12 || memcmp(data, "MR64RP01", 8))
        return false;
    replay->data = data;
    replay->ticks = *(uint32_t *)(data + 8);
    replay->next = 0;
    return size >= 12 + 6 * (int)replay->ticks;
}

bool replay_next(replay_t *replay, input_t *out) {
    if (replay->next >= replay->ticks)
        return false;
    const uint8_t *p = replay->data + 12 + 6 * replay->next++;
    uint32_t bits = (uint32_t)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3];
    memcpy(&out->dt, &bits, 4);
    out->held = p[4] << 8 | p[5];
    out->move = axis(out->held, ACT_FORWARD, ACT_BACK);
    out->turn = axis(out->held, ACT_RIGHT, ACT_LEFT);
    return true;
}

void input_from_controller(input_t *out, float dt) {
    joypad_poll();
    joypad_inputs_t in = joypad_get_inputs(JOYPAD_PORT_1);
    input_from_joypad(out, &in, dt);
}

void input_from_joypad(input_t *out, const joypad_inputs_t *pad, float dt) {
    const joypad_inputs_t in = *pad;
    uint16_t held = 0;
    float move = in.stick_y / 80.0f, turn = in.stick_x / 80.0f;
    if (move > 1) move = 1;
    if (move < -1) move = -1;
    if (turn > 1) turn = 1;
    if (turn < -1) turn = -1;
    if (move > 0.25f) held |= ACT_FORWARD;
    if (move < -0.25f) held |= ACT_BACK;
    if (turn < -0.25f) held |= ACT_LEFT;
    if (turn > 0.25f) held |= ACT_RIGHT;
    if (in.btn.a) held |= ACT_JUMP;
    if (in.btn.b) held |= ACT_KICK;
    if (in.btn.z) held |= ACT_PUNCH;
    if (in.btn.c_up) held |= ACT_GLANCE_UP;
    if (in.btn.c_down) held |= ACT_GLANCE_DOWN;
    if (in.btn.c_left) held |= ACT_SLIDE_LEFT;
    if (in.btn.c_right) held |= ACT_SLIDE_RIGHT;
    out->held = held;
    out->move = move;
    out->turn = turn;
    out->dt = dt;
}

joypad_inputs_t input_replay_pad(uint16_t actions) {
    joypad_inputs_t pad={0};
    pad.stick_x=80*((bool)(actions&ACT_RIGHT)-(bool)(actions&ACT_LEFT));
    pad.stick_y=80*((bool)(actions&ACT_FORWARD)-(bool)(actions&ACT_BACK));
    pad.btn.a=!!(actions&ACT_JUMP);
    pad.btn.b=!!(actions&ACT_KICK);
    pad.btn.z=!!(actions&ACT_PUNCH);
    pad.btn.c_left=!!(actions&ACT_SLIDE_LEFT);
    pad.btn.c_right=!!(actions&ACT_SLIDE_RIGHT);
    pad.btn.c_up=!!(actions&ACT_GLANCE_UP);
    pad.btn.c_down=!!(actions&ACT_GLANCE_DOWN);
    return pad;
}
