"""Compile finite bursts or explicit-budget continuous physical emitters."""
import copy
import math
import struct
from src.formats import script
from n64.tools.mr64factory import scene_trees,value,body_depth

MAX_TICK=.1
MAX_PARTICLES=1024


def continuous_children(conv,spec):
    """Validate the child behavior represented by the PT02 scheduler."""
    children=spec["product"].find("body_subobjects")
    result={};bindings=[]
    for index,raw in enumerate(children.children or () if children else ()):
        tree=script.merge_tree(conv.library,raw)
        kind=value(tree,"object_type").lower()
        if kind not in ("light","point_sound") or kind in result:
            raise ValueError("continuous particle needs at most one point light and sound child")
        frame=list(map(float,tree.find("objstr").args[1:])) if tree.find("objstr") else [0.]*12+[1.]*3
        if (len(frame)!=15 or any(not math.isfinite(v) for v in frame) or
                any(frame[3:12]) or frame[12:]!=[1.,1.,1.] or tree.find("body_subobjects") or
                tree.find("path") or tree.find("additional_active_rooms") or
                any(float(v) for key in ("body_rotation","body_offset") for v in (tree.find(key).args if tree.find(key) else ()))):
            raise ValueError("continuous particle child requires a stationary local offset")
        event=conv.event_index[(*spec["product_key"],index)]
        if value(tree,"enabled","true").lower()=="false":
            raise ValueError("continuous particle child enable controller is unsupported")
        if kind=="light":
            from n64.tools.mr64lighting import compile_particle_light_keys
            compile_particle_light_keys([(event,tree)]) # validate before emitting the profile
            intensity=float(value(tree,"light_intensity","-1"))
            if not math.isfinite(intensity) or intensity<0:
                raise ValueError("continuous particle light needs finite intensity")
            bindings.append((event,tree));result[kind]=(event,intensity,frame[:3])
        else:
            delay=float(value(tree,"sound_delay","0"))
            if not value(tree,"sound") or not math.isfinite(delay) or delay<0:
                raise ValueError("invalid continuous particle child sound")
            result[kind]=(event,delay,frame[:3])
    return result,bindings


def discover(conv):
    specs=[]
    detached = {s["key"] for s in getattr(conv, "factory_specs", ()) if s.get("finite_movable")}
    for room,key,tree in scene_trees(conv):
        if key in detached or value(tree,"object_type").lower()!="factory":continue
        raw=tree.find("factory_product_attribs")
        if not raw:continue
        product=script.merge_tree(conv.library,raw)
        if (value(product,"object_type").lower()!="intelligent_actor" or
                value(product,"controller_type").lower() not in ("null", "bubble") or
                value(product,"can_pickup","false").lower()=="true"):continue
        bubble = value(product, "controller_type").lower() == "bubble"
        if bubble:
            def vector(name):
                node = product.find(name)
                return tuple(map(float, node.args)) if node else ()
            if (vector("float_velocity") != (0, 1, 0) or vector("warble_factor") != (1, 0, 1)
                    or value(product, "body_sprite_mode").lower() != "on"):
                continue  # Keep the original path, body and controller in the deferred diagnostic.
        if float(value(product,"lifetime","0"))<=0:raise ValueError("unbounded non-controller factory product")
        description=tree.find("factory_product")
        if not description:raise ValueError("particle factory lacks product frame")
        product=copy.deepcopy(product)
        product.children=[n for n in product.children if n.key!="objstr"]
        product.children.append(script.Node("objstr",description.args[:]))
        specs.append(dict(room=room,key=key,tree=tree,product=product,
                          product_key=(*key,"particle"),reuse_key=None,bubble=bubble))
    conv.particle_specs=specs
    conv.template_keys.update(s["product_key"] for s in specs)
    handled = {s["key"] for s in specs}
    conv.factory_deferred = [s for s in conv.factory_deferred if s["key"] not in handled]
    if conv.factory_deferred:
        details = []
        for factory in conv.factory_deferred:
            path = "/".join(map(str, factory["key"]))
            fields = ", ".join(f"{field}={factory[field]}" for field in
                               ("object_type", "controller", "body") if factory[field])
            details.append(f"{path} {factory['id'] or '(unnamed)'} ({fields})")
        raise ValueError("unsupported factory products: " + "; ".join(details))


def compile_particles(conv,objects,actions,targets,actors,actor_pack):
    actor_of={struct.unpack_from(">h",record,16)[0]:i for i,(_,record) in enumerate(actors)}
    records=[];report=[];capacity=0;profile=None;light_bindings=[]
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
        bounded=(len(on)==1 and len(off)==1 and on[0][0]==off[0][0] and off[0][1]>on[0][1]
                 and value(spec["tree"],"on","true").lower()=="false")
        continuous=not bounded
        if profile is not None and continuous!=profile:
            raise ValueError("mixed finite and continuous particle profiles need separate scheduling")
        profile=continuous
        if bounded and any(s["reuse_key"] and conv.event_index[s["reuse_key"]]==on[0][0] for s in conv.factory_specs):
            raise ValueError("respawning particle producer needs a lifetime-based pool proof")
        tree,product=spec["tree"],spec["product"]
        children=product.find("body_subobjects")
        if spec.get("bubble") and bounded:
            raise ValueError("bubble requires a continuous emitter")
        if bounded and children and children.children:
            raise ValueError("finite particle child effects require persistent scheduling")
        if continuous and not getattr(conv,"preserve_light_frames",False):
            raise ValueError("continuous particles require --scene-lighting and retained child frames")
        period=float(value(tree,"factory_period","0"));life=float(value(product,"lifetime","0"))
        delay=float(value(tree,"factory_delay",str(period)))
        chance=float(value(tree,"factory_period_randomness","0"))
        if any(not math.isfinite(v) for v in (period,life,delay,chance)) or period<=0 or life<=0 or delay<0 or chance<0 or int(chance)!=chance:raise ValueError("invalid particle clock")
        if continuous and chance>1:raise ValueError("continuous random factory chance requires native RNG integration")
        # Hidden products can accumulate independently of gameplay lifetime.
        # Every continuous emitter may use the shared pool, until explicit
        # exhaustion; this storage budget is NOT a native lifetime bound.
        bound=MAX_PARTICLES if continuous else math.ceil((off[0][1]-on[0][1]+2*MAX_TICK)/period)+1
        if bound>65535:raise ValueError("particle burst bound exceeds metadata")
        capacity=max(capacity,bound) if continuous else capacity+bound
        frame=list(map(float,product.find("objstr").args[1:]))
        if len(frame)!=15 or any(not math.isfinite(v) for v in frame):raise ValueError("invalid particle product frame")
        factors=[]
        for field in ("scale_factor_low","scale_factor_high"):
            node=tree.find(field);factor=list(map(float,node.args)) if node else [1.,1.,1.]
            if len(factor)!=3 or any(not math.isfinite(x) or x<=0 for x in factor):raise ValueError("invalid particle random scale")
            factors.extend(factor)
        room=conv.level.rooms.index(spec["room"])
        _,physical=actor_pack(product,prototype_event,room,(0,0,0),frame[7],"","movable",body_depth(conv,product))
        record=struct.pack(">HHHHffIf18f",event,prototype,room,bound,period,delay,int(chance),life,*frame[:12],*factors)+physical
        if continuous:
            if value(product,"body_sprite_mode","off").lower() not in ("on","off"):
                raise ValueError("unsupported particle sprite mode")
            sprite=value(product,"body_sprite_mode","off").lower()=="on"
            if sprite and (any(factors[k]!=factors[k//3*3] for k in range(6)) or
                           len(set(frame[12:]))!=1 or any(frame[6:12])):
                raise ValueError("continuous sprite requires uniform scale and no physical rotation")
            children,bindings=continuous_children(conv,spec);light_bindings.extend(bindings)
            sound_event,sound_delay,sound_position=children.get("point_sound",(0xffff,0.,[0.,0.,0.]))
            light_event,intensity,light_position=children.get("light",(0xffff,0.,[0.,0.,0.]))
            record+=struct.pack(">IHH8f",1|(2 if sprite else 0)|(4 if spec.get("bubble") else 0),sound_event,light_event,sound_delay,intensity,*sound_position,*light_position)
        records.append(record)
        report.append(dict(factory=value(tree,"id"),prototype=prototype,period=period,chance=int(chance),
                           lifetime=life,**(dict(maximum_live_products=bound,shared_storage=True,exhaustion="explicit_error",lifetime_bound=False) if continuous else dict(on_seconds=off[0][1]-on[0][1],maximum_productions=bound)),
                           local_velocity=frame[3:6],angular_velocity=frame[9:12]))
    capacity=1<<(max(1,capacity)-1).bit_length()
    if capacity>MAX_PARTICLES:raise ValueError(f"particle pool needs {capacity}, budget {MAX_PARTICLES}")
    conv.particle_light_bindings=light_bindings
    data=(b"MR64PT02" if profile else b"MR64PT01")+struct.pack(">HHf",len(records),capacity,MAX_TICK)+b"".join(records)
    return data,dict(emitters=report,capacity=capacity,max_tick=MAX_TICK,bytes=len(data),
                     transient_particles=not profile,persistent_emitter_clocks=True,
                     **(dict(profile="continuous",persistent_live_products=True,exhaustion="explicit_error",native_live_bound_proven=False) if profile else {}))
