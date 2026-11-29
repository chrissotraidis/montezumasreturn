"""Compile original KIP cubic/quaternion keys and script clip bindings.

MR64AN01 is big-endian. Header: magic, clip count, binding count, reserved.
Clips: name[8], frames:u16, tracks:u16, fps:f32, track offset:u32 (20 bytes).
Bindings: instance:u16, six role clips:u16, reserved:u16 (16 bytes).
Tracks: node:u16, position/rotation key counts:u16, reserved:u16, two u32
key offsets (16 bytes). Each key is a frame float plus twelve floats:
position cubic coefficients or q/a/b quaternions (52 bytes).
"""
import hashlib
import struct

from src.formats import script
from src.formats.kip import parse_kip

NONE = 0xFFFF


def bind_nodes(animation,nodes):
    """Names first; one renamed part may use an otherwise matching index map.

    Skin variants can replace a part's name without changing the authored
    skeleton. Require all other tracks to agree with their explicit indices;
    this is not an arbitrary nearest-name or nearest-pose match.
    """
    bound=[]
    for track in animation.tracks:
        found=[i for i,n in enumerate(nodes) if n.part==track.name]
        if not found:
            found=[i for i,n in enumerate(nodes) if n.part and n.part[2:]==track.name[2:]]
        bound.append(found[0] if len(found)==1 else NONE)
    parts=[i for i,n in enumerate(nodes) if n.part]
    indices=[t.index for t in animation.tracks]
    if (bound.count(NONE)==1 and len(parts)==len(indices) and
            sorted(indices)==list(range(len(parts))) and
            all(node==NONE or node==parts[track.index] for node,track in zip(bound,animation.tracks))):
        missing=bound.index(NONE)
        bound[missing]=parts[indices[missing]]
    return bound


def compile_animations(conv):
    clips, bindings, cache, estimates, unmatched, renamed = [], [], {}, set(), [], []
    clip_bodies = []
    conv.animation_clips = {}
    conv.animation_trees = {}
    conv.animation_role_clips = {}

    def value(tree, key, default=""):
        node = tree.find(key)
        return node.args[0] if node and node.args else default

    def clip(body, name, fps):
        key = body, name, fps
        if key in cache:
            return cache[key]
        raw = None
        for archive in conv.library.archives:
            try:
                raw = archive.read(name + ".KIP")
                break
            except KeyError:
                pass
        if raw is None:
            raise ValueError(f"missing animation {name}.KIP for {body}")
        conv.inputs[name + ".KIP"] = hashlib.sha256(raw).hexdigest()
        animation = parse_kip(raw)
        nodes = conv.object_skeletons[body].nodes
        tracks = []
        for track,node in zip(animation.tracks,bind_nodes(animation,nodes)):
            if node==NONE:
                unmatched.append([body, name, track.name])
                continue
            if nodes[node].part!=track.name:
                renamed.append([body,name,track.name,nodes[node].part])
            if not track.pos or not track.rot:
                raise ValueError(f"empty KIP track {name}/{track.name}")
            tracks.append((node, track))
        index = len(clips)
        cache[key] = index
        clips.append((name, animation.frames, fps, tracks))
        clip_bodies.append(body)
        return index

    def visit(tree, key):
        instance = conv.instance_of.get(key)
        body = value(tree, "body").upper()
        if instance is not None and body in conv.object_skeletons:
            node = tree.find("body_anim")
            names = [n.upper() for n in node.args] if node else []
            defaults = tree.find("default_animation_list")
            rates = {}
            default = None
            for item in (defaults.children or []) if defaults else []:
                name = value(item, "anim").upper()
                if name:
                    rates[name] = float(value(item, "fps", "30"))
                    default = default or name
                    if name not in names:
                        names.append(name)
            if names:
                from mr64animprog import definitions
                for spec in definitions(conv.library, tree):
                    if spec["name"] not in names:
                        names.append(spec["name"])
                for name in names:
                    if name not in rates:
                        estimates.add(name)
                indices = {name: clip(body, name, rates.get(name, 30.)) for name in names}

                def choose(parts, fallback):
                    return next((indices[n] for n in names if any(p in n for p in parts)), fallback)

                idle = indices[default] if default else choose(("STAND", "PNDST", "LOOK", "IDLE"), indices[names[0]])
                move = choose(("WALK", "FLY"), idle)
                run = choose(("RUN", "GLIDE"), move)
                attack = next((indices[n] for n in names if n.endswith("AT") or
                               any(p in n for p in ("ATAK", "ATTACK", "UPCUT", "JAB", "SWAT"))), move)
                hit = choose(("HURT", "OUCH", "PAIN", "STUN"), move)
                death = choose(("DIE", "DEATH"), NONE)
                bindings.append((instance, (idle, move, run, attack, hit, death)))
                conv.animation_clips[instance] = indices
                conv.animation_trees[instance] = tree
                conv.animation_role_clips[instance] = (idle, move, run, attack, hit, death)
        subs = tree.find("body_subobjects")
        children = [s for s in (subs.children or []) if s.children is not None] if subs else []
        for i, child in enumerate(children):
            visit(script.merge_tree(conv.library, child), (*key, i))

    for room in conv.level.rooms:
        name = room.name + ".RAT"
        if name in conv.entries:
            for i, tree in enumerate(script.objects(script.parse(conv.archive.read(name).decode("latin-1")), conv.library)):
                visit(script.merge_tree(conv.library, tree), (room.name, i))

    # A generated boss has its own pose clock. Its hit recovery can finish
    # only when the instance's authored reaction animation advances.
    if getattr(conv, "level_name", "") in ("WATER.LEV", "WATERB.LEV", "WATERX.LEV"):
        for spec in conv.factory_specs:
            if spec["reuse_key"] is None:
                visit(spec["product"], spec["product_key"])

    conv.animation_clip_names = [row[0] for row in clips]
    out = pack_animations(clips, bindings)
    return out, dict(clips=len(clips), bindings=len(bindings), bytes=len(out),
                           clip_models=clip_bodies,
                           estimated_30fps=sorted(estimates), unmatched_tracks=unmatched,
                           renamed_tracks=renamed)


def pack_animations(clips, bindings):
    out = bytearray(b"MR64AN01" + struct.pack(">HHI", len(clips), len(bindings), 0))
    out += bytes(20 * len(clips))
    for instance, roles in bindings:
        out += struct.pack(">8H", instance, *roles, 0)
    for i, (name, frames, fps, tracks) in enumerate(clips):
        offset = len(out)
        struct.pack_into(">8sHHfI", out, 16 + 20 * i, name.encode()[:8], frames, len(tracks), fps, offset)
        out += bytes(16 * len(tracks))
        for j, (node, track) in enumerate(tracks):
            positions = len(out)
            for k in track.pos:
                out += struct.pack(">13f", float(k.frame), *(v for axis in k.cubic for v in axis))
            rotations = len(out)
            for k in track.rot:
                out += struct.pack(">13f", float(k.frame), *k.q, *k.a, *k.b)
            struct.pack_into(">4H2I", out, offset + 16 * j, node, len(track.pos), len(track.rot), 0,
                             positions, rotations)
    return bytes(out)
