"""Discover bounded gameplay products in the player's level scripts.

Point-sound factories remain in the effects converter. Feather emitters are
reported separately. Replacements reuse their proven slot; other products
reserve dormant slots from their authored production sites.
"""
import copy
import math
import struct

from src.formats import script


def value(tree, key, default=""):
    node = tree.find(key)
    return node.args[0] if node and node.args else default


def canonical(tree, placement=False):
    def token(word):
        try:
            return float(word)
        except ValueError:
            return word.upper()
    children = [c for c in tree.children or () if not placement or c.key != "objstr"]
    return (tuple(token(v) for v in tree.args),
            tuple((c.key, canonical(c)) for c in sorted(children, key=lambda c: c.key)))


def object_trees(library, tree, room, key):
    yield room, key, tree
    block = tree.find("body_subobjects")
    children = [n for n in block.children or () if n.children is not None] if block else []
    for i, child in enumerate(children):
        yield from object_trees(library, script.merge_tree(library, child), room, (*key, i))


def scene_trees(conv):
    for room in conv.level.rooms:
        name = room.name + ".RAT"
        if name not in conv.entries:
            continue
        for i, raw in enumerate(script.objects(script.parse(conv.archive.read(name).decode("latin-1")), conv.library)):
            yield from object_trees(conv.library, script.merge_tree(conv.library, raw), room, (room.name, i))


def produced_factories(entry):
    """Named targets of an authored animation-entry factory PRODUCE message."""
    action = entry.find("action")
    if not action or value(action, "type").lower() != "message":
        return ()
    messages = action.find("message_list")
    if not messages or not any(value(m, "target").lower() == "factory" and
                               value(m, "contents").lower() == "produce" for m in messages.children or ()):
        return ()
    targets = entry.find("targets")
    return tuple((n.args[0] if n.args else n.key).upper() for n in targets.children or ()) if targets else ()


def discover(conv):
    trees = list(scene_trees(conv))
    from n64.tools.mr64animprog import definitions
    clip_factories = set()
    for _, _, owner in trees:
        if value(owner, "controller_type").lower() != "cobra":
            continue
        for definition in definitions(conv.library, owner):
            block = definition["tree"].find("enter_actions")
            for entry in block.children or () if block else ():
                clip_factories.update(produced_factories(entry))
    specs, deferred = [], []
    lineages = {}
    for room, key, tree in trees:
        if value(tree, "object_type").lower() != "factory":
            continue
        raw = tree.find("factory_product_attribs")
        if not raw:
            continue
        product = script.merge_tree(conv.library, raw)
        controller = value(product, "controller_type").lower()
        pickup = value(product, "can_pickup", "false").lower() == "true"
        children=product.find("body_subobjects")
        timed=(value(product,"object_type").lower()=="body_object" and
               children is not None and bool(children.children) and
               all(value(script.merge_tree(conv.library,c),"object_type").lower()=="force_zone"
                   for c in children.children))
        only_child = (script.merge_tree(conv.library, children.children[0])
                      if children is not None and len(children.children or ()) == 1 else None)
        light_carrier = (
            value(product, "object_type").lower() == "body_object"
            and value(product, "body").lower() == "dummy"
            and all(value(product, k).lower() == "false" for k in
                    ("body_collide", "body_bounds_collide", "body_sphere_collide"))
            and not product.find("lifetime") and only_child is not None
            and value(only_child, "object_type").lower() == "light"
            and value(only_child, "light_type").lower() == "point")
        if light_carrier and not getattr(conv, "preserve_light_frames", False):
            raise ValueError("a factory-produced point light requires scene lighting")
        if timed:
            life=float(value(product,"lifetime","0"))
            if not math.isfinite(life) or life<=0:
                raise ValueError("force factory product requires a finite positive lifetime")
        if value(product, "object_type").lower() == "point_sound":
            continue
        finite_movable = (value(tree, "id").upper() in clip_factories and controller == "null" and
                          value(product, "object_type").lower() == "intelligent_actor")
        if finite_movable:
            life = float(value(product, "lifetime", "0"))
            if not math.isfinite(life) or life <= 0:
                raise ValueError("animation-produced body requires a finite positive lifetime")
        if not finite_movable and controller not in ("land", "bat2") and not pickup and not timed and not light_carrier:
            deferred.append(dict(key=key, id=value(tree, "id"), body=value(product, "body"),
                                 object_type=value(product, "object_type"), controller=controller))
            continue
        if float(value(tree, "factory_period", "0")) != 0:
            raise ValueError("periodic gameplay factory requires a lifetime-bounded pool")
        for field in ("scale_factor_low", "scale_factor_high"):
            node = tree.find(field)
            if node and any(float(v) != 1 for v in node.args):
                raise ValueError("gameplay factory random scale is not yet supported")
        description = tree.find("factory_product")
        if not description:
            raise ValueError("gameplay factory lacks FACTORY_PRODUCT")
        product = copy.deepcopy(product)
        product.children = [c for c in product.children if c.key != "objstr"]
        product.children.append(script.Node("objstr", description.args[:]))
        if timed or light_carrier:
            frame=list(map(float,description.args[1:]))
            if len(frame)!=15 or any(frame[k] for k in (3,4,5,9,10,11)):
                raise ValueError("force and light carriers require a stationary product frame")
        reuse = None
        ident = value(product, "id").upper()
        if ident:
            matches = [(candidate_key, candidate) for _, candidate_key, candidate in trees
                       if value(candidate, "id").upper() == ident and
                       value(candidate, "controller_type").lower() in ("land", "bat2")]
            if len(matches) == 1:
                candidate_key, candidate = matches[0]
                if canonical(candidate, True) == canonical(product, True):
                    _, angles, scale = script.object_frame(candidate)
                    _, new_angles, new_scale = script.object_frame(product)
                    if scale == new_scale and angles[0::2] == new_angles[0::2]:
                        reuse = candidate_key
        # Reserve one dormant lineage per authored production site. This is
        # a storage bound, not permission to overwrite a live product. The
        # runtime reports exhaustion when repeated sites exceed this pool.
        ident = value(tree, "id").upper()
        sites = 0
        for _, _, source in trees:
            for list_name in ("enter_actions", "exit_actions", "trigger_actions", "actions", "death_actions", "predeath_actions", "die_actions"):
                block = source.find(list_name)
                for entry in block.children or () if block else ():
                    action = entry.find("action")
                    messages = action.find("message_list") if action else None
                    produces = sum(value(m, "target").lower() == "factory" and
                                   value(m, "contents").lower() == "produce"
                                   for m in messages.children or ()) if messages else 0
                    targets = entry.find("targets")
                    matches = sum((n.args[0] if n.args else n.key).upper() == ident
                                  for n in targets.children or ()) if targets else 0
                    sites += produces * matches
        slots = 1 if reuse else max(1, sites)
        if finite_movable:
            # Room for the observed overlapping pair plus two spare lineages.
            # The runtime explicitly rejects saturation before changing a live slot.
            slots = max(4, slots)
        for slot in range(slots):
            product_key = (*key, "product") if slots == 1 else (*key, "product", slot)
            if reuse is None:
                # A produced actor can itself carry finite death factories.
                ancestors = next((lineages[key[:n]] for n in range(len(key), 1, -1)
                                  if key[:n] in lineages), ())
                signature = canonical(product, placement=True)
                if signature in ancestors:
                    raise ValueError("recursive factory product needs an explicit pool")
                lineages[product_key] = (*ancestors, signature)
                trees.extend(object_trees(conv.library, product, room, product_key))
            specs.append(dict(room=room, key=key, tree=tree, product=product,
                              product_key=product_key, reuse_key=reuse, finite_movable=finite_movable,
                              physical=controller not in ("land", "bat2"),timed=timed or light_carrier,light_carrier=light_carrier))
    conv.carrier_light_keys = {(*s["product_key"], 0) for s in specs if s["light_carrier"]}
    # Both WOODX boss projectiles carry a point at their gameplay origin
    # across four measured generations, independently of the visual mesh.
    projectiles = {("MFACT", "DIZZY"): ("DLIGHT", (0., 1., 0.)),
                   ("MEXFACT", "EXPLODE"): ("MEXLIGHT", (0., 0., 0.))}
    conv.projectile_light_keys = set()
    for spec in specs:
        owner = spec["product"]
        match = projectiles.get((value(spec["tree"], "id").upper(), value(owner, "id").upper()))
        if not match or spec["reuse_key"] is not None or value(owner, "controller_type").lower() != "bat2":
            continue
        root = spec["product_key"]
        for _, key, child in object_trees(conv.library, owner, spec["room"], root):
            if (key[:-1] == root and value(child, "id").upper() == match[0] and
                    value(child, "object_type").lower() == "light" and
                    value(child, "light_type").lower() == "point" and
                    script.object_frame(child)[0] == match[1]):
                conv.projectile_light_keys.add(key)
    conv.factory_specs = specs
    conv.factory_deferred = deferred
    conv.template_keys = {s["product_key"] for s in specs if s["reuse_key"] is None}


def is_template(conv, key):
    return any(key[:len(root)] == root for root in conv.template_keys)


def model_depths(model):
    """Original part depth; unlabelled wrapper frames do not count as parts."""
    inherited=[];result=[]
    for node in model.nodes:
        depth=(inherited[node.parent] if node.parent>=0 else -1)+int(bool(node.part))
        inherited.append(depth)
        if depth>=255:raise ValueError("model hierarchy exceeds depth metadata")
        result.append(depth if node.part else 255)
    return result


def body_depth(conv,tree):
    name=value(tree,"body").upper()
    model=conv.object_skeletons.get(name)
    return max((d for d in model_depths(model) if d!=255),default=-1)+1 if model else 0


def death_parameters(tree, initial_depth=10.):
    lifetime = float(value(tree, "die_time", "0"))
    start, target, period = float(initial_depth), float(initial_depth), 0.  # supplied by original model topology
    block = tree.find("die_actions")
    if block:
        for entry in block.children or ():
            action = entry.find("action")
            messages = action.find("message_list") if action else None
            for message in messages.children or () if messages else ():
                destination, command = value(message, "target").lower(), value(message, "contents").lower()
                if destination == "object" and command == "set_lifetime":
                    lifetime = float(value(message, "lifetime", "0"))
                if destination == "body" and command == "target_scale_depth":
                    target = float(value(message, "scale", "10"))
                    period = float(value(message, "period", "0"))
    return lifetime, start, target, period


def compile_factories(conv, actors, objects, actions, targets, clip_sites=()):
    entries, report = [], []
    actor_of = {struct.unpack_from(">h", record, 16)[0]: i for i, (_, record) in enumerate(actors)}
    for spec in conv.factory_specs:
        factory = conv.event_index[spec["key"]]
        root = conv.event_index[spec["reuse_key"] or spec["product_key"]]
        actor = actor_of[root]
        producers = []
        for owner, obj in enumerate(objects):
            for event_list, (first, count) in enumerate(obj["lists"]):
                for action in actions[first:first+count]:
                    start, number = action["target"]
                    if factory in targets[start:start+number] and (4, 8) in action["messages"]:
                        if spec["reuse_key"] and (event_list != 4 or owner not in actor_of):
                            raise ValueError("gameplay factory is not exclusively death-produced")
                        if spec["reuse_key"] and owner != root:
                            raise ValueError("replacement slot has another producer")
                        producers.append(owner)
        for owner, first, count in clip_sites:
            for action in actions[first:first + count]:
                start, number = action["target"]
                if factory in targets[start:start + number] and (4, 8) in action["messages"]:
                    producers.append(owner)
        if not producers:
            raise ValueError("gameplay factory has no supported producer")
        line = spec["product"].find("objstr").args[1:]
        numbers = [float(v) for v in line]
        if len(numbers) != 15 or numbers[6] != 0 or numbers[8] != 0 :
            raise ValueError("unsupported factory product frame")
        entries.append(struct.pack(">HH12f", factory, actor, *numbers[:3], *numbers[3:6], *numbers[6:9], *numbers[9:12]))
        report.append(dict(factory=value(spec["tree"], "id"), actor=actor, event=root,
                           reused=spec["reuse_key"] is not None, producers=producers))
    data = b"MR64FC02" + struct.pack(">HHI", len(entries), 0, 0) + b"".join(entries)
    return data, dict(factories=report, deferred_visual_products=conv.factory_deferred,
                      reused=sum(r["reused"] for r in report), bytes=len(data))
