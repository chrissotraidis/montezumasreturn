"""Extract private swimming defaults and normal-water force parameters.

Measured breath, drowning and surface controls stay separate from extracted defaults.
Native force/contact parity remains a verification requirement.
"""
import struct

from n64.tools.mr64defaults import retail_numbers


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
    digest,number=retail_numbers(conv)
    period=number(0x454e1c)
    turn=number(0x4e3dbe)
    values=[-number(0x4e1c20,"d"),number(0x447a39)/100,number(0x454e79)*period,number(0x454e7e)*period,
            number(0x454e3c)*number(0x4e3db6,"d"),period,
            number(0x454eaa),turn,turn/2,30.,1/15,
            number(0x4e1bb7,"d"),number(0x4e1c30,"d"),number(0x457ef2),.2]
    names=("surface_band","linear_drag","impulse","strong_impulse","boost_acceleration",
           "period","surface_impulse","angular_acceleration","pitch_limit","breath_seconds","drowning_health_rate",
           "buoyancy_gain","buoyancy_top","turn_rate","surface_dive_angle")
    return b"MR64SW03"+struct.pack(">15f",*values),dict(zones=len(waters),
        submerged_zones=sum(t.find("object_type").args[0].lower()=="water_zone" for t in waters),
        executable_sha256=digest,parameters=dict(zip(names,values)),
        measured_fit=["breath_seconds","drowning_health_rate","surface_dive_angle"],drag_force_coefficient=number(0x447a39),player_mass=100,
        source_addresses=["454e1c","454e79","454e7e","454e3c","4e3db6","454eaa","4e3dbe",
                          "4e1c20","447a39","4e1bb7","4e1c30","457ef2"])
