"""Army messages where a title precedes a live commander."""
from . import amaryllis as base,checkpoint
from .remaster import check

u=base.unit
b,a,t,r,w=u.b,u.a,u.t,u.r,u.w
raw,word,long=u.raw,u.word,u.long
ROOT=r.WORK/'army-castle'
STORM='The enemy army storms the castle gate!'
FAILED='failed to protect the castle...'
LINES=["the gate won't",'last much longer!','No, no, no!',"This can't happen!",
       'Curse the Abyss!','Ready your arms!','Open the castle gaaate!']


def samples(key):
    if key=='show':
        return {19:[51,203]}
    if key=='names':
        return {h*256+19:[203] for h in range(1,15)}
    if key=='warning':
        return {76:[50,197,268,421]}
    if key=='lords':
        return {h*256+76:[50] for h in range(48,96)}
    if key=='roles':
        return {h*256+191:[48,154] for h in range(1,15)}
    if key=='wait':
        return {191:[48,154,297]}
    raise ValueError(key)


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_castle')


def setup(ident,ptr):
    h,i=divmod(ident,256)
    if i==76 and h:
        t.v.ctypes.memmove(ptr+0x17c59,bytes([h]),1)
        return i
    if i==191 and h:
        counters=bytearray(7)
        if h%8:
            counters[h%8-1]=5
        t.v.ctypes.memmove(ptr+0xfaf8,bytes(counters),7)
    return a.setup(ident,ptr)


def prefix(pool,addr):
    # Only the final wide transfer of the title moves the saved pen
    # two columns right. The next line resets the column as usual.
    page,k=divmod(addr-a.src.DATA,256)
    slot=0x650000+pool.read(0x651200+2*page)+2*k
    desc=next(data for pc,old,data in pool.edits if pc==slot)
    marker=2*int.from_bytes(desc,'little')+1
    delay=w.DELAY-b.c.renderer.COST-112+10-60-40-40
    old=w.delay(delay)+raw('e220 5cca11c3')
    at=pool.cart.index(old,0x583519,0x583560)
    offset=raw('a51f 18 690200 851f')
    branch=raw('e0')+word(marker)+raw('d0')+bytes([len(offset)+2])+offset+raw('80')+bytes([len(b.pad(118))])+b.pad(118)
    pool.put(at,pool.jump(branch+w.delay(delay-32-164)+raw('e220 5cca11c3')))


def commander(pool):
    # The first hero cell is at native index 3 on this line. Move the
    # default strip base back by three cells. Edited names index the
    # existing pen-position table three words earlier for this parent.
    pool.put(0x587821+2*0x17,word(0xc417))
    offsets=0x582d29+2*0x17
    names=t.m.names(pool.cart)
    block,tail=bytearray(),bytearray()
    for j in range(8):
        name,n=names[j]
        data=bytearray(256)
        t.a.strip(data,w.lettering(name,8),0,n+1)
        loc=checkpoint.fit(pool.images,len(data))
        pool.put(0x540000+loc,data)
        block+=word(loc-48)
        tail+=word(loc+n*16)
    pool.put(0x58340d+96,tail)
    block=pool.reserve(block)
    pool.put(offsets,word(block&65535))
    start=pool.cart[0x661820:0x66182f]
    check(start==raw('8b f46b6b ab ab afdb0300 29ff00 0a aa'),'Custom opening')
    # The first six pixels of the fourth native cell fall in the previous
    # tile. Leave those pixels blank and use the particle after the name
    # to finish any letters that extend beyond the original name length.
    regular=raw('bd0030')+b.pad(76)
    special=raw('af5bc97f c917c4 d00b bdfa2f 18 69c400 8000 80')+bytes([len(regular)])+regular+raw('8507 5c341866')
    jump=pool.jump(start+special)
    for pc,delay in [(0x662b0d,1444),(0x587c00,948)]:
        pool.put(pc,t.v.f.delay(delay-202)+jump)


def castle(pool,runs):
    pool.line(STORM,20,runs[0],0)
    pool.line('Commander',18,runs[1],20)
    prefix(pool,runs[1][-1])
    commander(pool)
    pool.cursor(runs[2][0],96)
    pool.line(FAILED,20,runs[3],25)


def warning(pool,runs):
    # The native name holds as few as two cells. Allow the next two
    # script draws to supply the honorific, leaving all name cells for
    # the live opponent and the comma.
    table=bytearray(768)
    for actor,(name,n) in t.m.names(pool.cart).items():
        if not 48<=actor<96:
            continue
        planes=w.planar(w.lettering(name+',',96))
        length=max(x for x,y in planes[0])//8-11
        start=0x1481+actor*8
        steps=[(start+j,j%8==0)for j in range(n)]
        chunks=w.chunks([length],steps)
        check(chunks,'Opponent '+name)
        for j,(addr,x,size,short) in enumerate(chunks[0]):
            tile=(j//5+3)*32+j%5*3
            index=pool.index((addr,3,12+x,tile,size,w.strip(planes,(12+x)*8,size),short))
            pos=2*(addr-0x1601)
            table[pos:pos+2]=word(2*index+1)
    labels=pool.reserve(table)
    # Match CA4E on the FD14..FD17 miss path. Retain the clock of all
    # other callers including the matchup, and the original DMA sizes.
    old=raw('a20500 cad0fd ea 5c00b668')
    check(pool.cart[0x6629f2:0x6629f2+len(old)]==old,'Opponent router')
    normal=t.v.f.delay(140)+raw('5c00b668')
    begin=b.c.gate(0x588200,w.begin()[3:])
    draw=raw('afd60300 0a aa bf')+long(labels-2*0x1601)+begin+w.delay(20960-472)+raw('e220 5cca11c3')
    pool.put(0x6629f2,pool.jump(raw('c94eca f0')+bytes([len(normal)])+normal+draw))
    title=w.planar(w.lettering('Lord',68))
    for j,addr in enumerate([runs[0][0],runs[1][0]]):
        job=(addr,3,8+2*j,j*3,2,w.strip(title,64+16*j,2),True)
        if j==0:
            pool.dynamic([(*job[:-1],k==0)for k in range(8)])
        else:
            pool.install(job)
    pool.put(0x580cab,pool.variants)
    for j,(text,run,y,k) in enumerate(zip(LINES,runs[1:],(5,7,3,5,7,3,5),(2,6,0,3,11,0,7))):
        if j==0:
            pool.line(text,y,run[1:],k,shorts=[False]*4)
        else:
            pool.line(text,y,run,k)


def roles(cart):
    # $46 picks the largest of seven statistics, defaulting to Commander.
    check(cart[0x3db7fd:0x3db826]==raw('216021c621f55020c020db50239522085022fc2398502139219d5023fb214a5022ee214a5022312212'),'Rank data')
    with a.src.closing(a.src.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("SELECT ja,en FROM strings WHERE category='army_roles' ORDER BY id").fetchall()
    check([s for s,en in rows]==['指揮官','死神','疾風','爆裂','突撃','智将','猛将','鉄壁'],'Army roles')
    return [en for s,en in rows]


def rank(pool):
    # Three consecutive draws place the title just before the two
    # original ellipsis cells. All eight titles use the same right edge.
    labels=bytearray(80)
    for j,name in enumerate(roles(pool.cart)):
        pos=0x3db080+j*2
        pc=0x3db094+pool.read(pos)
        ink=t.a.ink(name)
        planes=w.planar({(127+x-max(v for v,y in ink),row) for x,row in ink})
        check(min(x for x,y in planes[0])>=65,'Long title')
        for k,(col,n) in enumerate([(8,2),(10,3),(13,3)]):
            pc+=1+(pool.cart[pc]<0x24)
            idx=pool.index((pc,5,col,192+3*k,n,w.strip(planes,col*8,n),k==0))
            at=2*(pc-0x3db7ff)
            check(0<=at<len(labels) and not any(labels[at:at+2]),'Rank cursor')
            labels[at:at+2]=word(2*idx+1)
    table=pool.reserve(labels)
    # This branch already excluded page IDs 0..6. Fold the next two
    # legacy tests into the gate so that all misses keep their clock.
    at=0x561603
    check(pool.cart[at:at+14]==b.pad(104)+raw('5c00bc68'),'Rank gate')
    check(pool.cart[0x68bc00:0x68bc05]==raw('c97600 d04c')and
          pool.cart[0x68bc51:0x68bc56]==raw('c90700 b045'),'Earlier gate')
    former=b.pad(72)+raw('5c05bc68')
    miss=b.pad(56)+raw('38 5c00a369')
    code=raw('c97600 d0')+bytes([len(former)])+former+raw('ae5bc9 e096d4 f0')+bytes([len(miss)])+miss
    begin=b.c.gate(0x588200,w.begin()[3:])
    draw=raw('afd60300 0a aa bf')+long(table-(2*0xb7ff&65535))+begin
    pool.put(at,pool.jump(code+draw+w.delay(20960-542-164-124)+raw('e220 5cca11c3')))


def dots(pool):
    # Final suffix entry in the custom-name atlas and the eighth row
    # of the continuation table. The signed pen can start off either edge.
    old,_,_,tail=u.p.atlas()
    first=tail-168*28+3*46*28
    check(first+46*28<=u.p.END and pool.cart[0x6b3400+len(old):0x6bc000]==r.rom_bytes()[0x2b3400+len(old):0x2bc000],'Rank suffix space')
    mask=bytearray()
    for shift in range(-32,14):
        for y in range(1,15):
            mask+=word(sum(0x8000>>(x+shift-1)for x,v in t.a.ink('...')if v==y and 0<=x+shift-1<14))
    pool.put(0x6b0000+first,mask)
    pool.put(0x580907+2*0x9a,word(first))
    block,late=bytearray(),bytearray()
    players=t.m.names(pool.cart)
    for j in range(8):
        name,n=players[j]
        data=bytearray(256)
        t.a.strip(data,t.m.title(name+'...',n+1),0,n+1)
        loc=checkpoint.fit(pool.images,len(data))
        pool.put(0x540000+loc,data)
        block+=word(loc)
        late+=word(loc+16*n)
    pool.put(0x58340d+112,late)
    pool.put(0x582d29+2*0x9a,word(pool.reserve(block)&65535))
    pool.put(0x587821+2*0x9a,word(0xd49a))


def waiting(pool,runs):
    rank(pool)
    dots(pool)
    # The player name and the live formation use native tiles at the
    # bottom of the buffer even when they appear later on the page.
    pool.line("I've been waiting...",3,runs[0],20)
    pool.line('...',5,runs[1],33,left=129,shorts=[False,False])
    pool.cursor(runs[2][0],112)
    pool.line('All forces advance!',5,runs[3],25)


def compiled(cart):
    check(r.sha(cart)==base.SHA,'Wrong castle parent')
    pool=u.compiled(u.base.read())
    pool.edits=[]
    pool.cart=cart
    for i,pc,data in a.src.directory(cart):
        if i==19:
            castle(pool,a.src.runs(pc,data))
        if i==76:
            warning(pool,a.src.runs(pc,data))
        if i==191:
            waiting(pool,a.src.runs(pc,data))
    return pool


def changes(cart):
    return compiled(cart).edits


def trial():
    return checkpoint.compose(base.read(),base.SHA,changes(base.read()))


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=samples(key),setup=setup)
