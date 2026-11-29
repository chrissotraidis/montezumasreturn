"""Compile original effect descriptors and WAV64 streams into private assets.

MR64FX02: six u16 counts (samples, cues, player bindings, object bindings,
animation cues, factories), reserved u32; 24-byte header. Sample names are
16 bytes. Descriptors are sample/flags:u16 and six f32 (volume, frequency,
minimum volume, falloff, fade in/out). Bindings: player role/cue:u16;
object event/cue/kind/reserved:u16; animation definition/cue:u16, frame:f32;
factory event/cue:u16 and period:f32, chance:u32, delay/lifetime:f32.
"""
import hashlib
import io
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import wave

from src.formats import script
from mr64animprog import value
from mr64music import audio_cache_lock, music_tools
from xmidi import parse

ROOT = Path(__file__).resolve().parents[2]
PLAYER_KEYS = ("jump_sound", "jump_land_soft_sound", "jump_land_medium_sound",
               "jump_land_hard_sound", "punch_sound", "kick_sound",
               "punch_impact_sound", "kick_impact_sound", "bite_impact_sound",
               "hurt_sound", "default_left_footstep_sound", "default_right_footstep_sound",
               "deathwarp_sound", "deathpic_sound", "rope_climb_sound1", "rope_climb_sound2",
               "swim_sound", "dizzy_sound", "gasp_sound", "bonus_life_sound", "all_treasures_sound")
NON_SOURCED, OVERRIDE, LOOP, TRIGGER, AUTODISABLE = 1, 2, 4, 8, 16
PICKUP, POINT, TOUCH, BUMPER = 1, 2, 3, 4
EFFECTS_BUDGET_BYTES = 16_000_000


def sha(data):
    return hashlib.sha256(data).hexdigest()


def convert_sample(source, name, looping, tools):
    """audioconv64 performs the mono downmix and bandlimited resampling."""
    config, _, renderer, font, audioconv = tools
    midi = name.endswith(".XMI")
    settings = dict(source=sha(source), converter=sha(audioconv.read_bytes()),
                    mono=True, rate=24000 if midi else 22050, codec=2 if midi else 1,
                    loop=looping, container="pcm-only-v1", midi=config if midi else None)
    if not midi:
        # Plain VADPCM streams directly from ROM through async PI DMA. The
        # optional lossless Huffman layer otherwise decodes on the CPU.
        # Include the choice in the key so old Huffman assets are not reused.
        settings["vadpcm_huffman"] = False
    cache = ROOT / "build/n64/effects-cache" / sha(json.dumps(settings, sort_keys=True).encode())
    cache.mkdir(parents=True, exist_ok=True)
    output = cache / "effect.wav64"
    stamp = cache / "complete.json"
    with audio_cache_lock(cache):
        valid = False
        if output.exists() and stamp.exists():
            try:
                valid = json.loads(stamp.read_text()).get("sha256") == sha(output.read_bytes())
            except ValueError:
                pass
        if not valid:
            if midi:
                sequence = parse(source)
                (cache / "events.bin").write_bytes(sequence.binary())
                with (cache / "render.log").open("w") as log:
                    subprocess.run([str(renderer), str(cache / "events.bin"), str(font),
                                    str(cache / "effect.wav"), str(int(looping)), "-18"], stdout=log, check=True)
                if "clipped=0 " not in (cache / "render.log").read_text():
                    raise ValueError(f"effect MIDI render clips: {name}")
            else:
                # Validate the original container before feeding the external tool.
                with wave.open(io.BytesIO(source)) as w:
                    if w.getnchannels() not in (1, 2) or w.getsampwidth() not in (1, 2) or w.getcomptype() != "NONE":
                        raise ValueError(f"unsupported original effect WAV: {name}")
                    if not 4000 <= w.getframerate() <= 96000 or w.getnframes() > 96_000 * 120:
                        raise ValueError(f"unbounded original effect WAV: {name}")
                    pcm = w.readframes(w.getnframes())
                    parameters = w.getparams()
                    if len(pcm) != w.getnframes() * w.getnchannels() * w.getsampwidth():
                        raise ValueError(f"truncated original effect WAV: {name}")
                # Some original RIFFs have editor skip/loop points beyond the
                # converted sample end. Effects use explicit script loops and
                # finite mixer-event restarts, so retain PCM and its format only.
                with wave.open(str(cache / "effect.wav"), "wb") as w:
                    w.setparams(parameters); w.writeframes(pcm)
            with (cache / "compress.log").open("w") as log:
                subprocess.run([str(audioconv), "--wav-mono", "--wav-resample", str(settings["rate"]),
                                "--wav-compress", "2" if midi else "vadpcm,huffman=false", "--wav-loop", "false",
                                "-o", str(cache), str(cache / "effect.wav")], stdout=log, stderr=log, check=True)
            stamp.write_text(json.dumps(dict(sha256=sha(output.read_bytes()))) + "\n")
    return output, dict(name=name, input_sha256=sha(source), wav64_sha256=sha(output.read_bytes()),
                        wav64_bytes=output.stat().st_size, midi=midi, loop=looping, config=settings)


def compile_effects(conv, dest):
    tools = music_tools()
    names, samples, descriptors, descriptor_index = [], [], [], {}
    player, objects, anims, factories = [], [], [], []

    def cue(raw, non_sourced=False, looping=False):
        if raw is None:
            return None
        tree = script.merge_tree(conv.library, raw)
        name = value(tree, "sound").upper()
        if not name or name == "NULL":
            return None
        if not name.endswith((".WAV", ".XMI")):
            raise ValueError(f"unsupported effect resource: {name}")
        loop = value(tree, "loop", str(looping)).lower() == "true"
        key = (name, loop)
        if key not in names:
            source = next((a.read(name) for a in conv.library.archives if any(e.name == name for e in a.entries)), None)
            if source is None:
                raise ValueError(f"missing effect {name}")
            output, report = convert_sample(source, name, loop, tools)
            index = len(names); names.append(key); samples.append(report)
            shutil.copyfile(output, dest / "effects" / f"s{index:03d}.wav64")
        flags = NON_SOURCED if non_sourced else 0
        for field, bit in (("sound_non_sourced", NON_SOURCED), ("sound_override", OVERRIDE),
                           ("sound_trigger", TRIGGER), ("sound_autodisable", AUTODISABLE)):
            if tree.find(field):
                flags = flags | bit if value(tree, field).lower() == "true" else flags & ~bit
        if loop:
            flags |= LOOP
        numbers = tuple(float(value(tree, k, str(default))) for k, default in
                        (("sound_volume", 1), ("sound_frequency", 1), ("sound_min_volume", 0),
                         ("sound_falloff", 10), ("sound_fade_in", 0), ("sound_fade_out", 0)))
        if any(not math.isfinite(n) or n < 0 for n in numbers) or numbers[1] <= 0 or numbers[1] > 4:
            raise ValueError(f"invalid effect descriptor: {name}: {numbers}")
        record = (names.index(key), flags, *numbers)
        if record not in descriptor_index:
            descriptor_index[record] = len(descriptors); descriptors.append(record)
        return descriptor_index[record]

    (dest / "effects").mkdir()
    tree = conv.library.oat_tree("PLAYER")
    for role, key in enumerate(PLAYER_KEYS):
        ident = cue(tree.find(key), True)
        if ident is not None:
            player.append((role, ident))
    for event, tree in enumerate(conv.event_trees):
        kind = value(tree, "object_type").lower()
        pickup = value(tree, "can_pickup", "false").lower() == "true"
        if pickup or kind in ("point_sound", "touch_sensor", "bumper"):
            # PRELOAD's placeholder entries are never runtime sound sources.
            room = conv.event_rooms[event]
            if conv.level.rooms[room].name == "PRELOAD":
                continue
            ident = cue(tree, pickup)
            if ident is not None:
                objects.append((event, ident, PICKUP if pickup else POINT if kind == "point_sound" else BUMPER if kind == "bumper" else TOUCH, 0))
        if kind == "factory":
            product = tree.find("factory_product_attribs")
            if product and value(product, "object_type").lower() == "point_sound":
                ident = cue(product)
                if ident is not None:
                    numbers = [float(value(tree, key, str(default))) for key, default in
                               (("factory_period", 0), ("factory_period_randomness", 0),
                                ("factory_delay", value(tree, "factory_period", "0")),
                                ("factory_product_lifetime", 0))]
                    if numbers[1]<0 or numbers[1]!=int(numbers[1]) or numbers[1]>0xffffffff:
                        raise ValueError("factory sound chance must be a nonnegative integer")
                    numbers[1]=int(numbers[1])
                    if numbers[0] > 0:
                        factories.append((event, ident, *numbers))
    for index, definition in enumerate(conv.animation_program_defs):
        tree = definition["tree"]
        sounds = tree.find("anim_sounds") if tree else None
        for item in (sounds.children or []) if sounds else []:
            ident = cue(item)
            if ident is not None:
                anims.append((index, ident, float(value(item, "sound_startframe", "0"))))
    total = sum(s["wav64_bytes"] for s in samples)
    if total > EFFECTS_BUDGET_BYTES:
        raise ValueError(f"effects exceed full-game 16 MB allocation: {total}")
    binary = bytearray(b"MR64FX02" + struct.pack(">6HI", len(samples), len(descriptors), len(player),
                                              len(objects), len(anims), len(factories), 0))
    for name, _ in names:
        binary += struct.pack(">16s", name.encode())
    for record in descriptors:
        binary += struct.pack(">2H6f", *record)
    for record in player:
        binary += struct.pack(">2H", *record)
    for record in objects:
        binary += struct.pack(">4H", *record)
    for record in anims:
        binary += struct.pack(">2Hf", *record)
    for record in factories:
        binary += struct.pack(">2HfI2f", *record)
    (dest / "effects.bin").write_bytes(binary)
    report = dict(samples=samples, descriptors=len(descriptors), player_bindings=player,
                  object_bindings=objects, animation_cues=anims, factories=factories,
                  metadata_bytes=len(binary), streamed_bytes=total, effects_budget_bytes=EFFECTS_BUDGET_BYTES)
    (dest / "effects.json").write_text(json.dumps(report, indent=2) + "\n")
    return report
