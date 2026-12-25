"""Settings menu investigation on the repaired Cinnamon trial."""
from . import cinnamon as c, sequoia_formations as forms
from .remaster import check

r=c.r
ROOT=r.WORK/'cinnamon-menus'
driver=forms.forms.pair.skill.skill.d.names


def source():
    image=(c.FIXED/'test.sfc').read_bytes()
    check(r.sha(image)==c.REPAIR,'Expected corrected Cinnamon')
    return image


def capture(root,image):
    driver.capture(root,image,driver.batteries()['roll4'],driver='cinnamon_settings.lua')


menu=forms.forms.pair.menu
LABELS=(('Settings',4),('Sound',4),('Stereo',4),('Mono',2),
        ('Menu Cursor Speed',12),('Normal',4),('Fast',2))


def packet():
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("""SELECT id,ja,en FROM strings WHERE category='system'
                           AND id IN (730,742,743) ORDER BY id""").fetchall()
    check(rows==[(730,'環境設定','Settings'),(742,'短い','Fast'),(743,'標準','Normal')],'Steam labels')
    data=bytearray(2048)
    at=0
    for text,count in LABELS:
        points=menu.latin.compose(text,menu.batch.FONT)[0]
        x=min(i for i,_ in points)
        width=max(i for i,_ in points)-x+1
        origin=(16*count-width)//2
        data[at:at+64*count:2]=menu.shop_prompts.cell_data(text,count,origin-x+1)
        at+=64*count
    check(at==len(data),'Settings packet length')
    return bytes(data)


def edits(image):
    check(r.sha(image)==c.REPAIR,'Expected corrected Cinnamon')
    check(image[0x5ad000:0x5ae000]==image[0x1ad000:0x1ae000]==r.rom_bytes()[0x1ad000:0x1ae000],
          'Occupied Settings mirror')
    code=menu.name_entry.assemble('cinnamon_settings')
    check(len(code)<1024,'Settings routine too large')
    out=[(0x5ad000,code),(0x5ad400,packet())]
    for p,old,new in [(0x57d3d,'e2202003de','2200d05aea'),(0x57d5f,'e2202003de','2210d05aea'),
                      (0x57d95,'fa','f2'),(0x57e90,'11','12'),(0x57e94,'04','02'),(0x57ea5,'0c','0b'),
                      (0x57ead,'02','04'),(0x57eb1,'2a','22'),
                      (0x57df1,'50','48'),(0x57dfb,'80','78')]:
        data=bytes.fromhex(new)
        check(image[p:p+len(data)]==bytes.fromhex(old),'Settings code changed')
        out.append((p,data))
    return sorted(out)


def apply(image):
    return c.s.redwood.yew.join(image,image,edits(image))


SHA='1568f45e11976b69d468bf2e2ca44f546431d0918e80702f332a9236e27bd4a9'
ROUTES=('restore','keep','later')


def replay(root,base,image):
    for mode in ROUTES:
        for side,rom in [('base',base),('trial',image)]:
            capture(root/mode/side,rom)


def panel(v,fast,mono):
    """Rebuild the tile map, including the formerly occupied edges."""
    def write(row,x,values):
        pos=0xa000+64*row+2*x
        v[pos:pos+2*len(values)]=b''.join(x.to_bytes(2,'little')for x in values)
    for y in (0,1):
        dark=0x2000+2*y
        write(15+y,17,[0x2000,dark+0xea+1024*mono,dark+0xee+1024*mono,0x2000])
        write(18+y,10,[dark+0xf2+4*i for i in range(12)])
        write(21+y,11,[dark+0x122+4*i+1024*(1-fast) for i in range(4)])


def lettering(path,fast,mono):
    from PIL import Image
    with Image.open(path) as image:
        pic=image.convert('RGB')
    check(pic.size==(512,448),'Settings resolution')
    fields=((256,64,False),(256,192,False),(208,240,not mono),(304,240,mono),
            (256,288,False),(208,336,not fast),(304,336,fast))
    for (label,cells),(center,top,blue) in zip(LABELS,fields):
        pts=menu.latin.compose(label,menu.batch.FONT)[0]
        shift=center-(max(x for x,y in pts)+min(x for x,y in pts)+2)//2
        expected={(x+shift,y*2+j+top-2)for x,y in pts for j in (0,1)}
        color=(0,0,255) if blue else (8,8,8)
        actual={(x,y)for x in range(center-8*cells,center+8*cells)
                for y in range(top-2,top+30)if pic.getpixel((x,y))==color}
        check(expected==actual,f'{path} incorrect Bold lettering or color in {label}')
    return 7


def trace(a,b,mode):
    left,right=[r.read_trace(p) for p in (a,b)]
    check(len(left)==len(right) and left[-1]==right[-1]==(3360,'done','3360'),'Incomplete route')
    options={}
    clocks=[]
    widths=[]
    for (f,k,v),(g,j,w) in zip(left,right):
        if k=='settings':
            row=v.split()
            if 1592<=f<1862 or 2132<=f<2410:
                check(row[3] in ('50','80'),'Unexpected cursor')
                row[3]={'50':'48','80':'78'}[row[3]]
            options[f]=tuple(int(x,16)for x in row)
            v=' '.join(row)
        elif k=='beam':
            v,x=v.rsplit(' ',1)
            w,y=w.rsplit(' ',1)
            clocks.append(abs(int(x)-int(y)))
        elif k=='text':
            parts=v.split()
            replacement={'00FA':'00F2','012A':'0122'}
            for i in (3,7):
                parts[i]=replacement.get(parts[i],parts[i])
            v,w=parts[:-2],w.split()[:-2]
            if v[0]=='C57ED7':
                widths.append(int(v[8],16))
        check(f==g and k==j and v==w,f'{mode} unexpected {k} at {f}')
    check(len(options)==2681 and set(widths)=={60} and
          len(widths)=={'restore':10,'keep':4,'later':9}[mode],'Wrong number of redraws')
    check(options[1380][:2]==(0,0) and options[1440][1]==1 and options[1740][0]==1 and
          options[3360][:2]==((1,1) if mode=='keep' else (0,0)),'Settings did not persist')
    return options,dict(states=len(options),redraws=len(widths),beam=len(clocks),
                        max_beam_delta=max(clocks),changed_beam_clocks=sum(i>0 for i in clocks))


def verify(root,base,image):
    original=source()
    check(c.s.redwood.yew.join(base,original,edits(original))==image,'Wrong Settings overlay')
    report={}
    seed=driver.batteries()['roll4']
    art=packet()
    for m in ROUTES:
        a,b=[root/m/s for s in ('base','trial')]
        for p,rom in [(a,base),(b,image)]:
            check((p/'sha256.txt').read_text()==r.sha(rom) and (p/'initial.srm').read_bytes()==
                  seed==(p/'final.srm').read_bytes(),'Settings ROM or save mismatch')
        opts,result=trace(a,b,m)
        screens=labels=0
        for f in [300,*range(720,3361,60)]:
            screens+=1
            check((a/f'{f}.party').read_bytes()==(b/f'{f}.party').read_bytes(),'Changed party')
            v=bytearray((a/f'{f}.vram').read_bytes())
            if f>=720:
                sprites=bytearray((a/f'{f}.video').read_bytes())
                if 1592<=f<1862 or 2132<=f<2402:
                    check(sprites[1]==0xac and sprites[0] in (80,128),'Unexpected hand position')
                    sprites[0]-=8
                check(len(sprites)==1056 and sprites==(b/f'{f}.video').read_bytes(),
                      f'Changed sprites or palette at {f}')
            if 1320<=f<=(2760 if m=='later' else 3000):
                v[0x4ba0:0x53a0]=art
            if m!='later' and f==3060:
                # Field graphics above 5000 have already replaced the second strip.
                v[0x4ba0:0x5000]=art[:0x460]
            if 1320<=f<=2400 or m!='later' and 2640<=f<=2820:
                fast,mono,*_=opts[f]
                panel(v,fast,mono)
                if f in (1380,1440,1620,1740,1800,1920,2280,2700):
                    labels+=lettering(b/f'{f}.png',fast,mono)
            check(len(v)==65536 and v==(b/f'{f}.vram').read_bytes(),f'{m} unexpected VRAM at {f}')
        report[m]=dict(result,snapshots=screens,labels=labels)
    return report


def audit(image):
    """Check installed numeric hooks alongside the reviewed screen IDs."""
    import json
    from . import digits_spruce as ages, shop_digits as shops
    entries=json.loads((r.WORK/'birch-number-review.json').read_text())['entries']
    high={item['id'] for item in entries if item['id'][0] in 'CSEF'}-{'F04-SIZE'}
    waiting={k for k in high if k.startswith('E') or k=='F03-ROW'}
    fixture={'F06-SPECIAL'}
    check(len(entries)==62 and len(high)==42 and len(waiting)==7 and fixture<=high,
          'Changed Birch review')
    # Representative installed readers. Keep the two independent studies out.
    markers={0x590cc:'22602b5c',0x59190:'22902b5c',0x596fb:'2200315c',0x52a12:'2200f55c',
             0x59754:'2200fa5c',0x53b22:'2200165c',0x5e7056:'b042',0x53c04:'2200fb5d',
             0x53c74:'2220fb5d',0x5df756:'2080fb',0x5df8a7:'2000fa',0x5537b:'2210ff5d',
             0x5dfc00:'e22048ad7f3dc903f004c904',0x57f91:'2200f05d',0x58416:'2230f05d',
             0x5df070:'a9502299d63fa9522299d83f286b',0x57c40:'20a8cb',0x56989:'bd47f020a66a60'}
    for p in (0x56bbe,0x56ebd,0x56edf,0x568f4,0x56918):
        markers[p]='640f20a8cb'
    for p,(_,offset) in shops.HOOKS.items():
        markers[p]='22'+offset.to_bytes(2,'little').hex()+'5c'
    for pc,expected in markers.items():
        check(image[pc:pc+len(expected)//2].hex()==expected,f'Numeric hook changed at {pc:06x}')
    check(all(image[p:p+30]==ages.mask(image,n)for n,p in ages.MASKS.items()),'Roster age masks')
    catalog=shops.prices(image)
    check(image[0x5c4000:0x5c6400]==shops.masks(image) and
          image[0x5c6800:0x5c6800+len(catalog)]==catalog,'Shop amounts')
    return dict(compact=sorted(high-waiting-fixture),held=sorted(waiting),
                fixture=sorted(fixture),markers=len(markers))


def gallery(root=ROOT/'strict'):
    import json
    base=source()
    image=apply(base)
    check(r.sha(image)==SHA,'Changed Settings trial')
    report=dict(sha256=SHA,review=audit(image),routes=verify(root,base,image))
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Settings in English</title><style>
body{max-width:1080px;margin:auto;padding:3%;background:#112932;color:#fff6e1;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:22px}
img{width:100%;image-rendering:pixelated}figure{margin:0}strong,a,small{color:#a9e6d2}
h1,h2{font:38px Georgia}h2{margin:1.5em 0 .4em;font-size:30px}p{max-width:78ch}
figcaption{margin:.8em 0}</style>
<main><small>CINNAMON / FIELD MENU</small><h1>Settings in English</h1>
<p>The heading follows Steam. The original game has its own sound and menu cursor options.
Blue marks the current value. Both choices remain visible when the hand moves to the next row.</p>''']
    for mode,f,title in [('restore',1380,'Stereo and Normal'),('restore',1620,'Selecting cursor speed'),
                         ('keep',1740,'Mono and Fast'),('keep',2700,'Reopening Settings'),
                         ('later',2820,'Continuing into Equipment')]:
        page.append(f'<h2>{title}</h2><section>')
        for side,label in [('base','Cinnamon'),('trial','English Settings')]:
            path=f'{mode}/{side}/{f}.png'
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img src="{path}" alt="{title} · {label}"></a></figure>')
        page.append('</section>')
    page.append('''<h2>Hand placement</h2><p>Normal needs more room than the two original Japanese glyphs.
The first layout touched the N. The final layout keeps the hand in the same columns as the sound choices.</p>
<section><figure><figcaption>First test</figcaption><img src="../initial/restore/trial/1620.png" alt="Hand touches Normal"></figure>
<figure><figcaption>Aligned columns</figcaption><img src="restore/trial/1620.png" alt="Hand beside Normal"></figure></section>
<p><a href="results.json">Checks and number review</a></p></main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
