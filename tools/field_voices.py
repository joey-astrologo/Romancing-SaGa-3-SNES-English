"""Match the SFC's A9 speech helpers to tagged Steam dialogue."""
import re
from . import freesia, town_choices as town, residents, field_blocks
from .remaster import check

TAGS=tuple(freesia.HEROES[freesia.SPEAKERS.index(role)] for role in range(8))
# Party slot IDs in A9 voice order.
ACTORS=(0,3,5,4,2,1,7,6)
NAMES=('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')


def tagged(text):
    parts={}
    pos=0
    for m in re.finditer(r'\[\*(\w+)\](.*?)\[\*end\1\]',text,re.S):
        check(m.start()==pos and m[1] not in parts and '[' not in m[2],'Invalid speaker tag')
        parts[m[1]]=m[2]
        pos=m.end()
    check(text[pos:] in ('','⏸'),'Unexpected shared ending')
    if 'male' in parts and 'female' not in parts:
        check(set(parts)=={'male',*TAGS[4:]},'Missing female speaker')
        return (parts['male'],)*4+tuple(parts[tag] for tag in TAGS[4:])
    labels=('male','female') if 'male' in parts else ((*TAGS[:4],'female') if 'female' in parts else TAGS)
    check(set(parts)==set(labels),'Missing speaker')
    return tuple(parts[tag] for tag in labels)


def spoken(ops,role,cart,stack=(),*,bindings=None):
    """Execute only pure Japanese text helpers and their role tests."""
    entries,forms=town.archive()
    start=ops[0].pc
    out=[]
    for op in ops:
        if op.pc<start:
            continue
        check(op.pc==start,'Speech branch landed inside an instruction')
        start=op.end
        if op.glyph or op.code in (36,44) or (bindings and op.encode() in bindings):
            out.append(op)
        elif op.code in (-1,-2):
            target,=op.args
            check(0xb70<=target<=0xbff and target not in stack,'Unexpected speech helper')
            entry=entries[target]
            raw=town.event_rebuild.encode(entry,forms)
            a=entry['start']
            check(cart[a:a+len(raw)]==raw and cart[0x410000+5*target:0x410005+5*target]==bytes(5),
                  'Changed speech helper')
            body=decode(entry['ops'],forms)
            out.extend(spoken(body,role,cart,stack+(target,),bindings=bindings))
            if op.code==-1:
                break
        elif op.code in (0x2e,0x2e2e):
            break
        elif op.code==0x4e:
            start+=op.args[0]
        else:
            check(op.code in (0x33,0x34) and op.args[0]==0xa9,f'Non-speech operation {op} {stack}')
            value=op.args[1]
            if op.code==0x33:
                active=(value>>4)<=role<=(value&15)
            else:
                active=bool(role & (value&15))!=bool(value&128)
            if not active:
                start+=2
    else:
        check(start==ops[-1].end,'Speech helper overrun')
    return out


def decode(raw,forms):
    result=[]
    pos=0
    for code,args,count in raw:
        op=town.windows.Op(pos,code,tuple(args),count,extra_format=forms.get(code))
        result.append(op)
        pos=op.end
    return result


def variants(cart,record,ops,glyphs,differences,*,bindings=None):
    n=record['line']
    ja,en=map(tagged,(record['ja'],record['en']))
    check(len(ja)==len(en),'Mixed speaker sets')
    for role in range(8):
        native=''.join(glyphs[x.code] if x.glyph else bindings[x.encode()]
                       for x in spoken(ops,role,cart,bindings=bindings) if x.code not in (36,44))
        tag=role//4 if len(ja)==2 else min(role,len(ja)-1)
        a,b=map(residents.japanese,(native,ja[tag]))
        if (n,role) in differences:
            original,updated=differences[n,role]
            check(a.count(original)==1 and a.replace(original,updated)==b,'Japanese variant '+str(n))
        else:
            check(a==b!='',f'{n} {NAMES[role]} {native} / {ja[tag]}')
    bounds={2:(0,4,8),5:(0,1,2,3,4,8),8:tuple(range(9))}[len(en)]
    return [(range(bounds[i],bounds[i+1]),jp,english) for i,(jp,english) in enumerate(zip(ja,en))]


def dispatch(rows):
    """Use the native A9 range test. Each rejected branch skips exactly one body."""
    for row in rows:
        roles=row['roles']
        body=town.compile_group(([row],b''))
        size=len(body.data)
        check(0<size<256,'Speech too long for a single skip '+str(row['line']))
        row['pre']=bytes([0x33,0xa9,roles[0]*16+roles[-1],0x4e,2,0x4e,size])+row['pre']


def check_gates(cart,start,group,*,roles=range(8),shared_male=False):
    """Decode the bounds of every rendered voice and follow each possible A9."""
    from itertools import groupby
    pc=start
    seen=0
    for n,items in groupby(group[0],key=lambda x:x['number']):
        rows=list(items)
        if len(rows)==1:
            pc+=len(town.compile_group((rows,b'')).data)
            continue
        gate=pc+len(rows[0]['pre'])-7
        bodies={}
        for j,row in enumerate(rows):
            code=cart[gate:gate+7]
            check(code[:2]==b'\x33\xa9' and code[3:6]==b'\x4e\x02\x4e','Invalid A9 test')
            lo,hi=divmod(code[2],16)
            body=len(town.compile_group(([dict(row,pre=b'',post=b'')],b'')).data)
            check(body==code[6] and body>0,'Wrong speech skip')
            for role in range(lo,hi+1):
                check(role not in bodies,'Overlapping voice ranges')
                bodies[role]=row['line']
            gate+=7+body
            pc+=len(town.compile_group(([row],b'')).data)
            check(gate==pc-len(row['post']),'Speaker boundary')
        if shared_male:
            check(len(rows)==5,'Expected a male group and four individual voices')
            expected={k:(n,0 if k<4 else k) for k in roles}
        else:
            expected={k:(n,4*(k//4) if len(rows)==2 else min(k,4) if len(rows)==5 else k) for k in roles}
        check(bodies==expected,'Wrong voice order')
        seen+=1
    return seen


def directory(scene,cart,groups,*,shared=(),relocated=None):
    """Check the speaker tests and the encoded rows in each field bank."""
    from itertools import groupby
    from . import residents_check,town_choices_check,cartridge_audit
    survey=cartridge_audit.survey(cart)
    lines,regions={},{}
    gates=0
    remaining=dict(groups)
    for bank,ids in scene.BANKS.items():
        subset={i:remaining.pop(i)for i in ids}
        for i,(rows,tail)in subset.items():
            pc,end=residents_check.bounds(cart,i)
            for n,items in groupby(rows,key=lambda x:x['number']if x.get('roles')else x['line']):
                block=list(items),b''
                gates+=check_gates(cart,pc,block,shared_male=n in shared)
                pc+=len(town.compile_group(block).data)
            check(pc+len(tail)==end,'Event size')
        rows,stats=town_choices_check.directory(cart,subset,bank=bank,survey=survey,relocated=relocated)
        check(not rows.keys()&lines.keys(),'Repeated field passage')
        lines.update(rows)
        regions[bank]=stats
    check(not remaining,'Unchecked field event')
    data=dict(regions=regions,versions=len(lines),gates=gates,scripts=len(scene.LINES))
    for key in ('size','blocks','pages'):
        data[key]=sum(v[key] for v in regions.values())
    return lines,data
