"""Material dictionary for explicitly opted-in lit geometry; no game data."""
import math
import struct


class MaterialTable:
    def __init__(self, maximum=4096):
        if not 1<=maximum<=4096:
            raise ValueError('material dictionary budget must be in 1..4096')
        self.maximum=maximum
        self.records=[]
        self.indices={}

    def add(self, normal, albedo, ambient, diffuse):
        normal=tuple(map(float,normal));albedo=tuple(map(float,albedo))
        if len(normal)!=3 or len(albedo)!=3 or not all(math.isfinite(v) for v in (*normal,*albedo,ambient,diffuse)):
            raise ValueError('invalid light material fields')
        if any(v<0 for v in albedo):
            raise ValueError('negative light material coefficient')
        length=math.sqrt(sum(v*v for v in normal))
        if not math.isfinite(length) or length<=0:
            raise ValueError('light material needs a nonzero normal')
        normal=tuple(v/length for v in normal)
        try:
            # The original stores diffuse as f32 before its double 0.05 scale.
            diffuse=struct.unpack('>f',struct.pack('>f',diffuse))[0]
            record=struct.pack('>8f',*normal,*albedo,ambient,.05*diffuse)
        except (OverflowError,struct.error) as error:
            raise ValueError('light material exceeds f32') from error
        if not all(math.isfinite(v) for v in struct.unpack('>8f',record)):
            raise ValueError('non-finite packed light material')
        if record not in self.indices:
            if len(self.records)>=self.maximum:
                raise ValueError('light material dictionary budget exceeded')
            self.indices[record]=len(self.records)
            self.records.append(record)
        return self.indices[record]

    def binary(self):
        if not self.records:
            raise ValueError('empty light material dictionary')
        return b'MR64LM01'+struct.pack('>HHI',len(self.records),0,0)+b''.join(self.records)


def compile_particle_light_keys(bindings):
    """Encode authored point-child controllers; this does not admit a scene.

    MR64PL01: 16-byte header (count u16, six zero bytes), followed by
    event u16 / reserved u16 / key count u32 / period f32 / eight RGB f32 keys.
    Unused keys are zero. Other child-light behavior is validated by the profile.
    """
    from n64.tools.mr64factory import value
    if len(bindings)>32:
        raise ValueError('particle light controller budget exceeded')
    events=set();records=[]
    for event,tree in bindings:
        if not isinstance(event,int) or not 0<=event<0xffff or event in events:
            raise ValueError('invalid or duplicate particle light event')
        if value(tree,'object_type').lower()!='light' or value(tree,'light_type','point').lower()!='point':
            raise ValueError('particle light requires a point child')
        base=tree.find('light_color')
        if base and tuple(map(float,base.args))!=(1.,1.,1.):
            raise ValueError('particle light base color requires separate binding')
        if tree.find('intensity_controller') or float(value(tree,'intensity_fraction','1'))!=1:
            raise ValueError('particle light intensity controller requires separate binding')
        if tree.find('affected_rooms'):
            raise ValueError('particle light affected-room override requires separate binding')
        controller=tree.find('color_controller')
        if controller:
            if value(controller,'type').lower()!='key' or float(value(controller,'position','0'))!=0:
                raise ValueError('unsupported particle light color controller')
            keys=controller.find('keys')
            colors=[tuple(map(float,node.args)) for node in (keys.children or ())] if keys else []
            period=float(value(controller,'period','0'))
        else:
            colors=[(1.,1.,1.)];period=1.
        if not 1<=len(colors)<=8 or any(len(color)!=3 for color in colors) or not math.isfinite(period) or period<=0:
            raise ValueError('invalid particle light keys')
        if any(not math.isfinite(v) or v<0 for color in colors for v in color):
            raise ValueError('invalid particle light color')
        values=[v for color in colors for v in color]+[0.]*(3*(8-len(colors)))
        try:
            record=struct.pack('>HHIf24f',event,0,len(colors),period,*values)
        except (OverflowError,struct.error) as error:
            raise ValueError('particle light controller exceeds f32') from error
        fields=struct.unpack('>25f',record[8:])
        if not all(math.isfinite(v) for v in fields) or fields[0]<=0:
            raise ValueError('invalid packed particle light controller')
        events.add(event);records.append(record)
    return b'MR64PL01'+struct.pack('>HHI',len(records),0,0)+b''.join(records)


def compile_intensity_flicker(tree):
    """The native scalar flicker definition, as six BE f32 values.

    The retail constructor keeps default speed/minor bounds even when MINOR
    values are authored. Major bounds remain explicit.
    """
    from n64.tools.mr64factory import value
    if value(tree,'type').lower()!='flicker':
        raise ValueError('unsupported intensity flicker controller')
    if any(node.key not in ('type','range_low','range_high','minor') for node in tree.children or ()):
        raise ValueError('unsupported intensity flicker fields')
    if not tree.find('range_low') or not tree.find('range_high'):
        raise ValueError('intensity flicker needs explicit range')
    minor=tree.find('minor')
    if minor:
        if any(node.key not in ('range_low','range_high') for node in minor.children or ()) or not minor.find('range_low') or not minor.find('range_high'):
            raise ValueError('unsupported flicker minor fields')
        if any(not math.isfinite(float(value(minor,key))) for key in ('range_low','range_high')):
            raise ValueError('invalid flicker minor range')
        # The observed retail constructor reads these fields but retains its
        # fixed -0.1/+0.1 minor bounds. Preserve that behavior.
    low,high=(float(value(tree,key)) for key in ('range_low','range_high'))
    if not all(math.isfinite(v) for v in (low,high)) or low>high:
        raise ValueError('invalid intensity flicker range')
    try:
        data=struct.pack('>6f',low,high,-1,1,-.1,.1)
    except (OverflowError,struct.error) as error:
        raise ValueError('intensity flicker range exceeds f32') from error
    if not all(math.isfinite(v) for v in struct.unpack('>6f',data)):
        raise ValueError('nonfinite packed intensity flicker range')
    return data


def compile_color_program(controller):
    """Bounded native-order color tree: key, RGB channel and multiply nodes.

    MR64CP01 header16: count/root u16, reserved u32. Postorder nodes are 112B:
    kind/a/b/c u16, then a 104B union (keys, three flicker definitions, or zeros).
    """
    from n64.tools.mr64factory import value
    records=[]
    positions=[]
    def visit(tree,depth=0):
        position = 0.0
        if depth>=8:raise ValueError('color program depth budget exceeded')
        kind=value(tree,'type').lower()
        if kind=='multiply':
            if any(n.key not in ('type','lhs','rhs') for n in tree.children or ()):
                raise ValueError('unsupported color multiply fields')
            lhs,rhs=tree.find('lhs'),tree.find('rhs')
            if not lhs or not rhs:raise ValueError('color multiply needs both operands')
            a,b=visit(lhs,depth+1),visit(rhs,depth+1)
            record=struct.pack('>4H',3,a,b,0xffff)+bytes(104)
        elif kind=='channel':
            if any(n.key not in ('type','red','green','blue') for n in tree.children or ()):
                raise ValueError('unsupported color channel fields')
            mask=0;payload=b''
            for k,name in enumerate(('red','green','blue')):
                child=tree.find(name)
                if child:mask|=1<<k
                payload+=compile_intensity_flicker(child) if child else bytes(24)
            record=struct.pack('>4H',2,mask,0xffff,0xffff)+payload+bytes(32)
        elif kind=='key':
            if any(n.key not in ('type','keys','period','position') for n in tree.children or ()):
                raise ValueError('unsupported color key fields')
            # Reuse the validated controller encoding; discard its event prefix.
            from src.formats import script
            keys = tree.find("keys")
            position = float(value(tree, 'position', '0'))
            period = float(value(tree, 'period', '0'))
            if not math.isfinite(position) or not math.isfinite(period) or period <= 0:
                raise ValueError('invalid color key clock')
            position %= period
            children = [n for n in tree.children if n.key != 'position']
            kind, intervals = 1, 0xffff
            if keys and len(keys.children or ()) > 8:
                # Repeated final keys still consume full time intervals before
                # the last-to-first blend. Store the color once and keep time.
                colors = list(keys.children)
                intervals = len(colors)
                while len(colors) > 1 and colors[-1].args == colors[-2].args:
                    colors.pop()
                if len(colors) > 8 or intervals >= 0xffff:
                    raise ValueError("scene color keys exceed the stored color budget")
                kind = 4
                children = [script.Node("keys", [], colors) if n is keys else n for n in children]
            light=script.Node('light',[],[script.Node('object_type',['light']),script.Node('color_controller',[],children)])
            payload=compile_particle_light_keys([(0,light)])[20:]
            record=struct.pack('>4H',kind,intervals,0xffff,0xffff)+payload
        else:raise ValueError('unsupported color program node')
        if len(records)>=8:raise ValueError('color program node budget exceeded')
        index=len(records);records.append(record);positions.append(position);return index
    root=visit(controller)
    header = b'MR64CP02' if any(positions) else b'MR64CP01'
    clocks = struct.pack(f'>{len(records)}f', *positions) if any(positions) else b''
    return header + struct.pack('>HHI',len(records),root,0) + b''.join(records) + clocks


def compile_scene_lights(entries,rooms,event_count,*,body_frames=False,warnings=None):
    """MR64LS01 scene descriptors with embedded validated controller programs.

    Entries carry event/room/parent/template/tree from the scene event registry.
    This export is explicit; legacy conversion does not select scene lighting.
    Frame resolution, event delivery and save integration remain runtime owners.
    """
    from src.formats import script
    from n64.tools.mr64factory import value
    if not 1<=len(rooms)<=64 or not 1<=event_count<=0xffff:
        raise ValueError('invalid scene light dimensions')
    room_of={room.name.upper():i for i,room in enumerate(rooms)}
    records=[];events=set()
    def room_mask(block):
        mask=0
        for node in block.children or () if block else ():
            name=node.args[0].upper() if node.args else node.key.upper()
            if name not in room_of:
                if warnings is not None:warnings.append(f'unresolved light room {name} ignored')
                continue
            mask|=1<<room_of[name]
        return mask
    for entry in entries:
        tree=entry['tree']
        if value(tree,'object_type').lower()!='light':continue
        event,home=entry['event'],entry['room']
        if not isinstance(event,int) or not 0<=event<event_count or event in events or not 0<=home<len(rooms):
            raise ValueError('invalid scene light event or home')
        kinds={'point':0,'directional':1,'planar':2,'planar_fill':3,'infinite_directional':4}
        kind=kinds.get(value(tree,'light_type','point').lower())
        if kind is None:raise ValueError('unsupported scene light kind')
        position,angles,scale=script.object_frame(tree)
        if any(not math.isfinite(v) for v in angles):raise ValueError('nonfinite light rotation')
        if any(angles) and not body_frames:raise ValueError('light local rotation requires frame export')
        if body_frames and entry.get('instance',-1)<0:raise ValueError('scene light requires retained body frame')
        if any(not math.isfinite(v) or v<=0 for v in scale):raise ValueError('invalid light scale')
        if entry.get('parent',-1)<0:position=tuple(a+b for a,b in zip(position,rooms[home].translation))
        node=tree.find('light_dir');direction=tuple(map(float,node.args[:3])) if node and kind else (0.,0.,0.)
        if node and kind and len(node.args)>3 and warnings is not None:warnings.append(f'light event {event}: surplus direction values ignored')
        if len(direction)!=3:raise ValueError('invalid light direction')
        if kind:
            length=math.sqrt(sum(v*v for v in direction))
            if not math.isfinite(length) or length<=0:raise ValueError('nonpoint light needs a direction')
            direction=tuple(v/length for v in direction)
        node=tree.find('light_color');color=tuple(map(float,node.args)) if node else (1.,1.,1.)
        if len(color)!=3 or any(v<0 for v in color):raise ValueError('invalid scene light color')
        if not tree.find('light_intensity'):raise ValueError('light needs explicit intensity')
        intensity,fraction=float(value(tree,'light_intensity')),float(value(tree,'intensity_fraction','1'))
        if fraction<0:raise ValueError('negative scene light fraction')
        affected=room_mask(tree.find('affected_rooms'));flags=8 if affected else 0
        if not affected:affected=1<<home  # empty authored list falls back to home
        also=room_mask(tree.find('additional_active_rooms'))
        if entry.get('projectile', False):flags|=32
        elif entry.get('carrier', False):flags|=16
        elif entry.get('template',False):flags|=4
        controller=tree.find('intensity_controller');flicker=compile_intensity_flicker(controller) if controller else bytes(24)
        if controller:flags|=1
        controller=tree.find('color_controller');program=compile_color_program(controller) if controller else b''
        if controller:flags|=2
        values=(intensity,fraction,*position,*direction,*color)
        if not all(math.isfinite(v) for v in values):raise ValueError('nonfinite scene light fields')
        try:
            scalars=struct.pack('>11f',*values)
            scales=struct.pack('>3f',*scale)
            struct.pack('>f',intensity*fraction)
        except (OverflowError,struct.error) as error:raise ValueError('scene light exceeds f32') from error
        if not all(math.isfinite(v) for v in struct.unpack('>11f',scalars)) or any(not math.isfinite(v) or v<=0 for v in struct.unpack('>3f',scales)):
            raise ValueError('invalid packed scene light')
        record=struct.pack('>4H2Q',event,home,kind,flags,affected,also)+scalars+flicker+struct.pack('>I',len(program))+scales+bytes(4)+program
        assert len(record)==112+len(program)
        records.append(record);events.add(event)
        if len(records)>256:raise ValueError('scene light budget exceeded')
    if not records:raise ValueError('empty scene light table')
    return b'MR64LS01'+struct.pack('>4H',len(records),len(rooms),event_count,0)+b''.join(records)
