"""Selectable rows and cancellation redraws, using Buttercup's action artwork."""
from contextlib import closing
import sqlite3
import struct
from . import battle_brook, battle_moves as moves, buttercup as base, checkpoint, name_entry, system_fidelity
from .remaster import check

r=base.r
ROOT=r.WORK/'battle-lists'


def entries(cart):
    stock=r.rom_bytes()
    names=system_fidelity.inv.reviewed_names(stock)
    check(cart[0x3d0280:0x3d0a80]==stock[0x3d0280:0x3d0a80] and
          cart[0x3d0a78:0x3d0a80]==cart[0x3d0330:0x3d0338],'Khamsin source')
    check(cart[0x3d9a0d:0x3d9a10]==bytes.fromhex('dfae92') and
          cart[0x3d9b1a:0x3d9b1d]==bytes.fromhex('9b8ca1'),'Unarmed sources')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        for key,jp,en in [(1,'パンチ','Punch'),(262,'ハサミ','Pincer')]:
            check(db.execute("SELECT ja,en FROM strings WHERE category='skills' AND id=?",(key,)).fetchone()
                  ==(jp,en),'Changed unarmed command')
    result={0x280+8*i:(0x2800+8*i,names[i]) for i in range(80)}
    result.update({0xa78:(0x2a80,names[22]),0x9a0d:(0x2a88,'Punch'),0x9b1a:(0x2a90,'Pincer')})
    for src,(pc,name,_,_) in moves.records(cart).items():
        if src<0x31c0:
            result[src]=(0xc500+src-0x27c0,name)
        if src>=0x3bc0:
            result[src]=(0x2500+src-0x3bc0,name)
    return result


def masks(name):
    cells,_=moves.tiles(name)
    # The title renderer centers short words. Commands share one left edge.
    raw=battle_brook.tiles(name,cells,False)
    n=2*moves.INTERIOR[cells]
    return cells,(raw[16:16+n],raw[16+len(raw)//2:16+len(raw)//2+n])


def layout(cart):
    gaps=checkpoint.mirror_gaps(r.rom_bytes(),cart,0x64,0x2500,0x2d00)
    run=next(p for p in gaps if p[0]<=0xc500 and p[1]>=0xcf00)
    gaps.remove(run)
    gaps.extend([(run[0],0xc500),(0xcf00,run[1])])
    old={}
    for offset,name,_,_ in moves.records(cart).values():
        pc=0x4e0000+offset
        n,last,a,b,bank=struct.unpack_from('<BBHHB',cart,pc)
        if all(cart[bank<<16|pos:(bank<<16|pos)+last+1]==row for pos,row in zip((a,b),masks(name)[1])):
            old[name]=cart[pc:pc+7]
    labels=entries(cart)
    shapes={name:masks(name) for _,name in labels.values() if name not in old}
    payload={}
    for name,(cells,(a,b)) in sorted(shapes.items(),key=lambda pair:(-pair[1][0],pair[0])):
        top=checkpoint.fit(gaps,len(a))
        bottom=checkpoint.fit(gaps,len(b))
        payload[0x640000+top]=a
        payload[0x640000+bottom]=b
        old[name]=struct.pack('<BBHHB',cells,len(a)-1,top,bottom,0x64)
    for src,(dest,name) in labels.items():
        payload[0x640000+dest]=old[name]+b'R'
    return payload


def changes(cart):
    data=layout(cart)
    code=name_entry.assemble('battle_lists')
    check(len(code)<=0x200,'Too much command code')
    data[0x642b00]=code
    h=bytes.fromhex
    return [(0x2384b,h('2200405d'),h('22002b64')),
            (0x2380b,h('2240ecff2200c2682260405d'),h('a57a857e22002c64a51e29ef')),
            (0x23d1a,h('2280685e'),h('22002c64'))]+[
                (pc,cart[pc:pc+len(v)],v) for pc,v in data.items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def capture(cart,keys):
    from concurrent.futures import ThreadPoolExecutor
    from . import battle_shortcuts as shortcuts
    folder=ROOT/r.sha(cart)[:8]
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'start.mss').write_bytes((shortcuts.center.CONTROL/'start.mss').read_bytes())
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(shortcuts.spell_menu.capture,folder/k,cart,script='battle_shortcuts.lua',
                         last=13300,tavern_hold=5850) for k in keys]
        for job in jobs:
            job.result()


CASES=(0x280,0x2b8,0x308,0x388,0x448,0x498,0x4f8,0xa78,0x2856,0x28ec,
       0x2b26,0x2da6,0x2f36,0x301c,0x3bc0,0x3e18,0x9a0d,0x9b1a)


def panels(cart):
    from . import battle_shortcuts as shortcuts
    folder=ROOT/r.sha(cart)[:8]/'list'
    folder.mkdir(parents=True)
    (folder/'start.mss').write_bytes((shortcuts.center.CONTROL/'start.mss').read_bytes())
    (folder/'cases.txt').write_text(' '.join(map(str,CASES)))
    shortcuts.spell_menu.capture(folder/'assist',cart,script='battle_targets.lua',last=13210,tavern_hold=5850)


def audit(cart):
    labels=entries(cart)
    reused=0
    for src,(offset,name) in labels.items():
        n,last,top,bottom,bank,mark=struct.unpack_from('<BBHHBB',cart,0x640000+offset)
        cells,rows=masks(name)
        check(n==cells and bank in (0x64,0x77,0x78) and mark==ord('R'),'Bad command descriptor')
        for addr,row in zip((top,bottom),rows):
            pc=bank<<16|addr
            check(addr+last<65536 and cart[pc:pc+last+1]==row,'Bad command mask '+name)
        reused+=int(bank!=0x64)
    return dict(records=len(labels),names=len({name for _,name in labels.values()}),reused=reused)


def folders(cart,key):
    return [ROOT/h[:8]/key for h in (base.SHA,r.sha(cart))]


def verify_panels(cart):
    from PIL import Image
    records=entries(cart)
    for d,h in zip(folders(cart,'list/assist'),(base.SHA,r.sha(cart))):
        trace=[line.split() for line in (d/'probe.tsv').read_text().splitlines()]
        check((d/'sha256.txt').read_text().strip()==h and [(int(x[0]),x[1]) for x in trace]==
              [(i,k) for i in CASES for k in ('in','out')],'Unverified list captures')
    for before,after in zip(trace[::2],trace[1::2]):
        src=int(before[0])
        name=records[src][1]
        cells,rows=masks(name)
        check(before[3:6]==after[3:6]==[f'{src:04X}','0404',f'{max(3,cells):04X}'] and
              before[9]==after[9],'Command width or stack '+name)
        buf=bytearray((d/f'{src}in.bin').read_bytes())
        for j,row in enumerate(rows):
            at=64+512*j
            check(buf[at:at+len(row)]==bytes.fromhex('005500aa')*(len(row)//4),'Border overlap '+name)
            buf[at:at+len(row)]=row
        check(len(buf)==1024 and buf==(d/f'{src}out.bin').read_bytes(),'Unexpected staging '+name)
        lettering(d/f'{src}.png',name)
    return len(CASES)


def lettering(path,name):
    from PIL import Image
    ink=moves.latin.compose(name,moves.batch.FONT)[0]
    img=Image.open(path).convert('RGB')
    check(all(img.getpixel((x+32,y+31))==(222,)*3 for x,y in ink),'Missing command text '+name)


def controls(cart):
    result={}
    for key,frames,name in (('spear',460,'Long Spear'),('punch',580,'Punch'),('bow',400,'Hunting Bow'),
                            ('balm',520,'Quality Balm'),('squall',460,'Squall'),('defend',2800,None)):
        a,b=folders(cart,key)
        for folder,digest in ((a,base.SHA),(b,r.sha(cart))):
            check((folder/'sha256.txt').read_text().strip()==digest,'Wrong list replay')
        left,right=[(d/'state.bin').read_bytes() for d in (a,b)]
        check(len(left)==len(right)==2308*frames,'Missing control samples')
        changes=0
        for i in range(0,len(left),2308):
            x,y=left[i:i+2308],right[i:i+2308]
            if x==y:
                continue
            check(x[:2060]==y[:2060] and x[2062:2304]==y[2062:2304] and x[2306:]==y[2306:],
                  'Battle or party changed '+key)
            tick=lambda row:int.from_bytes(row[2304:2306],'little')
            check((tick(x)-tick(y))%1024==1 and 60*(x[2060]-y[2060])+x[2061]-y[2061]==1,
                  'Unexpected menu clock '+key)
            changes+=1
        def actions(path):
            return [(v[0],v[1],v[2]) for line in (path/'draw.tsv').read_text().splitlines()
                    if (v:=line.split())[1] in ('C23C48','C23C79','C23D1A','C244DB','C2CC78','C2E09C')]
        check(actions(a)==actions(b),'Changed input or attack '+key)
        if name:
            for j in (2,4):
                lettering(b/f'{j:02}.png',name)
        else:
            check(left[:2400*2308]==right[:2400*2308],'Different first fight')
        result[key]=dict(frames=frames,clock_only=changes)
    return result
