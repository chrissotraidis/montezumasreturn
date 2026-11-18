#pragma once
#include <libdragon.h>
#include "input.h"

// Hardware samples and scripted pad samples use this same mapping.
void input_from_joypad(input_t *out, const joypad_inputs_t *pad, float dt);
