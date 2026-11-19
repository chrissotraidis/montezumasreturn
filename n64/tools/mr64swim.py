"""Extract private swimming defaults and normal-water force parameters.

The measured breath duration stays separate from directly extracted defaults.
Native force/contact parity remains a verification requirement.
"""
import hashlib
import struct

from scripts.audit_binary import Binary, pe_report


def validate_water_frame(instances,index):
    """Surface queries currently require an upright, unattached box frame."""
    while index>=0:
        frame=instances[index]
        rotation,scale,paths,flags,intrinsic=frame[3],frame[4],frame[5],frame[6],frame[8]
        tilted=abs(rotation[0])>1e-6 or abs(rotation[2])>1e-6
        tilted|=abs(intrinsic[3])>1e-6 or abs(intrinsic[5])>1e-6 or intrinsic[4]<0
        tilted|=any(p[0] in (1,2) and (abs(p[6][0])>1e-6 or abs(p[6][2])>1e-6) for p in paths)
        if tilted or any(s<=0 for s in scale) or flags&0xfc:
            raise ValueError("unsupported tilted, reflected or attached swimming volume")
        index=(flags>>16)-1


def compile_swim(conv):
    waters=[t for t in conv.event_trees if t.find("object_type") and
            t.find("object_type").args[0].lower() in ("normal_water_zone", "water_zone")]
    if not waters:
        return None, dict(zones=0)
    executable=getattr(conv,"executable",None)
    if executable is None:
        raise ValueError("swimming conversion requires the retail executable beside the archive")
    data=executable.read_bytes()
    digest=hashlib.sha256(data).hexdigest()
    if digest!="14a6b639f538d15b6920b66f92d981d96d0881b6b29b2831ba5927af6ba8f15b":
        raise ValueError("unsupported executable for swimming defaults")
    binary=Binary(data)
    pe=pe_report(binary,binary.u32(60))
    def number(va,fmt="f"):
        for section in pe["sections"]:
            delta=va-pe["image_base"]-section["rva"]
            if 0<=delta and delta+struct.calcsize("<"+fmt)<=section["raw_size"]:
                return binary.unpack(fmt,section["raw_offset"]+delta)[0]
        raise ValueError("swimming default is outside file-backed executable data")
    period=number(0x454e1c)
    turn=number(0x4e3dbe)
    values=[-number(0x4e1c20,"d"),number(0x447a39)/100,number(0x454e79)*period,number(0x454e7e)*period,
            number(0x454e3c)*number(0x4e3db6,"d"),period,
            number(0x454eaa),turn,turn/2,30.,number(0x4e5c38,"d"),
            number(0x4e1bb7,"d"),number(0x4e1c30,"d")]
    names=("surface_band","linear_drag","impulse","strong_impulse","boost_acceleration",
           "period","surface_impulse","turn_rate","pitch_limit","breath_seconds","refill_rate",
           "buoyancy_gain","buoyancy_top")
    return b"MR64SW02"+struct.pack(">13f",*values),dict(zones=len(waters),
        submerged_zones=sum(t.find("object_type").args[0].lower()=="water_zone" for t in waters),
        executable_sha256=digest,parameters=dict(zip(names,values)),
        measured_fit=["breath_seconds"],drag_force_coefficient=number(0x447a39),player_mass=100,
        source_addresses=["454e1c","454e79","454e7e","454e3c","4e3db6","454eaa","4e3dbe","4e5c38",
                          "4e1c20","447a39","4e1bb7","4e1c30"])
