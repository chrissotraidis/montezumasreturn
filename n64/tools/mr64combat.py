"""Compile authored hit coefficients and the flyer damage-mode cue."""
import re
import struct
from mr64animprog import definitions,role_of,HIT,value


def compile_combat(conv):
    rows=[];report=[]
    for index,tree in enumerate(conv.combat_trees):
        kind=value(tree,'controller_type').lower()
        flags=int(kind in ('land','bat2') and value(tree,'hurt_by_monte','true').lower()!='false')
        side=float(value(tree,'side_damage','0'))
        back=float(value(tree,'back_damage','1'))
        cue=-1.
        if kind=='land' and any(role_of(s['path'])==HIT and
                value(s['tree'],'play_type','INDEF').upper()=='TIMES'
                for s in definitions(conv.library,tree)):flags|=4
        if kind=='land' and value(tree,'stun_while_punching','false').lower()=='true':flags|=8
        if kind=='bat2':
            flags|=2
            cues=[]
            clips=definitions(conv.library,tree)
            for spec in clips:
                if role_of(spec['path'])!=HIT:continue
                item=spec['tree'];modes=item.find('set_mode')
                pairs=re.findall(r'(-?\d+(?:\.\d+)?)\s*:\s*(-?\d+)', ' '.join(modes.args) if modes else '')
                frames=[float(frame) for frame,mode in pairs if int(mode)==1]
                if value(item,'init_mode','0')=='1':frames.append(0.)
                if not frames:raise ValueError('flyer hit definition lacks damage mode 1')
                cues.append(min(frames))
            if not clips and not tree.find("body_anim"):
                # These projectiles have no animation controller to deliver mode 1.
                flags|=16
            elif not cues or len(set(cues))!=1:
                raise ValueError('unsupported variable flyer hit mode cue')
            else:
                cue=cues[0]
        rows.append(struct.pack('>HH3f',index,flags,side,back,cue))
        report.append(dict(actor=index,controller=kind,hurt_by_monte=bool(flags&1),side=side,back=back,mode1_frame=cue))
    return b'MR64CB01'+struct.pack('>HHI',len(rows),16,0)+b''.join(rows),report
