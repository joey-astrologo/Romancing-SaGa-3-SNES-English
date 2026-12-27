"""Constant-time mask substitution for the mass combat script directory."""
from . import army_text as src, checkpoint
from .remaster import check

base,r=src.base,src.r
m=base.match
f,v,a,word,raw=m.f,m.v,m.a,m.word,m.raw
ROOT=r.WORK/'army-notices'
START=875


def pages(data):
    """Count runs per screen, distinguishing $40 panels from $3a $40 pauses."""
    origin,runs,writing=64,0,False
    for off,command in src.commands(data):
        op=command[0]
        if not 0x24<=op<=0x46:
            runs+=not writing
            writing=True
            continue
        writing=False
        if op==0x40:
            check(not runs,'Mid-page window')
            origin=8
        elif op in (0x2e,0x2f):
            if runs:
                yield origin,runs
            origin,runs=64,0


def available(cells):
    # At an exact tile boundary the map ends before both spare columns.
    return min(14*cells+2,((14*cells+7)//8)*8)


def placements(cart,items,*,overhang=()):
    """Retain the native command stream. Move only the first tile of a line."""
    result={}
    for i,pc,data in src.directory(cart):
        if i not in items:
            continue
        sections=items[i]
        count=0
        for origin,groups in pages(data):
            for _ in range(groups):
                text,addresses,width=sections[count]
                count+=1
                center=groups==1
                goal=(256-width)//2 if center else origin+1
                # Work within the existing 14-pixel drawing cells. Each
                # complete tile at the left is an eight-pixel map shift.
                limit=available(len(addresses)) if i in overhang else 14*len(addresses)
                room=limit-width
                check(room>=0,'Line overflow '+str(i))
                shift,left=min(((s,max(0,min(room,goal-origin-8*s))) for s in range(16)),
                               key=lambda p:(abs(origin+8*p[0]+p[1]-goal),p[1]))
                check(left>=0 and 0<=shift<=15,'Notice too wide '+str(i))
                points={(x+left,y) for x,y in a.ink(text)}
                check(max(x for x,y in points)<limit,'Clipped message')
                result[i,count-1]=(text,addresses,origin+shift*8,shift,points)
        check(count==len(sections),'Row count '+str(i))
    return result


def router():
    # Enter after Arnica's four special page tests, or from its FD:D7 miss.
    # Both paths arrive at Common after 468 master clocks including the
    # unrolled dispatch. All other pages return to the earlier selector.
    normal=raw('eaeaea 5c00b668')
    header=raw('38 e9c2fd c91800 90')+bytes([len(normal)])+normal+raw('8007')
    d7=raw('a91500 ea ea ea ea')
    # Long indirect lookup of a two-byte cursor table for this page.
    common=raw('0a aa a90065 8508 bf001265 8507 afd60300 29ff00 0a a8 b707')
    native=raw('ad8500 0a aa bf00a868')+a.finish(0xec,v.f.delay(342))
    # The low nibble of an aligned mask address holds the tile shift.
    chosen=raw('a8 290f00 18 6fde0300 8fde0300 98 29f0ff')+a.finish(0x71,v.f.delay(210))
    return header+d7+common+raw('d0')+bytes([len(native)])+native+chosen,len(header)


def changes(cart,*,extra=None,additional=()):
    stock=r.rom_bytes()
    code,entry=router()
    edits=[]
    def put(pc,data):
        old=stock[pc-0x400000:pc-0x400000+len(data)]
        check(cart[pc:pc+len(data)]==old,'Occupied notice area')
        edits.append((pc,old,bytes(data)))
    # Hook only the two fallback delays in the verified matchup dispatcher.
    check(cart[0x662960:0x662960+len(m.router())]==m.router(),'Wrong captain reader')
    for pc,dest in [(0x6629d4,0x651100),(0x662aa1,0x651100+entry)]:
        edits.append((pc,cart[pc:pc+4],b'\x5c'+dest.to_bytes(3,'little')))
    gaps=checkpoint.mirror_gaps(stock,cart,0x65,0x1100,0x1230)
    put(0x651100,code)
    pages=[bytearray(512)for _ in range(24)]
    art=checkpoint.mirror_gaps(stock,cart,0x71,0x4000,0x4100)
    art=[((lo+15)&~15,hi)for lo,hi in art]
    seen={}
    tiles=[]
    def insert(pc,tile,shift=0):
        check(len(tile)==32 and 0<=shift<16,'Mask size')
        if tile not in seen:
            n=len(seen)
            if n%8==0:
                start=checkpoint.fit(art,256) if n else 0x4000
                tiles.append((start,bytearray(256)))
            start,block=tiles[-1]
            j=(n%8)*16
            block[j:j+16]=tile[:16]
            block[128+j:144+j]=tile[16:]
            seen[tile]=start+j
        hi,lo=divmod(pc-src.DATA,256)
        check(0<=hi<len(pages)and pages[hi][2*lo:2*lo+2]==bytes(2),'Duplicate cursor')
        pages[hi][2*lo:2*lo+2]=word(seen[tile]+shift)
    # The existing prompt and victory art also use this source range.
    for table,bank,source in [(0x697000,0x690000,0x3dc200),(0x68bd00,0x680000,0x3dc800)]:
        for i in range(256):
            ptr=int.from_bytes(cart[table+i*2:table+i*2+2],'little')
            if ptr:
                p=bank+ptr
                insert(source+i,cart[p:p+16]+cart[p+128:p+144])
    rows=src.roster(cart)
    items=src.direct(cart,rows)
    if extra:
        check(not items.keys()&extra.keys(),'Unexpected notice replacement')
        items.update(extra)
    masks=list(placements(cart,items,overhang=extra or ()).values())
    for text,positions,x,shift,points in [*masks,*additional]:
        data=bytearray(256*((len(positions)+7)//8))
        a.strip(data,points,0,len(positions))
        for j,pc in enumerate(positions):
            ptr=m.m.glyph(j)
            insert(pc,bytes(data[ptr:ptr+16]+data[ptr+128:ptr+144]),shift if j==0 else 0)
    for pc,data in tiles:
        put(0x710000+pc,data)
    pointers=bytearray()
    for page in pages:
        offset=checkpoint.fit(gaps,512)
        put(0x650000+offset,page)
        pointers+=word(offset)
    put(0x651200,pointers)
    return edits


def trial():
    b=base.read()
    return checkpoint.compose(b,base.SHA,changes(b))


def schedule(items=None):
    times={}
    for row in (ROOT/base.SHA[:8]/'survey/samples.tsv').read_text().splitlines():
        i,tick,pc,*_=row.split()
        times.setdefault(int(i),{}).setdefault(int(pc,16)-0xc00000,int(tick))
    if items is None:
        b=base.read()
        items=src.direct(b,src.roster(b))
    return {i:[times[i][run[-1]]+1 for name,run,width in lines]
            for i,lines in items.items()}


def cases(key):
    if key=='wrapped':
        from .army_reflow import extra
        b=base.read()
        return schedule(extra(b,src.roster(b)))
    if key=='prompts':
        return {4:[46],58:[70]}
    if key=='direct':
        return schedule()
    if key=='types':
        return {i:[40] for i in (5,10,20,38,59,68,70,95,123,189,222)}
    if key=='survey':
        b=base.read()
        index=src.roster(b)
        return {i:[int(75+155*row['source'].count('$2f')+145*(i in (5,16))+
                        140*(row['source'].count('$3a')>1))]
                for i,row in index.items()if row['group']=='Static'}
    raise ValueError(key)


def play(key,*,samples=None,inspect=None,advance=None,setup=None):
    c,lib=v.CORE,v.bridge()
    seed=f.SEED.read_bytes()
    check(r.sha(seed)=='b3e97d000f4f5babc655c353c5275167b809a8233c13e75e11524fbcf62ea3aa','Army seed')
    buf=v.ctypes.create_string_buffer(len(seed))
    if samples is None:
        samples=cases(key)
    shots={}
    tests={}
    t0=START
    for i,times in samples.items():
        for tick in range(max(times)+1):
            tests[t0+tick]=(i,tick)
        for j,time in enumerate(times):
            shots[t0+time]=f'{i}-{j}'
        t0+=max(times)+1
    def button(t,hero):
        if t==1:
            return
        if t==2:
            check(lib.retro_unserialize(seed,len(seed)),'Army seed restore')
        if t<START:
            return c.A if 576<=t<581 else None
        i,tick=tests[t]
        if tick==0:
            if t==START:
                check(lib.retro_serialize(buf,len(buf)),'Pre-panel snapshot')
            else:
                check(lib.retro_unserialize(buf,len(buf)),'Pre-panel restore')
        ptr=lib.retro_get_memory_data(2)
        if tick==0:
            message=setup(i,ptr) if setup else i
            v.ctypes.memmove(ptr+0x17c65,word(message),2)
        ram=v.ctypes.string_at(ptr,131072)
        if inspect:
            inspect(i,tick,ram)
        log.write(f'{i} {tick} {ram[0x3d6:0x3d9][::-1].hex()} {ram[0x3db]} {ram[0x3ed]} {ram[0x3de]} {ram[0x3dc]} {ram[0x361:0x363].hex()} {r.sha(ram[0xf000:0x10000])} {r.sha(ram[0x16c00:0x1c800])}\n')
        if 6<=tick<11 or (advance and advance(i,tick)):
            return c.A
    extra={t:name+'.png'for t,name in shots.items()if t!=max(shots)}
    shots={max(shots):shots[max(shots)]}
    with v.patch.dict(c.NATURAL,{'khalid':shots}),v.patch.object(c,'button',button),\
            v.patch.object(c,'natural_shots',return_value=shots),v.Path('samples.tsv').open('w')as log:
        c.run(r.CORES/'snes9x_libretro.dylib',v.Path(v.os.environ['RS_ARMY_CART']),r.fills()['FF'],'khalid',extra_frames=extra)


def capture(cart,key):
    f.capture(cart,key,root=ROOT,module='tools.army_notices')


if __name__=='__main__':
    play(v.sys.argv[1])
