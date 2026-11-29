"""Compile Temple's scripted objects and their actions into events.bin.

Every RAT object (and every BODY_SUBOBJECTS entry) becomes an event object:
its ID, room, kind, enabled flag, trigger zone and the body it drives. Action
lists (ENTER_ACTIONS, EXIT_ACTIONS, TRIGGER_ACTIONS, ACTIONS for counters,
DEATH_ACTIONS) are compiled into records the engine runs (n64/engine/events.h).
Big-endian; game-derived, so it stays in build/.
"""
from __future__ import annotations

import math
import struct

from src.formats import script
from n64.tools.mr64animprog import definitions
from n64.tools.mr64factory import body_depth, death_parameters, is_template, compile_factories, produced_factories

MAGIC = b"MR64EV03"
KINDS = {"action_zone": 1, "counter_action": 2, "touch_sensor": 3, "body_object": 4,
         "flag_zone": 5, "damage_zone": 6, "flic_zone": 7, "factory": 8,
         "normal_water_zone": 9, "water_zone": 10, "bumper": 11}
LISTS = ("enter_actions", "exit_actions", "trigger_actions", "actions", "death_actions", "predeath_actions")
ACTION = {"message": 1, "enable": 2, "disable": 3}
GAME = {"": 0, "points": 1, "boss_save": 2}
TARGET = {"path": 1, "object": 2, "counter": 3, "factory": 4, "light": 5, "controller": 6}
CONTENTS = {"turn_on": 1, "turn_off": 2, "dir_forward": 3, "dir_backward": 4, "dir_reverse": 14,
            "enable": 5, "disable": 6, "add": 7, "produce": 8, "points": 9, "wake_up": 10, "die": 11}
NONE = 0xFFFF


def fnv(text: str) -> int:
    h = 0x811C9DC5
    for ch in text.upper().encode():
        h = ((h ^ ch) * 0x01000193) & 0xFFFFFFFF
    return h


def _value(node, key, default="0"):
    if node is None:return default
    found = node.find(key)
    return found.args[0] if found is not None and found.args else default


def player_activator(tree):
    block=tree.find("activators")
    if not block or not block.children: return True
    return any((n.args[0] if n.args else n.key).upper()=="PLAYER" for n in block.children)


def immediate_body_appearance(action):
    """The two native-observed T2 appearance profiles need only ENABLE.

    FADE_ATTRIBUTES is delay, speed, unused. Native BULLRING/SKINKEY
    enable immediately and retain their draw scale; no tween state is needed
    for these profiles. Other fades remain explicitly unhandled.
    """
    attrs = action.find("fade_attributes")
    if attrs is None or len(attrs.args) != 3:
        return False
    try:
        delay, speed, unused = map(float, attrs.args)
    except ValueError:
        return False
    return delay == 0 and speed in (-.5, -.15) and unused == 0


def die_factory_actions(tree, *, counter_messages=False):
    """Select supported death-onset messages. Actor metadata handles body shrink and lifetime."""
    onset = {("factory", "produce"), ("light", "set_intensity_fraction"), ("light", "target_intensity_fraction")}
    if counter_messages:
        onset.add(("counter", "add"))
    block=tree.find("die_actions")
    for entry in block.children or () if block else ():
        action=entry.find("action")
        messages=action.find("message_list") if action else None
        if any((_value(m, "target", "").lower(), _value(m, "contents", "").lower()) in onset
               for m in ((messages.children or ()) if messages else ())):
            yield entry


def rope_record(tree, event, room, pos, parent):
    vertical = _value(tree, "rope_verticle", "true").lower() != "false"
    extended = parent >= 0 or not vertical
    _, angles, scale = script.object_frame(tree)
    if not tree.find("objstr"):
        scale = (1., 1., 1.)
    ends = []
    for key in ("rope_end_a", "rope_end_b"):
        point = [float(v) for v in tree.find(key).args]
        if len(point) != 3:
            raise ValueError("rope endpoint requires three coordinates")
        if extended:
            x, y, z = [a * b for a, b in zip(point, scale)]
            ax, ay, az = angles
            x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
            y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
            x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
            point = (x, y, z)
        ends.append(tuple(a + b for a, b in zip(point, pos)))
    capture = float(_value(tree, "rope_capture_radius", ".5"))
    orbit = float(_value(tree, "rope_orbit_radius", ".3"))
    across = float(_value(tree, "rope_across_dampening", "200"))
    along = float(_value(tree, "rope_along_dampening", "800"))
    values = (*ends[0], *ends[1], capture, orbit, across, along)
    if (not all(math.isfinite(v) for v in values) or min(capture, orbit) <= 0 or
            min(across, along) < 0 or math.dist(*ends) <= 1e-6):
        raise ValueError("invalid rope geometry or damping")
    flags = int(vertical) | (2 if _value(tree, "rope_no_gravity", "false").lower() == "true" else 0)
    return dict(base=struct.pack(">hH8f", room, 0, *ends[0], *ends[1], capture, orbit),
                binding=struct.pack(">hH2f", event, flags, across, along), extended=extended)


def compile_events(conv, rooms, *, light_messages=False):
    conv.throw_actions = None
    conv.light_messages=None
    conv.combat_trees=[]
    objects, actions, targets, unknown = [], [], [], {}
    conv.event_trees, conv.event_rooms = [], []
    conv.event_parents, conv.event_instances = [], []
    conv.event_index = {}
    actors, pickups, ropes = [], [], []
    pending = []   # (action index, [target ids])
    light_parameters = []
    particle_roots = tuple(spec["product_key"] for spec in conv.particle_specs)

    def add_object(tree, room, translation, parent, key):
        index = len(objects)
        conv.event_index[key]=index
        conv.event_trees.append(tree)
        conv.event_rooms.append(room)
        conv.event_parents.append(parent)
        conv.event_instances.append(conv.instance_of.get(key,-1))
        kind_word = _value(tree, "object_type", "").lower()
        kind = KINDS.get(kind_word, 0)
        field=tree.find("force_field")
        if kind_word=="force_zone" and (parent>=0 or _value(field,"field_type","").lower()=="point_radial"):
            kind=12
        elif key in getattr(conv,'static_force_zones',{}):
            kind=13
        damaged = tree.find("damaged_actions")
        if (damaged and damaged.children and kind_word == "intelligent_actor"
                and getattr(conv, "level_name", None) == "BONUS9.LEV"):
            # GEMBOX walkers dispatch their own counter on each damaging blow.
            kind = 14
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
            # Collection fires EV_TRIGGER; passive pickups have no separate
            # collision-trigger callback in this runtime.
            if name=="trigger_actions" and _value(tree,"can_pickup","false").lower()=="true":
                pickup=tree.find("pickup_actions")
                if pickup and pickup.children:
                    if block and block.children:
                        raise ValueError("pickup has both trigger_actions and pickup_actions")
                    block=pickup
            if kind == 14 and name == "trigger_actions":
                if block and block.children:
                    raise ValueError("damageable actor also has trigger actions")
                block = damaged
            first = len(actions)
            entries=list(block.children or []) if block else []
            if name=="predeath_actions":
                water_guard = (ident.upper() in ("NICKPIT1", "NICKPIT2", "NICKDY1", "NICKDY2")
                               and conv.level_name in ("WATER.LEV", "WATERB.LEV", "WATERX.LEV"))
                entries.extend(die_factory_actions(tree, counter_messages=water_guard))
                if _value(tree, "controller_type", "").lower() == "cobra":
                    die = tree.find("die_actions")
                    entries.extend(n for n in (die.children or () if die else ()) if
                                   _value(n, "type", "").lower() == "game" or
                                   _value(n.find("action"), "type", "").lower() in ("enable", "disable"))
            for item in entries:
                if item.children is None:
                    continue
                compile_action(item, name)
            lists.append((first, len(actions) - first))
        objects.append(dict(id=fnv(ident) if ident else 0, room=room, kind=kind, enabled=enabled,
                            parent=parent, instance=conv.instance_of.get(key, -1), box=box,
                            pos=tuple(p + (t if parent < 0 else 0.) for p, t in zip(pos, translation)),
                            counter=(int(_value(tree,"on","true").lower()!="false") if kind==8 else int(float(_value(tree, "counter", "0")))), lists=lists,
                            damage=max(0.,float(_value(tree,"health_penalty","0"))) if kind==6 else 0.,
                            player_damage=player_activator(tree),template=is_template(conv,key),
                            inventory=bool(tree.find("inv_condition")),
                            water_flags=(sum(bit for name,bit in (("use_underwater",16),("use_surface",32),("use_boyancy",64))
                                             if _value(tree,name,"true").lower()!="false") if kind==9 else 0)))
        actor_count = len(actors)
        controller = _value(tree, "controller_type", "").lower()
        if kind_word == "intelligent_actor" and controller in ("bat2", "land", "cobra"):
            actors.append(actor_record(tree, index, room, objects[index]["pos"], rot[1], ident, controller, body_depth(conv,tree)))
        elif is_template(conv,key) and _value(tree,"can_pickup","false").lower()=="true":
            actors.append(actor_record(tree,index,room,objects[index]["pos"],rot[1],ident,"movable",body_depth(conv,tree)))
        elif any(s.get("timed") and s["product_key"]==key for s in conv.factory_specs):
            actors.append(actor_record(tree,index,room,objects[index]["pos"],rot[1],ident,"timed",body_depth(conv,tree)))
        elif any(s.get("finite_movable") and s["product_key"] == key for s in conv.factory_specs):
            actors.append(actor_record(tree, index, room, objects[index]["pos"], rot[1], ident,
                                       "finite_movable", body_depth(conv, tree)))
        elif (kind_word == "intelligent_actor" and controller == "null"
              and not any(key[:len(root)] == root for root in particle_roots)):
            # Particle products have their own integrator, including their
            # descendants. Ordinary null controllers remain physical bodies.
            actors.append(actor_record(tree,index,room,objects[index]["pos"],rot[1],ident,"movable",body_depth(conv,tree)))
        if len(actors)>actor_count:conv.combat_trees.append(tree)
        if is_template(conv,key) and len(actors)>actor_count:
            name,record=actors[-1]
            record=bytearray(record);record[21]|=8;actors[-1]=(name,bytes(record))
        if kind_word == "rope" and tree.find("rope_end_a") and tree.find("rope_end_b"):
            if parent >= 0 and objects[parent]["instance"] < 0:
                raise ValueError("parented rope requires a direct body parent")
            ropes.append(rope_record(tree, index, room, objects[index]["pos"], parent))
        if _value(tree, "can_pickup", "false").lower() == "true":
            flags = int(_value(tree, "is_treasure", "false").lower() == "true")
            if is_template(conv, key):
                flags |= 2
            offset = tree.find("body_offset")
            if kind_word == "body_object" and offset and any(float(v) for v in offset.args):
                flags |= 4
            pickups.append(struct.pack(">hhHH6f", index, room, flags, 0,
                                       *objects[index]["pos"], float(_value(tree, "radius", ".5")),
                                       float(_value(tree, "points", "0")), float(_value(tree, "health", "0"))))
        subs = tree.find("body_subobjects")
        children = [s for s in (subs.children or []) if s.children is not None] if subs else []
        for k, sub in enumerate(children):
            add_object(script.merge_tree(conv.library, sub), room, translation, index, (*key, k))
        return index

    def compile_action(item, list_name):
        kind_word = _value(item, "type", "object").lower()
        action_node=item.find("action")
        delay = float(_value(item, "delay", _value(action_node,"delay","0") if action_node else "0"))
        condition = int(float(_value(item, "counter", "-1")))
        record = dict(delay=delay, condition=condition, kind=0, value=0.0, messages=[], target=(0, 0))
        if kind_word == "game":
            contents = _value(item, "contents", "").lower()
            if contents in GAME:
                record["kind"] = 16 + GAME[contents]
            else:
                unknown[f"game {contents}"] = unknown.get(f"game {contents}", 0) + 1
            record["value"] = float(_value(item, "value", "0"))
        else:
            action = item.find("action")
            word = _value(action, "type", "").lower() if action is not None else ""
            record["kind"] = ACTION.get(word, 0)
            if word == "body_fadeaway" and immediate_body_appearance(action):
                record["kind"] = ACTION["enable"]
            if word == "message":
                msgs = action.find("message_list")
                for msg in (msgs.children or []) if msgs else []:
                    t = _value(msg, "target", "").lower()
                    c = _value(msg, "contents", "").lower()
                    if light_messages and t=="light" and c in ("set_intensity_fraction","target_intensity_fraction"):
                        if len(record["messages"])>=4:
                            raise ValueError("light message exceeds four-message action budget")
                        fraction=msg.find("intensity_fraction")
                        period=msg.find("period")
                        if fraction is None or len(fraction.args)!=1 or (c=="target_intensity_fraction" and (period is None or len(period.args)!=1)):
                            raise ValueError("light message needs intensity fraction and fade period")
                        f=float(fraction.args[0]);p=float(period.args[0]) if c=="target_intensity_fraction" else 0.
                        original=(f,p)
                        if not math.isfinite(f) or f<0 or not math.isfinite(p) or (c=="target_intensity_fraction" and p<=0):
                            raise ValueError("invalid light message fraction or period")
                        try:f,p=struct.unpack('>2f',struct.pack('>2f',f,p))
                        except (OverflowError,struct.error) as error:raise ValueError("light message parameter exceeds float range") from error
                        if any(a!=0 and b==0 for a,b in zip(original,(f,p))) or not math.isfinite(f) or f<0 or not math.isfinite(p) or (c=="target_intensity_fraction" and p<=0):
                            raise ValueError("invalid light message fraction or period")
                        light_parameters.append((len(actions),len(record["messages"]),f,p))
                        record["messages"].append((5,12 if c=="set_intensity_fraction" else 13))
                    elif t == "controller" and c in ("throw0", "throw1", "throw2"):
                        record["messages"].append((TARGET[t], 15 + int(c[-1])))
                    elif t == "counter" and c == "add":
                        amount = float(_value(msg, "value", "1"))
                        if not amount.is_integer() or not -128 <= amount <= 127:
                            raise ValueError(f"counter delta outside signed byte range: {amount}")
                        # Preserve the existing +1 encoding and save identity.
                        record["messages"].append((3, 7) if amount == 1 else (7, int(amount) & 255))
                    elif t == "counter" and c in ("xor", "set"):
                        amount = float(_value(msg, "value", "0"))
                        if not amount.is_integer() or not 0 <= amount <= 255:
                            raise ValueError(f"counter {c} outside unsigned byte range: {amount}")
                        record["messages"].append((8 if c == "xor" else 9, int(amount)))
                    elif t in TARGET and c in CONTENTS:
                        record["messages"].append((TARGET[t], CONTENTS[c]))
                    else:
                        unknown[f"{t}/{c}"] = unknown.get(f"{t}/{c}", 0) + 1
            elif word not in ACTION and not record["kind"]:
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
        for ordinal, obj in enumerate(script.objects(script.parse(conv.archive.read(rat).decode("latin-1")), conv.library)):
            add_object(script.merge_tree(conv.library, obj), room_index, room.translation, -1,
                       (room.name, ordinal))

    for spec in conv.factory_specs+conv.particle_specs:
        if spec["reuse_key"] is None:
            room=spec["room"]
            add_object(spec["product"], rooms.index(room), room.translation, -1, spec["product_key"])

    clip_sites, clip_bindings = [], []
    owners = {obj["instance"]: i for i, obj in enumerate(objects) if obj["instance"] >= 0}
    for definition, spec in enumerate(getattr(conv, "animation_program_defs", ())):
        item = spec["tree"]
        block = item.find("enter_actions") if item else None
        if not block or _value(conv.animation_trees[spec["instance"]], "controller_type", "").lower() != "cobra":
            continue
        first = len(actions)
        for entry in block.children or ():
            action = entry.find("action")
            if produced_factories(entry) or _value(action, "type", "").lower() in ("enable", "disable"):
                compile_action(entry, "enter_actions")
        count = len(actions) - first
        if count:
            clip_sites.append((owners[spec["instance"]], first, count))
            clip_bindings.append((definition, first, count))
    throw_bindings = []
    for instance, tree in getattr(conv, "animation_trees", {}).items():
        raw = tree.find("landai_message_list")
        if raw is None:
            continue
        controller = script.merge_tree(conv.library, raw)
        if not any(controller.find(f"throw{i}_action") for i in range(3)):
            continue
        specs = definitions(conv.library, tree)
        owner = owners[instance]
        for command in range(3):
            key = f"throw{command}"
            block = controller.find(key + "_action")
            clips = [spec for spec in specs if key + "_messages" in spec["path"]]
            if block is None or len(clips) != 1:
                raise ValueError(f"incomplete land throw program {key}")
            spec, = clips
            clip = conv.animation_clips[instance][spec["name"]]
            item = spec["tree"]
            modes = [pair.split(":") for pair in item.find("set_mode").args if ":" in pair]
            if (len(modes) != 1 or modes[0][1] != "681" or _value(item, "init_mode") != "680"
                    or _value(item, "exit_mode") != "682" or _value(item, "play_type").upper() != "TIMES"
                    or float(_value(item, "repeat_value")) != 1):
                raise ValueError(f"unsupported land throw sequence {key}")
            first = len(actions)
            for entry in block.children or ():
                compile_action(entry, key + "_action")
            count = len(actions) - first
            clip_sites.append((owner, first, count))
            throw_bindings.append((owner, command, clip, int(modes[0][0]), first, count,
                                   float(_value(item, "fps", "30"))))
    if throw_bindings:
        conv.throw_actions = b"MR64TH01" + struct.pack(">4H", len(throw_bindings), len(objects), len(actions), 0)
        conv.throw_actions += b"".join(struct.pack(">6Hf", *row) for row in throw_bindings)
    conv.clip_actions = None
    if clip_bindings:
        conv.clip_actions = b"MR64CA01" + struct.pack(">4H", len(clip_bindings), len(conv.animation_program_defs),
                                                      len(actions), 0)
        conv.clip_actions += b"".join(struct.pack(">3H", *binding) for binding in clip_bindings)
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

    for obj, tree in zip(objects, conv.event_trees):
        block = tree.find("activators")
        if obj["kind"] == KINDS["damage_zone"] and block:
            recipients = [target for n in block.children or ()
                          for target in by_id.get(fnv(n.args[0] if n.args else n.key), ())
                          if _value(conv.event_trees[target], "controller_type", "").lower() == "cobra"]
            if recipients:
                first = len(targets)
                targets.extend(recipients)
                obj["damage_recipients"] = (first << 16) | len(recipients)
        if obj["kind"] not in (KINDS["action_zone"], KINDS["touch_sensor"]) or not block:
            continue
        names = [(n.args[0] if n.args else n.key).upper() for n in block.children or ()]
        named = [name for name in names if name != "PLAYER"]
        if named:
            first = len(targets)
            for name in named:
                found = by_id.get(fnv(name), ())
                if not found:
                    missing.add(name)
                targets.extend(found)
            obj["activators"] = (first, len(targets) - first)

    actor_events = {struct.unpack_from(">h", record, 16)[0]: record for _, record in actors}
    if light_messages:
        action_names=dict(pending)
        carrier_lights = {conv.event_index[key] for key in (*getattr(conv, "carrier_light_keys", ()), *getattr(conv, "projectile_light_keys", ()))}
        for index,slot,_,_ in light_parameters:
            action=actions[index]
            if len(action['messages'])>4:raise ValueError("light message exceeds four-message action budget")
            first,count=action['target']
            if not count or any(not by_id.get(fnv(name)) for name in action_names[index]) or any(_value(conv.event_trees[t],'object_type','').lower()!='light' or (objects[t]['template'] and t not in carrier_lights)
                                for t in targets[first:first+count]):
                raise ValueError(f"light fraction message requires placed light targets: {action_names[index]}")
        conv.light_messages=b'MR64EM01'+struct.pack('>4H',len(light_parameters),len(objects),len(actions),0)+b''.join(
            struct.pack('>HHff',*record) for record in light_parameters)
    for action in actions:
        if (2, 11) in action["messages"]:
            first, count = action["target"]
            if any(t not in actor_events for t in targets[first:first + count]):
                raise ValueError("OBJECT/DIE currently requires actor targets")
            for target in targets[first:first + count]:
                block = conv.event_trees[target].find("die_actions")
                if block and block.children and struct.unpack_from(">f", actor_events[target], 96)[0] <= 0:
                    raise ValueError("OBJECT/DIE with actions currently requires an authored positive lifetime")

    header = MAGIC + struct.pack(">HHHH", len(objects), len(actions), len(targets), 0)
    out = bytearray(header)
    for o in objects:
        box = o["box"] or (0., 0., 0., 0., 0., 0.)
        flags = int(o["enabled"]) | (int(o["box"] is not None) << 1)
        flags |= 8 if o["template"] else 0
        flags |= 4 if o["player_damage"] and o["damage"]>0 else 0
        if "activators" in o:
            flags |= 32 | (64 if o["player_damage"] else 0)
        if "damage_recipients" in o: flags |= 32
        if o["inventory"]: flags |= 16
        if o["kind"] in (9,10):
            flags |= o["water_flags"] | (128 if o["player_damage"] else 0)
        out += struct.pack(">IhBBhh3f6fi", o["id"], o["room"], o["kind"], flags, o["parent"],
                           o["instance"], *o["pos"], *box, o.get("damage_recipients", o["counter"]))
        for first, count in o["lists"]:
            out += struct.pack(">HH", first, count)
        out += (struct.pack(">HH", *o["activators"]) if "activators" in o
                else struct.pack(">f", o["damage"]))
    for a in actions:
        msgs = (a["messages"] + [(0, 0)] * 4)[:4]
        out += struct.pack(">fiBB2xfHH", a["delay"], a["condition"], a["kind"], len(a["messages"][:4]),
                           a["value"], *a["target"])
        for t, c in msgs:
            out += struct.pack(">BB", t, c)
    for t in targets:
        out += struct.pack(">H", t)
    report = {"objects": len(objects), "actions": len(actions), "targets": len(targets),
              "unhandled": dict(sorted(unknown.items())), "missing_targets": sorted(missing),
              "damage_zones":sum(o["kind"]==6 and o["damage"]>0 and o["player_damage"] for o in objects),
              "actors": [a[0] for a in actors], "pickups": len(pickups), "ropes": len(ropes)}
    extended_ropes = any(r["extended"] for r in ropes)
    report["extended_ropes"] = extended_ropes
    # A placed movable starts with its OBJSTR linear/angular velocity. Pool
    # slots take their velocity from the producer when they are born.
    motion = []
    for (_, record), tree in zip(actors, conv.combat_trees):
        frame = tree.find("objstr")
        values = [0.] * 5
        if record[20] == 3 and not record[21] & 8 and frame:
            f = list(map(float, frame.args[1:]))
            if len(f) == 15:
                values = f[3:6] + f[9:11]
        if not all(math.isfinite(v) for v in values):
            raise ValueError("nonfinite placed actor motion")
        motion.append(values)
    has_motion = any(any(row) for row in motion)
    actors_bin = bytearray((b"MR64AC06" if extended_ropes else b"MR64AC05") + struct.pack(">HHHH", len(actors), len(pickups), len(ropes), int(has_motion)))
    for _, record in actors:
        actors_bin += record
    for record in pickups:
        actors_bin += record
    for record in ropes:
        actors_bin += record["base"]
        if extended_ropes:
            actors_bin += record["binding"]
    if has_motion:
        for row in motion:
            actors_bin += struct.pack(">5f", *row)
    factories, factory_report=compile_factories(conv,actors,objects,actions,targets,clip_sites)
    from n64.tools.mr64particles import compile_particles
    particles,particle_report=compile_particles(conv,objects,actions,targets,actors,actor_record)
    return bytes(out), report, bytes(actors_bin), factories, factory_report, particles, particle_report


def actor_record(tree, event, room, pos, yaw, ident, controller, initial_depth=10.):
    """actors.bin entry from a controller, independently of IS_ENEMY statistics."""
    num = lambda key, default: float(_value(tree, key, str(default)))
    flyer = controller == "bat2"
    radius = num("radius", .5)
    if flyer:
        values = dict(kind=1, flags=0, force=num("max_attack_accel", 120), speed=6.0, walk=6.0,
                      turn=math.pi, attack=num("end_attack_dist", 30), reach=.8,
                      damage=num("health_penalty", .03))
    else:
        bite = num("bite_damage_hi", 0)
        values = dict(kind=2, flags=int(_value(tree, "start_asleep", "false").lower() == "true"),
                      force=num("max_force", 12000), speed=num("run_max_velocity", 4),
                      walk=num("walk_max_velocity", 1.6),
                      turn=math.radians(num("attack_yaw_velocity", 180)),
                      attack=num("max_attack_dist", 12),
                      reach=radius + .5 + num("init_punch_dist", .2),
                      damage=bite if bite else .1)
    if _value(tree,"is_enemy","false").lower()!="true": values["flags"]|=2
    if _value(tree,"behavior","").upper()=="SCARED":
        values["flags"]|=4
        values["turn"]=math.radians(num("yaw_velocity",135))
    if controller in ("movable", "finite_movable"):
        values.update(kind=3,force=0,speed=0,walk=0,turn=0,attack=0,reach=0,damage=0)
    if controller == "cobra":
        values.update(kind=5, flags=0, force=200, speed=0, walk=num("default_target_yaw", 0),
                      turn=num("yaw_change_speed", 0), attack=num("activate_distance", 0),
                      reach=num("attack_distance", 0), damage=0)
        if num("yaw_vary_mag", 0) != 0:
            raise ValueError("cobra oscillating yaw requires a controller clock")
    if controller=="timed":
        values.update(kind=4,force=0,speed=0,walk=0,turn=0,attack=0,reach=0,damage=0)
    physics=int(_value(tree,"gravity_affected","true").lower()=="true") | (2*int(_value(tree,"collide_with_env","true").lower()=="true")) | (4*int(_value(tree,"collide_with_obj","true").lower()=="true"))
    physics |= 8*int(_value(tree,"sphere_punchable","false").lower()=="true")
    if controller in ("movable", "finite_movable") and _value(tree, "collide_with_other", "false").lower() == "true":
        physics |= 16
    life,depth_start,depth_target,depth_period=death_parameters(tree,initial_depth)
    if controller in ("timed", "finite_movable"):life=num("lifetime",0)
    # A flying product may expire while its controller is still alive.
    # Only share the lifetime field when combat has no authored death delay.
    die_actions = tree.find("die_actions")
    if controller == "bat2" and life == 0 and not (die_actions and die_actions.children):
        natural_life = num("lifetime", 0)
        if natural_life > 0:
            life = natural_life
            values["flags"] |= 16
    if controller == "finite_movable": values["flags"] |= 16
    name = ident.upper().encode()[:16].ljust(16, b"\0")
    record = name + struct.pack(">hhBBH4f21f", event, room, values["kind"], values["flags"], physics,
                                *pos, yaw, num("object_health" if controller == "cobra" else "init_health", 1), radius, num("mass", 100),
                                values["force"], values["speed"], values["walk"], values["turn"],
                                values["attack"], values["reach"], values["damage"],
                                num("num_bites_hi", 0), num("lurk_after_bite_time_lo", 3),
                                num("scared_retreat_dist",0),num("bounce_factor",0),life,
                                depth_start,depth_target,depth_period,num("air_resistance_factor",1),num("surface_friction_factor",1),num("gravity_accel_factor",1))
    return ident.upper(), record
