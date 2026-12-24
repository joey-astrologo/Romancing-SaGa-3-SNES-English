"""Ten-pixel attributes on the Inventory recipient panel."""
from . import item_target_join as joined, digits_alder as digits
from .remaster import check

target=joined.target
r=joined.r
ROOT=r.WORK/'ash-digits'
SHA='906f94c18cbbcaed183271b3d9a442869bb9da16f0e152aa63011e7e416ae85d'


def tiles(image,d,shift):
    out=bytearray(64)
    for x,y in digits.glyph(image,d):
        x+=shift
        out[(x//8)*16+(y//8)*32+2*(y%8)]|=128>>(x%8)
    return bytes(out)


def atlas(image):
    return b''.join(tiles(image,n,8) for n in range(1,10))+b''.join(tiles(image,n,2) for n in range(10))


def map_packet(image):
    data=bytearray(target.layout(image))
    pos=0
    while data[pos]!=255:
        cells=data[pos+2]
        pos+=3
        for i in range(2*cells):
            ref=int.from_bytes(data[pos:pos+2],'little')
            if 0x2254<=ref<0x22c0:
                data[pos:pos+2]=(ref+0x4c).to_bytes(2,'little')
            pos+=2
    check(pos==221,'Unexpected target map length')
    return bytes(data)


def edits(image):
    check(r.sha(image)==joined.SHA,'Wrong joined Ash image')
    code=target.name_entry.assemble('ash_digits')
    data=atlas(image)+map_packet(image)
    check(len(code)<512 and len(data)==1439,'Changed digit layout')
    check(image[0x5db6c0:0x5db79f]==target.layout(image),'Changed label map')
    for a,b in ((0x5db79f,0x5db6c0+len(data)),(0x5dfa00,0x5dfa00+len(code))):
        check(image[a:b]==image[a-0x400000:b-0x400000],'Occupied digit mirror')
    out=[(0x5db6c0,data),(0x5dfa00,code)]
    for pc,old,new in ((0x5df694,'20ecf8','2000fa'),(0x5df836,'2080f9','20a0fa'),
                       (0x5df992,'a2c1b6','a281bb'),
                       (0x5df9aa,'a9a012','a90015'),
                       (0x5df854,'a940058d262b','2060faeaeaea'),
                       (0x5788c,'850620702e','2240fa5dea'),(0x5777c,'20702e8008','5c50fa5dea')):
        check(image[pc:pc+len(bytes.fromhex(old))]==bytes.fromhex(old),f'Changed call at {pc:06X}')
        out.append((pc,bytes.fromhex(new)))
    return sorted(out)


def apply(image):
    out=bytearray(image)
    for pc,data in edits(image):
        out[pc:pc+len(data)]=data
    trial=target.pine.join.banner.checksum(out)
    check(r.sha(trial)==SHA,'Changed Ash digit trial')
    return trial


def capture(folder,image):
    folder.parent.mkdir(parents=True,exist_ok=True)
    target.pine.join.skills.creation_cedar.capture(folder,image,0,driver='ash_digits.lua')


def _attribute(values):
    """Original map → native digits with both rows and palette checked."""
    from struct import unpack
    left,right,low,high=unpack('<4H',values)
    colors=left&0xfc00
    check(colors in (0x2000,0x2400,0x2800) and right&0xfc00==colors,'Wrong attribute color')
    tens,units=left&1023,right&1023
    check(tens in (0,*range(6,39,4)) and units in range(2,39,4),'Unexpected attribute digits')
    check(low==left+(2 if tens else 0) and high==right+2,'Changed lower attribute row')
    return ('' if not tens else str((tens-2)//4))+str((units-2)//4),colors


def mapped(cell):
    from struct import pack
    text,pal=_attribute(cell)
    a=pal+(0x250+4*int(text[0]) if len(text)==2 else 0)
    b=pal+0x278+4*int(text[-1])
    return pack('<4H',a,b,a+(2 if len(text)==2 else 0),b+2)


def pixels(image,cell):
    text,pal=_attribute(cell)
    color={0x2000:(8,8,8),0x2400:(0,0,255),0x2800:(255,0,0)}[pal]
    return {(x+18-10*j,2*y+h):color for j,c in enumerate(reversed(text))
            for x,y in digits.glyph(image,int(c)) for h in (0,1)}


def _beam(path):
    rows=[tuple(map(int,line.split())) for line in (path/'beam.tsv').read_text().splitlines()]
    frames=list(range(9087,9690))
    check([(f,v) for f,_,_,v in rows]==[(i,j) for i in frames for j in (128,15)],
          'Missing forced blank transition')
    check(all(225<=y<262 and 0<=h<1364 for _,y,h,_ in rows),'Blank extended into visible frame')
    return max((y,h) for _,y,h,v in rows if v==15)


def _values(before,after):
    first,second=[(p/'values.bin').read_bytes() for p in (before,after)]
    check(len(first)==len(second)==603*56,'Truncated attributes')
    changes=[]
    previous=None
    for i in range(0,len(first),56):
        packet=first[i:i+56]
        actual=second[i:i+56]
        expected=b''.join(mapped(packet[j:j+8]) for j in range(0,56,8)) if any(packet) else packet
        check(expected==actual,f'Wrong attribute upload at {9087+i//56}')
        if packet!=previous and any(packet):
            changes.append(9087+i//56)
        previous=packet
    return first,changes


def _screen(image,shot,packet):
    for n in range(7):
        y0=190+32*n
        box=shot.crop((336,y0,368,y0+32))
        actual={(x,y):box.getpixel((x,y)) for x in range(32) for y in range(32)
                if box.getpixel((x,y)) in target.digits.lp.COLORS}
        check(actual==pixels(image,packet[n*8:n*8+8]),f'Incorrect attribute {n}')


def _labels(memory,start):
    """Translate only the 28 visible label cells by 19 cells."""
    from struct import pack_into, unpack_from
    out=bytearray(memory)
    for i in range(0,len(out),2):
        j=start+i
        if not (0x9080<=j<0x9680 and 34<=j%64<62):
            continue
        value=unpack_from('<H',out,i)[0]
        if 0x2254<=value<0x22c0:
            pack_into('<H',out,i,value+0x4c)
    return out


def _vram(image,before,after,frame):
    a,b=[(p/f'{frame}.vram').read_bytes() for p in (before,after)]
    check(len(a)==len(b)==65536,'Truncated video RAM')
    if frame==8100:
        check(a==b,'Unexpected early tile difference')
        return
    expected=_labels(a,0)
    if frame==9600:
        check(a[0x2540:0x2c00]==target.digits.labels(),'Missing reference labels')
        expected[0x2540:0x30c0]=atlas(image)+a[0x2540:0x2c00]
    for j in range(0x932a,0x96aa,128):
        cell=mapped(a[j:j+4]+a[j+64:j+68])
        expected[j:j+4]=cell[:4]
        expected[j+64:j+68]=cell[4:]
    check(expected==b,f'Unexpected adjacent VRAM changes at {frame}')


def _stage(image,mode,before,after):
    masks=atlas(image)
    tags=sorted(before.glob('*.stage'))
    check(len(tags)==53,'Missing transfer samples')
    if mode=='group':
        live=sorted(before.glob('*.live'))
        check(len(live)==192,'Missing group sample')
        tags+=live
        for j in range(9485,9677):
            a,b=[(d/f'{j}.map').read_bytes() for d in (before,after)]
            check(len(a)==640 and _labels(a,0x9080)==b,f'Wrong group point color or timing at {j}')
    for old in tags:
        frame=int(old.stem)
        a=old.read_bytes()
        b=(after/old.name).read_bytes()
        check(len(a)==len(b)==3072 and a[:1344]==b[:1344],f'Wrong dynamic tiles at {frame}')
        active=(9490<=frame<=9676 if mode=='group'
                else 9094<=frame<=9180 or 9420<=frame<=9600)
        if active:
            check(b[0x540:0xa00]==masks,f'Missing numeral tiles at {frame}')
            if frame>=(9492 if mode=='group' else 9096):
                check(b[0xa00:]==a[0x540:0x740]==target.digits.labels()[:512],
                      f'Wrong static label upload at {frame}')
        else:
            check(a==b,f'Unexpected earlier transfer at {frame}')
    return len(tags)


def verify_pair(root,mode,image,*,base=joined.SHA,candidate=SHA):
    from PIL import ImageChops
    before=root/mode/'base'
    after=root/mode/'trial'
    check(r.sha(image)==candidate,'Wrong Ash digit cartridge')
    titles=target.sources(image)
    for d,digest in ((before,base),(after,candidate)):
        check((d/'image.sha256').read_text().strip()==digest and
              (d/'initial.srm').read_bytes()==r.fills()['FF'],'Unexpected recording')
        joined.joined_history(mode,d)
    def refresh(d):
        return [t for t,k,v in r.read_trace(d) if k=='panel' and v.startswith('C5777C')]
    times=refresh(before)
    check(times==refresh(after) and len(times)==(32 if mode=='group' else 16),'Changed recovery timing')
    for f in range(8100,10441,30):
        a,b=[(p/f'{f}.bin').read_bytes() for p in (before,after)]
        check(len(a)==1280 and a==b,'Changed actor, flag or inventory')
    for f in (8100,9600,10110):
        _vram(image,before,after,f)
        joined.party_screen(after,image,f,2 if mode in ('switch','group') else 1)
    stages=_stage(image,mode,before,after) if mode in ('switch','group') else 0
    packets,changes=_values(before,after)
    expected={'group':[9491,9589],'switch':[9095,9435]}.get(mode,[9095])
    check(changes==expected,'Unexpected timing of attribute updates')
    visible=range(9510,9661,30) if mode=='group' else target.PANELS
    for f in visible:
        a,b=[target.status_panel.screenshot(p,str(f)) for p in (before,after)]
        _screen(image,b,packets[(f-9087)*56:][:56])
        raw=(after/f'{f}.bin').read_bytes()
        index=int((mode=='group' and f>=9600) or (mode=='switch' and f>=9450))
        if mode!='group' and (f<=9480 or f==9600):
            target.check_panel(image,titles,raw[128*index:],b)
        diff=ImageChops.difference(a,b)
        diff.paste(0,(336,190,368,414))
        for j in range(raw[0x319]):
            diff.paste(0,(32,30+j*64,112,98+j*64))
        if mode=='group' or 9480<f<9600:
            # The screenshots can show different ticks of recovery.
            # All point tiles are compared directly on the group route.
            for box in (*target.digits.lp.BOXES,*target.digits.wp.BOXES,*target.digits.BOXES):
                diff.paste(0,box)
            for j in range(raw[0x319]):
                diff.paste(0,(192,80+j*64,224,94+j*64))
        check(not diff.getbbox(),f'Unexpected image difference in {mode} at {f} {diff.getbbox()}')
    return dict(states=2641,actors=79,refresh=len(times),panels=len(visible),stages=stages,
                changes=changes,latest=[_beam(p) for p in (before,after)])


def replay(root,base,image,*,control=joined.SHA,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(base)==control and r.sha(image)==candidate,'Wrong recordings requested')
    tasks=[(root/m/k,cart) for m in target.CASES for k,cart in (('base',base),('trial',image))]
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda pair:capture(*pair),tasks))


def verify(root,image,*,control=joined.SHA,candidate=SHA):
    return {m:verify_pair(root,m,image,base=control,candidate=candidate) for m in target.CASES}


def gallery(root=ROOT,image=None,*,control=joined.SHA,candidate=SHA,title='Trial'):
    from html import escape
    trial=apply(joined.CART.read_bytes()) if image is None else image
    reports=verify(root/'pairs',trial,control=control,candidate=candidate)
    control_name='Ash' if control==joined.SHA else 'Control'
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Inventory · Attribute spacing</title><style>
body{margin:auto;padding:1.25rem;max-width:1072px;background:#121d24;color:#edf5f6;font:17px/1.5 system-ui}
p{max-width:76ch}h2{margin-bottom:.3rem}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0}figcaption{color:#eace8a;font-weight:bold;margin-bottom:.3rem}
img{width:100%;display:block;image-rendering:pixelated}
a{color:#a8e4df}.zoom{overflow:hidden;aspect-ratio:120/232;max-width:300px;margin:auto}
.zoom img{width:426.666667%;transform:translate(-51.5625%,-41.071429%)}
@media(max-width:640px){section.full{grid-template-columns:1fr}}</style>
<main><h1>Inventory · Recipient attributes</h1>
<p>Compare the seven rows from Strength through Charm. The prototype keeps the original
numeral shapes, the red warning color and the empty tens column on single digits.
The units move left by one pixel and the tens move right by five. Open any picture for the full capture.</p>''']
    for mode,frame,scene,zoom in (
        ('switch',9450,'Julian · Selecting a recipient',True),
        ('normal',9150,'Katarina · Before using Skill Salts',False),
        ('switch',9450,'Julian · Full screen',False),
        ('restore',9600,'Katarina · After a Twig of Life',False),
        ('group',9630,'Julian · Barrier Stone recovery',False)):
        out.append(f'<h2>{scene}</h2><section class="{"zoomed" if zoom else "full"}">')
        for key,tag in (('base',f'{control_name} · 16 px'),('trial',f'{escape(title)} · 10 px')):
            path=f'pairs/{mode}/{key}/{frame}.png'
            out.append(f'<figure><figcaption>{tag} · {frame}</figcaption><a href="{path}">'
                       f'<div class="{"zoom" if zoom else "capture"}"><img src="{path}" alt="{tag} · {scene}"></div></a></figure>')
        out.append('</section>')
    out.append(f'''<p>Four paired Mesen runs with assisted inventory data. The second character
has controlled point values. During recovery the screenshot may show a different animation tick.
The tests check the numbers in video memory directly.</p>
<p>{sum(x["states"] for x in reports.values()):,} matching state samples ·
{sum(x["actors"] for x in reports.values())} matching party and inventory snapshots ·
{sum(x["refresh"] for x in reports.values())} recovery redraws ·
2,412 pairs of screen-blank intervals checked.</p>
<p>Control <code>{control[:8]}</code> / trial <code>{candidate[:8]}</code></p></main></html>''')
    dest=root/'index.html'
    dest.write_text('\n'.join(out))
    return dest
