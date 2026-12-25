"""Fixed-pitch Funds in the party menu, using the existing shop numerals."""
from concurrent.futures import ThreadPoolExecutor
import struct
from PIL import Image, ImageChops
from . import forest_outcome, item_forest, laurel_time
from . import field_menu, shop_digits, sycamore, creation_cedar
from .remaster import check

r=sycamore.r
ROOT=r.WORK/'sycamore-digits'
CART=sycamore.ROOT/'guard/test.sfc'
SHA="7b656a93e23661a93a8aad69ef15d229e81b0f86aed45476f312e006ef980b77"
CELLS=(0x268,0x26c,0x278,0x27c)


def graphics(image):
    table,layout,_=field_menu.pack(field_menu.formations(image))
    refs=struct.unpack_from('<44H',table)
    check(image[0x17ee10:0x17ee10+88]==table[:88] and
          image[0x17f510:0x17f510+len(layout)]==layout,'Wrong field command or layout')
    data=bytearray(2816)
    for i,x in enumerate(refs):
        pos=0x170000+x
        data[64*i:64*(i+1):2]=image[pos:pos+32]
    for t in (*CELLS,0x29c):
        i=(t-0x250)*16
        check(not any(data[i:i+64]),'Occupied label cell')
    return bytes(data)


def layout(image):
    """Spend five empty map entries on the longer Funds line."""
    out=bytearray()
    pos=field_menu.LAYOUT
    for x,y,text,_ in field_menu.fields():
        check(image[pos:pos+3]==bytes([x,y,4]),'Changed command row')
        refs=list(struct.unpack_from('<4H',image,pos+3))
        if refs[-1] in (0x26c,0x27c,0x29c,0x2bc,0x2cc):
            refs.pop()
        if y==24:
            x+=1
            refs=refs[1:]+[0x2a,0x29c,*CELLS]
        else:
            refs=[0x29c if n in CELLS else n for n in refs]
        out.extend([x,y,len(refs)])
        out.extend(struct.pack('<'+'H'*len(refs),*refs))
        pos+=11
    check(len(out)==121 and image[pos]==255,'Wrong map size')
    return bytes(out)


def edits(image):
    check(r.sha(image)==sycamore.PUNCT,'Expected Sycamore guard')
    check(all(y>=2 for n in range(10) for _,y in shop_digits.digits_alder.glyph(image,n)),"Clipped digit")
    check(image[0x5c4000:0x5c6400]==shop_digits.masks(image),'Changed shop font')
    code=shop_digits.name_entry.assemble('sycamore_digits')
    check(len(code)<=0xa00 and image[0x5c1600:0x5c2b00]==image[0x1c1600:0x1c2b00],
          'Occupied menu mirror')
    check(image[0x53b22:0x53b28]==bytes.fromhex('20ba2aa010f5'),'Changed menu reader')
    return [(0x53b22,bytes.fromhex('2200165ceaea')),(field_menu.LAYOUT,layout(image)),
            (0x5c1600,code),(0x5c2000,graphics(image))]


def apply(image):
    b=sycamore.h.join(image,image,edits(image))
    check(r.sha(b)==SHA,"Changed compact Funds image")
    return b


VALUES=(100,0,1,9,10,99,100,999,1000,9999,10000,0,8,5555,4321)


def digits(image,n):
    """Four 16-pixel 2bpp tiles, calculated independently of the shift tables."""
    check(0<=n<=10000,'Invalid wallet')
    result=bytearray(256)
    for place,c in enumerate(reversed(str(n))):
        for x,y in shop_digits.digits_alder.glyph(image,int(c)):
            col=51-10*place+x
            index=64*(col//16)+32*(y//8)+16*((col//8)%2)+2*(y%8)
            result[index]|=128>>(col%8)
    return bytes(result)


def expected(original,image,n,offset):
    """Reconstruct the complete VRAM, including the unused references on exit."""
    if offset<41:
        return original
    out=bytearray(original)
    for y in (5,7,11,15,17,24):
        x=17 if y==24 else 21
        for row in (y,y+1):
            struct.pack_into('<H',out,0x8800+64*row+2*x,0)
    for x,y,tile in [(20,5,0x29c),(20,7,0x29c)]+[(22+i,24,t) for i,t in enumerate((0x29c,*CELLS))]:
        for row in (0,1):
            struct.pack_into('<H',out,0x8800+(y+row)*64+2*x,0x2000+tile+row*2)
    if offset!=210:
        payload=digits(image,n)
        for i,cell in enumerate(CELLS):
            out[cell*16:cell*16+64]=payload[i*64:i*64+64]
    return bytes(out)


def _ink(pair,image,n):
    shots=[]
    for path in pair:
        with Image.open(path) as shot:
            check(shot.size in ((512,224),(512,448)),'Bad menu resolution')
            shots.append(shot.convert('RGB').resize((512,448),Image.Resampling.NEAREST))
    shop_digits.compare_ink(shots,'Funds',pair[1].stem,image,[(432,382,5,n)])


def _same(roots,name):
    a,b=[(p/name).read_bytes() for p in roots]
    check(a==b,f'Changed {name}')


def _verify_mesen(pair,image,*,torch=False,beam_check=None):
    for path,digest in zip(pair,(sycamore.PUNCT,r.sha(image))):
        check((path/'image.sha256').read_text().strip()==digest and
              (path/'initial.srm').read_bytes()==b'\xff'*8192,'Changed Funds input')
    _same(pair,'trace.tsv')
    trace=(pair[0]/'trace.tsv').read_text().splitlines()
    check(len(trace)==len(VALUES)*240+2 and trace[-1].split()==['11459','done','11459'],'Truncated wallet states')
    def table(file):
        return [[s.split() for s in (p/file).read_text().splitlines()] for p in pair]
    old,new=table('beam.tsv')
    check(len(old)==len(new)==6268,'Truncated brightness trace')
    if beam_check is not None:
        beam_check(pair,old,new)
    else:
        for a,b in zip(old,new):
            check(a[:2]==b[:2] and a[3]==b[3],'Changed fade scanline')
    old,new=table('cost.tsv')
    check(len(old)==len(new)==len(VALUES)*7,'Incomplete command reader')
    costs=[]
    for j,(a,b) in enumerate(zip(old,new)):
        check(a[:2]==b[:2] and a[4:6]==b[4:6] and int(b[4])==VALUES[j//7],'Changed Funds call')
        if j%7==6:
            check(b[1]=='C53B64' and b[5:]==['2816','209'],'Changed graphics transfer')
            costs.append((int(b[2])-int(a[2]))*1364+int(b[3])-int(a[3]))
    rooms={(pair[0]/f'{7860+240*i+j}.png').read_bytes()
           for i in range(len(VALUES)) for j in range(202,219)}
    if torch:
        # A further torch pose occurs between samples on the first run.
        # Require a byte-for-byte match to a complete known room picture.
        room=(ROOT/'after/8558.png').read_bytes()
        check(r.sha(room)=='b29ba7e7325675244bf24c3124ad9bb1941c58707e7c820357e5910e9a0c5cfe',
              'Unrecognized field torch')
        rooms.add(room)
    phases=0
    for i,v in enumerate(VALUES):
        start=7860+240*i
        for delta in (36,39,40,41,90,210):
            frame=start+delta
            a,b=[(p/f'{frame}.party').read_bytes() for p in pair]
            check(len(a)==1280 and a==b and struct.unpack_from('<H',b,0x31a)[0]==v,'Changed wallet or party')
            a,b=[(p/f'{frame}.vram').read_bytes() for p in pair]
            check(len(a)==65536 and expected(a,image,v,delta)==b,f'VRAM mismatch at {frame}')
        _ink([p/f'{start+90}.png' for p in pair],image,v)
        control,trial=[(p/f'{start+210}.png').read_bytes() for p in pair]
        if control!=trial:
            old,new=[Image.open(p/f'{start+210}.png').convert('RGB') for p in pair]
            check(trial in rooms and ImageChops.difference(old,new).getbbox()==(85,84,91,91),
                  f'Unknown room frame on exit {i}')
            phases+=1
    return dict(values=VALUES,snapshots=90,room_phases=phases,clocks=costs)


def _verify_saves(root,image):
    for kind in ('slots','load'):
        pair=(CART.parent/'B'/kind,root/'saves'/kind)
        for p,digest in zip(pair,(sycamore.PUNCT,r.sha(image))):
            check((p/'image.sha256').read_text().strip()==digest,'Wrong save source')
        for name in ('core.json','final.srm'):
            _same(pair,name)
        for file in pair[0].glob('*.png'):
            if kind=='slots' and file.stem in ('menu','saved'):
                _ink([p/file.name for p in pair],image,100)
            else:
                _same(pair,file.name)


def replay(root,base,image):
    check(image==apply(base),'Unknown trial')
    root.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(creation_cedar.capture,root/side,cart,0,driver='sycamore_digits.lua')
              for side,cart in [('before',base),('after',image)]]
        jobs.append(pool.submit(laurel_time.multiple,root/'saves',image))
        jobs.extend(pool.submit(item_forest.capture,root,'forest',image,i,follow=True) for i in range(8))
        for job in jobs:
            job.result()


def verify(root,base,image):
    check(image==apply(base),'Unknown trial')
    result=_verify_mesen((root/'before',root/'after'),image)
    _verify_saves(root,image)
    result['forest']=[]
    for i in range(8):
        pair=(CART.parent/f'forest/{i}',root/f'forest/{i}')
        left,right=[forest_outcome.record(path,digest,i) for path,digest in zip(pair,(sycamore.PUNCT,r.sha(image)))]
        check(left==right,f'Changed forest record for {i}')
        result['forest'].append(forest_outcome.compare(left,right,i)['next_delta'])
        for label in item_forest.frames(i,True,None).values():
            if label=='party':
                _ink([p/'party.png' for p in pair],image,100)
            else:
                _same(pair,f'{label}.png')
    return result


def gallery(root):
    """Point to original captures. Magnify a second view of the same pixels in CSS."""
    parts=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Party menu · Funds</title>
<style>
body{max-width:1100px;margin:auto;padding:3vw;background:#101c27;color:#f3f6fb;font:17px/1.5 system-ui}
h1,h2{line-height:1.15}h2{margin:1.6em 0 .55em}header,section{display:grid;grid-template-columns:1fr 1fr;gap:12px}
header{position:sticky;top:0;background:#101c27;padding:.7em 0;z-index:2;color:#abcaff}
header b+ b,a{color:#7ce4c3}img{width:100%;aspect-ratio:8/7;image-rendering:pixelated}
.crop{overflow:hidden;position:relative;aspect-ratio:176/25;background:#091a23}
.crop img{position:absolute;top:-748%;left:-163.63636%;width:290.90909%}
</style><h1>Party menu · Funds</h1>
<p>Katarina opens the menu carrying 100 aurums. The trial keeps the units beside the
currency sign and uses the shop’s 10-pixel spacing. Open any view for the original screenshot.</p>
<header><b>Sycamore · 16 pixels</b><b>Trial · 10 pixels</b></header>''']
    for i,n in enumerate(VALUES):
        title='100 · Ordinary play' if i==0 else f'{n} · Assisted wallet'
        if i==11:
            title+=' after 10000'
        parts.append(f'<h2>{title}</h2><section>')
        for side in ('before','after'):
            src=f'{side}/{7950+i*240}.png'
            picture=f'<img alt="{side}, {n} aurums" src="{src}">'
            parts.append(f'<a href="{src}"><div class="crop">{picture}</div>{picture if i in (0,10) else ""}</a>')
        parts.append('</section>')
    parts.append('<p>Each pair uses the same controller inputs and Mesen frame. Only the wallet amount is supplied on visits 2–15. The last four visits check shorter numbers after the maximum.</p></html>')
    (root/'index.html').write_text('\n'.join(parts))
