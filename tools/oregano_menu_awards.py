"""Private expanded attack strategy notice and battle 4 experiments."""
from . import oregano_menu_phase as p

m,v,r,check,raw,word=p.m,p.v,p.r,p.check,p.raw,p.word
ROOT=p.ROOT/'awards'
POOL=sorted(set(v.POOL))
FORM={99:(4,'攻撃の波陣','Atk Wave','5021a0219d69220221765050'),
      104:(9,'疾風陣','Aero Wedge','505050239522082176505050')}
SLOTS=0x695000
FD57=0x695200
FD52=0x695800
ART=0x696200
FD2=0x697000
BANNER=0x697600
RESULT=0x695600
ORDERS=0x695400
END=0x698000


def source(base):
    refs=v.rosemary.orders.labels(base)
    check(base[0x2fd53c:0x2fd549]==bytes(v.POOL),'Changed attack strategy IDs')
    for slot,(_,ja,en,data) in FORM.items():
        addr=m.SOURCE+12*slot
        check(base[addr:addr+12]==raw(data),'Different formation row')
        refs[slot]=(slot,FORM[slot][0],ja,en,data)
    with m.closing(m.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for slot in FORM:
            idx,ja,en,_=FORM[slot]
            check(db.execute("SELECT ja,en FROM strings WHERE category='army_formations' AND id=?",(idx,)).fetchall()==[(ja,en)],'Wrong formation name')
        check(db.execute("SELECT ja,en FROM strings WHERE category='battle' AND id=4").fetchall()==
              [('$26$02$34 $3d$32$03$24　　　勝利！！$2e','$26$02$34 $3d$32$03$24Victory!$2e')],'Wrong victory text')
    check(base[0x3dc008:0x3dc00c]==raw('b000c100')and base[0x3dc2b0:0x3dc2c1]==raw('34 26 02 3d 32 03 24 50 50 50 20 ed 22 f3 ea ea 2e'),'Changed battle 4')
    return {k:refs[k]for k in POOL}


def ink(text):
    return m.latin.compose(text,m.batch.FONT)[0]


def strip(data,mask,index,n):
    # Consecutive cells advance 14 pixels. The final two columns in the
    # last mask remain available since there is no following letter.
    for u,y in mask:
        check(0<=u<14*n+2 and 1<=y<=14,'Oversize '+str((u,y)))
        cell=min(n-1,u//14)
        dx=u-cell*14
        pos=m.glyph(index+cell)+8*(dx//8)+128*((y-1)//8)+(y-1)%8
        data[pos]|=128>>(dx%8)


def order_art(base):
    text=source(base)
    select=bytearray(257)
    t52,t57=bytearray(2048),bytearray(512)
    data=bytearray(2816)
    ends=bytearray(512)
    for i,k in enumerate(POOL):
        select[k]=1
        label=text[k][3]+' is'
        row=ink(label)
        left=(98-m.latin.compose(label,m.batch.FONT)[1])//2+1
        row={(x+left,y)for x,y in row}
        strip(data,{(x,y)for x,y in row if x<84},i*6,6)
        tail={(x-84,y)for x,y in row if x>=84}
        strip(data,tail,74+i,1)
        ends[k*2:k*2+2]=word(ART+m.glyph(74+i))
        line=raw(text[k][4])
        start=m.SOURCE+12*k
        buf=t57 if k in FORM else t52
        pos=0
        for b in range(6):
            pos+=1+(line[pos]<0x24)
            off=(start+pos-(0x3d5700 if k in FORM else 0x3d5200))*2
            check(0<=off<len(buf)and not any(buf[off:off+2]),'Overlap')
            buf[off:off+2]=word(ART+m.glyph(i*6+b))

    return bytes(select),bytes(t52),bytes(t57),bytes(data),bytes(ends)


def notices(base):
    out=[]
    for pos in (0x69a500,0x69a580):
        check(base[pos+39:pos+42]==raw('242101'),'Wrong award line break')
        out.append((pos+39,raw('210124')))
        off=(pos-0x69a500)*2+2*41
        out.append((0x69a700+off,word(65535)))

    # Keep the normal final mask address and the existing return to FD:C6FC.
    copy=bytearray(1280)
    strip(copy,ink('added to the book!'),27,7)
    for j in range(27,34):
        for b in (m.glyph(j),m.glyph(j)+128):
            out.append((0x69a900+b,bytes(copy[b:b+16])))
    return out


def finish(bank,wait):
    return raw('a8840c a900')+bytes([bank])+raw('85086407')+wait+raw('5cad0fc3')


def banner(base):
    tab=bytearray(512)
    art=bytearray(256)
    entry=ink('Victory!')
    strip(art,{(x+42,y)for x,y in entry},0,7)
    for j,k in enumerate((0xbc,0xbe,0xbf,0xc0),3):
        tab[k*2:k*2+2]=word(BANNER+m.glyph(j))
    native=raw('ad85000aaabf00a868')
    # The renderer fetches two bytes per row for 14 rows. At two extra
    # master clocks per byte, moving EC to 69 consumes 56 of the 146
    # remaining clocks. Keep all three original leading blank characters.
    hit=finish(0x69,p.delay(146-56))
    near=native+finish(0xec,p.delay(24))
    miss=native+finish(0xec,v.f.delay(188))
    gate=raw('afd60300 29ff00 0aaa bf007069 f0')+bytes([len(hit)])
    code=raw('c97000 d0')+bytes([len(gate+hit+near)])+gate+hit+near+miss
    return [(0x69a33c,raw('4c0056')),(RESULT,code),(FD2,bytes(tab)),(BANNER,bytes(art))]


def formations(base):
    # At BC51 keep X (twice the source offset). Reverse the hit branch.
    code=raw('5c005469')+finish(0x68,v.f.delay(272))
    gate=raw('d004')+code
    native=raw('ad85000aaabf00a868')+finish(0xec,p.delay(14))
    hit=raw('bf005269')+finish(0x69,p.delay(116))
    receive=raw('ad5bc9 c925a5 f0')+bytes([len(native)+5])+raw('c9a5a5 f0')+bytes([len(native)])+native+hit
    return [(0x68bc63,gate),(ORDERS,receive)]


def selector(base):
    # A contains the original message cursor. Preserve the 112/118-clock
    # decision by checking the two active caller offsets directly.
    gate=raw('c9c9c6 f0 15 c980a5 d0 16 d000 d000 affff27e c900e6 9036 4c00be 8000 8000 80ee f000 f000 4c00a4')
    verify=raw('aa bf005069 29ff00')
    early=verify+raw('f03b 8007')
    late=verify+raw('f013 8005')
    return [(0x69a312,gate),(0x69a11a,early),(0x6bc000,late),
            (0x69a22f,(FD52-0xa400).to_bytes(3,'little'))]


def edits(base,*,plain=True,system=True):
    check(r.sha(base)==p.SHA,'Expected corrected edited study')
    check(base[SLOTS:END]==base[SLOTS-0x400000:END-0x400000]==r.rom_bytes()[SLOTS-0x400000:END-0x400000],'Occupied range')
    for k in (SLOTS,FD57,FD52,FD52-0xa400,ART,FD2,BANNER,RESULT,ORDERS,0x696e00):
        check(k.to_bytes(3,'little')not in base,'New reference '+hex(k))
    out=banner(base)if plain else []
    if system:
        slots,t52,t57,masks,ends=order_art(base)
        # The $FFFF pointer marks the literal immediately after the six
        # live order cells. Look up its final 16 pixels by learned ID.
        ordinary=p.delay(28)+raw('4c8da3')
        extra=raw('af4a0300 29ff00 0aaa bf006e69 4c8da3')
        instr=raw('c9ffff f0')+bytes([len(ordinary)])+ordinary+extra
        out+=[(0x69a440,bytes([0x10,len(instr)])+instr+raw('4c00be')),(0x696e00,ends)]
        out+=selector(base)+formations(base)+notices(base)+[(SLOTS,slots),(FD52,t52),(FD57,t57),(ART,masks)]
        # Balance the altered caller gate, lookup and row lengths. Stock
        # and custom have different first-page counts but share the notice.
        out.extend([(0x69a15d,raw('80021860')+v.f.delay(220-22)+raw('3860')),
                    (0x6bc0b4,p.delay(90)+raw('e2205c50be69'))])
    for (pos,bits),(next_pos,_) in zip(sorted(out),sorted(out)[1:]):
        check(pos+len(bits)<=next_pos,'Overlapping army notice patch')
    return sorted(out)


def apply(base,*,plain=True,system=True):
    image=m.marjoram.yew.join(base,base,edits(base,plain=plain,system=system))
    if plain and system:
        check(r.sha(image)==SHA,'Wrong expanded notice trial')
    return image


SHA='b0604b62a358e0ca55fc448f02bb3b3bd3832af3d171e82ca852fde5cdf37fa0'
PLAIN={35940:'plain',48740:'plain-2'}
LUNA={39800:'win1',53120:'notice2',53210:'new2'}
NAMES=('Khalid','Luna','WWWWWWWW','I')
CASES=[(name,k)for name in NAMES for k in POOL]


def record(folder,cart,mode):
    folder.mkdir(parents=True)
    (folder/'test.sfc').write_bytes(cart)
    if mode=='matrix':
        (folder/'start.state').write_bytes((v.ROOT/'paired/control/35960.state').read_bytes())
    with (folder/'log').open('w')as out:
        v.subprocess.run([v.sys.executable,'-B','-m','tools.oregano_menu_awards',mode,r.sha(cart)],cwd=folder,
            stdout=out,stderr=v.subprocess.STDOUT,check=True,timeout=300,
            env=dict(v.os.environ,HOME=str(folder),RS3_CORES=str(r.CORES),PYTHONPATH=v.os.pathsep.join([str(r.ROOT),*v.sys.path])))


def worker(mode,digest):
    from . import oregano_menu_luna as luna
    check(digest==r.sha(v.Path('test.sfc').read_bytes()),'Wrong live recording')
    if mode=='luna':
        with v.patch.dict(luna.SHOTS,LUNA):
            luna.worker(digest)
    elif mode=='default':
        with v.patch.dict(v.f.VICTORY,PLAIN):
            v.worker(digest)
    elif mode=='matrix':
        matrix_worker()
    else:
        raise ValueError('Unknown route')


def matrix_worker():
    core,lib=v.CORE,v.bridge()
    state=v.Path('start.state').read_bytes()
    buf=v.ctypes.create_string_buffer(len(state))
    shots={i*p.LENGTH+222:f'order-{k}'for i,k in enumerate(POOL)}
    shots.update({i*len(POOL)*p.LENGTH+80:name for i,name in enumerate(NAMES)})
    shots[len(CASES)*p.LENGTH-1]='end'
    def press(t,hero):
        if t==1:
            return
        n,i=divmod(t-2,p.LENGTH)
        name,slot=CASES[n]
        if not i:
            check(lib.retro_unserialize(state,len(state)),'Bad snapshot')
        ptr=lib.retro_get_memory_data(2)
        if not i and name!='Khalid':
            v.ctypes.memmove(ptr+0xf300,v.name_entry.encode(name.ljust(8)),8)
        if i==31:
            v.ctypes.memmove(ptr+0x34a,bytes([slot]),1)
        ram=v.ctypes.string_at(ptr,131072)
        pc='-'
        if 175<=i<245:
            check(lib.retro_serialize(buf,len(buf))and buf[92:103]==b'REG:000016:','Unexpected CPU register block')
            pc=(buf[103:104]+buf[117:119]).hex()
        f.write(f"{n} {i} {ram[0xf300:0xf308].hex()} {ram[0x34a]} {ram[0x361:0x363].hex()} "
                f"{ram[0x3d6:0x3d9].hex()} {pc} {r.sha(ram[0xf000:0x10000])}\n")
    with v.patch.dict(core.NATURAL,{'khalid':shots}),v.patch.object(core,'button',press),\
            v.patch.object(core,'natural_shots',return_value=shots),v.Path('samples.tsv').open('w')as f:
        core.run(r.CORES/'snes9x_libretro.dylib',v.Path('test.sfc').resolve(),r.fills()['FF'],'khalid')


if __name__=='__main__':
    worker(*v.sys.argv[1:])


def replay(root,base,image):
    check(apply(base)==image,'Expected private notices')
    for side,cart in [('control',base),('trial',image)]:
        for mode in ('matrix','default','luna'):
            record(root/side/mode,cart,mode)


def picture(old,new,key,kind,labels):
    from PIL import Image,ImageChops
    files=[f/(key+'.png')for f in (old,new)]
    if isinstance(kind,str):
        p.image_check(*files,name=kind)
        return
    a,b=(Image.open(f).convert('RGB')for f in files)
    diff=ImageChops.difference(a,b)
    check(a.size==b.size==(256,224)and diff.getbbox(),'Missing banner '+key)
    if kind==0:
        rows=[('Victory!',106,39)]
        box=(106,39,156,55)
    else:
        phrase=labels[kind][3]+' is'
        left=65+(98-m.latin.compose(phrase,m.batch.FONT)[1])//2
        rows=[('Attack strategy',63,23),(phrase,left,39),('added to the book!',64,55)]
        box=(64,39,175,68)if kind in (32,42)else (64,24,170,71)
    diff.paste((0,0,0),box)
    check(not diff.getbbox(),'Changed surrounding pixels '+key)
    actual={(x,y)for x in range(56,190)for y in range(23,71)if b.getpixel((x,y))==(255,255,255)}
    expected={(x+left,y+top)for text,left,top in rows for x,y in ink(text)}
    check(actual==expected,'Changed letters '+key)


SCENES={
    'matrix':{**{f'order-{k}':k for k in POOL},**{name:name for name in NAMES},'end':104},
    'default':{'plain':0,'plain-2':0,'one-b':42,'two-b':32,'victory':32},
    'luna':{'win1':0,'learned':32,'result':0,'notice2':'Luna','new2':99},
}


def pages(root,base,image):
    labels=source(base)
    count=0
    for mode,changes in SCENES.items():
        old,new=root/'control'/mode,root/'trial'/mode
        check((old/'test.sfc').read_bytes()==base and (new/'test.sfc').read_bytes()==image,'Wrong replay image')
        p.paired(old,new,['core.json'])
        frames=list(v.json.loads((new/'core.json').read_text())['captures'].values())
        check(len(frames)=={'matrix':16,'default':26,'luna':21}[mode]and set(changes)<=set(frames),'Missing pictures')
        for key in frames:
            if key in changes:
                picture(old,new,key,changes[key],labels)
                count+=1
            else:
                p.paired(old,new,[key+'.png'])
    return count


def matrix(root):
    logs=[]
    for side,pin in [('control','750096109a0fdb3ff1e2fd172520c06ed13e8fa6ec493f38a3062a34ffa5f477'),
                     ('trial','78475f60107c311b0a7020cd0c8b5a023416a03e6acdf41ba1a322290e50652b')]:
        d=root/side/'matrix'
        data=(d/'samples.tsv').read_bytes()
        check(r.sha(data)==pin and (d/'start.state').read_bytes()==(v.ROOT/'paired/control/35960.state').read_bytes(),
              'Changed slot matrix')
        logs.append(data.decode().splitlines())
    observations=0
    for t,(before,after)in enumerate(zip(*logs)):
        n,i=divmod(t,p.LENGTH)
        label,k=CASES[n]
        actor=v.ACTOR if label=='Khalid'else v.name_entry.encode(label.ljust(8))
        a,b=before.split(),after.split()
        check(a[:4]==b[:4]and a[6:]==b[6:]and a[:3]==[str(n),str(i),actor.hex()],'Unexpected player or CPU state')
        if i>=31:
            check(int(a[3])==k,'Wrong live strategy')
        wait=163+(4 if label=='Khalid'else len(label))
        check((a[5]=='fcc6fd')==(b[5]=='fcc6fd')and (a==b or 33<=i<wait),'Changed wait phase')
        if i==wait:
            check(a[5]=='fcc6fd','Late input return')
        if 175<=i<245:
            check(len(a[6])==6,'Missing CPU registers')
            observations+=1
    return len(logs[0]),observations


PINS={'luna':('e7ba5759d5ade6b897f5d9f6d45cffda9321ae4f4a4f11c5d1bb5a24856555cb',
              '50d48fa5bcb29d393b22012b701073486da0a541f34a888498a6d86cb477115a'),
      'default':('331cbe5f32db2cb4145c96e4e9d9f4cda8412f8f742b8a6e4717ebab43c58d67',
                 '80513c70ce703a307b8364e15e285e52122b02c5cc229dbd4925764bd0a84e56')}


def campaign(root,mode):
    old,new=root/'control'/mode,root/'trial'/mode
    custom=mode=='luna'
    key='luna.tsv'if custom else 'state.tsv'
    ref=p.ROOT/('corrected'if custom else 'defaults')
    p.paired(ref,old,['battle.tsv','trace.tsv',key])
    p.paired(old,new,['trace.tsv'])
    check(tuple(r.sha((new/k).read_bytes())for k in ('battle.tsv',key))==PINS[mode],'Changed campaign '+mode)
    cursor=6 if custom else 2
    starts=[39843,53043]if custom else [35992,48797]
    observed=[]
    for stock,trial in zip(*[(d/key).read_text().splitlines()for d in (old,new)]):
        a,b=stock.split(),trial.split()
        t=int(a[0])
        check(a[:cursor]==b[:cursor]and a[cursor+2:]==b[cursor+2:],'Changed army data or inputs')
        if a!=b:
            check(any(s<=t<s+134 for s in starts),'Changed clock outside award')
        if t in [s+134 for s in starts]:
            check(b[cursor+1]=='fcc6fd','Changed wait')
            observed.append(int(b[cursor-1]))
    check(observed==([32,99]if custom else [42,32]),'Unexpected acquired orders')
    return len((new/'trace.tsv').read_bytes().splitlines())


def verify(root,base,image):
    check(image==apply(base),'Wrong complete trial')
    count,phase=matrix(root)
    return dict(sha=SHA,assisted=count,phase=phase,pictures=pages(root,base,image),
                default=campaign(root,'default'),luna=campaign(root,'luna'))


def gallery(root,base,image):
    import html
    stats=verify(root,base,image)
    out=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Victory and new strategies</title>
<style>
body{margin:auto;padding:1em;max-width:1050px;background:#111c25;color:#ebf3fa;font:17px/1.5 system-ui}
section{display:flex;gap:22px;margin-bottom:1.7em}figure{margin:0;width:50%}figcaption{font-weight:bold;color:#abdae6}
img{display:block;width:100%;image-rendering:pixelated}a{color:#abd6f3}h2{margin-top:1.6em}
@media(max-width:650px){section{display:block}figure{width:100%}}
</style><h1>Victory and new strategies</h1>
<p>Private Snes9x trial b0604b62 against <a href="../../index.html">84638cfb</a>.
Both controller routes start at power-on. The first uses Khalid’s original name, the second enters Luna on the keyboard.
Both finish both battles on the same frames as the control.</p>''']
    def pair(mode,key,title):
        out.append('<h3>'+html.escape(title)+'</h3><section>')
        for side,caption in [('control','Before · 84638cfb'),('trial','After · b0604b62')]:
            out.append(f'<figure><figcaption>{caption}</figcaption><img src="{side}/{mode}/{key}.png" alt="{caption}"></figure>')
        out.append('</section>')
    pair('default','plain','Victory! · Khalid')
    pair('default','one-b','Rear March · Khalid')
    pair('default','two-b','Swift March · Khalid')
    out.append('''<h2>Second battle with an edited name</h2>
<p>Here the game gives the player a formation as an attack strategy.
The Japanese slot reads 攻撃の波陣, which Steam calls Atk Wave. The line breaks follow Steam with “is” after the label.</p>''')
    for title,key in [('Victory!', 'result'),('Luna’s live name','notice2'),('Atk Wave · ID 99','new2')]:
        pair('luna',key,title)
    out.append('''<h2>Longest label</h2><p>The earlier six cells provided 84 pixels. The revised second line uses a seventh cell.
Its last two pixels are available because no glyph follows on that line. “Withdraw Attack is” uses all 100 foreground columns, with no change to Bold spacing.
This case and the others below use test IDs supplied after selection.</p>''')
    pair('matrix','order-18','Withdraw Attack · ID 18')
    out.append('<h2>Other assisted awards</h2>')
    for k,(_,idx,ja,en,_)in source(base).items():
        if k in (18,32,42,99):
            continue
        pool='army_formations'if k in FORM else 'army_orders'
        pair('matrix','order-'+str(k),f'{en} · {ja} · ID {k} · Steam {pool} {idx}')
    out.append(f'''<p>The matrix includes 44 paired checks with the original name, Luna, I and eight Ws.
All {stats["phase"]:,} program counter and random cursor comparisons after the notice agree.</p></html>''')
    (root/'index.html').write_text(''.join(out))
