"""Compile finite, one-shot physical particle emitters from the disc scripts."""
import copy
import math
import struct
from src.formats import script
from n64.tools.mr64factory import scene_trees,value,body_depth

MAX_TICK=.1
MAX_PARTICLES=1024


def discover(conv):
    specs=[]
    for room,key,tree in scene_trees(conv):
        if value(tree,"object_type").lower()!="factory":continue
        raw=tree.find("factory_product_attribs")
        if not raw:continue
        product=script.merge_tree(conv.library,raw)
        if (value(product,"object_type").lower()!="intelligent_actor" or
                value(product,"controller_type").lower()!="null" or
                value(product,"can_pickup","false").lower()=="true"):continue
        if float(value(product,"lifetime","0"))<=0:raise ValueError("unbounded non-controller factory product")
        description=tree.find("factory_product")
        if not description:raise ValueError("particle factory lacks product frame")
        product=copy.deepcopy(product)
        product.children=[n for n in product.children if n.key!="objstr"]
        product.children.append(script.Node("objstr",description.args[:]))
        specs.append(dict(room=room,key=key,tree=tree,product=product,
                          product_key=(*key,"particle"),reuse_key=None))
    conv.particle_specs=specs
    conv.template_keys.update(s["product_key"] for s in specs)
    handled={value(s["tree"],"id") for s in specs}
    conv.factory_deferred=[s for s in conv.factory_deferred if s["id"] not in handled]
    if conv.factory_deferred:raise ValueError("unhandled finite factory products")


def compile_particles(conv,objects,actions,targets,actors,actor_pack):
    actor_of={struct.unpack_from(">h",record,16)[0]:i for i,(_,record) in enumerate(actors)}
    records=[];report=[];capacity=0
    for spec in conv.particle_specs:
        event=conv.event_index[spec["key"]]
        prototype_event=conv.event_index[spec["product_key"]]
        prototype=objects[prototype_event]["instance"]
        on=[];off=[]
        for owner,obj in enumerate(objects):
            for event_list,(first,count) in enumerate(obj["lists"]):
                for action in actions[first:first+count]:
                    start,number=action["target"]
                    if event not in targets[start:start+number]:continue
                    for destination,command in action["messages"]:
                        if destination!=4:continue
                        if command==8:raise ValueError("particle PRODUCE needs a separate capacity proof")
                        if command not in (1,2):continue
                        if event_list!=5 or owner not in actor_of:raise ValueError("particle factory is not PREDEATH-only")
                        (on if command==1 else off).append((owner,action["delay"]))
        if len(on)!=1 or len(off)!=1 or on[0][0]!=off[0][0] or off[0][1]<=on[0][1]:
            raise ValueError("particle emitter needs one bounded ON/OFF burst")
        if any(s["reuse_key"] and conv.event_index[s["reuse_key"]]==on[0][0] for s in conv.factory_specs):
            raise ValueError("respawning particle producer needs a lifetime-based pool proof")
        tree,product=spec["tree"],spec["product"]
        if value(tree,"on","true").lower()!="false":raise ValueError("particle emitter must start OFF")
        period=float(value(tree,"factory_period","0"));life=float(value(product,"lifetime","0"))
        delay=float(value(tree,"factory_delay",str(period)))
        chance=float(value(tree,"factory_period_randomness","0"))
        if period<=0 or life<=0 or delay<0 or chance<0 or int(chance)!=chance:raise ValueError("invalid particle clock")
        bound=math.ceil((off[0][1]-on[0][1]+2*MAX_TICK)/period)+1
        if bound>65535:raise ValueError("particle burst bound exceeds metadata")
        capacity+=bound
        frame=list(map(float,product.find("objstr").args[1:]))
        if len(frame)!=15:raise ValueError("invalid particle product frame")
        factors=[]
        for field in ("scale_factor_low","scale_factor_high"):
            node=tree.find(field);factor=list(map(float,node.args)) if node else [1.,1.,1.]
            if len(factor)!=3 or any(x<=0 for x in factor):raise ValueError("invalid particle random scale")
            factors.extend(factor)
        room=conv.level.rooms.index(spec["room"])
        _,physical=actor_pack(product,prototype_event,room,(0,0,0),frame[7],"","movable",body_depth(conv,product))
        records.append(struct.pack(">HHHHffIf18f",event,prototype,room,bound,period,delay,int(chance),life,
                                   *frame[:12],*factors)+physical)
        report.append(dict(factory=value(tree,"id"),prototype=prototype,period=period,chance=int(chance),
                           lifetime=life,on_seconds=off[0][1]-on[0][1],maximum_productions=bound,
                           local_velocity=frame[3:6],angular_velocity=frame[9:12]))
    capacity=1<<(max(1,capacity)-1).bit_length()
    if capacity>MAX_PARTICLES:raise ValueError(f"particle pool needs {capacity}, budget {MAX_PARTICLES}")
    data=b"MR64PT01"+struct.pack(">HHf",len(records),capacity,MAX_TICK)+b"".join(records)
    return data,dict(emitters=report,capacity=capacity,max_tick=MAX_TICK,bytes=len(data),
                     transient_particles=True,persistent_emitter_clocks=True)
