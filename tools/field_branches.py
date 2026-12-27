"""Check original calls, installed English callers and selected role-dependent paths."""
from collections import defaultdict
from . import field_inventory as audit, field_voices as voices, town_choices as town
from .remaster import check

h=bytes.fromhex
INLINE={0x85:{0x84},0x86:{0x85},0x88:{0x87},0xbd:{0xbc},0x4dc:{0x4db},
        0x6aa:{*range(0x6a4,0x6aa),0x6ab}}
ROLES={0x469:(0x28,(0,4)),0x472:(0x36,(0,4,5)),0x490:(0,(0,3,4,5)),
       0x492:(0,(0,1,4,5)),0x553:(0xe8,(0,2,3,4,5,6,7)),0xb33:(0,range(8))}


def trace(data,commands,start,end,value,*,initial=False):
    """Walk the local comparison/skip sequences only. Stop on a return."""
    following=dict(zip(commands,(*list(commands)[1:],len(data))))
    p=start
    visited=set()
    while p<end:
        check(p in commands and p not in visited,f'Invalid branch into {p:X}')
        visited.add(p)
        op=data[p]
        if commands[p]:
            p=following[p]
        elif op==0x2e:
            break
        elif op==0x4e:
            p+=2+data[p+1]
        elif op in (0x33,0x45):
            check(data[p:p+2]==(b'\x45\0' if initial else b'\x33\xa9'),'Unexpected branch variable')
            test=data[p+2]
            match=value==test if initial else test>>4<=value<=test&15
            p+=3 if match else 5
        else:
            check(op>11 or data[p:p+2]==h('0be0'),'Unexpected helper call')
            p=following[p]
    else:
        check(p==end,'Branch overshoot')
    return visited


def inline(body,commands):
    from . import ruins,recruits,fairies
    for module,ids in ((ruins,(0x84,0x87)),(recruits,(0xbc,)),(fairies,INLINE[0x6aa])):
        source=module.groups(module.base.read())
        for i in ids:
            compiled=town.compile_group(source[i])
            check(body(i)==compiled.data and set(compiled.marks)=={p for p,v in commands[i].items() if v},
                  f'Changed inline text {i:03X}')
    d=body(0x4db)
    check(d[20:25]==h('33b0124e59') and d[0x70:0x72]==h('4e4e') and
          all(commands[0x4db][p] for p in (25,0x72)),'Guest greeting switch')


def verify(cart):
    from . import cumin_sisters_check,damson_pub
    entries,forms=town.archive()
    spans=audit.spans(cart)
    refs,commands={},{}
    residual,scan=audit.scan(cart,references=refs,commands=commands)
    if 0xbfb in spans:
        # The four binary rows keep their original numeric prefixes.
        start=spans[0xbfb][1]-32
        check(residual.pop(0xbfb)==[(start+8*i+2*j,0x2300+(i if j==0 else 13))
                                    for i in range(4) for j in range(2)],'Diagnostic digits')
    def body(i):
        a,z=spans[i]
        return cart[audit.offset(a):audit.offset(a)+z-a]
    original=defaultdict(set)
    for i,e in enumerate(entries):
        for op,args,_ in e.get('ops',()):
            if op in (-1,-2,0x30,0x32):
                for j in args:
                    original[j].add(i)
    for target,callers in INLINE.items():
        check(original[target]==callers and not refs.get(target),'Inline call tree')
    inline(body,commands)
    cumin_sisters_check.dormant(audit.r.rom_bytes())
    d=body(0x48e)
    check(refs[0x48f]=={0x48e} and d[1:11]==h('3333aa04903334aa0492') and d[0x6f]==0x2e
          and d[0xa9:0xab]==h('048f') and all(p>=spans[0x48e][0]+0x70 for p,_ in residual[0x48e]),
          'Dormant invitation')
    # Include native callers, even when the callee itself has no literal glyphs.
    inbound={}
    for j in range(0xb74,0xc00):
        if j in spans:
            continue
        callers=(original[j]-spans.keys())|refs.get(j,set())
        external={i for i in callers if i<0xb74 or i in spans}
        if external:
            inbound[j]=external
    if 0xbfb in spans:
        for target in range(0xbfc,0xc00):
            check(inbound.pop(target,None)=={0xbfb},'Diagnostic settings')
    check(inbound=={0xb74:{0x532,0x5cc},0xb8b:{0x490,0x492,0x553},0xb8d:{0x469},
                    0xb8e:{0x472},0xbb6:{0x8f9},0xbc1:{0x8f9},0xbe0:{0xb33},0xbe4:{0x553}},
          'Changed native helper callers')
    check(cart[0x3b68e2:0x3b68e4]==cart[0x3c55b4:0x3c55b6]==h('4f5c')
          and cart[0x536de5:0x536de9]==h('5c00ca53') and cart[0x53ca3f:0x53ca43]==h('5c00086b')
          and h('c9f908d019a961ca8578') in cart[0x53ca00:0x53ca40]
          and h('c93205d017a95b428578') in cart[0x6b0800:0x6b0840],'Missing speaker redirects')
    check(refs[0x553]=={0x54e} and body(0x54e)[0x68:0x6f]==h('3333cc4e020553'),'Thomas bypass')
    check(set(residual)=={0x469,0x472,0x48e,0x490,0x492,0x4b1,0x4f6,0x553,0x852,0xb32},
          'Changed native glyph inventory')
    def route(i,start,value,initial=False):
        d=body(i)
        steps=trace(d,commands[i],start,0x46c if i==0x553 else len(d),value,initial=initial)
        check(any(commands[i][p] for p in steps) and
              not steps.intersection(a-spans[i][0] for a,_ in residual.get(i,())),
              f'Untranslated branch {i:X} value {value:X}')
        return steps
    be0=entries[0xbe0]
    a=be0['start']
    check(cart[a:a+be0['length']]==audit.r.rom_bytes()[a:a+be0['length']],'Changed BE0')
    for i,(start,roles) in ROLES.items():
        for role in roles:
            steps=route(i,start,role)
            if i==0xb33 and any(body(i)[p:p+2]==h('0be0') for p in steps):
                check(not voices.spoken(voices.decode(be0['ops'],forms),role,cart),'Audible helper')
    for value in (0xa4,*range(0xe6,0x100)):
        check(0x186 not in route(0x4b1,4,value,True),'Imported initial fallback')
    for i in (*damson_pub.PUBS,0x4d0):
        check(body(i)[:10]==h('45150d4e134515114e53'),'Pub speaker gates')
    check(len(residual[0x4f6])==33 and all(0x2300<=c<=0x2309 or c==0x230f for _,c in residual[0x4f6]),
          'Fare columns')
    check(residual[0x852]==[(0x420185,0xe8),(0x4207ae,0xe8),(0x420bdd,0xe7)],'Camp punctuation')
    return dict(scan=scan,inline=sorted(INLINE),role_paths=sum(len(roles) for _,roles in ROLES.values()),
                initials=27,helper_callers={f'{k:03X}':sorted(v) for k,v in inbound.items()})
