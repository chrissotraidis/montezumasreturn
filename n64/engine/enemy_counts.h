#pragma once
#include <stdbool.h>
#include <stdint.h>

typedef struct {
    uint32_t killed, total;
    bool known;
} enemy_counts_t;
