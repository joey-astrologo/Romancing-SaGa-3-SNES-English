"""Timing study for edited captains. Uses only ROM tables and the existing direct page."""
from . import oregano_menu_edited as e
from .remaster import check

m,r,v=e.m,e.r,e.v
ROOT=e.ROOT/'phase'
BASE=0x6b0000
ENTRY=0x1400
ADV,ADDR,START=0x2800,0x2c00,0x3000
MASK=0x3400
END=0xc000
INLINE='b820cb8dc716f809bf82ed0dccbf8daeefd2463d06e760def1b4f791f434d5f5'
word=lambda n:m.pack('<H',n&65535)
raw=bytes.fromhex


def atlas():
    table=bytearray(512)
    advance=bytearray(512)
    masks=bytearray(28)
    def frames(points,first,limit):
        addr=MASK+len(masks)-28*first
        for shift in range(first,limit):
            for y in range(1,15):
                masks.extend(word(sum(0x8000>>(x+shift) for x,row in points if row==y and 0<=x+shift<14)))
        return addr
    for c,code in e.CODES.items():
        ink,w=m.latin.letter(c,m.batch.FONT)
        table[2*code:2*code+2]=word(frames(ink,-7,14))
        advance[2*code:2*code+2]=word(28*w)
    ink,_=m.latin.compose(' develops',m.batch.FONT)
    tail=frames({(x-1,y)for x,y in ink},-168,11)
    check(MASK+len(masks)<=END,'Packed name overflow')
    return bytes(masks),bytes(table),bytes(advance),tail


def delay(ticks):
    # Deterministic straight-line slow ROM padding preserving A, X and Y.
    if not ticks:
        return b''
    for a in range(ticks//24,-1,-1):
        for b in range((ticks-24*a)//22,-1,-1):
            c,left=divmod(ticks-24*a-22*b,14)
            if not left:
                return raw('890000')*a+raw('8000')*b+raw('ea')*c
    raise ValueError(ticks)


def letter(i):
    # X holds the next occupied mask slot. Y is a keyboard code times two.
    # DP 07 is the signed starting position in 28-byte mask units.
    # The three bypasses use the same time as taking a visible letter.
    head=raw('af')+m.pack('<H',0xf300+i)+raw('7e 29ff00 0a a8 b9')+word(ADV)
    start=raw('18 6507 8509 c93800')
    left=raw('a507 c98801')
    paint=raw('18 79')+word(ADDR)+raw('950b e8 e8')
    save=raw('a509 8507')
    # All widths use the two-byte indexed read.
    cost=14+46+38+14+14
    skip_r=delay(cost-6)
    skip_l=delay(32+24+16+cost-6)
    skip_b=delay(14+32+32+24+16+32+24+16+cost+64-6)
    ops=[(0xf0,skip_b),(0x30,skip_l+save),(0x10,skip_r+save)]
    chunks=[head,start,left,paint+save]
    # Fall through for visible letters, equal-cost BRA to the next slot.
    branches=bytearray()
    out=bytearray(chunks[-1])
    for opcode,block in reversed(ops):
        out=bytearray(chunks[len(chunks)-2])+bytes([opcode,len(out)+len(branches)+2])+out
        chunks.pop()
        branches.extend(block+bytes([0x80,0]))
    out+=bytes([0x80,len(branches)])
    for j,(_,block)in enumerate(reversed(ops)):
        out+=block+bytes([0x80,sum(2+len(x)for _,x in ops[:len(ops)-1-j])])
    return out


# Rewrapping the first page changes which entries of the native 14-pixel
# shift table (C3:12C2) are visited. The row-end cost depends on the
# original name length. Measured in master clocks against the stock waits.
DELTA=(-168,-160,-152,416,280,288,-264,-112)
SHA='84638cfb1efacafebd2f09c25b0bfa5022774250b49c69f88a2e53f313743fe4'

def code(tail,cost,tail_cost,corrections):
    # Enter via JML from $69:BE67. Existing PHD is restored by C3:12C0.
    out=bytearray(raw('8b 4b ab afdb0300 29ff00 0a aa bd')+word(START)+raw('8507 a20000'))
    for j in range(5):
        out+=raw('a9')+word(MASK)+bytes([0x85,11+2*j])
    for i in range(8):
        out+=letter(i)
    # If five name glyphs intersect this block the first suffix pixel is
    # beyond the cell edge. Clamp before depositing its mask pointer.
    pad=delay(92)
    out+=raw('a507 c93401 1008 18 69')+word(tail)+raw('950b 80')+bytes([len(pad)])+pad
    # Always OR five clipped records. No gameplay RAM used as a buffer.
    for n in range(5):
        out+=bytes([0xa6,11+2*n])
        for j in range(14):
            out+=raw('bd')+word(2*j)
            if n:
                out+=bytes([0x05,30+2*j])
            out+=bytes([0x85,30+2*j])
    left=v.f.delay(cost-134-114)
    normal=v.f.delay(tail_cost-118-88-22)
    get=raw('afdb0300 29ff00 0a aa 7c00c4')
    right=raw('afd60300 c984a5 f0')+bytes([len(normal)+2])+normal+raw('80')+bytes([len(get)])+get
    out+=raw('afd80300 29ff00 c96900 f0')+bytes([len(left)+2])+left+bytes([0x80,len(right)])+right
    end=ENTRY+len(out)
    out+=raw('ab 5c00c369')
    branches=bytearray()
    for adjust in corrections:
        branches+=word(ENTRY+len(out))
        out+=delay(tail_cost-382+adjust+74)+b'\x4c'+word(end)
    return bytes(out),bytes(branches)


def validate():
    # Check the actual leader bytes against the supported alphabet. The
    # first must be uppercase. The remaining seven may include padding.
    # 32 path has a 60-clock pad. 42 uses a 14-clock pad for parity.
    out=bytearray(raw('c92000 d006 890000 ea 8006 c92a00 d00d ea'))
    out.extend(raw('af00f37e 29ff00 c9e600 b004 5c61be69'))
    for j in range(1,8):
        out+=raw('af')+word(0xf300+j)+raw('7e 29ff00 aa bf00cc6b 29ff00 d004 5c61be69')
    out+=raw('e220 5c50be69')
    return bytes(out)


def apply(image):
    check(r.sha(image)==INLINE,'Expected inline prototype')
    masks,table,advance,tail=atlas()
    ops,lookup=code(tail,1200,740,DELTA)
    check(ENTRY+len(ops)<ADV,'Oversize code')
    check(image[0x6b1000:0x6be000]==image[0x2b1000:0x2be000]==r.rom_bytes()[0x2b1000:0x2be000],
          'Occupied phase mirror')
    check(all((BASE+p).to_bytes(3,'little')not in image for p in
              (ENTRY,ADV,ADDR,START,MASK,0xc000,0xc400,0xc402,0xcc00)),'New phase reference')
    # Rebuild the two order comparisons with a shorter delay on success.
    old=image[0x69a100:0x69a165]
    leader=bytearray(old[:26]+raw('c92000 d007 890000 d000 8007 c92a00 d033 d000')+old[49:])
    leader[7]-=4
    leader[18]-=4
    check(len(leader)==len(old)-4,'Changed stock selector')
    # Unrelated slots spend 66 clocks on one JMP and three NOPs.
    gate=raw('af4a0300 29f500 c92000 d00c affff27e c900e6 9038 4c00be 4c00a4')
    native=raw('ad8500 0aaa bf00a868 a8840c a900ec 8508 6407 ea ea ea 5cad0fc3')
    result=m.marjoram.yew.join(image,image,[
        (0x69a100,bytes(leader)),(0x69a312,gate),(0x69a400,native),
        (BASE+ENTRY,ops),(0x69be22,raw('5c00c06b')),(BASE+0xc000,validate()),(BASE+0xc402,lookup),
        (BASE+0xcc00,bytes(int(i in v.name_entry.CODES.values() and i!=0x6b)for i in range(257))),(BASE+ADV,advance),(BASE+ADDR,table),
        (BASE+START,b''.join(word((2-14*j)*28)for j in range(16))),
        (BASE+MASK,masks),(0x69be67,raw('5c00146b')),(0x69be64,raw('4c00a4'))])

    check(r.sha(result)==SHA,'Wrong constant-cost trial')
    return result

# First letter is always uppercase. Together these use all 52 keyed letters.
NAMES=('I','Jo','Abe','Luna','Iiiii','Khalid','WHIJKLA','WWWWWWWW','Iiiiiiii','Abcdefgh',
       'ABCDEFGH','IJKLMNOP','QRSTUVWX','YZabcdef','Gghijklm','Nnopqrst','Uuvwxyz')
COMBOS=[(name,k)for k in (42,32)for name in NAMES]
LENGTH=248


def probe():
    core,lib=v.CORE,v.bridge()
    state=v.Path('start.state').read_bytes()
    check(state[:14]==b'#!s9xsnp:0014\n','Expected Snes9x snapshot format 14')
    buf=v.ctypes.create_string_buffer(len(state))
    shots={i*LENGTH+80:f'{i:02}-{name}' for i,name in enumerate(NAMES)}
    shots[222]='rear'
    shots[LENGTH*len(NAMES)+222]='swift'
    shots[LENGTH*len(COMBOS)-1]='last'
    def press(t,hero):
        if t==1:
            return
        n,i=divmod(t-2,LENGTH)
        name,slot=COMBOS[n]
        if not i:
            check(lib.retro_unserialize(state,len(state)),'Bad state')
        ptr=lib.retro_get_memory_data(2)
        if not i:
            v.ctypes.memmove(ptr+0xf300,v.name_entry.encode(name.ljust(8)),8)
        if i==31:
            v.ctypes.memmove(ptr+0x34a,bytes([slot]),1)
        raw=v.ctypes.string_at(ptr,131072)
        pc='-'
        if 175<=i<245:
            check(lib.retro_serialize(buf,len(buf))and buf[92:103]==b'REG:000016:','Unexpected CPU register block')
            pc=(buf[103:104]+buf[117:119]).hex()
        f.write(f"{n} {i} {raw[0xf300:0xf308].hex()} {raw[0x34a]} {raw[0x361:0x363].hex()} "
                f"{raw[0x3d6:0x3d9].hex()} {pc} {r.sha(raw[0xf000:0x10000])}\n")
    with v.patch.dict(core.NATURAL,{'khalid':shots}),v.patch.object(core,'button',press),\
            v.patch.object(core,'natural_shots',return_value=shots),v.Path('samples.tsv').open('w')as f:
        core.run(r.CORES/'snes9x_libretro.dylib',v.Path('test.sfc').resolve(),r.fills()['FF'],'khalid')


OTHER=sorted(set(v.POOL)-{32,42})
FALLBACK=[('',32),('Luna',42)]


def record(folder,cart,mode):
    folder.mkdir(parents=True)
    (folder/'test.sfc').write_bytes(cart)
    if mode in ('stock','custom'):
        target=folder.parent/'control'
        target.mkdir(exist_ok=True)
        (target/'35960.state').write_bytes((v.ROOT/'paired/control/35960.state').read_bytes())
    if mode=='matrix':
        (folder/'start.state').write_bytes((v.ROOT/'paired/control/35960.state').read_bytes())
    with (folder/'log').open('w')as out:
        v.subprocess.run([v.sys.executable,'-B','-m','tools.oregano_menu_phase',mode,r.sha(cart)],cwd=folder,
            stdout=out,stderr=v.subprocess.STDOUT,check=True,timeout=300,
            env=dict(v.os.environ,HOME=str(folder),RS3_CORES=str(r.CORES),PYTHONPATH=v.os.pathsep.join([str(r.ROOT),*v.sys.path])))


if __name__=='__main__':
    from . import oregano_menu_luna
    op,digest=v.sys.argv[1:]
    check(digest==r.sha(v.Path('test.sfc').read_bytes()),'Wrong phase recording')
    if op in ('stock','custom'):
        name='Luna'if op=='custom'else ''
        with v.patch.object(v,'CASES',FALLBACK+[(name,k)for k in OTHER]):
            v.fallback()
    elif op=='matrix':
        probe()
    elif op=='default':
        v.worker(digest)
    elif op=='luna':
        oregano_menu_luna.worker(digest)


def build():
    return apply(e.apply(v.apply(v.rosemary.read())))


def replay(root):
    image=build()
    for side,cart in [('baseline',v.rosemary.read()),('candidate',image)]:
        record(root/side,cart,'matrix')
        for mode in ('stock','custom'):
            record(root/mode/side,cart,mode)
    record(root/'defaults',image,'default')
    record(root/'corrected',image,'luna')


def image_check(a,b,name=None,page=None):
    from PIL import Image,ImageChops
    left,right=(Image.open(item).convert('RGB')for item in (a,b))
    diff=ImageChops.difference(left,right)
    check(left.size==right.size==(256,224)and diff.getbbox(),'Missing notice '+str(b))
    diff.paste((0,0,0),(64,23,190,71))
    check(not diff.getbbox(),'Army background changed '+str(b))
    def ink(pic):
        return {(x,y)for x in range(56,200)for y in range(23,71)if pic.getpixel((x,y))==(255,255,255)}
    if page:
        expected=ink(Image.open(v.ROOT/'paired/trial'/(page+'.png')).convert('RGB'))
    else:
        expected=set.union(*e.foreground(name,'inline'))
    check(ink(right)==expected,'Bad letter spacing '+str(b))
    if name=='Khalid':
        stock=Image.open(v.ROOT/'paired/trial/one-a.png').convert('RGB')
        check(not ImageChops.difference(right,stock).getbbox(),'Typed and stock Khalid differ')


def paired(old,new,items):
    for item in items:
        check((old/item).read_bytes()==(new/item).read_bytes(),'Changed '+str(new/item))


def matrix(root,base,image):
    by_name=[f'{i:02}-{n}.png'for i,n in enumerate(NAMES)]
    old,new=root/'baseline',root/'candidate'
    paired(old,new,['core.json','start.state'])
    check((old/'start.state').read_bytes()==(v.ROOT/'paired/control/35960.state').read_bytes(),'Wrong checkpoint')
    logs=[]
    for path,cart,pin in [(old,base,'33183236678a52e6a1f9124a2dcc739e0b528b016bba1b230b36f9292fe08dba'),
                          (new,image,'60cfe4427a9cece374dfa156bc65da08bdea9d2c9695b8be2340dbb72395c06c')]:
        data=(path/'samples.tsv').read_bytes()
        check((path/'test.sfc').read_bytes()==cart and r.sha(data)==pin,'Changed matrix '+str(path))
        logs.append(data.decode().splitlines())
    n_pc=0
    for t,(pre,post)in enumerate(zip(*logs)):
        n,i=divmod(t,LENGTH)
        label,slot=COMBOS[n]
        a,b=pre.split(),post.split()
        check(a[:4]==b[:4]and a[6:]==b[6:]and a[:3]==[str(n),str(i),v.name_entry.encode(label.ljust(8)).hex()],
              'Changed name, strategy, player data or CPU')
        if i>=31:
            check(a[3]==str(slot),'Wrong order')
        wait=163+len(label)
        check((a[5]=='fcc6fd')==(b[5]=='fcc6fd')and (pre==post or 33<=i<wait),'Award phase leaked')
        if i==wait:
            check(a[5]=='fcc6fd','Wrong return frame')
        if 175<=i<245:
            check(len(a[6])==6,'Missing CPU observation')
            n_pc+=1
    for label,file in zip(NAMES,by_name):
        image_check(old/file,new/file,name=label)
    for file,page in [('rear.png','one-b'),('swift.png','two-b'),('last.png','two-b')]:
        image_check(old/file,new/file,page=page)
    return len(logs[0]),n_pc


def fallback(root,base,image):
    total=0
    for mode,name,pin in [('stock','','e7d66ad9c091a97a635ebea30e0e6d368bdbd69c7daa75b2a53e4afc28d159b5'),
                          ('custom','Luna','1e38f061a6184b1486689be10ef0d3b2f8633ea54c0d3947d0e6439ede36c173')]:
        old,new=root/mode/'baseline',root/mode/'candidate'
        paired(root/mode/'control',v.ROOT/'paired/control',['35960.state'])
        paired(old,new,['core.json']+[f'order-{i+2}.png'for i in range(len(OTHER))])
        check((old/'test.sfc').read_bytes()==base and (new/'test.sfc').read_bytes()==image,'Wrong fallback images')
        data=(old/'fallback.tsv').read_bytes()
        x,y=data.splitlines(),(new/'fallback.tsv').read_bytes().splitlines()
        check(r.sha(data)==pin and x[460:]==y[460:],'Changed native fallback')
        for j,slot in enumerate(OTHER):
            actor=v.name_entry.encode(name.ljust(8))if name else v.ACTOR
            check(y[230*(j+2)+157].decode().split()[2:4]==[str(slot),actor.hex()],'Wrong fallback fixture')
        total+=len(x)-460
    return total


def campaign(root,base,image):
    from . import oregano_menu_luna as luna
    ref,new=v.ROOT/'paired/trial',root/'defaults'
    check((new/'test.sfc').read_bytes()==image and (new/'core.json').read_bytes()==(ref/'army.json').read_bytes(),
          'Wrong default replay')
    paired(ref,new,['trace.tsv','battle.tsv','state.tsv']+[k+'.png'for k in v.json.loads((ref/'army.json').read_text())['captures'].values()])
    old,bad,new=luna.ROOT/'control',luna.ROOT/'inline',root/'corrected'
    paired(old,new,['core.json','trace.tsv']+[k+'.png'for k in luna.SHOTS.values()if k not in ('name','learned')])
    check(r.sha((old/'trace.tsv').read_bytes())=='aeed195ecc2678757c6019609439061364243b277bfa631896a140dd7eee2197',
          'Unexpected field controls')
    for d,cart,full,select in [
            (old,base,'fe45872a12aa5202540f96f28ad0aeaf2deafc3795b91b98e298ff21ec167656',
             'ad3174164c5c179e0e8a8380009a4f83be1c68614a2ddb56d078e22c2278ffd8'),
            (bad,e.apply(v.apply(base)),'647715f55387247309a8a71109907c79472572b2da5b1ff2af28405781e70d11',
             '4d269f2d266e0cca01755201231870d10b07e0d2f29239038bb4d93389e750e2'),
            (new,image,'699105d8fbccb231f3cd1b9dd4ed04b8aed3601faf023500015f58d5e91d1f2a',
             '90ca04b981211fcbc14a55b9900d79f5547a04662c2374042b3b2c497e19cf83')]:
        check((d/'test.sfc').read_bytes()==cart and r.sha((d/'battle.tsv').read_bytes())==full
              and r.sha((d/'luna.tsv').read_bytes())==select,'Changed name replay '+str(d))
    failures=[]
    for a,b,c in zip(*[(d/'luna.tsv').read_text().splitlines()for d in (old,bad,new)]):
        x,y,z=a.split(),b.split(),c.split()
        t=int(x[0])
        check(x[:2]==y[:2]and x[:6]==z[:6]and x[8:]==z[8:]and x[4]=='f1655e5150505050','Changed Luna inputs or data')
        if a!=c:
            check(39843<=t<=39976,'Unrecovered clock difference')
        if x[9]!=y[9]:
            failures.append(t)
    check(t==54317 and z[5]=='99'and failures[0]==46490,'Missed late army divergence')
    image_check(old/'name.png',new/'name.png',name='Luna')
    image_check(old/'learned.png',new/'learned.png',page='two-b')
    return t+1


def verify(root=ROOT):
    base=v.rosemary.read()
    v.verify(v.ROOT/'paired',base,v.apply(base))
    image=build()
    count,pc=matrix(root,base,image)
    return dict(sha=SHA,assisted=count,phase=pc,fallback=fallback(root,base,image),
                luna=campaign(root,base,image),default=51630)


def gallery(root=ROOT):
    import html
    stats=verify(root)
    parts=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Army awards and battle timing</title>
<style>body{max-width:1080px;background:#111b29;color:#eeeefa;font:17px/1.45 system-ui;margin:auto;padding:1em}
section{display:flex;gap:18px}figure{margin:0;width:50%}figcaption{margin-bottom:6px;color:#c2e7ed;font-weight:bold}
img{width:100%;image-rendering:pixelated}a{color:#ade0eb}h2{margin-top:1.8em}
@media(max-width:660px){section{display:block}figure{width:100%}}</style>
<h1>Army awards and battle timing</h1><p>Private Snes9x 1.63 trial 84638cfb on Rosemary. Both controller runs start at power-on.
The same buttons at the same times lead to both victories, the same learned orders and the same return to the field.</p>''']
    def pair(*entries):
        parts.append('<section>')
        for title,path in entries:
            path=v.os.path.relpath(path.with_suffix('.png'),root)
            parts.append(f'<figure><figcaption>{html.escape(title)}</figcaption><img src="{path}" alt="{html.escape(title)}"></figure>')
        parts.append('</section>')
    old=e.ROOT/'luna/control'
    bad=e.ROOT/'luna/inline'
    new=root/'corrected'
    pair(('Luna entered on the keyboard',new/'keyboard'),('First army victory',new/'name'))
    parts.append('<h2>First award on the same inputs</h2><p>Steam battle 43 keeps its two live inserts. Rosemary reads the English name codes as Japanese.</p>')
    for k,t in [('name','39,888'),('learned','40,078')]:
        pair(('Rosemary · '+t,old/k),('Corrected · '+t,new/k))
    parts.append('''<h2>Why the first attempt was rejected</h2><p>In the first English version, drawing each letter took a different amount of time.
The army random cursor diverged at frame 39,843. The party data first diverged at 46,490. The second fight then ended differently.
The corrected renderer takes a fixed time per cell and matches the original return timing for each name length.</p>''')
    pair(('Rejected · Commander incapacitated',bad/'result'),('Corrected · Victory at frame 52,958',new/'result'))
    pair(('Rosemary · Return at 54,318',old/'exit'),('Corrected · Return at 54,318',new/'exit'))
    parts.append('''<p>The second award on Luna’s route uses a different order, 99. That notice and the plain victory message still use Japanese.
Only the two attack strategy notices below are translated in this trial.</p><h2>Original name and words</h2>''')
    pair(('Default Khalid · Power-on run',root/'defaults/one-a'),('Typed Khalid · Assisted replay',root/'candidate/05-Khalid'))
    pair(('Rear March · Power-on run',root/'defaults/one-b'),('Swift March · Power-on run',root/'defaults/two-b'))
    parts.append('''<h2>Widths under test</h2><p>These replays start from a common pre-award snapshot with the test name and order supplied in RAM.
The eight Ws have one blank foreground column between letters and five before the next word. The last line ends at x=147.
<a href="../aligned/index.html">Compare earlier layouts</a>.</p>''')
    for j in (0,7,8,9):
        file=f'{j:02}-{NAMES[j]}'
        pair(('Rosemary · '+NAMES[j],root/'baseline'/file),('Corrected · '+NAMES[j],root/'candidate'/file))
    parts.append(f'''<p>The 34 paired name and order checks include {stats["phase"]:,} matching post-award CPU and random cursor observations.
For nine untranslated orders, {stats["fallback"]:,} full memory comparisons match across two leaders.</p></html>''')
    (root/'index.html').write_text(''.join(parts))
