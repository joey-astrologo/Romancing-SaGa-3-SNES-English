"""Decode the actual text bytes and compare assisted Mesen examples on both images."""
from . import residents as u, cartridge_audit, latin
from .remaster import check
from .trade_actions_check import trace, image
r = u.r
TARGETS = {0x5d8:0x5da,0x6b1:0x6b2}
FLAGS = {0x04d:[(0xf477,0,16),(0xf4c7,112,116)],0x0ba:[(0xf4ae,0,3)]}


def bounds(cart,i):
    lo,bank,hi = u.event_direct.SLOT.unpack_from(cart,0x410000+5*i)
    if bank:
        return bank*65536+lo,bank*65536+hi
    _,_,a,b = list(u.sfc.event_ranges(r.rom_bytes()))[i]
    return a+0xc00000,b+0xc00000


def directory(cart,rows):
    pool = cartridge_audit.pool
    status = cartridge_audit.survey(cart)['73']
    bitmap = b''.join(cart[t:t+2048] for t in pool.TABLES)
    marks = cartridge_audit.marker_set(pool.FIRST,bitmap)
    lengths = []
    cells = 0
    for i,row in rows.items():
        a,b = bounds(cart,i)
        check(a>>16==0x73 and a%8==0 and cart[b]==0 and status['occupied'][f'{i:03X}']==[a,b],
              f'Bounds {i:03X}')
        lengths.append(b-a)
        pc = a
        def take(raw):
            nonlocal pc
            check(cart[pc:pc+len(raw)]==raw,f'Control {i:03X} at {pc:X}')
            pc+=len(raw)
        take(row['pre'])
        expected = set()
        for j,page in enumerate(row['pages']):
            if j:
                take(u.NEXT)
            check(0<len(page)<=row['height'],'Window height')
            for k,line in enumerate(page):
                if k:
                    take(b'\x24')
                start = pc
                while pc<b and (0x50<=cart[pc]<=0x5f or cart[pc]>=128):
                    if cart[pc]<128:
                        expected.add(pc)
                    pc+=1
                ink,count = u.batch.decode(cart[start:pc])
                check(0<count<row['width'] and ink==latin.compose(line,u.batch.FONT)[0],
                      f'Lettering {i:03X} page {j+1} row {k+1}')
                cells+=count
        if row['wait']:
            take(b'\x2c')
        take(row['post'])
        check(pc==b and expected==marks.intersection(range(a,b+1)),f'Marker map {i:03X}')
    return dict(records=len(rows),pages=sum(len(x['pages']) for x in rows.values()),
                bytes=sum(lengths),blocks=cells,free73=status['available'])


def picture(row,j):
    return f'page{j+1}' if j+1<len(row['pages']) or row['wait'] else 'end'


def compare(cart,i,row):
    target = TARGETS.get(i,i)
    before,after = u.base.read(),cart
    logs = [trace(c,u.folder(c,i)) for c in (before,after)]
    def events(log,key):
        return [v for _,k,v in log if k==key]
    for c,log in zip((before,after),logs):
        check(events(log,'request')==([f'{target:03X}'] if i!=target else []),'Destination')
        a,b = bounds(c,target)
        check(events(log,'exit')==[f'{b:06X}'] and not events(log,'wait'),'Script exit')
        ops = [(int(v[:6],16),int(v[7:],16)) for v in events(log,'op')]
        check(ops[0][0]==bounds(c,i)[0] and any(pc==a for pc,_ in ops),'Entry')
        check(all(c[pc-0xc00000 if pc>=0xc00000 else pc]==code for pc,code in ops),'Instruction')
        pauses = len(row['pages'])-1+row['wait'] if c is after else row['native']
        check(events(log,'done')==[str(pauses)] and sum(op==44 for _,op in ops)==pauses,'Pauses')
    states = []
    for key in ('start','state'):
        left,right = [events(log,key) for log in logs]
        check(len(left)==1 and left==right and len(left[0])==512,f'Flags {i:03X}')
        states.append(bytes.fromhex(left[0]))
    delta = [(0xf46a+k,x,y) for k,(x,y) in enumerate(zip(*states)) if x!=y]
    check(delta==FLAGS.get(i,[]),'Unexpected flag change')
    count = 0
    for j,page in enumerate(row['pages']):
        screen = image(u.folder(cart,i)/(picture(row,j)+'.png'))
        top = 31 if row['width']==9 else 15
        want = {(x+16,y+top+16*k) for k,line in enumerate(page)
                for x,y in latin.compose(line,u.batch.FONT)[0]}
        actual = {(p%256,p//256) for p,color in enumerate(screen.getdata()) if color==(255,255,255)}
        check(screen.size==(256,224) and actual==want,f'Pixels {target:03X} page {j+1}')
        count+=len(actual)
    return dict(target=f'{target:03X}',flags=delta,pixels=count,pages=len(row['pages']),
                exit_frames=[next(t for t,k,_ in log if k=='exit') for log in logs])


def verify(cart,rows):
    data = directory(cart,rows)
    data['samples'] = {f'{i:03X}':compare(cart,i,rows[TARGETS.get(i,i)]) for i in u.CASES}
    for k in ('pages','pixels'):
        data['captured_'+k] = sum(v[k] for v in data['samples'].values())
    return data
