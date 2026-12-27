"""Live numbers in the mass combat reports."""
from . import caladium as base,checkpoint
from .remaster import check

p=base.reports
c,b,a,t,w,r=p.c,p.b,p.a,p.t,p.w,p.r
raw,word,long=c.raw,c.word,c.long
ROOT=r.WORK/'army-totals'
HEAD='Battle report!'
LABELS={2:'Soldiers Defeated:',3:'Casualties:'}
PARENTS=(0xc265,0xc277,0xc298,0xc2a6)
CASES=(0,1,9,10,40,99)


def samples(key):
    if key=='show':
        return {2:[43,100,160],3:[43,100,147]}
    if key=='counts':
        return {n*256+i:[160]for n in CASES for i in (2,3)}
    if key=='hits':
        return {n*256+42:[53,133,197]for n in (0,1,9,10,42,99,100,255)}
    if key=='siege':
        return {42:[53,133,197]}
    if key=='match':
        return {9:[123]}
    if key=='teams':
        return {256*h+9:[123]for h in range(1,15)}
    if key=='allies':
        return {256*(h+16)+9:[123]for h in (*range(8),255)}
    raise ValueError(key)


def setup(ident,ptr):
    n,i=divmod(ident,256)
    if i in (2,3):
        for j in (0x6cd1,0x6cd3,0x6ce9,0x6cea,0x6cec,0x6ced):
            val=n if j in (0x6ce9,0x6cea,0x6cec,0x6ced) else 99
            t.v.ctypes.memmove(ptr+0x10000+j,bytes([val]),1)
        for j in (0x6ceb,0x6cee):
            t.v.ctypes.memmove(ptr+0x10000+j,bytes(1),1)
    if i==9:
        h=n
        if h>=16:
            t.v.ctypes.memmove(ptr+0x16f04,bytes([h-16]),1)
            return i
        for off,val in [(0x16cd1,h-1),(0x16cd3,100-h),(0x16ceb,0),(0x16cee,0),(0x17c59,h+47)]:
            t.v.ctypes.memmove(ptr+off,bytes([val]),1)
        return a.setup(ident,ptr)
    if i==42:
        t.v.ctypes.memmove(ptr+0x17f58,bytes([n,n,1]),3)
    return i


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_totals')


def branch(op,skip):
    check(len(skip)<128,'Branch range')
    return bytes([op,len(skip)])+skip


def queue(pool):
    # The earlier odd descriptors reference bank 54 above 5000. Use the
    # remaining low gaps in bank 58 for the report strips. Each path
    # consumes the old wait of 288 clocks before the first map store.
    old=0x581028
    wait=b.pad(288)
    start=old+len(wait)
    check(pool.cart[old:start]==wait,'Queue entry')
    end=pool.cart.index(raw('5c4f08c3'),start)+4
    body=pool.cart[start:end]
    check(body.count(raw('a954'))==1,'Transfer bank')
    low=body.replace(raw('a954'),raw('a958'))
    code=raw('bf060058 c90050')+branch(0x90,b.pad(136)+raw('5c')+long(start))+b.pad(162)+low
    pool.put(old,pool.jump(code))


class Pool(b.Pool):
    def __init__(self,cart):
        previous=p.compiled(p.base.read())
        self.__dict__.update(vars(previous))
        self.cart=cart
        self.edits=[]

    def index(self,job):
        mask=job[5]
        if mask not in self.masks:
            gaps=[g for g in self.data if g[1]<=0x3600]
            if not any(z-x>=len(mask)for x,z in gaps):
                return super().index(job)
            pos=checkpoint.fit(gaps,len(mask))
            self.data=[g for g in self.data if g[1]>0x3600]+gaps
            self.put(0x580000+pos,mask)
            self.masks[mask]=pos
        return super().index(job)


def number_gate(pool,parents,body):
    # Match saved script words using their low byte. Relocate the
    # following page check and the start of the opponent gate by two
    # bytes. The original fallbacks and their cycle counts stay intact.
    table=bytearray(257)
    for parent in (*parents,0xd7a2,0xd7bc):
        k=parent%256
        table[k:k+2]=word(parent)
    table[0]=1
    check({j for j in range(65536)if table[j%256:j%256+2]==word(j)}==set(parents)|{0xd7a2,0xd7bc},'Number aliases')
    check(pool.cart[0x6629c7:0x6629cc]==raw('d0034c1d2b'),'Digit gate')
    # A is the full validated parent on entry. Keep the original
    # matchup digit code, shortening five waits by six loop iterations.
    for pc in (0x662b62,0x662b8a,0x662bae,0x662bd7,0x662bf5):
        check(pool.cart[pc]==0xa2,'Match wait')
        pool.put(pc+1,bytes([pool.cart[pc+1]-6]))
    start=raw('ad5bc9 29ff00 aa bf')+long(pool.reserve(table))+raw('cd5bc9 f0')
    gate=start+bytes([0x2a30-0x29c9-len(start)-1,0x80,0x2a15-0x29db])
    check(len(gate)==18,'Gate entry')
    lower=pool.cart[0x6629cc:0x6629d8]
    pool.put(0x6629b0,raw('4ce729'))
    pool.put(0x6629c7,raw('d012')+gate+lower)
    pool.put(0x662a30,pool.jump(body))


def heading(pool,runs):
    cells=[pc for run in runs for pc in run]
    pool.line(HEAD,3,cells,20,left=p.center(HEAD),parts=['B','at','tle',' re','po','rt','!'])


def label(pool,s,y,first,last):
    # Four draws before the counter and three after. The native blank
    # and the two zeros are now included in the number strip.
    pool.line(s,y,first+last,30 if y==5 else 40,left=59,
              shorts=[True]+[False]*5+[True])


def values(pool,cost_before):
    # Packed decimal in 033C already reflects the active side.
    data=bytearray(0x9a*8)
    for n in range(100):
        digits=f'{100*n:4d}'
        for k in range(4):
            part=k%2
            col=20+part
            width=2+part
            y=5+2*(k//2)
            points=set()
            for j in ([0]if not part else [1,2,3]):
                if digits[j]!=' ':
                    points.update(w.lettering(digits[j],161+8*j))
            mask=w.strip(w.planar(points),col*8,width)
            index=pool.index((0,y,col,168+64*(k//2)+3*part,width,mask,False))
            at=8*int(str(n),16)+2*k
            data[at:at+2]=word(2*index+1)
    table=pool.reserve(data)
    # 033C * 8 + (row - 5) * 2 + (cell & 1) * 2.
    code=raw('af3c0300 29ff00 0a0a0a 8507 afdc0300 29ff00 0a 18 6507 8507 afdb0300 290100 0a 18 6507 aa bf')+long(table-10)
    cost=48+24+42+32+48+24+14+14+32+32+48+24+14+14+32+14+48
    begin=b.c.gate(0x588200,w.begin()[3:])
    return code+begin+w.delay(20960-498-cost_before-cost)+raw('e220 5cca11c3')


def siege(pool,runs):
    # The first two digits share a strip. Only 00..25 are possible
    # because the game uses the low byte of the product. The final
    # digit shares the start of "trebuchet" on page two.
    heading(pool,runs[2:6])
    label=w.planar(w.lettering('trebuchet',92))
    def draw(tile,col,n,planes):
        idx=pool.index((0,5,col,tile,n,w.strip(planes,col*8,n),False))
        return 2*idx+1
    high=bytearray(76)
    low=bytearray()
    for n in range(26):
        ink=set()
        for j,ch in enumerate(f'{n:2d}'):
            if n and ch!=' ':
                ink.update(w.lettering(ch,65+8*j))
        slot=int(str(n),16)*2
        high[slot:slot+2]=word(draw(64,8,2,w.planar(ink)))
    for page in range(2):
        for n in range(10):
            ink=w.lettering(str(n),81)
            if page:
                ink.update(label[0])
            low+=word(draw(67,10,3 if page else 2,w.planar(ink)))
    # The leading native blank is overwritten by the first digit job.
    pool.cursor(runs[0][0],0x4030)
    extra=draw(70,13,3,label)
    pool.install((runs[-1][0],5,15,73,3,w.strip(label,120,3),False))
    pool.line('soldiers down.',7,runs[-2],30,shorts=[True,False,False,False])
    hit=w.planar(w.lettering('enemies hit!',92))
    first=draw(70,11,2,hit)
    for j,(addr,x) in enumerate(zip(runs[1],(12,14,15,17,18))):
        pool.install((addr,5,x,96+3*j,2,w.strip(hit,8*x,2),j==4))
    # Each route begins with the same absolute cell number. Both pages
    # use three full transfers after one or four native script draws.
    high_code=raw('af3c0300 4a4a4a 29fe00 aa bf')+long(pool.reserve(high))
    lo=pool.reserve(low)
    def last(add):
        return raw('af3c0300 290f00 0a aa bf')+long(lo+add)
    def finish(code,cost):
        begin=b.c.gate(0x588200,w.begin()[3:])
        return code+begin+w.delay(20960-498-126-cost)+raw('e220 5cca11c3')
    head=raw('afdb0300 29ff00 0a aa')
    jobs=[(high_code,176),(last(0),148),(raw('a9')+word(first),24),
          (high_code,176),(last(20),148),(raw('a9')+word(extra),24)]
    # The queue descriptors and code occupy bank 58. Use a table of
    # 16-bit destinations for JMP (abs,X) from this same bank.
    table=bytearray()
    for code,cost in jobs:
        entry=pool.reserve(finish(code,48+24+14+14+46+cost))
        table+=word(entry&65535)
    jumps=pool.reserve(table)
    return head+raw('7c')+word((jumps&65535)-2)


def legend(pool):
    # Low indices in the FD script table are masks for the troops row.
    # Use the same labels and the two zeros as the earlier matchup.
    cart=pool.cart
    check(cart[0x651196:0x65119b]==raw('890000 b000'),'Mask dispatch')
    def finish(wait):
        return t.a.finish(0x66,b.pad(wait))
    # Earlier messages use low masks starting at 0130. Reserve the gap
    # immediately above the regular glyph range for these seven selectors.
    for x in range(0x651200,0x651230,2):
        at=0x650000+pool.read(x)
        check(all(not 0x100<=pool.read(at+2*j)<0x130 for j in range(256)),'Mask alias')
    offsets=(0x600,0x610,0x620,0x640,0x630,0x2d50)
    table=pool.reserve(b''.join(map(word,offsets)))
    other=raw('aa bf')+long(table-0x102)+finish(84)
    blank=raw('a97006')+finish(46)
    zeros=raw('a95006')+finish(52)
    zero=raw('af3c0300')+branch(0xf0,zeros)+blank
    body=raw('c90001')+branch(0xf0,other)+zero
    pool.put(0x651196,raw('c93001 9027'))
    pool.put(0x6511c2,pool.jump(body))
    data=bytearray(256)
    t.a.strip(data,w.lettering('/',4),5,1)
    for pos in [0x50,0xd0]:
        at=0x662d00+pos
        check(cart[at:at+16]==bytes(16),'Slash space')
        pool.put(at,data[pos:pos+16])


def name_slots(pool):
    # The left side uses eight padded actor cells. The final blank
    # cells must use a blank mask and never read address zero.
    at=0x5834a1
    cart=pool.cart
    check(cart[at:at+5]==raw('c94eca f00b'),'Opponent reader')
    end=cart.index(raw('e220 5cca11c3'),at)+6
    draw=cart[at+16:end]
    old=w.delay(20960-472)
    check(draw.count(old)==1,'Warning wait')
    warning=pool.jump(draw.replace(old,w.delay(20960-466)))
    def actor(cost):
        lookup=raw('afd60300 0a aa bffe3466')
        blank=raw('a93006')+t.a.finish(0x66,t.v.f.delay(1206-cost-124-16-24))
        normal=t.a.finish(0x66,t.v.f.delay(1206-cost-124-22))
        return pool.jump(lookup+branch(0xd0,blank)+normal)
    # Keep the earlier matchup fallback for actors outside the army.
    # Each branch reaches the name lookup at clock 342.
    second=b.pad(42)
    first=b.pad(60)+raw('80')+bytes([len(second)])
    look=raw('afd60300 0a aa bffe3466 d004 5c00b668')
    entry=first+second+look+pool.jump(t.a.finish(0x66,t.v.f.delay(686)))
    check(len(entry)<=36,'Matchup lookup space')
    pool.put(0x662b1d,entry)
    # The two loss reports and both survivor slots share the roster.
    # The unrecognized parent reaches the native reader after the final comparison.
    gate=(raw('ad5bc9 c995d7 f036 c9aed7 f034 c94eca d004')+warning+
          raw('c914c2 d004')+actor(388)+
          raw('c938c2 f00e c90fc3 f00d c913c3 f00c 5c00b668')+
          actor(440)+actor(480)+actor(520)+raw('4c1d2b 4c')+word(0x2b1d+len(first)))
    check(len(gate)==68 and gate[46:50]==raw('5c00b668'),'Captain dispatch')
    pool.put(0x6629e7,gate)

    # Leaderless uses the same five cells on either side.
    head=raw('afdb0300 29ff00')
    scale=raw('0a0a0a0a 18 69002d')
    check(cart[0x662c25:0x662c48]==head+scale+t.a.finish(0x66,t.v.f.delay(522)),'Leaderless entry')
    left=b.pad(62)
    adjust=raw('c90900')+branch(0x90,raw('e90900 8000 80')+bytes([len(left)]))+left
    pool.put(0x662c25,pool.jump(head+adjust+scale+t.a.finish(0x66,t.v.f.delay(382))))

    # The right side starts at the tenth cell. Rebase both the default
    # strip and the pen for a typed name without changing the save.
    key=0xc313
    k=2*(key%256)
    check(pool.read(0x587821+k)==0,'Right parent')
    pool.put(0x587821+k,word(key))
    slot=0x582d29+k
    orig=0x580000+pool.read(slot)
    block=pool.reserve(b''.join(word(pool.read(orig+2*j)-144)for j in range(8)))
    pool.put(slot,word(block&65535))
    start=cart[0x582419:0x582419+19]
    old=cart[0x582419+19:0x582419+46]
    check(old.startswith(raw('c917c4')) and old.endswith(raw('eaea')),'Edited title')
    tail=raw('8507 5c341866')
    # The original two equal branches from the comparison through the
    # load take 168 clocks. The extra comparison now costs 46.
    right=raw('bdee2f')+b.pad(128)+tail
    jump=pool.jump(start+raw('c913c3')+branch(0xd0,right)+old+tail)
    for pc,wait in [(0x662b0d,1242),(0x587c00,746)]:
        pool.put(pc,pool.jump(t.v.f.delay(wait-46-32)+jump))


def survivors(pool,runs):
    legend(pool)
    name_slots(pool)
    title='Survivors Match'
    pool.line(title,18,runs[0],40,left=p.center(title))
    indices=[0x102,0x104,0x106,0x108,0x100,0x10a]
    for run,slots in zip(runs[1:],[[0x10c],indices[:3],indices[3:]+[0x10c]+indices[:3],indices[3:]]):
        check(len(run)==len(slots),'Survivor count cells')
        for pc,index in zip(run,slots):
            pool.cursor(pc,index)


def compiled(cart):
    check(r.sha(cart)==base.SHA,'Totals parent')
    pool=Pool(cart)
    queue(pool)
    for i,pc,d in a.src.directory(cart):
        if i in LABELS:
            runs=a.src.runs(pc,d)
            heading(pool,runs[:4])
            label(pool,'Survivors:',5,*runs[4:6])
            label(pool,LABELS[i],7,*runs[6:8])
        elif i==42:
            hit=siege(pool,a.src.runs(pc,d))
        elif i==9:
            survivors(pool,a.src.runs(pc,d))
    ordinary=pool.jump(values(pool,86+32))
    legacy=raw('5c412b66')
    top=b.pad(112)+legacy
    side=b.pad(38)+legacy
    body=raw('c900d7')+branch(0xb0,raw('c900c3')+branch(0x90,raw('c900c6')+branch(0xb0,side)+hit)+ordinary)+top
    number_gate(pool,(*PARENTS,0xc69f,0xc6c4,0xc31b,0xc329),body)
    return pool


def changes(cart):
    return compiled(cart).edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=samples(key),setup=setup if key not in ('show','siege','match') else None)
