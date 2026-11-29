// Land boss controller requests remain pending until their release mode.
#pragma once
#include <stdbool.h>
#include <stdint.h>

enum { THROW_QUEUE_SLOTS = 6 };
typedef struct {
    uint8_t request[THROW_QUEUE_SLOTS], read, write;
} throw_queue_t;

static inline bool throw_queue_push(throw_queue_t *q, unsigned command) {
    const unsigned next=(q->write+1)%THROW_QUEUE_SLOTS;
    if (command>=3 || next==q->read) return false;
    q->request[q->write]=(uint8_t)command;
    q->write=(uint8_t)next;
    return true;
}

static inline int throw_queue_front(const throw_queue_t *q) {
    return q->read==q->write ? -1 : q->request[q->read];
}

static inline int throw_queue_release(throw_queue_t *q) {
    const int command=throw_queue_front(q);
    if (command>=0) q->read=(uint8_t)((q->read+1)%THROW_QUEUE_SLOTS);
    return command;
}
