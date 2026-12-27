"""Two-line item notifications. Share repeated 8x16 columns between all names."""
import struct
from . import battle_calls as calls, checkpoint, reward_willow as w
from .remaster import check

r,base=calls.r,calls.base
ROOT=r.WORK/'battle-loot'
CASES=(220,0,1,41,86,219,250,254,255,256,297,342,511)


def capture(cart):
    folder=ROOT/r.sha(cart)[:8]
    folder.mkdir(parents=True)
    seed=r.WORK/'reward-birch/checkpoints/menus6E6/start.mss'
    (folder/'start.mss').write_bytes(seed.read_bytes())
    (folder/'cases.txt').write_text(' '.join(map(str,CASES)))
    calls.battle_shortcuts.spell_menu.capture(folder/'assist',cart,script='battle_loot.lua',last=11250)


def names(cart):
    import sqlite3
    from contextlib import closing
    stock=r.rom_bytes()
    names=base.lists.system_fidelity.inv.reviewed_names(stock)
    check(cart[0x3d0280:0x3d0a80]==stock[0x3d0280:0x3d0a80] and
          cart[0x3d0330:0x3d0338]==cart[0x3d0a78:0x3d0a80],'Item table changed')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        check(db.execute("SELECT en FROM strings WHERE category='system' AND id IN (339,355) ORDER BY id")
              .fetchall()==[('You receive\n{I_NAME}!',),('{I_NAME} was\nbroken to pieces!',)],'Loot sources')
    return {**names,255:names[22]}


def rows(label):
    width=w.batch.width(label)+3
    return w.text_strips(label,(width+7)//8*8,2,speech=False)


def cells(name):
    return next(n for n in range(5,9) if len(rows(name+'!')[0])<=2*calls.moves.INTERIOR[n])


def line_store(data,gaps,bank):
    tiles={}
    lines={}
    def put(raw):
        offset=checkpoint.fit(gaps,len(raw))
        data[(bank<<16)+offset]=raw
        return offset
    def line(label):
        if label not in lines:
            a,b=rows(label)
            code=bytearray()
            for i in range(0,len(a),16):
                tile=a[i:i+16]+b[i:i+16]
                if tile not in tiles:
                    tiles[tile]=put(tile)
                code+=struct.pack('<H',tiles[tile])
            lines[label]=put(bytes(code)+bytes(2))
        return lines[label]
    return line


def layout(cart):
    gaps=checkpoint.mirror_gaps(r.rom_bytes(),cart,0x63,0x8200,0x8b01)
    data={}
    line=line_store(data,gaps,0x63)
    header=line('You receive')
    data[0x638aff]=struct.pack('<H',line('was broken to pieces!'))
    directory=bytearray(2048)
    for idx,name in names(cart).items():
        struct.pack_into('<BBHHH',directory,8*idx,cells(name)-1,0,line(name+'!'),line(name),header)
    data[0x638200]=bytes(directory)
    code=w.name_entry.assemble('battle_loot')
    check(len(code)<=255,'Drop routine too large')
    data[0x638a00]=code
    return data


def changes(cart):
    h=bytes.fromhex
    return [(0x2ce7d,h('2285b5fe'),h('22008a63')),
            (0x2cec0,h('22daaafe'),h('688015ea')),
            (0x2cee0,h('c22029ff000a2230e261'),h('eaeaea20070722408a63'))]+[
                (pc,cart[pc:pc+len(v)],v) for pc,v in layout(cart).items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,calls.changes(cart)+changes(cart))


def lines(name,broken):
    return (name,'was broken to pieces!') if broken else ('You receive',name+'!')


def audit(cart):
    items=names(cart)
    used=set()
    def extract(pos):
        top,bottom=bytearray(),bytearray()
        for offset in range(0,34,2):
            tile=struct.unpack_from('<H',cart,0x630000+pos+offset)[0]
            if not tile:
                return bytes(top),bytes(bottom)
            used.add(tile)
            top.extend(cart[0x630000+tile:0x630010+tile])
            bottom.extend(cart[0x630010+tile:0x630020+tile])
        raise ValueError('Unterminated loot line')
    footer=struct.unpack_from('<H',cart,0x638aff)[0]
    for idx,name in items.items():
        request,receipt,broken,header=struct.unpack_from('<BxHHH',cart,0x638200+idx*8)
        check(request+1==cells(name),'Item width '+name)
        for flag,seq in ((False,(header,receipt)),(True,(broken,footer))):
            for pos,label in zip(seq,lines(name,flag)):
                width=136 if flag else calls.moves.INTERIOR[request+1]
                check(extract(pos)==rows(label) and len(rows(label)[0])<=width*2,'Item row '+label)
    return dict(slots=len(items),unique=len(set(items.values())),tiles=len(used),messages=len(items)*2)


def folders(cart):
    return tuple(ROOT/h[:8]/'assist' for h in (base.SHA,r.sha(cart)))


def verify(cart):
    from PIL import Image
    items=names(cart)
    before,after=folders(cart)
    for p,h in zip((before,after),(base.SHA,r.sha(cart))):
        log=[s.split() for s in (p/'loot.tsv').read_text().splitlines()]
        check((p/'sha256.txt').read_text().strip()==h and [(int(s[0]),s[1])for s in log]==
              [(i,k) for i in CASES for k in ('in','out')],'Wrong loot captures')
    clocks=[]
    for start,end in zip(log[::2],log[1::2]):
        idx=int(start[0])
        name=items[idx%256]
        broken=idx>=256
        check(int(start[3],16)==0x280+8*(idx%256) and start[4]=='0405' and
              int(start[5],16)==(9 if broken else cells(name)) and
              int(end[9],16)-int(start[9],16)==2 and end[4]=='0604' and
              (end[3],end[11])==(('9A79','14') if broken else ('9A72','13')),'Drop return '+name)
        buf=bytearray((after/f'{idx}in.bin').read_bytes())
        img=Image.open(after/f'{idx}.png').convert('RGB')
        for y,label in enumerate(lines(name,broken)):
            for j,row in enumerate(rows(label)):
                off=0x240+1024*y+512*j
                check(buf[off:off+len(row)]==bytes.fromhex('005500aa')*(len(row)//4),'Loot border')
                buf[off:off+len(row)]=row
            ink=w.latin.compose(label,w.batch.FONT)[0]
            check(all(img.getpixel((34+dx,31+16*y+dy))==(222,)*3 for dx,dy in ink),'Loot pixels '+label)
        check(buf==(after/f'{idx}out.bin').read_bytes(),'Loot tile change '+name)
        a,b=[(root/f'{idx}state.bin').read_bytes() for root in (before,after)]
        check(len(a)==len(b)==2306,'Incomplete reward state')
        if a!=b:
            check([(i,abs(x-y))for i,(x,y) in enumerate(zip(a,b)) if x!=y]==[(1280+0x30d,1)]
                  and broken,'Reward state change '+name)
            clocks.append(idx)
    return dict(pairs=len(CASES),clock_only=clocks)
