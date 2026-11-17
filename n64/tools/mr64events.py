"""Compile Temple's scripted objects and their actions into events.bin.

Every RAT object (and every BODY_SUBOBJECTS entry) becomes an event object:
its ID, room, kind, enabled flag, trigger zone and the body it drives. Action
lists (ENTER_ACTIONS, EXIT_ACTIONS, TRIGGER_ACTIONS, ACTIONS for counters,
DEATH_ACTIONS) are compiled into records the engine runs (n64/engine/events.h).
Big-endian; game-derived, so it stays in build/.
"""
from __future__ import annotations

import struct

from src.formats import script

MAGIC = b"MR64EV01"
KINDS = {"action_zone": 1, "counter_action": 2, "touch_sensor": 3, "body_object": 4,
         "flag_zone": 5, "damage_zone": 6, "flic_zone": 7, "factory": 8}
LISTS = ("enter_actions", "exit_actions", "trigger_actions", "actions", "death_actions")
ACTION = {"message": 1, "enable": 2, "disable": 3}
GAME = {"points": 1, "boss_save": 2}
TARGET = {"path": 1, "object": 2, "counter": 3, "factory": 4, "light": 5}
CONTENTS = {"turn_on": 1, "turn_off": 2, "dir_forward": 3, "dir_backward": 4, "dir_reverse": 4,
            "enable": 5, "disable": 6, "add": 7, "produce": 8, "points": 9}
NONE = 0xFFFF


def fnv(text: str) -> int:
    h = 0x811C9DC5
    for ch in text.upper().encode():
        h = ((h ^ ch) * 0x01000193) & 0xFFFFFFFF
    return h


def _value(node, key, default="0"):
    found = node.find(key)
    return found.args[0] if found is not None and found.args else default


def compile_events(conv, rooms):
    objects, actions, targets, unknown = [], [], [], {}
    pending = []   # (action index, [target ids])

    def add_object(tree, room, translation, parent, frame):
        index = len(objects)
        kind = KINDS.get(_value(tree, "object_type", "").lower(), 0)
        ident = _value(tree, "id", "")
        enabled = _value(tree, "enabled", "true").lower() != "false"
        box = script.zone_box(tree.find("zone").args) if tree.find("zone") else None
        shapes = tree.find("shapes")
        if box is None and kind == KINDS["touch_sensor"] and shapes:
            # A touch sensor fires when Max touches its triangles; keep their
            # bounds (the engine adds Max's reach above them).
            corners = []
            for shape in shapes.children or []:
                values = [float(v) for v in shape.args[2:-1]] if shape.args and shape.args[0].lower() == "triangle" else []
                corners += [values[i:i + 3] for i in range(0, len(values) - 2, 3)]
            if corners:
                box = tuple(min(c[k] for c in corners) for k in range(3)) + tuple(max(c[k] for c in corners) for k in range(3))
        pos, rot, _ = script.object_frame(tree)
        lists = []
        for name in LISTS:
            block = tree.find(name)
            first = len(actions)
            for item in (block.children or []) if block else []:
                if item.children is None:
                    continue
                compile_action(item, name)
            lists.append((first, len(actions) - first))
        objects.append(dict(id=fnv(ident) if ident else 0, room=room, kind=kind, enabled=enabled,
                            parent=parent, instance=frame, box=box,
                            pos=tuple(p + (t if parent < 0 else 0.) for p, t in zip(pos, translation)),
                            counter=int(float(_value(tree, "counter", "0"))), lists=lists))
        subs = tree.find("body_subobjects")
        for sub in (subs.children or []) if subs else []:
            if sub.children is not None:
                add_object(script.merge_tree(conv.library, sub), room, translation, index, -1)
        return index

    def compile_action(item, list_name):
        kind_word = _value(item, "type", "object").lower()
        delay = float(_value(item, "delay", "0"))
        condition = int(float(_value(item, "counter", "-1")))
        record = dict(delay=delay, condition=condition, kind=0, value=0.0, messages=[], target=(0, 0))
        if kind_word == "game":
            record["kind"] = 16 + GAME.get(_value(item, "contents", "").lower(), 0)
            record["value"] = float(_value(item, "value", "0"))
        else:
            action = item.find("action")
            word = _value(action, "type", "").lower() if action is not None else ""
            record["kind"] = ACTION.get(word, 0)
            if word == "message":
                msgs = action.find("message_list")
                for msg in (msgs.children or []) if msgs else []:
                    t = _value(msg, "target", "").lower()
                    c = _value(msg, "contents", "").lower()
                    if t in TARGET and c in CONTENTS:
                        record["messages"].append((TARGET[t], CONTENTS[c]))
                    else:
                        unknown[f"{t}/{c}"] = unknown.get(f"{t}/{c}", 0) + 1
            elif word not in ACTION:
                unknown[f"action {word}"] = unknown.get(f"action {word}", 0) + 1
        names = []
        tgt = item.find("targets")
        for entry in (tgt.children or []) if tgt else []:
            names.append(entry.args[0] if entry.args else entry.key)
        pending.append((len(actions), names))
        actions.append(record)

    for room_index, room in enumerate(rooms):
        rat = room.name + ".RAT"
        if rat not in conv.entries:
            continue
        for ordinal, obj in enumerate(script.objects(script.parse(conv.archive.read(rat).decode("latin-1")))):
            add_object(script.merge_tree(conv.library, obj), room_index, room.translation, -1,
                       conv.instance_of.get((room.name, ordinal), -1))

    by_id = {}
    for i, o in enumerate(objects):
        if o["id"]:
            by_id.setdefault(o["id"], []).append(i)
    missing = set()
    for a, names in pending:
        first = len(targets)
        for name in names:
            found = by_id.get(fnv(name))
            if found:
                targets.extend(found)
            else:
                missing.add(name.upper())
        actions[a]["target"] = (first, len(targets) - first)

    header = MAGIC + struct.pack(">HHHH", len(objects), len(actions), len(targets), 0)
    out = bytearray(header)
    for o in objects:
        box = o["box"] or (0., 0., 0., 0., 0., 0.)
        flags = int(o["enabled"]) | (int(o["box"] is not None) << 1)
        out += struct.pack(">IhBBhh3f6fi", o["id"], o["room"], o["kind"], flags, o["parent"],
                           o["instance"], *o["pos"], *box, o["counter"])
        for first, count in o["lists"]:
            out += struct.pack(">HH", first, count)
    for a in actions:
        msgs = (a["messages"] + [(0, 0)] * 4)[:4]
        out += struct.pack(">fiBB2xfHH", a["delay"], a["condition"], a["kind"], len(a["messages"][:4]),
                           a["value"], *a["target"])
        for t, c in msgs:
            out += struct.pack(">BB", t, c)
    for t in targets:
        out += struct.pack(">H", t)
    report = {"objects": len(objects), "actions": len(actions), "targets": len(targets),
              "unhandled": dict(sorted(unknown.items())), "missing_targets": sorted(missing)}
    return bytes(out), report
