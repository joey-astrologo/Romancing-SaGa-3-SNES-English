"""Shared full-bag warning and the page title in Equipment."""
from concurrent.futures import ThreadPoolExecutor
import re
from . import chamomile as base, batch, checkpoint, hemlock_aliases, latin, name_entry, redwood_formations
from .remaster import check

r=base.r
ROOT=r.WORK/'menu-capacity'


def full():
    # Tuck the u beneath the F. Only its crossbar loses one dot.
    points,_=latin.compose('Full',batch.FONT)
    data=bytearray(64)
    for x,y in points:
        if (x,y)==(5,6):
            continue
        x-=1 if x<=6 else 3
        check(0<=x<16 and 0<=y<16,'Full overflow')
        data[2*(x//8*8+y//8*16+y%8)]|=128>>(x%8)
    return bytes(data)


def changes(cart):
    stock=r.rom_bytes()
    pc=0x65dd90
    check(cart[pc:pc+368]==stock[0x25dd90:0x25df00] and
          cart[0x3dfd44:0x3dfd46]==bytes.fromhex('2334'),'Changed warning or mirror')
    for image in (cart,stock):
        for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..\x65))',image,re.S):
            check(not pc-8<=int.from_bytes(m[1],'little')<pc+376,'Occupied capacity graphics')
    code=name_entry.assemble('menu_capacity')
    check(len(code)<=112 and code[32:34]==bytes.fromhex('a500') and code[64:66]==bytes.fromhex('a901'),
          'Capacity helper moved')
    page=cart[0x5ccf00:0x5ccfc0]
    return [(a,bytes.fromhex(old),bytes.fromhex(new)) for a,old,new in (
        (0x55817,'a280008e262b','2290dd65eaea'),(0x561e4,'a23200860e','22b0dd65ea'),
        (0x562b6,'a90185062003de','22d0dd65eaeaea'))]+[
        (pc,cart[pc:pc+len(code)],code),(0x65de00,cart[0x65de00:0x65df00],page+full())]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def capture(carts):
    seed=redwood_formations.seeds()['six']
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(hemlock_aliases.capture,ROOT/r.sha(c)[:8]/k,c,seed,driver='menu_capacity.lua')
              for c in carts for k in ('full','space')]
        for job in jobs:
            job.result()


def verify(cart):
    from PIL import Image
    import struct
    stats=dict(frames=0,snapshots=0,vram=0,headers=0)
    for mode in ('full','space'):
        a,b=(ROOT/base.SHA[:8]/mode,ROOT/r.sha(cart)[:8]/mode)
        trace=r.read_trace(b)
        check((b/'sha256.txt').read_text()==r.sha(cart) and (a/'sha256.txt').read_text()==base.SHA and
              trace==r.read_trace(a) and trace[-1][:2]==(1980,'done'),'Equipment menu state')
        check([t for t,k,v in trace if k=='state']==list(range(780,1981)),'Missing Equipment frames')
        stats['frames']+=1201
        check(sum(k=='draw' and v.startswith('C562BA') for t,k,v in trace)==(3 if mode=='full' else 0),
              'Unexpected full-bag branch')
        for t in range(780,1981,60):
            left,right=((d/f'{t}.party').read_bytes() for d in (a,b))
            check(len(left)==4096 and left==right,'Equipment party or bag changed')
            stats['snapshots']+=1
            if 1200<=t<=1440:
                img=Image.open(b/f'{t}.png').convert('RGB')
                def ink(x,w,color):
                    pixels=img.crop((x,14,x+w,46)).load()
                    return {(i,j) for i in range(w) for j in range(32) if pixels[i,j]==color}
                page={(x+20,2*y+j) for x,y in latin.compose('Page',batch.FONT)[0] for j in (0,1)}
                red={(x-(1 if x<=6 else 3),2*y+j) for x,y in latin.compose('Full',batch.FONT)[0]
                     if (x,y)!=(5,6) for j in (0,1)}
                check(ink(368,48,(8,8,8))==page and ink(464,16,(255,0,0))==(red if mode=='full' else set()),
                      'Incorrect Page or Full pixels')
                stats['headers']+=1
        for t in (1140,1200,1320,1500):
            expected=bytearray((a/f'{t}.vram').read_bytes())
            expected[0x78c0:0x7980]=cart[0x5ccf00:0x5ccfc0]
            if t in (1200,1320):
                for pc,i in ((0xa86e,0),(0xa8ae,2)):
                    struct.pack_into('<3H',expected,pc,*(0x238c+i+4*n for n in range(3)))
            if t>1140 and mode=='full':
                # The next native transfer reuses the beginning of the queue.
                check(expected[0x6be0:0x6c20]==expected[0x7fc0:0x8000],'Unknown residue')
                for pc in (0x6be0,0x7fc0):
                    expected[pc:pc+64]=full()
            check((b/f'{t}.vram').read_bytes()==expected,f'VRAM mismatch {mode} {t}')
            stats['vram']+=1
    return stats
