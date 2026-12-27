"""Steam formation descriptions on the field menu's Y button."""
from contextlib import closing
from struct import pack_into
import sqlite3
from . import checkpoint, chamomile as base, redwood_formations as forms, name_entry, hemlock_aliases
from .remaster import check

r=base.r
ROOT=r.WORK/'menu-formation-help'
GROUPS={1:[31],2:[29,30],3:[24,25,26],4:[16,17,18,19],6:list(range(11))}
SLOTS=sorted(n for seq in GROUPS.values() for n in seq)
# First line ends at this phrase. Other words and punctuation come from Steam.
BREAKS=('where','boosts','that','one member','guards members','amplifies',
        'for','for','defensive','projectile','the member','offensive','offensive',
        'defensive','attacker')


# Match the native Y panel's time away from the play clock. The original
# draw cost depends on Japanese glyphs, the English cost on strip length.
DELAYS={0:24780,1:27245,2:31559,3:24862,4:23606,5:25805,6:21790,7:21824,8:21815,
        9:27371,10:27885,16:24780,17:34952,18:25173,19:27868,24:24780,25:24784,
        26:24786,29:24780,30:23278,31:31517}


def rows(cart):
    names=forms.pair.menu.formations(cart)
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        for n in SLOTS:
            key=cart[0x3e9c66+n]
            raw,pc,jp=db.execute("SELECT raw,offset,decoded FROM descriptions WHERE section='help' AND slot=?",
                                  (key,)).fetchone()
            jp=jp.replace('　','').replace('<21A3>','列').replace('<223A>','員').replace('<23B2>','幅')
            ja,en=db.execute("SELECT ja,en FROM strings WHERE category='formation_help' AND id=?",(n+1,)).fetchone()
            check(ja==jp and cart[pc:pc+len(raw)]==raw and 165<=key<=179,'Formation source mismatch')
            # Solo uses the Japanese Desert Lance description, but Steam 32
            # gives its actual Free For All help. Follow the active formation ID.
            end=BREAKS[0 if n==31 else key-165]+' '
            split=en.index(end)+len(end)-1
            lines=(en[:split],en[split+1:])
            width=max(map(checkpoint.batch.width,lines))
            cells,span=next((c,w) for c,w in ((10,136),(12,168),(14,192),(15,208)) if width<=w)
            checkpoint.text_rows(db,'formation_help',n+1,lines,span,2)
            result[n]=(names[n],lines,cells,span)
    check(len(result)==21 and len({v[1] for v in result.values()})==15,'Missing formation help')
    return result


def changes(cart):
    stock=r.rom_bytes()
    for a,z in [(0x3e9c66,0x3e9c86),(0x2ef2c,0x2ef77),(0x17e5e3,0x17e603)]:
        check(cart[a:z]==stock[a:z],'Changed formation dispatch')
    gaps=checkpoint.mirror_gaps(stock,cart,0x70,0x4200,0x4500)
    code=name_entry.assemble('menu_formation_help')
    check(len(code)<=256 and code[:2]==b'\x5a\xda' and code[64:66]==b'\xda\x5a','Formation entry')
    table=bytearray(384)
    for n in SLOTS:
        pack_into('<H',table,32+n*2,DELAYS[n])
    data={0x4200:code,0x4300:table}
    pointers={}
    for n,(_,lines,cells,span) in sorted(rows(cart).items(),key=lambda item:-item[1][3]):
        table[n]=cells
        for j,line in enumerate(lines):
            k=(line,span)
            if k not in pointers:
                pc=checkpoint.fit(gaps,4*span)
                data[pc]=forms.pair.packet(line,span)
                pointers[k]=pc
            pack_into('<H',table,128+j*128+4*n,pointers[k])
        pack_into('<H',table,130+4*n,2*span-1)
    return [(0x2ef3e,bytes.fromhex('a90a8580'),bytes.fromhex('22004270')),
            (0x2ef60,bytes.fromhex('22a5b6fe'),bytes.fromhex('22404270')),
            *((0x700000+a,stock[0x300000+a:0x300000+a+len(d)],bytes(d)) for a,d in data.items())]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def capture(cart,n,root=ROOT):
    folder=root/r.sha(cart)[:8]/f'n{n}'
    if n==2:
        seed=forms.pair.skill.skill.d.names.batteries()['roll4']
    else:
        seed=forms.seeds()['one' if n==1 else 'six']
    hemlock_aliases.capture(folder,cart,seed,driver='menu_formation_help.lua')



def replay(carts,root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,cart,n,root) for n in reversed(GROUPS) for cart in carts]
        for job in jobs:
            job.result()


SHA='ddaf9e3ff5f1ec42198039ecfa43767a6acbe247d53052e2f55d280e3e98cfbe'


def verify(cart,root=ROOT,control=ROOT/'clock/dd28897e'):
    from PIL import Image,ImageChops
    from . import batch,latin
    data=rows(cart)
    seen={}
    samples=parties=0
    for n,choices in GROUPS.items():
        a,b=control/f'n{n}',root/r.sha(cart)[:8]/f'n{n}'
        for folder,digest in ((a,base.SHA),(b,r.sha(cart))):
            check((folder/'sha256.txt').read_text()==digest,'Formation capture mismatch')
        check((a/'initial.srm').read_bytes()==(b/'initial.srm').read_bytes(),'Formation seed')
        def signals(p):
            return [(t,k,v) for t,k,v in r.read_trace(p) if k in ('state','done','sram')]
        state=signals(b)
        last=1410+180*len(choices)
        check(signals(a)==state and state[-1][:2]==(last+270,'done'),'Formation state mismatch')
        check([t for t,k,v in state if k=='state']==list(range(1380,last+271,30)),'Missing sample')
        samples+=len(state)-2
        def visits(p):
            return [v for t,k,v in r.read_trace(p) if k=='help']
        check(visits(a)==visits(b) and sorted(int(v[:2],16) for v in visits(b))==choices,'Wrong list')
        shown={1440+180*i:int(v[:2],16) for i,v in enumerate(visits(b))}
        for t in range(1380,last+271,30):
            if t%180 not in (0,120) and t<last:
                continue
            party=(a/f'{t}.party').read_bytes()
            check(len(party)==4096 and party==(b/f'{t}.party').read_bytes(),'Party or clock mismatch')
            parties+=1
            old,new=(p/f'{t}.png' for p in (a,b))
            original,trial=(Image.open(p).convert('RGB') for p in (old,new))
            diff=ImageChops.difference(original,trial)
            if t in shown:
                slot=shown[t]
                name,lines,cells,width=data[slot]
                buf=(b/f'{slot}.stage').read_bytes()
                for i,line in enumerate(lines):
                    expected=forms.pair.packet(line,width)
                    pos=0x240+i*1024
                    check(b''.join(buf[j:j+2*width] for j in (pos,pos+512))==expected,'Formation strip')
                box=(32,31,32+width,63)
                pixels=trial.crop(box).load()
                actual={(x,y) for x in range(width) for y in range(32) if pixels[x,y]==(222,222,222)}
                ink={(x,y+16*i) for i,line in enumerate(lines) for x,y in latin.compose(line,batch.FONT)[0]}
                check(actual==ink,'Wrong formation lettering '+name)
                diff.paste((0,0,0),(24,27,46+width,67))
                seen[slot]=(name,old,new)
            elif t>=last+150 and t!=last+270:
                # The walking field sprites can be at different phases after exit.
                continue
            if n==1 and t==last+60 and diff.getbbox():
                # Compare a second capture of this exact fade. The emulator can
                # return the first lit frame instead of the preceding black frame.
                repeat=root/'fade'/b.parent.name/b.name
                check((repeat/'sha256.txt').read_bytes()==(b/'sha256.txt').read_bytes() and
                      r.read_trace(repeat)==r.read_trace(b) and
                      (repeat/new.name).read_bytes()==old.read_bytes() and
                      r.sha(new.read_bytes())=='e3c0964385a13207324740a5f1d0396c8341050ec43cca350f652c07244a68a1','Unexpected return fade')
                continue
            check(diff.getbbox() is None,f'Formation redraw n{n} at {t}')
    check(sorted(seen)==SLOTS,'Incomplete coverage')
    return dict(choices=len(seen),states=samples,party_samples=parties),seen
