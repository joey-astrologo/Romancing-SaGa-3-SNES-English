"""Two scripted tank entrances. The Professor's dialogue is separate."""
from . import teak_trade
from .remaster import check
r=teak_trade.r
ROOT=r.WORK/'tank-scene'/'play'
ROUTES={0x5b4:('Zweig','FB8F4B 19 7A',1875,'218'),0x5b5:('West Forest','FB8F68 19 7B',1826,'40')}


def folder(cart,i):
    return ROOT/r.sha(cart)[:8]/f'{i:x}'


def capture(cart):
    for i in ROUTES:
        teak_trade.capture(folder(cart,i),cart,script='tank_scene.lua',extra={'RS_ENTRY':str(i)})


def verify(cart):
    original=r.rom_bytes()
    check(cart[0x3b8f38:0x3b8fba]==original[0x3b8f38:0x3b8fba],'Tank event data')
    samples={}
    for i,(name,op,end,map_id) in ROUTES.items():
        old,new=folder(original,i),folder(cart,i)
        def events(image,path):
            check((path/'sha256.txt').read_text()==r.sha(image),'Wrong tank recording')
            # Within-frame CPU PCs vary. Compare field operations and their frames.
            return [row for row in r.read_trace(path)if row[1]!='sample']
        baseline=events(original,old)
        check((1301,'op',op) in baseline and baseline[-1]==(end,'map',map_id)
              and events(cart,new)==baseline,'Tank entry or return '+name)
        samples[name]=list(range(60,end-1301,60))
        for n in samples[name]:
            check((old/f'{n}.png').read_bytes()==(new/f'{n}.png').read_bytes(),f'Tank {name} +{n}')
    return samples
