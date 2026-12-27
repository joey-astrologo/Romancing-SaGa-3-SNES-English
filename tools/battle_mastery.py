"""Acquisition and ward notices on the same two-line frame as loot."""
from . import battle_growth as growth, battle_loot as loot, checkpoint
from .remaster import check

r,base=growth.r,growth.base
ROOT=r.WORK/'battle-mastery'
CASES=(16,40,94,130,131,219,220,226,244,248,255)


def capture(cart,cases=CASES,key='awards'):
    folder=ROOT/r.sha(cart)[:8]
    folder.mkdir(parents=True,exist_ok=True)
    seed=r.WORK/'reward-birch/checkpoints/menus6E6/start.mss'
    (folder/'start.mss').write_bytes(seed.read_bytes())
    (folder/'cases.txt').write_text(' '.join(map(str,cases)))
    base.calls.battle_shortcuts.spell_menu.capture(folder/key,cart,script='battle_loot.lua',last=11500)


def names(cart):
    from contextlib import closing
    import sqlite3
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        check(db.execute("SELECT en FROM strings WHERE category='system' AND id IN (342,343) ORDER BY id")
              .fetchall()==[('You acquire {ACTION}!',),('You acquire {ACTION} Ward!',)],'Mastery source')
    records=base.calls.moves.records(cart)
    return [records[0x27c0+10*i][1]+(' Ward!' if i>=220 else '!') for i in range(256)]


def layout(cart):
    import struct
    gaps=checkpoint.mirror_gaps(r.rom_bytes(),cart,0x57,0x2400,0x2902)
    data={}
    store=loot.line_store(data,gaps,0x57)
    data[0x572900]=struct.pack('<H',store('You acquire'))
    directory=bytearray()
    for idx,name in enumerate(names(cart)):
        width=len(loot.rows(name)[0])//2
        request=9 if idx>=220 else 7 if width>104 else 6
        check(width<=(144 if idx>=220 else 120),'Wide skill '+name)
        directory+=struct.pack('<BxH',request,store(name))
    data[0x572400]=bytes(directory)
    code=loot.w.name_entry.assemble('battle_loot',defines=('Mastery',))
    check(len(code)<=256,'Mastery reader')
    data[0x572800]=code
    return data


def changes(cart):
    h=bytes.fromhex
    return [(0x2d0e9,h('2285b5fe'),h('22002857')),
            (0x2d112,h('22daaafe'),h('800ceaea')),
            (0x2d134,h('22daaafe'),h('8002eaea')),
            (0x2d146,h('2200ee5e'),h('22402857'))]+[
                (pc,cart[pc:pc+len(v)],v) for pc,v in layout(cart).items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,growth.changes(cart)+changes(cart))


def audit(cart):
    from struct import unpack_from
    nameset=names(cart)
    def validate(offset,label):
        a,b=loot.rows(label)
        for q in range(0,len(a),16):
            tile=unpack_from('<H',cart,offset+0x570000)[0]
            check(tile and cart[0x570000+tile:0x570020+tile]==a[q:q+16]+b[q:q+16],
                  'Mastery tiles '+label)
            offset+=2
        check(cart[0x570000+offset:0x570002+offset]==bytes(2),'Mastery sentinel')
    validate(unpack_from('<H',cart,0x572900)[0],'You acquire')
    for idx,label in enumerate(nameset):
        size,ptr=unpack_from('<BxH',cart,0x572400+4*idx)
        check(size==(9 if idx>=220 else 7 if len(loot.rows(label)[0])>208 else 6),'Width '+label)
        validate(ptr,label)
    return dict(ordinary=220,ward=36,distinct=len(set(nameset)))


def folders(cart,key):
    return tuple(ROOT/h[:8]/key for h in (base.SHA,r.sha(cart)))


def verify(cart):
    from PIL import Image
    texts=names(cart)
    for key,ids in (('awards',CASES),('width',(214,))):
        before,after=folders(cart,key)
        for p,h in zip((before,after),(base.SHA,r.sha(cart))):
            log=[s.split()for s in (p/'loot.tsv').read_text().splitlines()]
            check((p/'sha256.txt').read_text().strip()==h and [(int(s[0]),s[1])for s in log]==
                  [(idx,k)for idx in ids for k in ('in','out')],'Wrong mastery recordings')
        for start,end in zip(log[::2],log[1::2]):
            idx=int(start[0])
            check(int(start[3],16)==0x27c0+10*idx and start[4]=='0405' and end[4]=='0604' and
                  start[9]==end[9] and (end[3],end[11])==(('9A63','12')if idx>=220 else ('9ADD','1D')),
                  'Award return')
            buf=bytearray((p/f'{idx}in.bin').read_bytes())
            img=Image.open(p/f'{idx}.png').convert('RGB')
            for k,label in enumerate(('You acquire',texts[idx])):
                for j,row in enumerate(loot.rows(label)):
                    off=0x240+k*1024+j*512
                    check(buf[off:off+len(row)]==bytes.fromhex('005500aa')*(len(row)//4),'Award border')
                    buf[off:off+len(row)]=row
                ink=loot.w.latin.compose(label,loot.w.batch.FONT)[0]
                check(all(img.getpixel((34+x,31+k*16+y))==(222,)*3 for x,y in ink),'Award pixels '+label)
            check(buf==(p/f'{idx}out.bin').read_bytes(),'Award buffer')
            state=(p/f'{idx}state.bin').read_bytes()
            check(len(state)==2306 and state==(before/f'{idx}state.bin').read_bytes(),'Award state')
    return len(CASES)+1
