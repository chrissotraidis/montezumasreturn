"""Event-bound point-radial acceleration fields, including factory children."""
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
    return (b"MR64FZ01"+struct.pack(">HHI",len(records),20,0)+b"".join(records)
            if records else None),dict(fields=report)
