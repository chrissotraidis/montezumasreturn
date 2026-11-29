#pragma once
#include <libdragon.h>
#include "input.h"

// Hardware samples and scripted pad samples use this same mapping.
void input_from_joypad(input_t *out, const joypad_inputs_t *pad, float dt);

// Digital recording played through the live Controller 1 entry point.
joypad_inputs_t input_replay_pad(uint16_t actions);
