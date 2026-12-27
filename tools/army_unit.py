"""Possessive commander names on the army movement and diversion banners."""
from . import lantana as base, checkpoint
from .remaster import check

b,a,t,r,w=base.banner,base.a,base.t,base.r,base.w
raw,word,long=b.raw,b.word,b.long
p=t.a.p
ROOT=r.WORK/'army-unit'
UNIT="'s unit"
SHORT="'s"
PARENTS={15:0xc393,52:0xc7ff,53:0xc81f,114:0xce77}
COPY={15:['is heading toward the rendezvous','point as planned.'],
      52:['advances further into the forest...'],53:['reaches the other side of the forest!'],
      114:['diversion plan failed...']}


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_unit')


def samples(key):
    show={15:[49],52:[49],53:[49],114:[184]}
    if key=='show':
        return show
    if key=='names':
        return {h*256+i:times for h in range(1,15) for i,times in show.items()}
    raise ValueError(key)


def atlas(pool):
    # The earlier 43 continuation used a single pre-shifted verb. Myrtle
    # uses the native script for 43, freeing its old masks for these tails.
    old,_,_,tail=p.atlas()
    first=tail-168*28
    check(pool.cart[0x6b3400:0x6b3400+len(old)]==old,'Verb atlas changed')
    masks=bytearray()
    tails={}
    for text in ('',UNIT,SHORT):
        tails[text]=first+len(masks)
        points=t.a.ink(text)if text else set()
        for shift in range(-32,14):
            for y in range(1,15):
                masks+=word(sum(0x8000>>(x+shift-1)for x,v in points if v==y and 0<=x+shift-1<14))
    check(first+len(masks)<=0x3400+len(old),'Oversize suffixes')
    pool.put(0x6b0000+first,masks)
    return tails


def table(pool,parents,tails):
    # Defaults use the same name cell count as native. Store the suffix
    # alongside the name so both can share the last partial glyph.
    blocks={}
    late=bytearray(128)
    index={}
    names=t.m.names(pool.cart)
    for text in tails:
        data=bytearray()
        for actor in range(8):
            name,n=names[actor]
            count={UNIT:4,SHORT:1,'':0}[text]
            ink=t.m.title(name+text,n+count)
            masks=bytearray(256)
            t.a.strip(masks,ink,0,n+count)
            loc=checkpoint.fit(pool.images,256)
            pool.put(0x540000+loc,masks)
            data+=word(loc)
            for k in range(count):
                idx=16*(1+k+(4 if text==SHORT else 0))
                index[text,k]=idx
                at=idx+2*actor
                late[at:at+2]=word(loc+(n+k)*16)
        blocks[text]=pool.reserve(data)&65535
    defaults=pool.reserve(b''.join(word(blocks[parents.get(k,'')])for k in range(256)))
    suffix=pool.reserve(b''.join(word(tails[parents.get(k,'')])for k in range(256)))
    return defaults,suffix,pool.reserve(late),index


def names(pool,defaults,suffix):
    # Index first by the saved parent, then by actor and 14-pixel cell.
    # Jump, parent, store, actor, store, cell and wait cost 660 clocks,
    # matching the previous 290-clock lookup and 370-clock wait.
    usual=(raw('ad5bc9 29ff00 0a aa bf')+long(defaults)+raw(
        '8507 af00f07e 29ff00 0a 6507 aa bf000058 8507 afdb0300 29ff00 0a0a0a0a 18 6507')+
        t.a.finish(0x54,b.pad(70)))
    pool.put(0x662add,pool.jump(usual))
    # $07 holds the next pen position in units of 28 bytes. Clamp to
    # the blank mask outside the cell. X indexes the list of letters.
    tail=(raw('9b af5bc97f 29ff00 0a aa a507 18 698003 c90805 b005 890000 8005 a90000 9000 '
              '18 7f')+long(suffix)+raw('bb 950b 5c002366'))
    check(pool.cart[0x661cd0:0x661cd4]==raw('5c002366'),'Custom name return')
    pool.put(0x661cd0,pool.jump(tail))
    pool.put(0x662b0d,t.v.f.delay(1860-416)+raw('5c201866'))


def cursor_gate(pool,late):
    # Reserved small table values identify continuations of the live
    # name. Return to the same compositor on a typed name. Compensate
    # for the comparison in each of the earlier transfer paths.
    for addr in range(0x651200,0x651230,2):
        table=0x650000+pool.read(addr)
        check(all(not 0<pool.read(table+j)<256 for j in range(0,512,2)),'Occupied suffix IDs')
    special=(raw('8507 affff27e c900e6 b0')+bytes([15+2+len(t.a.finish(0x54,b''))])+
             raw('b000 af00f07e 29ff00 0a 6507 aa bf')+long(late)+
             t.a.finish(0x54,b'')+pool.jump(t.v.f.delay(948)+raw('5c201866')))
    # Take the lower and upper mask paths after 92 and 132 clocks.
    normal=raw('890000 b000 a8290f00 18 6fde0300 8fde0300 98 29f0ff')+t.a.finish(0x71,b.pad(38))
    delay=w.DELAY-b.c.renderer.COST-112+10-60
    begin=raw('0a 1a')+b.c.gate(0x580000+0x8200,w.begin()[3:])
    end=raw('e220 5cca11c3')
    def wide(d):
        fixed=begin+w.delay(d-40)+end
        phased=(raw('e90037 0a0a0a0a 8507 afdb0300 290700 0a 0507 aa bf ab0c58')+
                begin[2:]+w.delay(d-46-264)+end)
        return raw('c90037 b0')+bytes([len(fixed)])+fixed+phased
    old=wide(delay)
    check(pool.cart[0x587b4a:0x587b4a+len(old)]==old,'Transfer entry changed')
    body=(raw('c90001 b0')+bytes([len(special)])+special+
          raw('c9001b 9009 c90039 b009')+pool.jump(wide(delay-40))+normal)
    check(len(body)<0x6a,'Dispatcher size')
    pool.put(0x651150,raw('c900b0 b0')+bytes([len(body)])+body+raw('5cc62556'))


def movement(pool,runs):
    # The first four native cells finish the possessive phrase. Five
    # further draws on that row depend on the length of the name.
    addresses=runs[0][4:]+runs[1][:4]
    planes=w.planar(w.lettering(COPY[15][0],10))
    length=max(x for x,y in planes[0])//8
    for j,addr in enumerate(addresses):
        rows=[]
        for k in range(8 if j<5 else 1):
            steps=[(pc,((k-j+n)%8==0 if n<5 else n==5))for n,pc in enumerate(addresses)]
            # Reserve the last four draws for a fixed ten-column ending.
            if j<5:
                pc,u,n,short=w.chunks([length-10],steps[:5])[0][j]
            else:
                pc,u,n,short=w.chunks([10],steps[5:])[0][j-5]
                u+=length-10
            tile=(j//5+3)*32+j%5*3
            rows.append((pc,20,u+1,tile,n,w.strip(planes,(u+1)*8,n),short))
        if j<5:
            pool.dynamic(rows)
        else:
            pool.install(rows[0])
    pool.line(COPY[15][1],22,runs[1][4:],25,shorts=[k==4 for k in range(7)])


def compiled(cart):
    check(r.sha(cart)==base.SHA,'Wrong unit parent')
    pool=b.compiled(b.base.read())
    pool.edits=[]
    pool.cart=cart
    old=0x587821
    lookup=bytearray(cart[old:old+512])
    parents={}
    for i,key in PARENTS.items():
        off=key%256
        check(lookup[2*off:2*off+2]==bytes(2),'Name parent collides')
        lookup[2*off:2*off+2]=word(key)
        parents[off]=SHORT if i==114 else UNIT
    pool.put(old,lookup)
    defaults,suffix,late,index=table(pool,parents,atlas(pool))
    names(pool,defaults,suffix)
    cursor_gate(pool,late)
    for i,pc,data in a.src.directory(cart):
        if i not in PARENTS:
            continue
        runs=a.src.runs(pc,data)
        key=parents[PARENTS[i]%256]
        for j,addr in enumerate(runs[0][:1 if i==114 else 4]):
            pool.cursor(addr,index[key,j])
        if i==15:
            movement(pool,runs)
        else:
            pool.line(COPY[i][0],20,runs[1],15)
    pool.put(0x580cab,pool.variants)
    return pool


def changes(cart):
    return compiled(cart).edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=samples(key),setup=a.setup)
