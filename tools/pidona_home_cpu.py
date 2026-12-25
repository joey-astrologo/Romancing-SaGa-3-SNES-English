"""Compare the three first-depth text callbacks and their original continuations."""
from . import pidona_home as home,chervil_scene_probe as cpu
from .remaster import check

r,h=home.r,home.h
LOOPS=(0x5d19b0,0x5d1a30,0x679600)
EXITS=((0x5d5407,),(0x5d60c7,),(0x534743,0x679640,0x679660,0x5d3106,0x679100,0x679625))
HITS=('FA5CAC','C6A287','679640','679660')


def fixture(image,kind):
    out=bytearray(image)
    stub=h('ad20d55c')+LOOPS[kind].to_bytes(3,'little')
    if kind==2:
        # The prefix returns via RTL on an unrecognized greeting.
        # Establish a fresh stack for each independent call.
        stub=h('a2ff1f9aa25500ad20d5220096675c201cc0')
    out[0x67cb20:0x67cb20+len(stub)]=stub
    for pc in EXITS[kind]:
        if pc!=0x679625:
            out[pc:pc+4]=h('5c201cc0')
    return bytes(out)


def cases(base,trial,kind):
    rows=[]
    for key in range(3072):
        if key in home.LIMITS:
            continue
        lo,bank,limit=home.a.event_direct.SLOT.unpack_from(base,home.slot(key))
        rows.append((0,key,limit if bank==0x53 else 65535,65535,4,0,0))
    def row(event,end,pc):
        return 0,event,end,pc,4,0xe595,0x8ea0
    # The previous Pidona greeting also uses the live Master prefix.
    old=[int.from_bytes(base[i:i+2],'little')for i in range(0x5d1d32,0x5d1d3c,2)]
    rows.extend(row(0xb4b,0x2783,pc)for pc in old)
    fixed=len(rows)
    info=home.event(base)
    targets=[]
    for i,pc in enumerate(info['names']):
        key=0x533 if i>=8 else 0x532
        if kind==0 and i%4==0 or kind==1 and i in (1,2,3) or kind==2 and i%4:
            targets.append((row(key,home.LIMITS[key]&65535,pc&65535),kind+int(kind==2 and i%4==3)))
    rows.extend(x for x,_ in targets)
    for target,_ in targets:
        for i in range(1,7 if kind==0 else 4):
            test=list(target)
            test[i]+=1
            rows.append(tuple(test))
    return rows,fixed,[HITS[t] for _,t in targets]


def record(root,base,trial):
    from unittest.mock import patch
    for kind in range(3):
        rows,_,_=cases(base,trial,kind)
        lua=cpu.PROBE.replace('hook(0x5d60c0,begin)','').replace('0xc6a287}', '0xc6a287,'+','.join(hex(pc)for pc in EXITS[kind])+'}')
        # Log at the continuation itself. Its replacement jumps straight to
        # the fixture loop, so every sample has exactly one recorded exit.
        with patch.object(cpu,'PROBE',lua):
            for tag,img in [('control',base),('trial',trial)]:
                cpu.capture(root/(tag+str(kind)),fixture(img,kind),rows)


def verify(root,base,trial):
    check(home.build(base)==trial,'Different home overlay')
    previous=accepted=rejected=0
    for kind in range(3):
        rows,n,hits=cases(base,trial,kind)
        def read(label,image):
            folder=root/(label+str(kind))
            check((folder/'sha256.txt').read_text().strip()==r.sha(fixture(image,kind)) and
                  (folder/'cases.tsv').read_text()==cpu.text(rows),'Different CPU fixture')
            samples=[x.split()for x in (folder/'cpu.tsv').read_text().splitlines()]
            check(len(samples)==len(rows)and all(len(x)==8 and x[0]==str(i+1) and
                  x[6]==str(8188 if kind==2 else 8191)for i,x in enumerate(samples)),'Incomplete CPU sweep')
            return samples
        a,b=read('control',base),read('trial',trial)
        check(a[:n]==b[:n] and n==3075,'Earlier name timing changed')
        stop=n+len(hits)
        check([x[1]for x in b[n:stop]]==hits and
              all(x[1] not in HITS for x in a[n:]),'Missing home name path')
        if kind==1:
            check(all(x[3]=='28'for x in b[n:stop]),'Wrong comma')
        for old,new in zip(a[stop:],b[stop:]):
            check(old[:2]+old[3:]==new[:2]+new[3:],'Changed rejected name state')
        previous+=n
        accepted+=len(hits)
        rejected+=len(rows)-stop
    return dict(earlier=previous,new=accepted,rejected=rejected)
