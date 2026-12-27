"""Mass combat substitutions from a retained command selection."""
from . import bergenia as base
from .remaster import check
t,r=base.t,base.r
src=base.w.src
ROOT=r.WORK/'army-live'
CALLS=(6,7,67,192,237)
PAUSES={237}


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_live')


def split(i):
    return (i,None) if i<256 else divmod(i,256)


def setup(i,ptr):
    message,slot=split(i)
    if slot is not None:
        location={6:0x7c69,7:0x6f14,237:0x6f14,67:0x6ce5,192:0x6ce1}[message]
        t.v.ctypes.memmove(ptr+0x10000+location,bytes([slot]),1)
    return message


def advance(i,tick):
    return split(i)[0] in PAUSES and tick>=48 and tick%48<5


def inputs(i,tick,ram):
    if tick<44:
        print('input',i,tick,ram[0x3d6:0x3d9][::-1].hex(),ram[0x1c95b:0x1c95d][::-1].hex(),
              *[ram[0x10000+n] for n in (0x7c69,0x6f14,0x6ce5,0x6ce1)],ram[0x3db],ram[0x3ed],ram[0x3de])


def samples(key):
    if key=='start':
        return {6:[22,29],7:[22,29],67:[25],192:[25],237:[23,42,103,152,212]}
    if key=='reserved':
        return {256*i+k:[26]for i in (67,192) for k in (0,45,46,47)}
    if key=='scroll':
        return {237:[62,85,108,176]}
    if key=='names':
        from . import rosemary_orders
        cart=base.read()
        forms=t.f.names(cart)
        orders=rosemary_orders.labels(cart)
        return {256*message+slot:[end]for message,end in [(6,30),(7,30),(237,42),(67,26),(192,26)]
                for slot in ([i-1 for i in forms]if message in (6,7,237)else orders)}
    raise ValueError(key)


def verify_names(cart):
    folder=ROOT/r.sha(cart)[:8]/'names'
    check((folder/'sha256.txt').read_text()==r.sha(cart),'Wrong order matrix')
    cases=samples('names')
    rows=(folder/'samples.tsv').read_text().splitlines()
    data={(int(k),int(tick)):int(cursor,16) for k,tick,cursor,*_ in map(str.split,rows)}
    check(len(rows)==len(data)==sum(t[-1]+1 for t in cases.values())==5265,'Order matrix length')
    for ident in cases:
        i,slot=split(ident)
        pc=(0x3d5740 if i in (6,7,237)else 0x3d52c0)+slot*12
        for tick in range(15,21):
            pc+=1+(cart[pc]<0x24)
            check(data[ident,tick]==pc+0xc00000,f'Order cursor {i}/{slot}')
        check((folder/f'{ident}-0.png').is_file(),'Missing matrix screen')
    return len(cases)


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=samples(key),inspect=inputs,advance=advance,setup=setup)
