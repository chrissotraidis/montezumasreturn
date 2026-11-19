"""Compile named pickup inventory and action-zone conditions when required."""
import struct
from n64.tools.mr64events import fnv


def compile_inventory(conv):
    def args(tree,key):
        node=tree.find(key)
        return node.args if node else []
    gates=[]
    for event,tree in enumerate(conv.event_trees):
        condition=args(tree,'inv_condition')
        if not condition:continue
        kind=args(tree,'object_type')
        if len(condition)!=2 or len(kind)!=1 or kind[0].lower() not in ('action_zone','touch_sensor'):
            raise ValueError('unsupported inventory condition')
        quantity=int(condition[1])
        if not 1<=quantity<=65535:raise ValueError('invalid inventory quantity')
        delete=args(tree,'inv_delete') or ['false']
        if len(delete)!=1 or delete[0].lower() not in ('true','false'):raise ValueError('invalid inventory delete flag')
        gates.append((event,condition[0].upper(),quantity,int(delete[0].lower()=='true')))
    if not gates:return None,dict(items=0,pickups=0,conditions=0)
    pickups=[]
    for event,tree in enumerate(conv.event_trees):
        name=args(tree,'inv_item_name')
        if args(tree,'can_pickup') and args(tree,'can_pickup')[0].lower()=='true' and name:
            if len(name)!=1:raise ValueError('invalid inventory name')
            pickups.append((event,name[0].upper()))
    names=sorted({name for _,name in pickups}|{name for _,name,_,_ in gates})
    hashes=[fnv(name) for name in names]
    if len(names)>10 or len(set(hashes))!=len(names):raise ValueError('unsupported inventory item table')
    index={name:i for i,name in enumerate(names)}
    out=b'MR64IV01'+struct.pack('>4H',len(names),len(pickups),len(gates),0)
    out+=b''.join(struct.pack('>I',h) for h in hashes)
    out+=b''.join(struct.pack('>HH',event,index[name]) for event,name in pickups)
    out+=b''.join(struct.pack('>4H',event,index[name],quantity,delete) for event,name,quantity,delete in gates)
    return out,dict(items=len(names),names=names,pickups=len(pickups),conditions=len(gates),
                    consumption='one item on qualifying entry',icons='not implemented')
