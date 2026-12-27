"""Encounter, blocked escape and initiative notifications."""
from concurrent.futures import ThreadPoolExecutor
from . import honeysuckle as base, checkpoint, battle_shortcuts as shortcuts
from .remaster import check

r=base.r
ROOT=r.WORK/'battle-open'
CASES=('blocked','surprise','player','enemy','fusion','first','last')


def capture(cart,keys=CASES,mode='verified'):
    root=ROOT/r.sha(cart)[:8]/mode
    root.mkdir(parents=True,exist_ok=True)
    (root/'early.mss').write_bytes((r.WORK/'aspen3/cases/forest/start.mss').read_bytes())
    (root/'start.mss').write_bytes((shortcuts.center.CONTROL/'start.mss').read_bytes())
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(shortcuts.spell_menu.capture,root/key,cart,script='battle_open.lua',
                          last=10900)for key in keys]
        for job in jobs:
            job.result()


def entries(cart):
    from contextlib import closing
    import sqlite3
    from . import battle_moves
    slots=[(0x9a04,356,'Cannot Flee!',104,0x6400),
           (0x9b1d,296,'Surprised enemy!',104,0x7300),
           (0x9b29,297,'Preemptive strike!',104,0x74a0),
           (0x9b32,298,'Enemy has first strike!',136,0xa600),
           (0x9ad4,65,'Fusion spell',80,0x9480),
           (0x9b06,282,'First Strike!',80,0x95c0),
           (0x9b0e,283,'Last Strike!',80,0x9700)]
    stock=r.rom_bytes()
    check(cart[0x3d9800:0x3d988e]==stock[0x3d9800:0x3d988e] and cart[0x3d9a00:0x3d9b3c]==stock[0x3d9a00:0x3d9b3c],'System directory changed')
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        for key,(ptr,i,label,width,address) in zip(CASES,slots):
            cat='formation_skills' if i==65 else 'system'
            check(db.execute('SELECT en FROM strings WHERE category=? AND id=?',(cat,i)).fetchone()==(label,),
                  'Changed battle notice')
            margins,ink=battle_moves.redwood_actions.b.layout(label,width)
            raw=battle_moves.redwood_actions.pack(label,width,margins)
            a,b=[raw[j:j+width*2]for j in (16,16+len(raw)//2)]
            if key=='blocked':
                raw=b''.join(a[p:p+32]+b[p:p+32]for p in range(0,len(a),32))
            else:
                raw=a+b
            result[key]=(ptr,label,address,raw,a,b,ink)
    return result


def changes(cart):
    from . import name_entry
    h=bytes.fromhex
    stock=r.rom_bytes()
    for a,b in ((0x6200,0x65a0),(0x7300,0x7640),(0x9480,0x9840),(0xa600,0xa820)):
        checkpoint.mirror_gaps(stock,cart,0x60,a,b,span=(a,b))
    data={0x606200:name_entry.assemble('battle_open')}
    check(len(data[0x606200])<=512,'Reader spill')
    for _,_,addr,raw,*_ in entries(cart).values():
        data[0x600000+addr]=raw
    return [(0x23cd9,h('22daaafe'),h('22506360')),
            (0x2cca8,h('2285b5fe'),h('22006260')),
            (0x2ccd2,h('22daaafe'),h('22d06260')),
            (0x2cc41,h('22008b4e'),h('22206260')),
            (0x2cc78,h('22a08b4e'),h('22806260'))]+[
                (pc,cart[pc:pc+len(v)],v) for pc,v in data.items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folders(cart,key):
    return tuple(ROOT/h[:8]/('vram' if key=='blocked' else 'verified')/key for h in (base.SHA,r.sha(cart)))


def verify(cart):
    from PIL import Image
    result={}
    for key,(ptr,label,addr,raw,top,bottom,ink) in entries(cart).items():
        before,after=folders(cart,key)
        check(cart[0x600000+addr:0x600000+addr+len(raw)]==raw,'Wrong art '+label)
        for p,h in zip((before,after),(base.SHA,r.sha(cart))):
            start,end=[line.split()for line in (p/'panels.tsv').read_text().splitlines()]
            check((p/'sha256.txt').read_text().strip()==h and start[2]==f'{ptr:04X}' and
                  start[2:6]==end[2:6],'Wrong encounter panel')
        y=1 if key in ('first','last','fusion') else 4
        check(int(start[3],16)==y*256+5,'Wrong notice origin')
        buf=bytearray((after/'in.bin').read_bytes())
        for j,row in enumerate((top,bottom)):
            pos=512*(y+j)+64
            check(buf[pos:pos+len(row)]==bytes.fromhex('005500aa')*(len(row)//4),'Notice border '+label)
            buf[pos:pos+len(row)]=row
        check(buf==(after/'out.bin').read_bytes(),'Unexpected tile edits')
        name='10577.png' if key=='blocked' else 'panel.png'
        img=Image.open(after/name).convert('RGB')
        check(all(img.getpixel((x+32,8*y-1+v))==(222,)*3 for x,v in ink),'Missing ink '+label)
        check((before/'party.bin').read_bytes()==(after/'party.bin').read_bytes(),'Party mismatch')
        if key=='blocked':
            for p,first in ((before,10574),(after,10573)):
                ref=(p/'out.bin').read_bytes()[2048:3584]
                visible=[t for t in range(10566,10626)if(p/f'{t}.vram').read_bytes()==ref]
                check(visible==list(range(first,10588)),'Flee dismissal')
            def times(folder):
                return [s.split()[:2] for s in (folder/'sequence.tsv').read_text().splitlines()]
            check(times(before)==times(after),'Flee return drift')
        result[key]=[label,int(start[1]),int(end[1])]
    return result


def defense(cart):
    from . import battle_lists
    folders=[battle_lists.ROOT/h[:8]/'defend' for h in (base.SHA,r.sha(cart))]
    for folder,h in zip(folders,(base.SHA,r.sha(cart))):
        check((folder/'sha256.txt').read_text().strip()==h,'Wrong Defend fixture')
    a,b=[(p/'state.bin').read_bytes() for p in folders]
    check(len(a)==2308*2800 and a==b,'Defend outcome changed')
    return len(a)//2308
