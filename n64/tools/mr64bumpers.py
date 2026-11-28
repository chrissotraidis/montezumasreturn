"""Compile triangular bumper geometry and authored response parameters."""
import math
import struct
from src.formats import script
from n64.tools.mr64defaults import retail_numbers


def compile_bumpers(conv):
    records=[];texture_triggers=0;moving=0
    for event,tree in enumerate(conv.event_trees):
        kind=tree.find('object_type')
        if not kind or kind.args[0].lower()!='bumper':continue
        ancestor=event
        dynamic=False
        attached_child=False
        while ancestor>=0:
            props=script.flatten(conv.event_trees[ancestor])
            path=props.get('path:type',[''])[0].lower()
            if path=='simple_conveyor':
                conv.conveyor_path(props,'path:',conv.level.rooms[conv.event_rooms[ancestor]].name)
            elif path and path not in conv.PATH_KINDS:
                raise ValueError('unsupported bumper path')
            if props.get('body_subobject_body_part'):
                if not attached_child:
                    raise ValueError('animated part bumper requires an attachment reference')
                dynamic = True
            if props.get('object_type', [''])[0].lower() == 'intelligent_actor':
                if props.get('controller_type', [''])[0].lower() != 'null' or props.get('body_anim'):
                    if not attached_child or not props.get('body_subobject_body_part'):
                        raise ValueError('animated actor bumper requires an attachment reference')
                dynamic = True
            attached_child = conv.event_instances[ancestor] in getattr(conv, "attached_instances", ())
            dynamic|=bool(path)
            ancestor=conv.event_parents[ancestor]
        shape=tree.find('shape')
        if not shape or len(shape.args)!=12 or shape.args[0].lower()!='triangle' or shape.args[1]!='(' or shape.args[-1]!=')':
            raise ValueError('bumper requires a supported TRIANGLE shape')
        vertices=[float(v) for v in shape.args[2:-1]]
        factor=tree.find('bumper_factor');value=factor or tree.find('bumper_velocity')
        if value is None or not value.args:raise ValueError('bumper lacks a response parameter')
        response=float(value.args[0])
        if not all(math.isfinite(v) for v in [*vertices,response]):raise ValueError('non-finite bumper')
        a=[vertices[3+k]-vertices[k] for k in range(3)]
        b=[vertices[6+k]-vertices[k] for k in range(3)]
        normal=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
        if sum(v*v for v in normal)<=0:raise ValueError('degenerate bumper triangle')
        if conv.event_instances[event]<0:raise ValueError('bumper frame is absent')
        texture_triggers+=bool(tree.find('tex_anim_trigger') and tree.find('tex_anim_trigger').args[0].lower()=='true')
        records.append(struct.pack('>HH10f',event,0 if factor else 1,response,*vertices))
        moving+=dynamic
    if not records:return None,dict(count=0)
    digest,number=retail_numbers(conv);threshold=number(0x4e32de,'d')
    return b'MR64BP01'+struct.pack('>HHf',len(records),0,threshold)+b''.join(records),dict(
        count=len(records),shape='triangles',moving=moving,executable_sha256=digest,
        activation_threshold=threshold,source_address='4e32de',
        texture_animation_triggers=texture_triggers,texture_animation_status='not implemented')
