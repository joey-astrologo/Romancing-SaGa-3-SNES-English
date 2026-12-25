"""Investigate forge-only messages separately from the verified Shop overlay."""
from . import nutmeg_shop as joined
from .remaster import check
r,shop=joined.r,joined.shop
ROOT=r.WORK/'nutmeg-labels'
driver=joined.settings.driver


def base():
    cart=joined.images()[2]
    check(r.sha(cart)==joined.SHA,'Expected Nutmeg + shop')
    return cart


def capture(root,cart):
    for mode in ('ready','empty'):
        driver.capture(root/mode,cart,driver.batteries()['roll4'],driver='nutmeg_forge.lua')


def packets():
    loc=shop.shop.shop_prompts
    def art(text,cells,center):
        shift=center-(loc.batch.width(text)-2)//2
        data=bytearray(cells*64)
        data[::2]=loc.cell_data(text,cells,shift)
        return bytes(data)
    return art('required.',3,23),art('Preparing',4,32)+art('stock.',5,32)


def edits(image,*,proposal=True):
    check(r.sha(image)==joined.SHA,'Forge parent')
    check(image[0x5ae600:0x5af000]==image[0x1ae600:0x1af000]==r.rom_bytes()[0x1ae600:0x1af000],
          'Forge storage changed')
    code=shop.shop.name_entry.assemble('nutmeg_forge')
    need,empty=packets()
    check(len(code)<=256 and len(need)==192 and len(empty)==576,'Forge storage size')
    out=[(0x5b214,bytes.fromhex('2200e65aea')),(0x5ae600,code if proposal else code[:64]),(0x5ae700,need)]
    if proposal:
        out.extend([(0x5a8af,bytes.fromhex('2240e65aea')),(0x5ae800,empty)])
    return sorted(out)


def apply(image,*,proposal=True):
    return joined.nutmeg.s.redwood.yew.join(image,image,edits(image,proposal=proposal))


SHA='a811cdbef58d018ed194c17165608144b0062d24e2f19449838cd41ec1cab2da'
REQUIRED='578eb351eec3b36bd460222fb18e973d005411a2e8a8551a97d638461f1813d3'
MODES=('ready','empty')
SCENES={'ready':(405,855,1035,1185,1335,1485,1635,1785,1935,2085,2235,2385),
        'empty':(405,855,1035,1185,1335,1485,1635,1785)}
VISIBLE={'ready':(1035,1335,1635,1935),'empty':(1035,1335)}


def source(image):
    from contextlib import closing
    import sqlite3,unicodedata,csv
    def plain(s):
        return ''.join(unicodedata.normalize('NFKC',s or '').split())
    def decode(data):
        out=''
        while data:
            n=1+(data[0]<0x50)
            out+=glyphs[data[:n].hex().upper()]
            data=data[n:]
        return out
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        glyphs=dict(db.execute('SELECT code,glyph FROM glyphs'))
        need=decode(image[0x3dfce9:0x3dfcee])
        empty=decode(image[0x3dfd1d:0x3dfd28])
        check(need=='が必要' and empty=='ただいま準備中です','Forge glyphs')
        system=db.execute("SELECT ja,en FROM strings WHERE category='system' AND id=807").fetchone()
        check(system==(need+'です。','required.'),'Steam system 807')
        rows=[row[0]for row in db.execute("SELECT ja FROM strings")]
        messages=[row[0]for row in db.execute("SELECT ja FROM messages")]
        assets=dict(db.execute('SELECT name,content FROM assets'))
        missing=all('準備中' not in plain(s) and 'ただいま準備' not in plain(s) for s in
                    rows+messages+list(assets.values()))
        check(missing,'Review new empty-catalog match')
        catalog=next(row for row in csv.reader(assets['breath_shop_item'].splitlines()) if row[0]=='33')
        forge=tuple(0xff if c=='0' else int(c)-1 for c in catalog[2:22:2])
        check(catalog[1]=='武器屋０' and bytes(forge)==image[0x3e9908:0x3e9912] and
              image[0x3e9dda:0x3e9dde]==bytes.fromhex('0cff0b28'),'Wrong forge catalog')
        items=db.execute("""SELECT slot,archive_en,unity_en FROM slots WHERE category='items'
                            AND slot IN (11,12) ORDER BY slot""").fetchall()
        check(items==[(11,'Crescent Blade','Crescent Blade'),(12,'Falchion','Falchion')],'Item sources')
    return dict(sfc=[need,empty],system_807=system,strings=len(rows),messages=len(messages),
                assets=len(assets),empty_match=False,catalog=catalog[1],steam_catalog=33,sfc_catalog=32)


def replay(root):
    a=base()
    for side,cart in [('control',a),('trial',apply(a)),('required',apply(a,proposal=False))]:
        capture(root/side,cart)


def picture(left,right,mode,f,changed):
    from PIL import Image, ImageChops
    loc=shop.shop.shop_prompts
    a,b=[Image.open(p/f'{f}.png').convert('RGB') for p in (left,right)]
    diff=ImageChops.difference(a,b)
    if changed and f in VISIBLE[mode]:
        labels=([('required.',64,174,23,48)] if mode=='ready' else
                [('Preparing',336,126,32,64),('stock.',336,158,32,80)])
        for text,x,y,center,width in labels:
            ink,w=loc.latin.compose(text,loc.batch.FONT)
            shift=center-(w-2)//2
            expected={(x+i+shift-1,y+j*2+k) for i,j in ink for k in (0,1)}
            actual={(i,j)for i in range(x,x+width)for j in range(y,y+32)
                    if b.getpixel((i,j))==(8,8,8)}
            check(expected==actual,f'{mode} {f} wrong lettering')
            for i in range(x,x+width):
                for j in range(y,y+32):
                    if (i,j) in actual or a.getpixel((i,j))==(8,8,8):
                        diff.putpixel((i,j),(0,0,0))
    check(diff.getbbox() is None,f'{mode} {f} changed outside the prompt')


def snapshot(left,right,mode,f,changed,*,initial=False):
    name='initial' if initial else 'vram'
    expected=bytearray((left/f'{f}.{name}').read_bytes())
    active=(964<=f<=(2085 if mode=='ready' else 1485))
    if changed and active:
        data=packets()[mode=='empty']
        p=0x6620 if mode=='ready' else 0x6bc0
        expected[p:p+len(data)]=data
    check(len(expected)==65536 and expected==(right/f'{f}.{name}').read_bytes(),
          f'{mode} {f} unexpected VRAM')
    suffix='oam' if initial else 'video'
    v=(left/f'{f}.{suffix}').read_bytes()
    check(len(v)==1056 and v==(right/f'{f}.{suffix}').read_bytes(),'Sprite or palette change')
    if initial:
        return
    party=(left/f'{f}.party').read_bytes()
    check(len(party)==1536 and party==(right/f'{f}.party').read_bytes(),'Party difference')
    if f>=855:
        done=mode=='ready' and f>=1935
        check(int.from_bytes(party[0x31a:0x31c],'little')==(3000 if done else 5000)
              and party[0x32a:0x32c]==bytes([11,3-done])
              and party[0x330:0x332]==bytes([12 if mode=='ready' and f>=1485 else 255,int(done)]),
              'Wrong payment, material or output')
    if f<=(2085 if mode=='ready' else 1485):
        picture(left,right,mode,f,changed)


def trace(left,right,mode):
    a,b=[r.read_trace(p)for p in (left,right)]
    additions=[f for f,k,v in b if k=='queue' and v=='39FF 0200 3310 00C0']
    expected=[963,1263,1564,1866] if mode=='ready' else []
    check(additions==expected,'Extra or missing forge DMA')
    b=[row for row in b if not (row[1]=='queue' and row[0] in additions)]
    finish=SCENES[mode][-1]
    check(len(a)==len(b) and a[-1]==(finish,'done',str(finish)),'Incomplete forge replay')
    states=[]
    beam=[]
    addresses=('C5B214','C5A893')
    calls=[f for f,k,v in a if k=='call' and v[:6] in addresses]
    check(calls==([962,1262,1563,1865] if mode=='ready' else [962,1262]),'Wrong prompt path')
    for (f,k,v),(g,j,w) in zip(a,b):
        if k=='beam':
            v,line,h=map(int,v.split())
            w,new,h2=map(int,w.split())
            dt=1364*(new-line)+h2-h
            if f in additions and v==15:
                check((line,new)==(231,232) and 2320<=dt<=2360,'Late material transfer')
                beam.append(dt)
            else:
                check(new==line and abs(dt)<=12,'Unexpected brightness timing')
        elif k=='end' and f in additions:
            check(v=='230' and w=='232','Unexpected material upload end')
            v=w
        elif k=='state':
            states.append(f)
        check(f==g and k==j and v==w,f'{mode} changed {k} at {f}')
    check(len(beam)==len(additions) and states==list(range(720,finish+1)),'Timing observation gap')
    return dict(states=len(states),prompts=len(calls),extra_dma=len(beam),
                extra_clocks=max(beam,default=0),snapshots=len(SCENES[mode]),transient=11)


def verify(root=ROOT/'final'):
    original=base()
    report=dict(base=joined.SHA,source=source(original),trial=SHA,required=REQUIRED)
    for side,rom,digest in [('trial',apply(original),SHA),('required',apply(original,proposal=False),REQUIRED)]:
        check(r.sha(rom)==digest,'Forge digest')
        report[side+'_routes']={}
        for mode in MODES:
            left,right=root/'control'/mode,root/side/mode
            for path,sha in ((left,joined.SHA),(right,digest)):
                check((path/'sha256.txt').read_text()==sha and
                      (path/'initial.srm').read_bytes()==driver.batteries()['roll4'],'Wrong replay')
            result=trace(left,right,mode)
            changed=mode=='ready' or side=='trial'
            for f in range(958,969):
                snapshot(left,right,mode,f,changed,initial=True)
            for f in SCENES[mode]:
                snapshot(left,right,mode,f,changed)
            report[side+'_routes'][mode]=result
    return report


def gallery(root=ROOT/'final'):
    import json
    data=verify(root)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Forge messages</title><style>
body{max-width:1080px;margin:auto;padding:3%;background:#10283c;color:#fff6e1;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:24px}
img{width:100%;image-rendering:pixelated}figure{margin:0}a,small{color:#a9e6d2}
h1,h2{font:38px Georgia}h2{margin:1.4em 0 .4em;font-size:28px}p{max-width:80ch}
figcaption{margin:.6em 0}</style>
<main><small>PRIVATE STUDY / NUTMEG</small><h1>Forge messages</h1>
<p>Both visits use the same weapon shop. The test sets the forge unlock flag, funds and bag contents at entry.
The game decides whether to list a Falchion. Controller inputs handle everything after entry.</p>''']
    for mode,f,side,title,desc in [
        ('empty',1035,'trial','Empty forge · proposed wording',
         'The original says ただいま準備中です, roughly “We’re getting ready.” It appears when Buy has no unlocked weapons. '
         'The trial uses “Preparing stock.” No matching line surfaced in the local Steam text.'),
        ('ready',1035,'required','Falchion · Steam wording',
         'The required material is a Crescent Blade. Steam system 807 gives “required.” '
         'The 3 at the right counts blades already owned.'),
        ('ready',1485,'trial','Checking the price',
         'A quote for one Falchion costs 2,000 aurums. Canceling leaves the money and blades untouched.'),
        ('ready',1935,'trial','After buying one',
         'The game consumes one blade, leaves two and deducts 2,000 aurums from 5,000.')]:
        page.append(f'<h2>{title}</h2><p>{desc}</p><section>')
        label='Proposal · Preparing stock.' if mode=='empty' else 'Steam · required.'
        for key,text in [('control','Nutmeg + compact shop digits'),(side,label)]:
            path=f'{key}/{mode}/{f}.png'
            page.append(f'<figure><figcaption>{text}</figcaption><a href="{path}"><img src="{path}" alt="{title} · {text}"></a></figure>')
        page.append('</section>')
    page.append('''<p><a href="required/empty/1035.png">Steam-only version with the original empty line</a>
 · <a href="results.json">Sources and checks</a></p></main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    return data
