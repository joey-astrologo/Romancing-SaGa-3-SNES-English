"""Audit the installed field scripts against the renderer and original event archive."""
from . import event_direct,cartridge_audit,quince_run,windows,town_choices
from .remaster import check

r=cartridge_audit.r
ROOT=r.WORK/'field-audit'


def spans(cart):
    result={i:(k*65536+lo,k*65536+(hi or 65536))
            for i,(lo,k,hi) in enumerate(event_direct.SLOT.iter_unpack(cart[0x410000:0x410000+event_direct.SIZE]))
            if k}
    check(not result.keys()&cartridge_audit.REDIRECTED.keys(),'Changed indirect selectors')
    result.update(cartridge_audit.REDIRECTED)
    return dict(sorted(result.items()))


def offset(pc):
    return pc-0xc00000 if pc>=0xc00000 else pc


def probe(cart):
    return probe_regions(cart,spans(cart),'full')


def probe_regions(cart,regions,label):
    """Check the renderer at candidate bytes within a fixed set of script ranges."""
    folder=ROOT/r.sha(cart)[:8]/label
    signature=folder/'sha256.txt'
    if not signature.exists():
        quince_run.probe(folder,cart,fixture='field_inventory.lua',
                         story_banks=' '.join(f'{i:X}:{a:X}:{b:X}' for i,(a,b) in regions.items()))
    check(signature.read_text()==r.sha(cart),'Marker sample image')
    data=(folder/'markers.bin').read_bytes()
    expected=[pc for a,b in regions.values() for pc in range(a,b) if 0x50<=cart[offset(pc)]<=0x5f]
    check(len(data)==4*len(expected) and set(data[3::4])<={0,1} and
          [int.from_bytes(data[i:i+3],'big') for i in range(0,len(data),4)]==expected,'Marker sample addresses')
    return {pc for pc,hit in zip(expected,data[3::4]) if hit},len(expected)


def skip_length(cart,i,pc,data):
    """Skip only single-byte fillers and known islands behind unconditional jumps."""
    from . import impostor,pidona_workshop
    size=data[0]
    if size==1:
        return 2
    if i==0x505 and any(pc+1<k<pc+1+size for k in pidona_workshop.ISLANDS):
        return size+1
    if i==0xb59:
        for helper,(a,b,_) in impostor.SPANS.items():
            if pc==impostor.ORIGIN+a+2:
                check(cart[pc-2:pc]==helper.to_bytes(2,'big') and size==b-a-4,'Palace skip')
                return size+1
    return 1


def scan(cart,*,references=None,commands=None):
    """Inspect all selected field bytes, including branches outside the recorded routes."""
    import struct
    regions=spans(cart)
    marks,n=probe(cart)
    flags={**windows.FORMS,**town_choices.archive()[1]}
    seen=set()
    residual={}
    for i,(start,end) in regions.items():
        if 0x805<=i<=0x808:  # Oxalis uses a separate title renderer.
            continue
        data=cart[offset(start):offset(start)+end-start]
        p=0
        if commands is not None:
            commands[i]={}
        while p<len(data):
            if commands is not None:
                commands[i][p]=start+p in marks
            pc=start+p
            code=data[p]
            p+=1
            if code==0x32 and references is not None:
                references.setdefault(int.from_bytes(data[p:p+2],'big'),set()).add(i)
            if code<=11:
                if references is not None:
                    references.setdefault(256*code+data[p],set()).add(i)
                p+=1  # Event number or branch target.
                continue
            if pc in marks:
                seen.add(pc)
                while p<len(data) and data[p]>=128:
                    p+=1
                continue
            if code==0x4f or 0x20<=code<=0x23:
                code=code*256+data[p]
                p+=1
            if windows.Op(pc,code).glyph:
                if code not in (0x50,0x2000,0xe6):
                    residual.setdefault(i,[]).append((pc,code))
            elif code==0x48:
                p+=data[p+1]+2
            elif code==0x4f5c and data[p]<8:
                p+=3
            elif code==0x4f43:
                p+=1
            elif code==0x4e:
                p+=skip_length(cart,i,pc,data[p:])
            elif code not in (0x30,0x4f5c,0x46):
                check(code in flags,f'Unknown opcode {code:X} at {pc:X}')
                p+=struct.calcsize(flags[code])
        check(p==len(data),f'Truncated field event {i:X}')
    # The early range-based reader accepts one operand and three skipped
    # fillers in 849/84A if called at those addresses outside normal execution.
    check(marks-seen=={0xfa5f6b,0xfce55d,0xfce6ca,0xfce6cd},'Unexpected non-command hits')
    return residual,dict(selected=len(regions)-4,candidates=n,marked=len(seen))


def actor_audit(cart,groups):
    """Decode the two-byte interactions before assigning them to field events."""
    from collections import Counter
    from . import citron_scene
    h=bytes.fromhex
    stock=r.rom_bytes()
    # Load B914, swap bytes into D9D2, then use the high command byte
    # as the jump-table index. The dispatcher rejects indices >= $20.
    for a,code in [(0x4aa6,'ad14b9eb9dd2d9'),(0xab3f,'b9d2d9482091af'),
                   (0xaf91,'daaebbd69dbdd6'),(0xb04f,'5ac920b00c'),
                   (0xbfaf,'a9188d1413'),(0xbfa8,'a9198d1413')]:
        check(cart[a:a+len(h(code))]==h(code),f'Actor dispatcher at {a:X}')
    dispatch=cart[0xb06b:0xb0ab]
    check(dispatch==stock[0xb06b:0xb0ab] and dispatch[:24]==h('47b8')*12
          and dispatch[48:56]==h('afbfa8bf26c6c5bb'),'Actor handlers')
    rows=list(citron_scene.actors(cart))
    check(rows==list(citron_scene.actors(stock)),'Changed map interactions')
    actions=Counter(i>>8 for i,_,_ in rows if i)
    events=Counter((i,place,start) for i,place,start in rows if 0<i<0xc00)
    check(set(actions)<=set(range(12))|{24,25,26,27,32},'Unknown actor commands')
    candidates=groups['indexed']|groups['unconfirmed']
    numbered={k:v for k,v in events.items() if k[0] in candidates}
    check(numbered=={(0x101,10,0x3195):1,(0x102,10,0x3195):1,(0x103,10,0x3195):2},'Numbered actors')
    entries,_=town_choices.archive()
    targets={a for row in entries for op,args,_ in row.get('ops',()) if op in (-1,-2,0x30,0x32) for a in args}
    check(not candidates&targets,'Numbered entry has an original script caller')
    active={i for i,_,_ in events}
    check(not active&groups['helpers'],'Direct grammar helper actor')
    empty={i for i,e in enumerate(entries) if e.get('empty')}
    used=spans(cart).keys()&empty
    check(not used&(active|targets),'New script masks an existing interaction')
    return dict(actors=sum(actions.values()),events=sum(events.values()),commands=sum(actions[i]for i in (24,25,26,27)),
                sentinel=actions[32],slots=len(active),helpers=len(used),numbered=sum(numbered.values()))


def sinon(cart):
    from . import teak_trade,trade_actions_check
    folder=ROOT/r.sha(cart)[:8]/'numbers'
    if not folder.exists():
        teak_trade.capture(folder,cart,script='sinon_actors.lua')
    trace=trade_actions_check.trace(cart,folder)
    def values(key):
        return [s for _,k,s in trace if k==key]
    actors=(0xfe,0xfe,0x100,0x101,0x102,0x103,0x103)
    check(values('actor')==[f'{i:04X} {j*64:04X}'for j,i in enumerate(actors,1)],'Sinon map')
    check(values('queue')==[f'{j} {i:04X}' for j,i in enumerate(actors[3:],4)] and
          values('event')==[f'{i:03X}'for i in actors[2:]] and values('done')==['0'],'Sinon queue')
    expected=[]
    for i in actors[3:]:
        pc=0xfa48de+6*(i-0x101)
        check(cart[offset(pc):offset(pc)+6]==bytes([35,0,35,0,35,i-0xfa]),'Sinon number')
        expected.extend(f'{i:03X} {pc+d:06X}' for d in (0,0,2,4))
    check(values('op')==expected,'Sinon event routing')
    return folder
