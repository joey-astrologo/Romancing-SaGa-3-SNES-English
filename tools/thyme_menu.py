"""Compact the two signed Equipment values, preserving both native sign shapes."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import basil, saffron_menu as prior
from .remaster import check

r=prior.r
gear=prior.gear
ROOT=r.WORK/'thyme-menu'
MODES=('normal','mixed','swap','neutral','limits')
CALLS=(0x568f4,0x56918)
ROUTINES={
    (0x2dba40,0x2dbcc0):'d7ad8394ed50de78b738209650944fcd71b7891edf6665cb22a08b77cfcd4644',
    (0x56a48,0x5713d):'be09a7697a82fa3b8621d2ac022e86a72614367d87fc4a6382659ed1f2e761f0',
    (0x65d200,0x65d6c0):'ca482947b1c63d47dc0a800d73612b42fbde7edd8a5a26e277c6d0e4652aa30f',
    (0x56714,0x56970):'4b276e6d9365b29c8bc401822b34d168f627a743050973fadbe2ecb37e0e3ae2',
    (0x5cba8,0x5cc4d):'6a4bce0de7a8ee8fb0118586cc7a9859d4377caea8ca101b6e03bab8a80835f9',
    (0x5d818,0x5d850):'4666e789644342fc69cb706eaf8dd9f2dc208efe7bd1b5846c217bdca8ac0cf3',
    (0x2dbfc0,0x2dc040):'b330db7177885e68fcc44dc08b89f08f6034694d3ac555c3a783187c645d8f00',
    (0x65d000,0x65d16e):'c61c7ed76f358470f4e4578279d9f3173b3cc08bbdbbf709195fc530cfc7b625',
    (0x65d180,0x65d1ac):'111e638ed61c1f06ee22b08367aa00cc63ef73b4f85bfdb3910e7d8910b4b0cf',
    (0x65d800,0x65dcc0):'0bc382751e7657b874adb82abf83e5c5e2eb281722459fde7c82185591bd7529',
}


def base():
    return basil.read()


def edits(image,*,closer=False):
    check(len(image)==8<<20,'Expected expanded Basil')
    for (a,b),digest in ROUTINES.items():
        check(r.sha(image[a:b])==digest,f'Different Equipment reader or art at {a:06X}')
    existing=bytes.fromhex('22a0d065ea')
    check(image[0x52e7f]==0x6b and image[0x5593c:0x55940]==bytes.fromhex('2200d065')
          and image[0x55c10:0x55c16]==bytes.fromhex('2210d065eaea')
          and image[0x5e0029:0x5e002d]==bytes.fromhex('5ca6d065')
          and image[0x56bbe:0x56bc3]==existing and
          all(image[pc:pc+5]==bytes.fromhex('640f20a8cb')for pc in CALLS),
          'Missing Saffron atlas or changed Equipment calls')
    out=[(pc,existing)for pc in CALLS]
    if closer:
        # Keep both arrays in the previous reservation. Restore two more
        # native cells and move the compact source back by exactly 128 bytes.
        check(image[0x65d6c0:0x65d800]==image[0x25d6c0:0x25d800]==
              r.rom_bytes()[0x25d6c0:0x25d800],'Occupied sign mirror')
        restore=gear.restore(image,True)
        check(r.sha(restore)=='aa9fbe4ea8982d77ad9111346c1867e11cbc601f439f230a7bd5cbbf61a17e74'
              and image[0x65d200:0x65d6c0]==restore[:-128],'Different Equipment headings')
        out.extend([(0x65d6c0,restore[-128:]),(0x65d780,image[0x65d800:0x65dcc0]+gear.signs(image))])
        # Same packet layout as Chestnut B, including both shield paths.
        for offset,value in [(2,'80d7'),(0x3c,'3f05'),(0x42,'4005'),(0x103,'82'),
                             (0x116,'6c3c'),(0x131,'8d'),(0x137,'82'),(0x15d,'6c3c'),
                             (0x19b,'82')]:
            out.append((0x65d000+offset,bytes.fromhex(value)))
        for offset in (0x56933,0x56956):
            out.extend([(offset,b'\x7e'),(offset+7,b'\0')])
    return sorted(out)


def apply(image,*,closer=False):
    return gear.yew.join(image,image,edits(image,closer=closer))


def capture(path,image):
    path.parent.mkdir(exist_ok=True,parents=True)
    gear.creation_cedar.capture(path,image,0,driver='thyme_menu.lua')


def _record(root,carts):
    def run(job):
        path,cart=job
        (capture_extra if path.parent.name in EXTRA else capture)(path,cart)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(run,[(root/mode/side,cart)for mode in (*MODES,*EXTRA) for side,cart in carts]))


def replay(root,control,image,*,closer=False):
    check(apply(control,closer=closer)==image,'Wrong signed Equipment comparison')
    _record(root,[('control',control),('closer' if closer else 'trial',image)])


def replay_choices(root,control):
    _record(root,[('control',control),('trial',apply(control)),('closer',apply(control,closer=True))])


SHA='0c2ff622076c25477a5e0aaca10f2e05e0d5053b54fc7fb14247de542baa2256'
CLOSER='c31ac2777f206e524f6bb811ec12781e9fda6e37a751f64493566bb73bba6a35'
EXAMPLES=(('normal',8550,'Leather Armor · one-digit increase'),
          ('normal',8640,'Remove Silk Shirt · one-digit decrease'),
          ('mixed',8550,'Byakko Armor · opposite changes of 10'),
          ('mixed',8640,'Remove Shucho Armor · two-digit decreases'),
          ('swap',8550,'Star Mail · two-digit increases'),
          ('neutral',8550,'Byakko Armor · unchanged physical defense'),
          ('limits',8550,'Display test · +99 and +10'),
          ('limits',8640,'Display test · −99 and −10'))
COLORS=((0,0,255),(255,0,0))


def compare(root,control,*,examples=EXAMPLES):
    """Compare actual Mesen screenshots. Both sides have identical digits."""
    from PIL import Image
    builds=[apply(control,closer=close)for close in (False,True)]
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Equipment · Choose the sign position</title>
<style>
body{max-width:1120px;margin:2rem auto;padding:0 1rem;color:#f2ebe2;background:#161b25;font:17px/1.45 system-ui}
h1,h2,strong,a{color:#ffda8b}h2{font-size:1.25rem;margin:2rem 0 .25rem}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure{margin:0}svg{display:block;width:100%;image-rendering:pixelated}p{max-width:88ch}
</style><h1>Equipment · Sign position</h1>
<p><strong>A</strong> keeps the original signs in place. <strong>B</strong> moves only the signs
four pixels right. Both use the same compact digits in the same columns. Select any crop to
open the actual full Mesen capture.</p>
<p>Read the two gap measurements as physical defense first, magic defense second.
The first two examples use ordinary play. The other examples supply armor or display
values to exercise longer changes.</p>''']
    result={}
    for mode,f,title in examples:
        page.append(f'<h2>{title}</h2><section>')
        images=[]
        measurements=[]
        for cart,side,caption in zip(builds,('trial','closer'),('A · Fixed signs','B · Four pixels closer')):
            folder=root/mode/side
            check((folder/'image.sha256').read_text().strip()==r.sha(cart),'Wrong sign image')
            file=f'{mode}/{side}/{f}.png'
            picture=Image.open(root/file).convert('RGB')
            images.append(picture)
            gaps=[]
            for j in (350,382):
                ink={(x,y)for x in range(160,208)for y in range(j,j+32)if picture.getpixel((x,y))in COLORS}
                gaps.append(min(x for x,y in ink if x>=176)-max(x for x,y in ink if x<176)-1)
            measurements.append(gaps)
            page.append(f'''<figure><figcaption><strong>{caption}</strong> · gaps {gaps[0]} / {gaps[1]} px</figcaption>
<a href="{file}"><svg viewBox="32 344 192 76" role="img" aria-label="{caption}">
<image href="{file}" width="512" height="448"/></svg></a></figure>''')
        a,b=images
        for top in (350,382):
            for x in range(160,176):
                for y in range(top,top+32):
                    value=a.getpixel((x,y))
                    expected=a.getpixel((x-4,y))if x>=164 else None
                    if value in COLORS:
                        check(x<172,'Clipped sign')
                    if expected in COLORS:
                        check(b.getpixel((x,y))==expected,'Incorrect shifted sign')
                    else:
                        check(b.getpixel((x,y))not in COLORS,'Stray sign ink')
        check(a.crop((176,344,224,420)).tobytes()==b.crop((176,344,224,420)).tobytes()
              and measurements[1]==[v-4 for v in measurements[0]],'Moved digit or unmatched gap')
        result[f'{mode}/{f}']=measurements
        page.append('</section>')
    page.append('</html>')
    (root/'signs.html').write_text('\n'.join(page))
    return result


EXTRA=('last','shoulder')


def capture_extra(path,image):
    path.parent.mkdir(exist_ok=True,parents=True)
    gear.creation_cedar.capture(path,image,0,driver='thyme_menu_extra.lua')


ARMOR={103:('Star Mail',32,24),108:('Shucho Armor',15,25),109:('Byakko Armor',25,15),
       111:('Koryu Armor',25,25),144:('Leather Armor',9,4),169:('Silk Shirt',3,3)}
LOADOUTS={'normal':(169,144),'mixed':(108,109),'swap':(169,103),'neutral':(111,109),
          'limits':(169,144)}


def sources(control):
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("""SELECT slot,decoded,unity_ja,archive_en,unity_en FROM slots
                          WHERE category='items' AND slot in (103,108,109,111,144,169)""").fetchall()
    check({i:en for i,j,j2,en,en2 in rows if j==j2 and en==en2}==
          {i:v[0]for i,v in ARMOR.items()},'Unexpected Steam armor names')
    for item,(_,physical,magic) in ARMOR.items():
        index=0x3e0180+9*(item-96)
        check(control[index:index+3:2]==bytes([physical,magic]),'Changed defense data')
    return ARMOR


def deltas(mode,second,*,display=False):
    old,new=LOADOUTS[mode]
    removal=second and mode!='swap'
    if display and mode=='limits':
        return (-99,-10) if removal else (99,10)
    return tuple((0 if removal else ARMOR[new][i])-ARMOR[old][i] for i in (1,2))


def _party(mode,before,after):
    if mode in EXTRA:
        if mode=='last':
            check(before[0x47:0x4b]==after[0x47:0x4b]==bytes([80,87,81,95]),'Changed shields')
        else:
            check(before[0x319]==after[0x319]==6,'Wrong six-person party')
        return
    old,new=LOADOUTS[mode]
    items=bytearray([255,0,new,1,192,1,255,0,255,0])
    check(before[0x4b]==old and before[0x328:0x332]==items,'Wrong initial Equipment')
    equipped=old
    if mode!='limits':
        items[6:8]=bytes([old,1])
        equipped=255
        if mode=='swap':
            items[2:4]=bytes([255,0])
            equipped=new
    check(after[0x4b]==equipped and after[0x328:0x332]==items,'Changed armor or inventory')


def video(before,control,values,*,closer):
    """Reconstruct the exact VRAM change from native signed values."""
    check(len(before)==65536 and before[0x47e0:0x4860]==gear.restore(control,True)[-128:],
          'Wrong Equipment headings')
    result=bytearray(before)
    if closer:
        result[0x47e0:0x4860]=gear.signs(control)
    masks=[]
    if values is None:
        return bytes(result),masks
    for y,value in zip((22,24),values):
        check(-99<=value<=99,'Invalid signed defense')
        color=1 if value<0 else 0
        palette=0x24+color*4
        # (x column, original tile, compact tile, expected horizontal shift)
        sign=0x384+color*4
        cells=[(10,sign,sign-0x306 if closer else sign,4 if closer else 0)]
        digits=str(abs(value))
        for i,digit in enumerate(digits):
            tile=2+int(digit)*4
            units=i==len(digits)-1
            cells.append((11+i,tile,tile+(0x54 if units else 0x2c),
                          (-1 if units else 5)-int(digit=='7')))
        for x,a,b,shift in cells:
            top=0xa800+64*y+2*x
            for side in (0,2):
                p=top+32*side
                check(int.from_bytes(before[p:p+2],'little')==palette*256+a+side,'Wrong native signed tile')
                result[p:p+2]=(palette*256+b+side).to_bytes(2,'little')
            old=gear._mask(before,x,y,a)
            new=gear._mask(result,x,y,b)
            check(old and new=={(i+shift,j)for i,j in old},'Clipped or altered sign or numeral')
            masks.append((old,new,COLORS[color]))
    return bytes(result),masks


def _pixels(left,right,f,masks,*,offsets=None):
    from PIL import Image
    target=Image.open(right/f'{f}.png').convert('RGB')
    background=Image.open(left/'8400.png').convert('RGB') if masks else None
    for old,new,color in masks:
        check(all(target.getpixel(p)==color for p in new),'Incorrect signed color or shape')
    if offsets is None:
        offsets=[0,*[k for i in range(1,13) for k in (-i,i)]]
    for offset in offsets:
        file=left/f'{f+offset}.png'
        if not file.exists():
            continue
        original=Image.open(file).convert('RGB')
        if any(any(original.getpixel(p)!=color for p in old) for old,_,color in masks):
            continue
        for old,new,color in masks:
            for p in old-new:
                original.putpixel(p,background.getpixel(p))
            for p in new:
                original.putpixel(p,color)
        if original.tobytes()==target.tobytes():
            return offset
    raise ValueError(f'Unmatched whole screenshot at {right}/{f}')


def _timing(left,right,mode,closer):
    old,new=[r.read_trace(path)for path in (left,right)]
    check(old[-1]==new[-1]==(9420,'done','9420') and len(old)==len(new)
          and [f for f,k,v in old if k=='state']==list(range(7800,9421)),'Incomplete timing trace')
    calls=[]
    transfers=[]
    settled=[]
    peak=0
    reads=[]
    for (f,k,v),(g,h,w) in zip(old,new):
        check((f,k)==(g,h),'Changed menu event or frame')
        q,p=v.split(),w.split()
        if k in ('complete','start'):
            reads.append((f,k,v,w))
        elif k=='delta' or (k=='draw' and len(q)==15):
            check(len(q)==len(p),'Mismatched trace rows')
            if q[0]=='C5F4AF':
                check(q[10:12]==['2190','04c0'],'Unexpected Equipment upload')
                transfers.append(f)
            if q[0]=='C5696C':
                settled.append((f,tuple(int(x,16) for x in q[3:6])))
            if q[0]=='C5CBA8' and q[1] in ('68f8','691c'):
                calls.append((f,q[1]))
                q[1]='2e7e'
            if k=='draw' and closer:
                if q[10] in ('2190','21ff') and q[11]=='04c0':
                    q[11]='0540'
                if ((q[0]=='C5D818' and q[1] in ('6948','696b')) or
                        (q[:2]==['C5F959','5a4f'] and f==8499 and mode in MODES)):
                    check(q[6] in ('0388','038c'),'Changed original sign pointer')
                    q[6]=f'{int(q[6],16)-0x306:04x}'
            check(q[:-2]==p[:-2],f'Changed {mode} register or argument at {f}, {q[0]}')
            dt=1364*(int(p[-2])-int(q[-2]))+int(p[-1])-int(q[-1])
            peak=max(peak,abs((dt+131*1364)%(262*1364)-131*1364))
        else:
            check(v==w,f'Changed {mode} {k} at {f}')
    previews=[] if mode in EXTRA else ([8498] if mode=='swap' else [8498,8581])
    check(calls==[(f,ret)for f in previews for ret in ('68f8','691c')],'Changed signed calls')
    expected=[]
    for f in previews:
        values=deltas(mode,f==8581)
        signbits=sum((1+(value<0))<<(8*i)for i,value in enumerate(values))
        expected.append((f,(*(abs(value)*256+4*(value<0) for value in values),signbits)))
    check(settled==expected,'Changed native defense calculation')
    check(transfers[0]==8077 and transfers[-1]==8793 and len(transfers)==(10 if mode=='shoulder'else 2),
          'Changed Equipment transfer count')
    planned=[]
    if mode in EXTRA:
        for f in transfers:
            before='65D200' if f==8793 else '65D800'
            after='65D780' if f!=8793 and closer else before
            planned.extend([(f-1,'start',before,after),(f-1,'complete','1216','1344' if closer else '1216')])
    check(reads==planned,'Incorrect graphics read sequence')
    old_beam,new_beam=[[tuple(map(int,line.split())) for line in (path/'beam.tsv').read_text().splitlines()]
                       for path in (left,right)]
    check(len(old_beam)==len(new_beam)==2820,'Incomplete scanline log')
    ends=[]
    for (f,y,x,a),(g,z,w,b) in zip(old_beam,new_beam):
        check((f,a)==(g,b),'Different forced-blank frame')
        upload=f in transfers and a==15
        if upload:
            ends.append(z)
            check(225<=z<262,'Late Equipment transfer')
        limit=1100 if upload and closer else 32
        check(abs((z-y)*1364+w-x)<=limit and (z==y or (closer and upload and z==y+1)),
              f'Shifted visible scanlines at {mode} {f}')
    check(len(ends)==len(transfers)and peak<=3500,'Exceeded menu timing bound')
    return dict(states=1621,events=len(old),calls=len(calls),transfers=transfers,
                blank_end_lines=ends,peak_draw_clocks=peak,reads=len(reads)//2)


def verify_case(path,mode,control,image,*,closer=False):
    left,right=path/'control',path/('closer' if closer else 'trial')
    for d,cart in ((left,control),(right,image)):
        check((d/'image.sha256').read_text().strip()==r.sha(cart),'Wrong signed Equipment cartridge')
    report=_timing(left,right,mode,closer)
    samples,frames,shots=prior.cases(mode)
    if mode in MODES:
        frames=sorted(set(frames).union(range(8494,8506),range(8579,8589),range(8669,8686)))
    for f in samples:
        a,b=[(p/f'{f}.party').read_bytes()for p in (left,right)]
        check(len(a)==1280 and a==b,'Different party or inventory')
    _party(mode,(right/'8040.party').read_bytes(),(right/'8760.party').read_bytes())
    poses={}
    phase={}
    for f in frames:
        a,b=[(p/f'{f}.vram').read_bytes()for p in (left,right)]
        masks=[]
        expected=a
        if 8078<=f<8794:
            values=None
            if mode in MODES and 8500<=f<(8676 if mode=='limits'else 8674):
                values=deltas(mode,f>=8583,display=True)
            expected,masks=video(a,control,values,closer=closer)
        check(len(a)==65536 and expected==b,f'Unexpected VRAM change at {mode}/{f}')
        if f in shots:
            try:
                poses[f]=_pixels(left,right,f,masks)
            except ValueError:
                if f==8640 and mode in ('neutral','limits') and (path.parent/'phase'/mode).exists():
                    phase[f]=_signed_phase(left,right,control,mode,f,masks,closer)
                elif f>=8880 and (path.parent/'phase'/mode).exists():
                    phase[f]=_phase(left,right,f)
                else:
                    raise
                poses[f]=0
    check(len(poses)==len(shots),'Incomplete screenshots')
    if mode=='shoulder' and 8880 in phase:
        # Also compare the intervening return to the party list. The
        # normal shoulder sample sequence jumps from 8880 straight to 9150.
        phase[9000]=_phase(left,right,9000)
    return dict(**report,video=len(frames),party=len(samples),poses=poses,phase=phase)


def verify(root,control,image,*,closer=False):
    check(apply(control,closer=closer)==image,'Different Equipment patch')
    sources(control)
    return {mode:verify_case(root/mode,mode,control,image,closer=closer) for mode in (*MODES,*EXTRA)}


def gallery(root,control,image,*,closer=False):
    checks=verify(root,control,image,closer=closer)
    caption='B · Signs four pixels closer' if closer else 'A · Fixed signs'
    letter='B' if closer else 'A'
    note=dict(option=letter,control=r.sha(control),image=r.sha(image),checks=checks)
    data=json.dumps(note,indent=2)+'\n'
    (root/'checks.json').write_text(data)
    (root/f'checks-{letter}.json').write_text(data)
    content=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Equipment · Defense changes</title>
<style>
body{max-width:1120px;margin:2rem auto;padding:0 1rem;color:#f2ebe2;background:#161b25;font:17px/1.45 system-ui}
h1,h2,strong,a{color:#ffda8b}h2{font-size:1.25rem;margin:2rem 0 .25rem}
section{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure{margin:0}img{display:block;width:100%;image-rendering:pixelated}p{max-width:88ch}
</style><h1>Equipment · Defense changes</h1>
<p>Look at the blue and red numbers to the right of the defense totals.
The first two pairs are Katarina’s starting gear. The next four pairs use supplied items,
followed by two display tests at 99 and 10. The last examples check for side effects.</p>''',
             f'<p>All seven routes passed. <a href="checks-{letter}.json">Verification details</a></p>']
    if (root/'signs.html').exists():
        content.append('<a href="signs.html">Zoom in on A and B</a>')
    rows=(*EXAMPLES,('swap',8760,'After equipping Star Mail'),('limits',8760,'After canceling removal'),
          ('last',8640,'Four shields · Wondrous Bangle at 99%'),
          ('shoulder',8580,'Six characters · after eight shoulder switches'),
          ('shoulder',8880,'After leaving Equipment'))
    for mode,f,title in rows:
        content.append(f'<h2>{title}</h2><section>')
        for folder,heading,offset in [('control','Before · Original changes',checks[mode]['poses'][f]),
                                      ('closer' if closer else 'trial',caption,0)]:
            if f in checks[mode]['phase'] and f==8640:
                file=f'{mode}/{folder}/{f-2}.png'
            elif f in checks[mode]['phase']:
                matched=min(checks[mode]['phase'][f]['matching'],key=lambda n:abs(n-f))
                file=f'phase/{mode}/{folder}/{matched}.png'
            else:
                file=f'{mode}/{folder}/{f+offset}.png'
            content.append(f'<figure><figcaption>{heading}</figcaption><a href="{file}">'
                           f'<img src="{file}" alt="{heading} · {title}"></a></figure>')
        content.append('</section>')
    content.append('</html>')
    page='\n'.join(content)
    (root/f'option-{letter}.html').write_text(page)
    (root/'index.html').write_text(page)
    return checks


def record_phase(root,control,image,mode,*,closer=False,workers=2):
    check(mode in (*MODES,*EXTRA) and workers in (1,2) and image==apply(control,closer=closer),
          'Unexpected phase check')
    path=root/'phase'/mode
    path.mkdir(exist_ok=True,parents=True)
    sides=[('control',control),('closer'if closer else 'trial',image)]
    fresh=[]
    for side,cart in sides:
        d=path/side
        if d.exists():
            check((d/'image.sha256').read_text().strip()==r.sha(cart),'Different phase control')
        else:
            fresh.append((d,cart))
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(lambda x:gear.creation_cedar.capture(*x,0,driver='thyme_menu_phase.lua'),fresh))


def _phase(left,right,f):
    """Require whole screenshots and an independent full PPU replay after leaving."""
    from PIL import Image
    check(f>=8880 and f%30==0,'Not a return frame')
    folder=left.parent.parent/'phase'/left.parent.name
    a,b=folder/left.name,folder/right.name
    for primary,repeat in ((left,a),(right,b)):
        for key in ('trace.tsv','beam.tsv','image.sha256',f'{f}.party',f'{f}.vram'):
            check((primary/key).read_bytes()==(repeat/key).read_bytes(),'Changed phase control '+key)
    ticks=range(f-6,min(f+6,9420)+1)
    for tick in ticks:
        u,v=[(p/f'{tick}.ppu').read_bytes() for p in (a,b)]
        check(u==v and len(u)==65536+544+512,'Changed PPU state')
        if tick==f:
            check(u[:65536]==(left/f'{f}.vram').read_bytes(),'Different primary VRAM')
    def picture(path,tick):
        return Image.open(path/f'{tick}.png').convert('RGB').tobytes()
    same=[i for i in ticks if picture(a,i)==picture(b,i)]
    check(any(abs(i-f)<=1 for i in same),'Different phase screenshots')
    cross=[i for i in ticks if picture(a,i)==picture(right,f)]
    if left.parent.name=='shoulder' and f in (8880,9000):
        # The six animated portraits need a second whole-screen reference.
        # Require all thirteen repeat screenshots and every byte of PPU data.
        from . import thyme
        check((right/'image.sha256').read_text().strip()==thyme.TUNED and same==list(ticks),
              'Different aligned shoulder animation')
        stock=ROOT/'paired'/'shoulder'/'control'
        check((stock/'image.sha256').read_text().strip()==basil.SHA,
              'Different standalone shoulder cartridge')
        for key in ('trace.tsv','beam.tsv',f'{f}.party',f'{f}.vram'):
            check((stock/key).read_bytes()==(left/key).read_bytes(),'Different shoulder control')
        # The primary six-person reload presents different animation phases
        # at these two ticks. Check both whole frames independently.
        if f==8880:
            check(picture(left,f)==picture(stock,f) and f in cross,
                  'Different character selector after shoulder switches')
            return dict(states=len(ticks),matching=same,matched_control=cross,original_control=f)
        reverse=[i for i in ticks if picture(b,i)==picture(left,f)]
        check(picture(right,f)==picture(stock,f) and f-1 in reverse,
              'Different party return after shoulder switches')
        return dict(states=len(ticks),matching=same,matched_trial=reverse,standalone=f)
    check(f in cross,'Original trial pose absent from repeat control at the same tick')
    # Check the original whole frames on either side of the target as well.
    neighbors=[i for i in (f-2,f-1,f+1,f+2) if i in ticks and picture(left,i)==picture(right,i)]
    check(any(i<f for i in neighbors) and (f==9420 or any(i>f for i in neighbors)),
          'Original animation endpoints changed')
    return dict(states=len(ticks),matching=same,original=neighbors,matched_control=cross)


def _signed_phase(left,right,control,mode,f,masks,closer):
    """Require intact primary screens, the nominal trial pose and full PPU data."""
    folder=left.parent.parent/'phase'/mode
    a,b=folder/left.name,folder/right.name
    for path,repeat in ((left,a),(right,b)):
        for key in ('trace.tsv','beam.tsv','image.sha256',f'{f}.party',f'{f}.vram'):
            check((path/key).read_bytes()==(repeat/key).read_bytes(),'Changed signed phase replay')
    for tick in range(f-6,f+7):
        u,v=[(p/f'{tick}.ppu').read_bytes()for p in (a,b)]
        expected,_=video(u[:65536],control,deltas(mode,True,display=True),closer=closer)
        check(len(u)==65536+544+512 and expected+u[65536:]==v,'Changed signed PPU')
        if tick==f:
            check(u[:65536]==(left/f'{f}.vram').read_bytes(),'Different primary VRAM')
    # The cursor crosses an animation boundary. Check both original
    # screens at the same tick, then the exact nominal trial frame.
    _pixels(left,right,f-2,masks,offsets=[0])
    source='repeat'
    try:
        cross=_pixels(a,right,f,masks)
    except ValueError:
        # The repeat can itself skip the cursor pose. Only allow an
        # independently verified identical route on the Basil control.
        standalone=ROOT/'paired'/mode/'control'
        check(standalone!=left and (standalone/'image.sha256').read_text().strip()==basil.SHA,
              'Different standalone phase control')
        for key in ('trace.tsv','beam.tsv',f'{f}.party',f'{f}.vram','8400.vram'):
            check((standalone/key).read_bytes()==(left/key).read_bytes(),'Different standalone phase state')
        source='Basil'
        cross=_pixels(standalone,right,f,masks)
    check(abs(cross)<=6,'Missing independent controller pose')
    return dict(primary=f-2,source=source,matched_control=f+cross,states=13)
