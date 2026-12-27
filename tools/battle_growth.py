"""Common HP, WP, MP and weapon or magic level balloons for every formation."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import sqlite3
import struct
from . import aspen_cases, checkpoint, gain_linden, nasturtium as base, reward_willow as w
from .remaster import check

r=base.r
ROOT=r.WORK/'battle-levels'
CASES=('hp','wp','mp','0','1','2','4','5','6','7','10')


def capture(cart,cases=CASES):
    root=ROOT/r.sha(cart)[:8]
    def run(key):
        p=root/key
        check(not p.exists(),'Existing replay '+key)
        solo=key in ('hp','wp','mp')
        seed=r.WORK/('aspen3/cases/menus6E6/start.mss' if solo else 'gain-alder/center/save/victory.mss')
        script='battle_growth.lua'
        aspen_cases.run(p,cart,script,RS_CASE='base' if key=='wp' else key,RS_STATE=str(seed),RS_TEST=str(r.TEST))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,cases))


def labels():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        labels=[line.replace('\n',' ')for line, in db.execute(
            "SELECT en FROM strings WHERE category='system' AND id BETWEEN 325 AND 338 ORDER BY id")]
    check(labels==['HP Increased!','SP Increased!','MP Increased!']+
          [n+' Level Up!' for n in gain_linden.LABELS],'Changed growth texts')
    labels[1]='WP Increased!'
    return labels


def mask(cart,index,name):
    width=w.batch.width(name)
    n=([8,9,9]+list(gain_linden.CELLS))[index]
    while base.calls.paper(cart,n)<width+16:
        n+=1
    span=base.calls.paper(cart,n)
    check(n<=13,'Wide level message')
    bias=(span-width)//2-2
    size=(width+7)//8*8
    return n,bias,w.text_strips(name,size,0,speech=True)


# Match the original work per row before the next random level roll.
WAITS=(8100,9400,9400,8600,7040,8600,3150,6200,7500,7650,7650,7500,7500,6200)


def layout(cart):
    gaps=checkpoint.mirror_gaps(r.rom_bytes(),cart,0x60,0x6800,0x6b00)
    data={}
    directory=bytearray()
    for i,name in enumerate(labels()):
        n,bias,(a,b)=mask(cart,i,name)
        top=checkpoint.fit(gaps,len(a))
        bottom=checkpoint.fit(gaps,len(b))
        data[0x600000+top]=a
        data[0x600000+bottom]=b
        directory+=struct.pack('<BBHHH',n,bias,top,bottom,len(a)-1)
    data[0x606800]=bytes(directory)
    code=w.name_entry.assemble('battle_growth')
    check(len(code)<=0x200,'Growth code')
    data[0x606a80]=b''.join(struct.pack('<H6x',n)for n in WAITS)
    data[0x606880]=code
    return data


def changes(cart):
    h=bytes.fromhex
    return [(0x2cd06,h('2260d852'),h('22a06860')),
            (0x2cd85,h('a90385652007'),h('22e068608017')),
            (0x2cdc2,h('a53d18690f85'),h('22f06860801a')),
            (0x2ce01,h('2285b5fec903'),h('22806860800a')),
            (0x2ce26,h('22daaa fe2285'),h('220069608013'))]+[
                (pc,cart[pc:pc+len(v)],v) for pc,v in layout(cart).items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def verify(cart):
    from PIL import Image
    from itertools import groupby
    shots=[]
    texts=labels()
    for key in CASES:
        before,after=(ROOT/h[:8]/key for h in (base.SHA,r.sha(cart)))
        end='after.bin' if key in ('hp','wp') else 'end.bin'
        check((before/'image.sha256').read_text()==base.SHA and
              (after/'image.sha256').read_text()==r.sha(cart),'Wrong growth recording')
        old=(before/end).read_bytes()
        check(len(old)==0x46a and old==(after/end).read_bytes(),'Changed gains '+key)
        if key.isdigit():
            check((before/'rng.tsv').read_bytes()==(after/'rng.tsv').read_bytes(),'Changed rolls '+key)
        def log(folder):
            return [s.split()for s in (folder/'times.tsv').read_text().splitlines()]
        def outcomes(rows):
            return [(pc,rng,id) for pc,clock,rng,id,*_ in rows if pc in ('C2DBE6','C2E09C')]
        events=log(after)
        check(outcomes(log(before))==outcomes(events) and events[-1][0]=='C2E09C','Award cursor')
        idx=0
        for pc,_,_,sel,xy,n,_ in events:
            if pc not in ('C2CE3F','C2CDA2','C2CDE2'):
                continue
            slot=3+int(sel,16) if key.isdigit() else CASES.index(key)
            name=texts[slot]
            cells,bias,(top,bottom)=mask(cart,slot,name)
            check(int(n,16)==cells,'Level width')
            loc=int(xy,16)
            x=(14*((loc%256)//2)+bias)//8*8
            y=loc//256*8-1
            img=Image.open(after/f'{idx}shot.png').convert('RGB')
            def paper(col):
                return all(img.getpixel((col,j)) in ((24,)*3,(123,107,90))for j in range(y,y+16))
            region=max((list(v) for ok,v in groupby(range(256),paper) if ok),key=len)
            expected={(x+u,v)for u,v in w.latin.compose(name,w.batch.FONT)[0]}
            actual={(u,v)for u in region for v in range(16) if img.getpixel((u,y+v))==(24,)*3}
            check(len(region)==base.calls.paper(cart,cells) and actual==expected,'Growth lettering '+name)
            buf=(after/f'{idx}post.bin').read_bytes()
            for j,row in enumerate((top,bottom)):
                off=(loc//256+j)*512+2*x
                check(buf[off:off+len(row)]==row,'Growth tiles')
            shots.append((key,idx,slot))
            idx+=1
    check({i for _,_,i in shots}==set(range(14)),'Missing growth')
    return shots
