"""Bounded XMIDI/IFF reader for offline music rendering.

EVNT delays are additive bytes at 120 Hz. Note-on messages carry a VLQ
duration, so the reader schedules their matching note-off. This matches the
native port's observed event interpretation; MIDI tempo meta-events do not
change the XMIDI tick rate. No game data is embedded in this module.
"""
from dataclasses import dataclass
import struct

MAX_BYTES = 8 * 1024 * 1024
MAX_EVENTS = 256000
MAX_TICKS = 120 * 60 * 60
GM_RESET = 0xFFFFFFFF


@dataclass(frozen=True)
class Sequence:
    ticks: int
    events: tuple[tuple[int, int], ...]

    def binary(self):
        return b"MR64MI01" + struct.pack(">II", len(self.events), self.ticks) + b"".join(
            struct.pack(">II", tick, message) for tick, message in self.events)


def _chunks(data, begin, end):
    while begin < end:
        if begin + 8 > end:
            raise ValueError("truncated IFF chunk")
        tag, size = struct.unpack_from(">4sI", data, begin)
        start, stop = begin + 8, begin + 8 + size
        if stop > end:
            raise ValueError("IFF chunk exceeds its parent")
        yield tag, start, stop
        begin = stop + (size & 1)


def _event_chunks(data, begin, end, depth=0):
    if depth > 32:
        raise ValueError("IFF nesting exceeds limit")
    for tag, start, stop in _chunks(data, begin, end):
        if tag in (b"FORM", b"CAT ", b"LIST"):
            if stop - start < 4:
                raise ValueError("missing IFF form type")
            yield from _event_chunks(data, start + 4, stop, depth + 1)
        elif tag == b"EVNT":
            yield data[start:stop]


def parse(data: bytes, track=0) -> Sequence:
    if not data or len(data) > MAX_BYTES or track < 0:
        raise ValueError("invalid XMIDI image or track")
    tracks = list(_event_chunks(data, 0, len(data)))
    if track >= len(tracks):
        raise ValueError("XMIDI track not found")
    events, tick, position, length = [], 0, 0, 0
    stream = tracks[track]

    def byte():
        nonlocal position
        if position >= len(stream):
            raise ValueError("truncated XMIDI event")
        value = stream[position]
        position += 1
        return value

    def vlq():
        value = 0
        for _ in range(4):
            v = byte()
            value = (value << 7) | (v & 127)
            if not v & 128:
                return value
        raise ValueError("XMIDI VLQ exceeds four bytes")

    def payload(size):
        nonlocal position
        if size > len(stream) - position:
            raise ValueError("truncated XMIDI payload")
        out = stream[position:position + size]
        position += size
        return out

    while position < len(stream) and len(events) < MAX_EVENTS:
        status = byte()
        if status < 128:
            tick += status
            if tick > MAX_TICKS:
                raise ValueError("XMIDI duration exceeds limit")
            continue
        if status == 255:
            kind = byte()
            meta = payload(vlq())
            if kind == 47:
                if meta or any(stream[position:]):
                    raise ValueError("invalid XMIDI end-of-track")
                return Sequence(max(length, tick), tuple(sorted(events, key=lambda event: event[0])))
            continue
        if status in (240, 247):
            sysex = bytes([240]) + payload(vlq()) if status == 240 else payload(vlq())
            if sysex != bytes.fromhex("f0 7e 7f 09 01 f7"):
                raise ValueError(f"unsupported XMIDI sysex: {sysex.hex()}")
            events.append((tick, GM_RESET))
            continue
        if status >= 240:
            raise ValueError(f"unsupported XMIDI system status: {status:02x}")
        kind, channel = status & 240, status & 15
        a, b = byte(), 0
        if kind not in (192, 208):
            b = byte()
        if a >= 128 or b >= 128:
            raise ValueError("invalid XMIDI message data")
        if kind == 176 and 110 <= a <= 120:
            raise ValueError(f"unsupported Miles controller: {a}")
        events.append((tick, status | a << 8 | b << 16))
        if kind == 144:
            end = tick + vlq()
            if end > MAX_TICKS:
                raise ValueError("XMIDI note exceeds duration limit")
            length = max(length, end)
            events.append((end, (128 | channel) | a << 8))
    raise ValueError("XMIDI end-of-track missing or event limit exceeded")
