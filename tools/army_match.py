"""Mass combat matchup, battle 235. Keep the captain and soldier substitutions live."""
from . import gazania as base, army_forms as f, checkpoint
from .remaster import check

r,m,v,raw,word=f.r,f.m,f.v,f.raw,f.word
a=f.awards
p=a.p
ROOT=r.WORK/'army-match'
SOURCE=0x3dd795
ORIGINAL=raw('3e04 3c01 24 2b01 24 2101fa230f 3101 230023002233 24 5050503f04 24 3c00 24 2b00 24 2101fa230f 3100 230023002233 452e')
EXPECTED='$3e$04$3c$01$24$2b$01$24Soldiers: $31$0100$24　　　$3f$04$24$3c$00$24$2b$00$24Soldiers: $31$0000$24$45$2e'


def opponents(cart):
    check(r.sha(cart[0x2fc05f:0x2fc792])=='5ec89cecacc59029a74a48ad8759d53c114564102562c7b96efbe088dc62bf19','Battle data')
    check(cart[0x36fc4:0x36fca]==raw('bf56c7ef aa85') and
          cart[0x37180:0x3718a]==raw('bf72c0ef 8d587c 8d597c'),'Army commander reader')
    ids=[]
    for n in range(30):
        offset=0x2fc756+n*2
        groups=0x2fc070+int.from_bytes(cart[offset:offset+2],'little')
        ids.append(cart[groups+1+cart[groups]*2])
    check(len(set(ids))==29 and all(48<=i<96 for i in ids),'Unexpected opponents')
    return ids


def names(cart):
    with m.closing(m.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        check(db.execute("SELECT en FROM strings WHERE category='battle' AND id=235").fetchall()==[(EXPECTED,)],'Changed army panel')
        rows={}
        for i,addr,data,en in db.execute("SELECT slot,offset,raw,unity_en FROM slots WHERE category='characters' AND slot<96 ORDER BY slot"):
            check(addr==0x3d1480+8*i and cart[addr:addr+8]==data and en,'Changed captain')
            if i<8 or i>=48:
                check(min(data)>=0x50,'Double-byte army name')
                rows[i]=(en,len(data.rstrip(b'P')))
    check(len(rows)==56 and set(opponents(cart))<=rows.keys(),'Incomplete army roster')
    check(cart[0x3ab226:0x3ab22e]==raw('216021c621f5655c'),'Missing leader label')
    rows[255]=('Leaderless',5)
    return rows


def title(text,n):
    ink=a.ink(text)
    left=min(1,14*n+1-max(x for x,y in ink))
    check(left>=0,'Captain overflow '+text)
    return {(x+left,y)for x,y in ink}


def custom():
    # Reuse the eight-letter mask lookup and outline routine of the
    # post-battle strategy message. This panel needs no verb after the name.
    start=raw('8b f46b6b ab ab afdb0300 29ff00 0a aa bd0030 8507 a20000')
    cells=b''.join(raw('a90034 85')+bytes([11+2*i]) for i in range(5))
    letters=b''.join(p.letter(i) for i in range(8))
    compose=bytearray()
    for i in range(5):
        compose+=bytes([0xa6,11+2*i])
        for j in range(14):
            compose+=raw('bd')+word(2*j)
            if i:
                compose+=bytes([5,30+2*j])
            compose+=bytes([0x85,30+2*j])
    return start+cells+letters+raw('5c002366'),bytes(compose)+raw('ab 5c00c369')


def router():
    # Unroll the four STZ dp,X stores. Each original loop iteration used
    # 196 clocks, less six on the last branch. Return with X=$10.
    clear=b''.join(bytes([0x64,j])for j in range(0x1e,0x5e,2))+raw('a21000')
    # Count from the end of the clear. Native = (8*196-6)+24-24-32*32-24-32.
    normal=482
    mask=normal+32+692
    start=0x2960
    def resume(cost):
        return (p.delay(normal-cost)if normal-cost<100 else v.f.delay(normal-cost))+raw('5c00b668')
    def finish(cost):
        return a.finish(0x66,v.f.delay(mask-cost))
    def jump(op,body):
        check(len(body)<128,'Long branch')
        return bytes([op,len(body)])+body
    # Both $3C calls and both $31 calls save the last parent script
    # position at $7F:C95B. Select only these instances.
    def saved(cost,first,second,body):
        fallback=resume(cost+40+80)
        # Match paths spend 40+46+62+22 or 40+40+46+44 clocks.
        pad=p.delay(62)
        return (raw('ad5bc9 c9')+word(first)+raw('f0')+bytes([5+len(fallback)])+
                raw('c9')+word(second)+jump(0xf0,fallback+pad+raw('8004'))+p.delay(44)+body(cost+170))
    def label(cost):
        # Cursor $D7xx is doubled, dropping bit 15.
        # Zero troops uses three blanks and a single trailing zero.
        cell=cost+124+16
        ordinary=finish(cell+40)
        empty=raw('a97006')+finish(cell+46+48+24+16+24)
        last=raw('af3c0300 29ff00')+jump(0xd0,empty)+raw('a95006')+finish(cell+46+48+24+22+24)
        selected=raw('c95006')+jump(0xf0,ordinary)+last
        return raw('afd60300 0a aa bf005665')+jump(0xf0,selected)+resume(cost+124+22)
    def actor(cost):
        return (raw('afd60300 0a aa bffe3466')+jump(0xd0,resume(cost+124+16))+
                finish(cost+124+22))
    def leaderless(cost):
        return raw('afdb0300 29ff00 0a0a0a0a 1869002d')+finish(cost+166)
    def hero(cost):
        default=raw('af00f07e 29ff00 0a0a0a 18 6fd60300 38 e901f3 0a aa bf005e66')+finish(cost+88+290)
        edited=v.f.delay(mask+1302-cost-94-32)+raw('5c201866')
        return raw('affff27e c900e6')+jump(0xb0,default)+edited
    def number(cost):
        digit=raw('ad8500 29ff00 0a aa')
        first=digit+raw('bf303966')+finish(cost+110+140)
        second=digit+raw('bf503966')+finish(cost+104+140)
        space=raw('a93006')+finish(cost+94+40+24)
        hidden=raw('a93006')+finish(cost+94+46+48+24+16+24)
        zero=raw('a96006')+finish(cost+94+46+48+24+22+24)
        blank=raw('c99a00')+jump(0xf0,space)+raw('af3c0300 29ff00')+jump(0xf0,hidden)+zero
        return raw('afd60300 c99b00')+jump(0x90,jump(0xf0,second)+first)+blank
    # Check FD14 through FD17 first. Keep the original page in Y.
    code=bytearray(clear+raw('afd70300 a8 29fcff'))
    blocks=bytearray(resume(330))
    dest=start+len(code)+5*8+1
    for page,cost,func in [(0xfd14,150,lambda c:saved(c,0xd795,0xd7ae,actor)),
                           (0xfdd7,210,label),
                           (0x7ef3,256,lambda c:saved(c,0xd795,0xd7ae,hero)),
                           (0x7f00,302,lambda c:saved(c,0xd7a2,0xd7bc,number)),
                           (0xfab2,348,lambda c:saved(c,0xd795,0xd7ae,leaderless))]:
        if page==0xfdd7:
            code+=raw('98')
        code+=raw('c9')+word(page)+raw('d0034c')+word(dest+len(blocks))
        blocks+=func(cost)
    return bytes(code+blocks)


def changes(cart):
    stock=r.rom_bytes()
    check(cart[SOURCE:SOURCE+len(ORIGINAL)]==ORIGINAL and cart[0x3dc1d6:0x3dc1da]==raw('9515c615'),'Wrong panel')
    gaps=checkpoint.mirror_gaps(stock,cart,0x66,0x0400,0x0780)
    edits=[]
    def put(pc,data):
        old=stock[pc-0x400000:pc-0x400000+len(data)]
        check(cart[pc:pc+len(data)]==old,'Occupied area '+hex(pc))
        edits.append((pc,old,bytes(data)))
    def reserve(addr,n):
        left,right=next((lo,hi)for lo,hi in gaps if lo<=addr<addr+n<=hi)
        gaps.remove((left,right))
        gaps.extend([(left,addr),(addr+n,right)])
    lookup,blend=custom()
    code=router()
    edits.append((0x30f73,raw('741e742e'),raw('5c602966')))
    digits=bytearray(0x320)
    for i in range(10):
        for j,x in enumerate((8,4)):
            pos=10*j+i
            digits[32*j+2*i:32*j+2*i+2]=word(0x3990+m.glyph(pos))
            a.strip(memoryview(digits)[0x60:],{(u+x,y)for u,y in a.ink(str(i))},pos,1)
    for addr,code in [(0x1820,lookup),(0x2300,blend),(0x2960,code),(0x3930,digits)]:

        reserve(addr,len(code))
        put(0x660000+addr,code)
    table=bytearray(2048)
    reserve(0x5d00,len(table))
    reserve(0x2d00,256)
    seen={}
    for i,key in names(cart).items():
        text,n=key
        if i==255:
            mask=bytearray(256)
            a.strip(mask,title(text,n),0,n)
            put(0x662d00,mask)
            continue
        if key not in seen:
            mask=bytearray(128+16*n)
            a.strip(mask,title(text,n),0,n)
            seen[key]=checkpoint.fit(gaps,len(mask))
            put(0x660000+seen[key],mask)
        for j in range(n):
            off=256+16*i+2*j
            table[off:off+2]=word(seen[key]+m.glyph(j))
    put(0x665d00,table)
    # Keep the native three prefix cells, the live number and both zeros.
    # The last suffix cell erases the Japanese counter.
    strip=bytearray(256)
    a.strip(strip,{(x-1,y)for x,y in a.ink('Soldiers:')},0,3)
    for j in (0,10):
        a.strip(strip,{(x+j,y)for x,y in a.ink('0')},4,2)
    a.strip(strip,{(x+10,y)for x,y in a.ink('0')},6,2)
    put(0x660600,strip)
    slots=bytearray(512)
    for pos in (0x9d,0xb7):
        for i,delta in enumerate((2,3,5,13)):
            off=2*(pos+delta)
            slots[off:off+2]=word(0x600+m.glyph(i))
    for pos in [0xa6,0xa8,0xc0,0xc2]:
        slots[pos*2:pos*2+2]=word(0x640 if pos in (0xa6,0xc0) else 0x650)
    for pos in [0xac,0xad,0xae]:
        slots[pos*2:pos*2+2]=word(0x630)
    put(0x660400,slots)
    return edits


def trial():
    b=base.read()
    return checkpoint.compose(b,base.SHA,changes(b))


def capture(cart,key):
    f.capture(cart,key,root=ROOT,module='tools.army_match')


START,STEP=875,69
CASES=[(i,i+48,(i+1)%8,None)for i in range(48)]+[(i,49,i,None)for i in range(8)]+[
    (4,48,4,name) for name in p.NAMES]+[(255,48,4,None)]


def play(key):
    c,lib=v.CORE,v.bridge()
    seed=f.SEED.read_bytes()
    check(r.sha(seed)=='b3e97d000f4f5babc655c353c5275167b809a8233c13e75e11524fbcf62ea3aa','Saved matchup')
    shots={1060:'decision',1500:'orders',1870:'start'}
    if key=='zero':
        shots={1060:'decision'}
    if key=='matrix':
        buf=v.ctypes.create_string_buffer(len(seed))
        shots={START+(i+1)*STEP-1:f'panel-{i}'for i in range(len(CASES))}
        stock=r.rom_bytes()
    def button(t,hero):
        if t==1:
            return
        if t==2:
            check(lib.retro_unserialize(seed,len(seed)),'Army seed')
        ptr=lib.retro_get_memory_data(2)
        if key=='matrix' and t>=START:
            i,tick=divmod(t-START,STEP)
            if not tick:
                if not i:
                    check(lib.retro_serialize(buf,len(buf)),'Match snapshot')
                else:
                    check(lib.retro_unserialize(buf,len(buf)),'Panel reset')
                one,two,actor,name=CASES[i]
                addr=0x3d1480+8*actor
                text=stock[addr:addr+8]if not name else v.name_entry.encode(name.ljust(8))
                for off,val in [(0x16f04,one),(0x17c59,two),(0xf000,actor),
                                (0x16cd1,i+1),(0x16cd3,99-i)]:
                    v.ctypes.memmove(ptr+off,bytes([val]),1)
                v.ctypes.memmove(ptr+0xf300,text,8)
        if key=='zero' and t==START:
            v.ctypes.memmove(ptr+0x16cd1,bytes([0,40,1]),3)
        ram=v.ctypes.string_at(ptr,131072)
        log.write(f"{t} {ram[0x3d6:0x3d9].hex()} {ram[0x1c95b:0x1c95d].hex()} {ram[0x361:0x363].hex()} "
                  f"{ram[0x33c]} {ram[0x409:0x40e].hex()} {r.sha(ram[0xf000:0x10000])} {r.sha(ram[0x16c00:0x1c800])}\n")
        if key=='matrix' and t>=START:
            return c.A if 6<=tick<11 else None
        if any(start<=t<start+5 for start in (576,881,1246)):
            return c.A
    with v.patch.dict(c.NATURAL,{'khalid':shots}),v.patch.object(c,'button',button),\
            v.patch.object(c,'natural_shots',return_value=shots),v.Path('trace.tsv').open('w')as log:
        c.run(r.CORES/'snes9x_libretro.dylib',v.Path(v.os.environ['RS_ARMY_CART']),r.fills()['FF'],'khalid')


if __name__=='__main__':
    play(v.sys.argv[1])
