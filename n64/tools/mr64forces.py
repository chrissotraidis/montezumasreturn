"""Point-radial fields and event gates for baked directional fields.

FZ01 retains its 20-byte point records. FZ02 also permits flag 2: event/flags,
room/zone (four u16), then twelve reserved zero bytes. Gating leaves the baked
field's arithmetic and query order intact. FZ03 adds flag 3 for another
room in which the same authored field is active. FZ04 uses the final header
word for the number of trailing 20-byte directional falloff records. Each
record stores room, zone, world center and radius.
"""
import math
import struct
from n64.tools.mr64factory import value
from src.formats import script


def compile_forces(conv):
    records=[];report=[]
    for event,tree in enumerate(conv.event_trees):
        if value(tree,"object_type").lower()!="force_zone":continue
        field=tree.find("force_field")
        kind=value(field,"field_type").lower() if field else ""
        if conv.event_parents[event]<0 and kind!="point_radial":continue
        if not field or kind!="point_radial" or value(field,"effect_type").lower()!="acceleration":
            raise ValueError("unsupported event-bound force field")
        position=field.find("position")
        origin=list(map(float,position.args)) if position else [0.,0.,0.]
        magnitude=float(value(field,"magnitude","0"))
        falloff=value(field,"falloff","false").lower()=="true"
        if len(origin)!=3 or not all(math.isfinite(v) for v in (*origin,magnitude)):
            raise ValueError("invalid point-radial field parameters")
        zone=tree.find("zone")
        if conv.event_instances[event]<0 or not zone or script.zone_box(zone.args) is None:
            raise ValueError("point-radial field requires a body frame and box")
        records.append(struct.pack(">HH4f",event,int(falloff),*origin,magnitude))
        report.append(dict(event=event,parent=conv.event_parents[event],origin=origin,
                           magnitude=magnitude,falloff=falloff))
    gates=[]
    for key,(room,zone) in getattr(conv,'static_force_zones',{}).items():
        event=conv.event_index[key]
        records.append(struct.pack('>4H12x',event,2,room,zone))
        gates.append(dict(event=event,room=room,zone=zone))
    aliases = getattr(conv, "additional_force_gates", ())
    for key,room,zone in aliases:
        event=conv.event_index[key]
        records.append(struct.pack(">4H12x",event,3,room,zone))
        gates.append(dict(event=event,room=room,zone=zone,additional=True))
    profiles = getattr(conv, "force_spheres", {})
    spheres = []
    for key, (room, zone) in getattr(conv, "static_force_zones", {}).items():
        if key in profiles:
            spheres.append(struct.pack(">2H4f", room, zone, *profiles[key]))
    for key, room, zone in aliases:
        if key in profiles:
            spheres.append(struct.pack(">2H4f", room, zone, *profiles[key]))
    version = b"MR64FZ03" if aliases else b"MR64FZ02" if gates else b"MR64FZ01"
    details = {"fields": report}
    if gates:
        details["gates"] = gates
    if spheres:
        version = b"MR64FZ04"
        details["spherical_falloffs"] = len(spheres)
    if not records:
        return None, details
    header = version + struct.pack(">HHI", len(records), 20, len(spheres))
    return header + b"".join(records + spheres), details
