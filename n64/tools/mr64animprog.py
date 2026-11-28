"""Compile controller animation definitions, including inherited sound cues.

MR64AP01: binding/definition/role counts and reserved (four u16).
Bindings: instance/flags:u16, seven first/count pairs:u16, six walk/run f32
parameters (56 bytes). Definitions: clip/flags:u16, fps min/max, start frame,
duration seconds, repeat/maximum duration (five f32, 24 bytes). Keys remain
in animations.bin. For finite clips the last float is the repeat count.
"""
import struct

from src.formats import script

IDLE, MOVE, RUN, ATTACK, HIT, DEATH, SLEEP = range(7)
ROLES = 7
NONE = 0xFFFF
LOOP = 1
IDLE_SEQUENCE = 1
WEIGHTED_FINITE_IDLE = 2


def value(node, key, default=""):
    found = node.find(key)
    return found.args[0] if found and found.args else default


def limits(node, key, default):
    found = node.find(key)
    if not found:
        return float(default), float(default)
    numbers = [float(word) for word in found.args if word not in ("[", "]", "(", ")")]
    if not numbers or len(numbers) > 2:
        raise ValueError(f"invalid animation {key}: {found.args}")
    return min(numbers), max(numbers)


def definitions(library, tree):
    """Resolve nested BASEFILEs and named overrides before reading lists."""
    result = []

    def visit(raw, path):
        node = script.merge_tree(library, raw)
        if node.key in ("animation_list", "default_animation_list"):
            for raw_item in node.children or []:
                if raw_item.children is None:
                    continue
                item = script.merge_tree(library, raw_item)
                name = value(item, "anim").upper()
                if name:
                    result.append(dict(path=path, name=name, tree=item))
            return
        for child in node.children or []:
            if child.children is not None and child.key not in ("body_subobjects", "factory_product_attribs"):
                visit(child, (*path, child.key))

    visit(tree, ())
    return result


def role_of(path):
    if "default_animation_list" in path:
        return IDLE
    for key, role in (("stand_messages", IDLE), ("walk0_messages", MOVE),
                      ("run0_messages", RUN), ("attack_messages", ATTACK),
                      ("punches", ATTACK), ("stuns", HIT), ("hit0_messages", HIT),
                      ("death_messages", DEATH), ("sleep_messages", SLEEP)):
        if key in path:
            return role
    return None


def compile_programs(conv):
    bindings, programs, report = [], [], []
    conv.animation_program_defs = []
    for instance, raw_clips in conv.animation_clips.items():
        tree = conv.animation_trees[instance]
        specs = definitions(conv.library, tree)
        has_stand = any("stand_messages" in s["path"] for s in specs)
        by_role = [[] for _ in range(ROLES)]
        for spec in specs:
            role = role_of(spec["path"])
            if role is None or spec["name"] not in raw_clips:
                continue
            # A controller stand list supersedes the whole generic default list.
            if role == IDLE and has_stand and "default_animation_list" in spec["path"]:
                continue
            by_role[role].append(spec)
        first_counts, resolved = [], []
        flags = IDLE_SEQUENCE if len(by_role[IDLE]) > 1 else 0
        if value(tree, "controller_type").lower() == "cobra":
            if len(by_role[IDLE]) < 2:
                raise ValueError("cobra requires multiple finite default animations")
            flags = WEIGHTED_FINITE_IDLE
        fallback = conv.animation_role_clips[instance]
        for role, items in enumerate(by_role):
            first = len(programs)
            if not items:
                clip = fallback[role] if role < len(fallback) else fallback[IDLE]
                if clip != NONE:
                    items = [dict(name=conv.animation_clip_names[clip], tree=None, path=("legacy_fallback",), clip=clip)]
            for spec in items:
                item = spec["tree"]
                low, high = limits(item, "fps", 30) if item else (30., 30.)
                if low < 0 or high < low:
                    raise ValueError(f"invalid animation FPS: {spec['name']}: {low}..{high}")
                begin = float(value(item, "begin_frame", "0")) if item else 0.
                play_type = value(item, "play_type", "INDEF").upper() if item else "INDEF"
                repeat_low, repeat_high = limits(item, "repeat_value", 1) if item else (1., 1.)
                duration = repeat_low if play_type == "SECONDS" else 0.
                loop = play_type in ("INDEF", "SECONDS")
                repeat = repeat_high if play_type == "SECONDS" else repeat_low if not loop else 0.
                clip = raw_clips[spec["name"]] if item else spec["clip"]
                weight = 0
                if flags == WEIGHTED_FINITE_IDLE and role == IDLE:
                    weight = int(value(item, "weight", "1"))
                    if (play_type != "TIMES" or value(item, "max_repeat") != "1" or
                            repeat_low != repeat_high or not repeat_low.is_integer() or repeat_low < 1 or
                            not 1 <= weight <= 32767):
                        raise ValueError(f"unsupported weighted default animation: {spec['name']}")
                programs.append((clip, (weight << 1) | int(loop), low, high, begin, duration, repeat))
                conv.animation_program_defs.append(dict(instance=instance, clip=clip, role=role,
                                                        name=spec["name"], tree=item))
                resolved.append(dict(role=role, name=spec["name"], fps=[low, high], begin=begin,
                                     path=list(spec["path"]), duration=[duration, repeat] if duration else 0,
                                     repetitions=repeat if not loop else 0, loop=loop))
            first_counts.append((first, len(programs) - first))
        rates = [float(value(tree, key, "0")) for key in
                 ("walk_base_speed", "walk_base_fps", "min_walk_fps",
                  "run_base_speed", "run_base_fps", "min_run_fps")]
        bindings.append((instance, flags, first_counts, rates))
        report.append(dict(instance=instance, roles=resolved, movement=rates))
    # AP02 retains the record layout. Definition flag bits 1..15 encode
    # selection weight for finite default lists with MAX_REPEAT 1.
    magic = b"MR64AP02" if any(b[1] == WEIGHTED_FINITE_IDLE for b in bindings) else b"MR64AP01"
    binary = bytearray(magic + struct.pack(">4H", len(bindings), len(programs), ROLES, 0))
    for instance, flags, counts, rates in bindings:
        binary += struct.pack(">2H", instance, flags)
        for first, count in counts:
            binary += struct.pack(">2H", first, count)
        binary += struct.pack(">6f", *rates)
    for record in programs:
        binary += struct.pack(">2H5f", *record)
    return bytes(binary), dict(bindings=len(bindings), definitions=len(programs), bytes=len(binary), instances=report)
