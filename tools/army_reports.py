"""Live substitutions in the remaining seven mass combat reports."""
from . import lobularia as base,checkpoint
from .remaster import check

c=base.castle
a,b,t,w,r=c.a,c.b,c.t,c.w,c.r
raw,word,long=c.raw,c.word,c.long
ROOT=r.WORK/'army-reports'
REPORTS=(0,1,2,3,9,22,42)


def samples(key):
    if key=='scan':
        return {i:[55,112,192,263] for i in REPORTS}
    if key=='show':
        return {0:[14,23,32,41,50,59,68,141],1:[15,24,33,42,51,134],
                22:[15,24,33,42,51,67,77,86,95,104,113,135]}
    if key=='names':
        return {h*256+i:[141] for i in (0,1)for h in range(1,15)}
    if key=='sides':
        return {256*h+i:[141] for i in (0,1)for h in (48,66,95,255,257,260)}
    if key=='strategies':
        return {(h+1)*256+22:[120]for h in range(49)}
    raise ValueError(key)


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_reports')


def trace(i,tick,ram):
    if tick>=12:
        print(i,tick,ram[0x3d6:0x3d9][::-1].hex(),ram[0x1c95b:0x1c95d][::-1].hex(),
              ram[0x3db],ram[0x3dc],ram[0x3de],ram[0x33c],ram[0x3ed],ram[0x3ac],ram[0x3eb],ram[0x3ec])


def setup(ident,ptr):
    h,i=divmod(ident,256)
    if h and i==22:
        t.v.ctypes.memmove(ptr+0x16ce1,bytes([h-1]),1)
        return i
    if h>=48 and i in (0,1):
        if h<256:
            t.v.ctypes.memmove(ptr+0x3ac,bytes([3]),1)
            t.v.ctypes.memmove(ptr+0x17c59,bytes([h]),1)
        else:
            t.v.ctypes.memmove(ptr+0x16f04,bytes([h%256]),1)
        return i
    return a.setup(ident,ptr)


CUES={0:['C','om','ma','nd','er',' d','ow','n.'],
      1:['Co','mm','an','der',' es','ca','ped.'],
      22:['Su','rp','ri','se',' st','rat','egy']}
INIT=['i','n','i','ti','at','ed','!']
ENDINGS={0:'has fallen!',1:'has fled!'}


def center(s):
    return (256-max(x for x,y in t.a.ink(s)))//2


def announce(pool,i,runs):
    parts=CUES[i]
    title=''.join(parts)
    cells=[pc for run in runs for pc in run]
    pool.line(title,3,cells[:len(parts)],20,left=center(title),parts=parts)
    if i==22:
        pool.cursor(cells[7],0x4030)
        pool.line('initiated!',7,cells[8:],30,left=center('initiated!'),parts=INIT)
    else:
        parent=[0xc214,0xc238][i]
        at=0x587821+2*(parent&255)
        check(pool.read(at)==0,'Captain collision')
        pool.put(at,word(parent))
        pool.cursor(runs[-2][0],0x4030)
        pool.line(ENDINGS[i],7,runs[-1],30)


def captains(pool):
    # $27 selects the other party when the battle side bit is set.
    # Qualify that live name by its full parent, as for $3C.
    # Leave the original matchup and its out-of-roster fallback in
    # place. Only use the 140 spare clocks after Lobularia checks CA4E.
    at=0x5834a6
    check(pool.cart[at:at+11]==raw('a20300 cad0fd ea 5c00b668'),'Warning fallback')
    miss=b.pad(28)+raw('5c00b668')
    def actor(cost):
        normal=raw('5c00b668')
        lookup=raw('afd60300 0a aa bffe3466 d0')+bytes([len(normal)])+normal
        return lookup+t.a.finish(0x66,t.v.f.delay(1206-cost-124-22))
    down,escape=actor(420),actor(460)
    gate=raw('c914c2 f0')+bytes([5+len(miss)])+raw('c938c2 f0')+bytes([len(miss+down)])
    pool.put(at,pool.jump(gate+miss+down+escape))
    # The five cells of the fixed leaderless label end at B228..B22E.
    # The page comparison leaves carry set. Other FAB2 calls retain
    # their previous miss delay, including the menu counters.
    at=0x662c06
    wait=b.pad(52)
    gate=raw('afd60300 e928b2 c90700 90')+bytes([0x662c25-at-12-len(wait)])+raw('8000 5c00b668')
    pool.put(at,gate)
    pool.put(0x662c25-len(wait),wait)


def order_descriptors(pool):
    # Scilla stores the same six order draws for message 192. The blank
    # before $42 makes the first transfer regular here. Keep its original
    # artwork, center each label to the nearest tile and extend only
    # the first DMA prefix.
    prior=b.c.changes(b.c.base.read())+a.s.changes(a.s.base.read())
    used=[(p%65536,p%65536+len(d)) for p,_,d in prior if p>>16==0x56]
    gaps=checkpoint.mirror_gaps(r.rom_bytes(),pool.cart,0x56,0x1810,0x1811,reserved=used)
    gaps=[(x+x%2,min(y,0x7e00))for x,y in gaps if x+16<0x7e00]
    table=bytearray(pool.cart[0x56401a:0x56401a+24*49])
    new={}
    for slot,name in b.c.names(pool.cart)[192].items():
        start=b.c.ORDER+12*slot
        xs=[x for x,y in b.c.label(192,name)]
        shift=(255-min(xs)-max(xs)+8)//16
        pc=start
        for k in range(6):
            pc+=1+(pool.cart[pc]<0x24)
            idx=24*slot+2*(pc-start)
            source=0x560000+int.from_bytes(table[idx:idx+2],'little')-0x8200
            desc=bytearray(pool.cart[source:source+16])
            if k==0:
                check(desc[10:]==raw('040020000100'),'Order transfer')
                desc[14:]=word(32)
            desc[1]+=shift
            check(7<=desc[1]<=25-desc[10]//2,'Order width')
            key=bytes(desc)
            if key not in new:
                pos=checkpoint.fit(gaps,16)
                pool.put(0x560000+pos,desc)
                new[key]=pos+0x8200
            table[idx:idx+2]=word(new[key])
    return pool.reserve(table)


def orders(pool):
    table=order_descriptors(pool)
    begin=b.c.gate(0x560000,w.begin()[3:])
    for at,delay,cost in [(0x5612d2,124,536+46),(0x561343,196,406+120)]:
        # Only the parent of the surprise strategy uses this table.
        # Preserve both lengths of the original fallback, including
        # those used by the four reserved test orders.
        native=raw('ad8500 0a aa bf00a868')
        check(pool.cart[at:at+len(native)]==native,'Order fallback')
        miss=native+t.a.finish(0xec,b.pad(delay-72))
        wait=w.DELAY-b.c.renderer.COST+404+38+932-920-cost-32-46-48-24
        draw=raw('bf')+long(table-0xa580)+begin+w.delay(wait)+raw('e220 5cca11c3')
        pool.put(at,pool.jump(raw('c96fc4 f0')+bytes([len(miss)])+miss+draw))


def compiled(cart):
    check(r.sha(cart)==base.SHA,'Report parent')
    pool=c.compiled(c.base.read())
    pool.edits=[]
    pool.cart=cart
    for i,pc,data in a.src.directory(cart):
        if i in CUES:
            announce(pool,i,a.src.runs(pc,data))
    captains(pool)
    orders(pool)
    return pool


def changes(cart):
    return compiled(cart).edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=samples(key),setup=setup,inspect=trace if key=='scan' else None)
