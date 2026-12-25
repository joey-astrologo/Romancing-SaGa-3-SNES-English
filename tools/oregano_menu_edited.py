"""Private comparison of two custom captain treatments in battle 43."""
from . import oregano_menu_victory as v

r,m,check=v.r,v.m,v.check
ROOT=v.ROOT/'edited'
CODES={char:code for char,code in v.name_entry.CODES.items() if char not in ' :'}


def art(fixed):
    cells=bytearray(11648)
    sizes=bytearray(256)
    table=bytearray(512)
    for i,(letter,code) in enumerate(CODES.items()):
        points,width=m.latin.letter(letter,m.batch.FONT)
        off=(code-0x50)*2
        (sizes if off<256 else table)[off%256]=width
        pos=m.glyph(i)if fixed else 224*i
        table[2*code:2*code+2]=m.pack('<H',0xce00+pos)
        for x,y in points:
            check(0<=x<8 and 1<=y<=14,'Unsupported glyph')
            if fixed:
                x+=(15-width)//2
                y-=1
                cells[pos+y//8*128+y%8+x//8*8]|=128>>(x%8)
            else:
                for shift in range(8):
                    cell=pos+28*shift+2*(y-1)
                    cells[cell+1-(x+shift)//8]|=128>>((x+shift)%8)
    return bytes(cells),bytes(sizes),bytes(table)


def script():
    raw,table,_=v.art()
    text=bytearray(raw[:2])
    masks=bytearray(512)
    ptr=bytearray(table[:256])
    i=0
    for label,count,wide in [('develops a new',6,4),('strategy from the battle!',10,0)]:
        text.append(0x24)
        for x,y in m.latin.compose(label,m.batch.FONT)[0]:
            x+=1
            y-=1
            check(x<count*14,'Oversize custom line')
            masks[m.glyph(i+x//14)+128*(y//8)+8*(x%14//8)+y%8]|=128>>(x%14%8)
        for k in range(count):
            text.extend(bytes.fromhex('2101') if k<wide else b'Q')
            off=len(text)*2
            ptr[off:off+2]=m.pack('<H',0xb900+m.glyph(i))
            i+=1
    check(len(text)==24,'Changed custom first page length')
    text.extend(raw[len(text):])
    return bytes(text),bytes(masks),bytes(ptr)


def compositor():
    # Fourteen words in existing font scratch. Source bytes are pre-shifted.
    out=bytearray()
    for side,clip in [(0,0xfffc),(-1,0xff00),(1,0xfc)]:
        for i in range(14):
            out.extend(b'\xbf'+(i*2+0x690000).to_bytes(3,'little'))
            if side:
                out.append(0xeb)
            out.extend(b'\x29'+m.pack('<H',clip))
            dest=0x1e+2*i
            out.extend([0x05,dest,0x85,dest])
        out.append(0x60)
        out.extend(bytes(256-len(out)%256))
    # Expand the ink and neighboring outline from the bottom up in-place.
    for y in reversed(range(16)):
        a=0x1c+2*y
        dst=0x1e+(y//8)*32+(y%8)*2
        out.extend([0xa5,a] if 1<=y<=14 else [0xa9,0,0])
        out.extend([0x85,0x12])
        if y>=2:
            out.extend([0x05,a-2])
        if y<=13:
            out.extend([0x05,a+2])
        out.extend(bytes.fromhex('8510 4a 0510 8510 0a0a 0510 8510 e220'))
        out.extend([0xa5,0x12,0x85,dst+16,0xa5,0x13,0x85,dst,0xa5,0x10,0x85,dst+17,0xa5,0x11,0x85,dst+1,0xc2,0x20])
    out.extend(bytes.fromhex('e220 5cca11c3'))
    return bytes(out)


def apply(base,*,fixed=False,suffix=True):
    check(r.sha(base)==v.SHA,'Requires the isolated default-name trial')
    check(base[0x69b900:0x69fd00]==base[0x29b900:0x29fd00]==r.rom_bytes()[0x29b900:0x29fd00],'Occupied custom reserve')
    for key in (0x69a400,0x69a440,0x69a477,0x69a480,0x69a580,0x69b900,0x69bb00,0x69bc00,0x69be00,
                0x69c000,0x69c100,0x69c200,0x69c300,0x69ce00,0x69ba60):
        check(key.to_bytes(3,'little')not in base,'Unexpected captain reference')
    check(base.count(bytes.fromhex('00a869'))==2 and
          all(base[k:k+11]==bytes.fromhex('0b9818691000a869300080')for k in (0x2f3310,0x6f3310)),
          'Changed table address lookalikes')
    raw,masks,ptr=script()
    cells,widths,table=art(fixed)
    if suffix:
        check(not fixed,'Use the proportional compositor for the name and suffix')
        raw,orig,_=v.art()
        ptr=bytearray(orig[:256])
        for off in (4,6,8,10):
            ptr[2*off:2*off+2]=b'\x01\0'
        ptr=bytes(ptr)
    code=v.name_entry.assemble('oregano_menu_edited',defines=('Fixed',)if fixed else ('Suffix',)if suffix else ())
    check(len(code)<512 and len(compositor())<0xe00,'Custom reader overflow')
    patches=[(0x69a207,bytes.fromhex('20c9a5a5f01bad85000aaabf00a868a8840ca900ec85086407eaea80005cad0fc3')+base[0x69a225:0x69a232]),
             (0x69a312,bytes.fromhex('c9c9c6 d00e a500 affff27e c900e6 903d 4c00be c980a5 d003 4c00be 4c00a4')),
             (0x69a400,bytes.fromhex('ad8500 0a aa bf00a868 a8840ca900ec85086407')+v.f.delay(68)+bytes.fromhex('5cad0fc3')),
             (0x69a383,bytes.fromhex('4c40a4')),
             (0x69a440,b'\x10'+bytes([len(v.f.delay(100))+3])+v.f.delay(100)+bytes.fromhex('4c8da3 4c00be')),
             (0x69a480,v.name_entry.encode('develops')),
             (0x69a580,raw),(0x69a800,ptr),(0x69b900,masks),(0x69bb00,widths),
             (0x69bc00,table),(0x69be00,code),(0x69c000,compositor()),(0x69ce00,cells)]
    return m.marjoram.yew.join(base,base,patches)

NAMES=('Luna','WWWWWWWW','Khalid','I','W','Iiiiiiii','Abcdefgh','Jo')
VERSIONS={'control':{},'fixed':{'fixed':True,'suffix':False},'alone':{'suffix':False},'inline':{}}


def worker():
    core=v.CORE
    lib=v.bridge()
    shots={80+n*240:f'name-{label}'for n,label in enumerate(NAMES)}
    shots[222]='rear'
    shots[462]='swift'
    shots[1901]='last'
    src=v.Path('initial.state').read_bytes()

    def press(t,hero):
        if t==1:
            return
        n,i=divmod(t-2,240)
        label=NAMES[n]
        if not i:
            check(lib.retro_unserialize(src,len(src)),'Cannot load the pre-award state')
        ram=lib.retro_get_memory_data(2)
        if not i:
            v.ctypes.memmove(ram+0xf300,v.name_entry.encode(label.ljust(8)),8)
        if i==31 and n%2:
            v.ctypes.memmove(ram+0x34a,b' ',1)
        data=v.ctypes.string_at(ram,0x20000)
        output.write(f"{n} {i} {data[0xf300:0xf308].hex()} {data[0x34a]} {data[0x361:0x363].hex()} "
                     f"{data[0x3d6:0x3d9].hex()} {r.sha(data[0xf000:0x10000])}\n")

    with v.patch.dict(core.NATURAL,{'khalid':shots}),v.patch.object(core,'button',press),\
            v.patch.object(core,'natural_shots',return_value=shots),v.Path('points.tsv').open('w')as output:
        core.run(r.CORES/'snes9x_libretro.dylib',v.Path('test.sfc').resolve(),r.fills()['FF'],'khalid')


def capture(root,base):
    for name,kwargs in VERSIONS.items():
        x=base if name=='control' else apply(base,**kwargs)
        folder=root/name
        folder.mkdir(parents=True)
        (folder/'test.sfc').write_bytes(x)
        (folder/'initial.state').write_bytes((v.ROOT/'paired/control/35960.state').read_bytes())
        with (folder/'log').open('w')as out:
            v.subprocess.run([v.sys.executable,'-B','-m','tools.oregano_menu_edited'],cwd=folder,
                stdout=out,stderr=v.subprocess.STDOUT,check=True,timeout=60,
                env=dict(v.os.environ,HOME=str(folder),RS3_CORES=str(r.CORES),PYTHONPATH=v.os.pathsep.join([str(r.ROOT),*v.sys.path])))


def keyboard(label):
    from . import juniper_names
    core=v.CORE
    lib=v.bridge()
    with v.patch.dict(juniper_names.HEROES,khalid=(3,4,4)):
        keys,confirm=juniper_names.keys('khalid',label,creation_delete=True)
    shots={confirm-12:'typed',confirm+420:'start'}
    original=core.button

    def press(t,hero):
        if t<300:
            return original(t,'field-julian')
        if t<confirm:
            return next((btn for at,btn in keys.items() if at<=t<at+4),None)
        if t==confirm+420:
            raw=v.ctypes.string_at(lib.retro_get_memory_data(2)+0xf300,8)
            check(raw==v.name_entry.encode(label.ljust(8)),'Wrong keyboard bytes for '+label)
            v.Path('actor.bin').write_bytes(raw)
        return original(t-confirm+600,'field-julian')

    with v.patch.dict(core.NATURAL,{'khalid':shots}),v.patch.object(core,'button',press),\
            v.patch.object(core,'natural_shots',return_value=shots):
        core.run(r.CORES/'snes9x_libretro.dylib',(v.Path('../../inline/test.sfc')).resolve(),r.fills()['FF'],'khalid')


def enter(root):
    for name in NAMES:
        path=root/'keyboard'/name
        path.mkdir(parents=True)
        with (path/'log').open('w')as out:
            v.subprocess.run([v.sys.executable,'-B','-m','tools.oregano_menu_edited',name],cwd=path,
                stdout=out,stderr=v.subprocess.STDOUT,check=True,timeout=60,
                env=dict(v.os.environ,HOME=str(path),RS3_CORES=str(r.CORES),PYTHONPATH=v.os.pathsep.join([str(r.ROOT),*v.sys.path])))


if __name__=='__main__':
    if len(v.sys.argv)>1:
        keyboard(v.sys.argv[1])
    else:
        worker()

PINS={
    'control':'2b2a54e85f3d77194675259bad45b92b0c7c99eb11dc2334ac70ce26baaaa339',
    'fixed':'93bce9fdadead41a517dbb7107d686526558dbbab7c589c0590b21bfb4bb7a6a',
    'alone':'b124c2d9cde3cda01abfeb9d02b8da3cfc061d0036c4ce5fa54f1abb343e6c0f',
    'inline':'2bba50565a0a2090f512bd0cce5a225bbdfd05aaab5a2476700df7c69dfb66bb',
}


def foreground(label,mode):
    if mode=='inline':
        rows=(label+' develops','a new strategy','from the battle!')
    else:
        rows=(label,'develops a new','strategy from the battle!')
    for j,text in enumerate(rows):
        if not j and mode=='fixed':
            ink=set()
            for i,c in enumerate(text):
                dots,width=m.latin.letter(c,m.batch.FONT)
                ink.update((x+64+14*i+(15-width)//2,y)for x,y in dots)
        else:
            ink={(x+65,y)for x,y in m.latin.compose(text,m.batch.FONT)[0]}
        yield {(x,y+23+16*j)for x,y in ink}


def compare(root,label,mode):
    from PIL import Image,ImageChops
    a,b=[Image.open(root/key/('name-'+label+'.png')).convert('RGB')for key in ('control',mode)]
    actual={(x,y)for x in range(56,200)for y in range(23,71)if b.getpixel((x,y))==(255,255,255)}
    check(actual==set.union(*foreground(label,mode)),'Wrong edited name '+label+' '+mode)
    diff=ImageChops.difference(a,b)
    diff.paste((0,0,0),(64,23,199,71))
    check(not diff.getbbox(),'Changed army background')
    if label=='Khalid'and mode=='inline':
        stock=Image.open(v.ROOT/'paired/trial/one-a.png').convert('RGB')
        check(not ImageChops.difference(stock,b).getbbox(),'Default differs from typed Khalid')
    if label=='WWWWWWWW'and mode=='inline':
        check([i for i in range(66,137)if not any((i,y)in actual for y in range(23,39))]==
              [74,83,92,101,110,119,128],'Changed W spacing')


def verify(root,base):
    control=(root/'control/points.tsv').read_text().splitlines()
    check(len(control)==1900,'Wrong sample size')
    typed={i:(root/'keyboard'/label/'actor.bin').read_bytes()for i,label in enumerate(NAMES)}
    check(all(typed[i]==v.name_entry.encode(label.ljust(8))for i,label in enumerate(NAMES)),'Wrong live spelling')
    late={}
    for mode,kwargs in VERSIONS.items():
        folder=root/mode
        cart=base if mode=='control' else apply(base,**kwargs)
        check((folder/'test.sfc').read_bytes()==cart and (folder/'initial.state').read_bytes()==
              (v.ROOT/'paired/control/35960.state').read_bytes(),'Changed checkpoint or candidate')
        check(r.sha((folder/'points.tsv').read_bytes())==PINS[mode],'Changed custom observations')
        log=(folder/'points.tsv').read_text().splitlines()
        check(len(log)==len(control),'Incomplete custom replay')
        different=set()
        for a,b in zip(control,log):
            x,y=a.split(),b.split()
            i=int(y[0])
            check(x[:4]==y[:4]and x[-1]==y[-1]and y[2]==typed[i].hex(),'Actor, order or learned data changed')
            check((x[5]=='fcc6fd')==(y[5]=='fcc6fd'),'Changed wait timing')
            if x[5]=='fcc6fd'and x[4]!=y[4]:
                different.add(NAMES[i])
        late[mode]=sorted(different)
        if mode!='control':
            for label in NAMES:
                compare(root,label,mode)
            for key,source in [('rear','one-b'),('swift','two-b')]:
                from PIL import Image
                im=Image.open(folder/(key+'.png')).convert('RGB')
                target=Image.open(v.ROOT/'paired/trial'/(source+'.png')).convert('RGB')
                for y in range(23,71):
                    for x in range(56,200):
                        check((im.getpixel((x,y))==(255,255,255))==(target.getpixel((x,y))==(255,255,255)),
                              'Wrong strategy pixels')
    return dict(names=len(NAMES),points=len(control),changed_idle_phase=late)


def gallery(root):
    html=['''<!doctype html><meta charset="utf-8"><title>Edited captain names</title>
<style>body{margin:auto;padding:1em;max-width:1110px;background:#101923;color:#ebefff;font:17px/1.45 system-ui}
section{display:flex;gap:14px}figure{margin:0;width:50%}img{width:100%;image-rendering:pixelated}small{color:#aed0e2}
</style><h1>Edited captain names</h1><p>Private Snes9x comparison. The keyboard runs verify spelling and storage. Separate pre-award replays use those same bytes in the leader field.
The clock-driven army random cursor can differ after drawing. This study is for spacing review only.</p>
<h2>Default and typed Khalid</h2><p>These two frames match down to the last pixel.</p>''']
    def pair(left,right):
        html.append('<section>')
        for title,src in [left,right]:
            html.append(f'<figure><strong>{title}</strong><img alt="{title}" src="{src}.png"></figure>')
        html.append('</section>')
    pair(('Default name','../../paired/trial/one-a'),('Keyboard input','inline/name-Khalid'))
    html.append('<h2>Matching the default line breaks</h2><p>The inline option keeps the subject and verb together. It leaves more room on the last line, even with one letter or eight Ws.</p>')
    for name in ('Luna','WWWWWWWW','I','Iiiiiiii'):
        pair(('A · Name alone','alone/name-'+name),('B · Inline, matching the default','inline/name-'+name))
    html.append('<h2>Spacing between letters</h2><p>With Bold, each W advances nine pixels. The eight-pixel letters leave one clear foreground column between them. The fixed cells spread the letters further apart.</p>')
    for name in ('Luna','WWWWWWWW'):
        pair(('Fixed 14-pixel cells','fixed/name-'+name),('Proportional Bold','alone/name-'+name))
    html.append('<h2>Keyboard and reward</h2><p>The original notice misreads these English codes as Japanese. These keyboard runs and assisted battles use the same eight-byte values.</p>')
    for name in NAMES:
        pair((name+' · Actual keyboard','keyboard/'+name+'/typed'),('B · Assisted reward','inline/name-'+name))
    pair(('Rear March','inline/rear'),('Swift March','inline/swift'))
    (root/'index.html').write_text(''.join(html))


def campaign(root):
    """Cold default campaign on the edited-name option, separate from the injected cases."""
    folder=root/'campaign'
    folder.mkdir()
    image=(root/'inline/test.sfc').read_bytes()
    (folder/'test.sfc').write_bytes(image)
    with (folder/'log').open('w')as out:
        v.subprocess.run([v.sys.executable,'-B','-m','tools.oregano_menu_victory','army',r.sha(image)],cwd=folder,
            stdout=out,stderr=v.subprocess.STDOUT,check=True,timeout=300,
            env=dict(v.os.environ,HOME=str(folder),RS3_CORES=str(r.CORES),PYTHONPATH=v.os.pathsep.join([str(r.ROOT),*v.sys.path])))


def verify_campaign(root):
    old=v.ROOT/'paired/trial'
    new=root/'campaign'
    check((new/'test.sfc').read_bytes()==(root/'inline/test.sfc').read_bytes(),'Wrong ordinary captain case')
    for name in ('battle.tsv','trace.tsv','state.tsv'):
        check((old/name).read_bytes()==(new/name).read_bytes(),'Cold battle changed '+name)
    check((old/'army.json').read_bytes()==(new/'core.json').read_bytes(),'Changed army controls')
    for name in v.json.loads((new/'core.json').read_text())['captures'].values():
        check((old/(name+'.png')).read_bytes()==(new/(name+'.png')).read_bytes(),'Changed default image '+name)
    return 51630
