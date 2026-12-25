"""Compact field-shop stat preview."""
from . import cinnamon_menus as menus, shop_digits as shop
from .remaster import check

r=shop.r
ROOT=r.WORK/'cinnamon-shop'


def capture(path,image):
    menus.driver.capture(path,image,menus.driver.batteries()['roll4'],driver='cinnamon_shop.lua')


def references(image):
    """Detect new direct references into the reserved expansion window."""
    import re
    pattern=b'['+re.escape(bytes.fromhex('225c8f9fafbf'))+b'].[\xe0-\xef]\x5a'
    return [(m.start(),m.group())for m in re.finditer(pattern,image,re.S)]


def edits(image):
    layout(image)
    check(len(image)==8<<20 and references(image)==references(r.rom_bytes()*2),
          'New direct reference into shop storage')
    check(image[0x5ae000:0x5af000]==image[0x1ae000:0x1af000]==r.rom_bytes()[0x1ae000:0x1af000],
          'Shop storage occupied')
    check(image[0x52e7f]==0x6b,'Missing wait return')
    code=shop.name_entry.assemble('cinnamon_shop')
    check(len(code)<4096,'Shop routine too large')
    out=[(0x5ae000,code)]
    for p,old,new in [(0x56bc3,'2055f9a00000','2200e05aeaea'),(0x56d97,'2055f9a918','2240e05aea'),
                      (0x56ee4,'2055f9a20000','2220e05aeaea')]:
        data=bytes.fromhex(new)
        check(image[p:p+len(data)]==bytes.fromhex(old),'Shop wait changed')
        out.append((p,data))
    return sorted(out)


def apply(image):
    return menus.c.s.redwood.yew.join(image,image,edits(image))

SHA='4ad6e41413244cee8525a662c5b70cd2d46f79a1fc96c3baf9dc3dc4c5fc4876'
ROUTES=('scan','sale','shields')
BAG=(0,17,106,147,167,172,194,64)
SHIELDS=(80,86,87,88,94,95,96,64)


def layout(image):
    """Bound the native detail graphics before the new two-row scratch tiles."""
    check(r.sha(image[0x56a48:0x5713d])=='26cc0fad0572007e2b99059de3f2fc367357146337d2cf1a387a9cd99e81df25'
          and r.sha(image[0x3e0000:0x3e0600])=='a06852722e298ac3412787f2e7f1c15047e7be47a77840158c2511dc2cd6c5bc',
          'Changed detail packets or equipment')
    # A weapon redraws two 10-cell skill names. Shields write 12 cells.
    # Armor with native help bypasses the icon loop. On the icon path
    # there are two rows of modifiers, then a variable strip for flags.
    counts=[]
    for item in range(96,224):
        start=0x3e0180+9*(item-96)
        data=image[start:start+9]
        if data[8]&128:
            continue
        total=sum(bool(value&7)+bin(value>>4).count('1') for value in (data[1],data[3]))
        total+=sum(width for i,width in enumerate(image[0x56a50:0x56a58]) if data[4]&(128>>i))
        counts.append(total)
    limit=0x2be+4*max(20,12,max(counts))
    check(limit<=0x310 and image[0x5c4000:0x5c6400]==shop.masks(image),'Overlapping graphics')
    return dict(armor_cells=max(counts),detail_end=limit,first_digit=0x310,quote=0x320)


def replay(root,base,image):
    for mode in ROUTES:
        for side,cart in [('control',base),('trial',image)]:
            capture(root/mode/side,cart)


def fields(cart,item):
    """(row, right pixel, value) for a vanilla item identifier."""
    if item<8:
        return ()
    if item<80:
        return ((0,128,cart[0x3e0001+4*item]&127),)
    if item<96:
        n,v=cart[0x3e0001+4*item:0x3e0003+4*item]
        return (((0,112,n&127),) if v&128 else ())+((1,112,v&127),)
    check(item<224,'Unexpected alias')
    at=0x3e0180+9*(item-96)
    return tuple((i,128,cart[at+2*i]&127) for i in (0,1))


def glyphs(cart,n):
    payload=bytearray(128)
    for i,c in enumerate(reversed(str(n))):
        for x,y in shop.digits_alder.glyph(cart,int(c)):
            x+=19-10*i
            payload[64*(x//16)+32*(y//8)+16*((x//8)%2)+2*(y%8)]|=128>>(x%8)
    return payload


def paint(vram,cart,rows,sell):
    for index,(row,edge,n) in enumerate(rows):
        tile=0x310+8*index
        at=0x4000+tile*16
        vram[at:at+128]=glyphs(cart,n)
        for col in range(2):
            for line in (0,1):
                p=(0xad00 if sell else 0xb500)+128*row+64*line+2*(edge//16-2+col)
                digit=(n//10 if col==0 else n%10)
                old=0x2000 if not col and n<10 else 0x2002+4*digit+2*line
                check(vram[p:p+2]==old.to_bytes(2,'little'),f'Unexpected native {n} at {p:x}')
                vram[p:p+2]=(0x2000+tile+4*col+2*line).to_bytes(2,'little')


def screens(mode,cart):
    sale=mode=='sale'
    bag=SHIELDS if mode=='shields' else BAG
    frames=[405,855,1035]
    if sale:
        frames.extend(range(1185,3136,150))
    else:
        frames.extend(range(1140,1981,105))
        frames.extend((2115,2235))
        frames.extend(range(2355,2986,105))
        frames.extend((3105,3225))
    frames.extend((3375,3465,3555,3645,3735,3855,3975,4095,4215,4380))
    for f in frames:
        sell=f>=(2235 if sale else 2355)
        item=None
        if sale:
            if 1035<=f<=1785:
                item=9
            elif 2235<=f<=3135:
                item=bag[min((f-2235)//150,2)]
        elif 1035<=f<=1980:
            item=cart[0x3e97dc+(f-1035)//105]
        elif 2355<=f<=3225:
            item=bag[min((f-2355)//105,6)]
        yield f,sell,fields(cart,item) if item is not None else ()


def wallet(mode,frame,party):
    if frame<855:
        return
    value=int.from_bytes(party[0x31a:0x31c],'little')
    bought=mode=='sale' and frame>=1785
    sold=mode=='sale' and frame>=2835
    check(value==2100-600*bought+4999*sold,'Shop funds')
    bag=SHIELDS if mode=='shields' else BAG
    for i,item in enumerate(bag):
        count=i+3-(i==2 and sold)
        check(party[0x32a+2*i:0x32c+2*i]==bytes([item,count]),'Shop quantity')
    if bought:
        check(party[0x33a:0x33c]==bytes([9,1]),'Missing Broadsword')


def ink(mode,frame,cart,pics,rows):
    """Undo only the blue help strip's even-pixel SNES color math."""
    boxes=[(edge,318+32*row,2,n) for row,edge,n in rows]
    for pic in pics:
        for edge,top,_,n in boxes:
            for y in range(top,top+32):
                prior=pic.getpixel((edge-33,y))[0]==8
                for x in range(edge-32,edge):
                    color=pic.getpixel((x,y))
                    dark=color[0]==8
                    odd=x%2
                    if dark:
                        expect=(8,8,8 if prior or odd else 132)
                        plain=(8,8,8)
                    else:
                        tint={(181,173):148,(156,148):140,(214,214):181}.get(color[:2])
                        check(tint is not None,'Unexpected backdrop')
                        expect=(*color[:2],255 if odd or not prior else tint)
                        plain=(*color[:2],255)
                    check(color==expect,f'{mode} {frame} color at {x},{y} for {n}: {color}')
                    pic.putpixel((x,y),plain)
                    prior=dark
    return shop.compare_ink(pics,mode,frame,cart,boxes)


def trace(a,b,mode):
    x,y=[r.read_trace(path) for path in (a,b)]
    extra=[(f,int(v.split()[1],16)) for f,k,v in y if k=='upload' and v.startswith('3880 ')]
    y=[row for row in y if not (row[1]=='upload' and row[2].startswith('3880 '))]
    check(len(x)==len(y) and x[-1]==(4380,'done','4380'),'Incomplete shop capture')
    uploads=dict(extra)
    expected={}
    count=0
    beams=[]
    end=[]
    for (f,k,v),(g,j,w) in zip(x,y):
        if k=='draw':
            left,right=v.split(),w.split()
            if left[0] in ('C56BC0','C56D29','C56D94','C56EBF','C56EE1') and left[4]=='0208':
                expected[f+1]=expected.get(f+1,0)+128
            if left[12:14]!=right[12:14]:
                check(left[12].endswith('FF') and right[12]=='38FF' and
                      right[13] in ('0080','0100'),'Unexpected secondary packet')
                left[12:14]=right[12:14]
            v,w=left,right
        elif k=='beam':
            v,line,h=map(int,v.split())
            w,line2,h2=map(int,w.split())
            delta=(line2-line)*1364+h2-h
            if f in uploads and v==15:
                check(225<=line<=line2<=243 and abs(delta-8*uploads[f]-760)<96,'Late shop DMA')
                beams.append(delta)
            else:
                check(line2==line and abs(delta)<=24,'Changed nonpreview display timing')
        elif k=='end':
            before,after=int(v),int(w)
            check(225<=before<=261 and 225<=after<=261,'Late upload')
            if f in uploads:
                check(after<=242 and 0<after-before<=2,'Unexpected DMA duration')
                v=w
            end.append(after)
        elif k=='state':
            count+=1
        check(f==g and k==j and v==w,f'{mode} changed {k} at {f}')
    check(expected==uploads and len(expected)==len(extra)==len(beams)==
          {'scan':15,'sale':6,'shields':16}[mode] and count==3661,'Missing shop uploads')
    check([(f,v)for f,k,v in x if k=='menu']==[(797,'0'),(3317,'0')],'Shop or return menu missing')
    return dict(states=count,uploads=len(extra),last_line=max(end),extra_clocks=max(beams))


def verify(root,base,image,*,source=None):
    from PIL import Image
    # Clove shares the unused tail of the shop bank with the forge. Derive
    # the patch on the clean parent and check every target byte on the control.
    parent=base if source is None else source
    check(menus.c.s.redwood.yew.join(base,parent,edits(parent))==image,'Changed shop overlay')
    report={}
    for mode in ROUTES:
        a,b=[root/mode/s for s in ('control','trial')]
        for side,rom in ((a,base),(b,image)):
            check((side/'sha256.txt').read_text()==r.sha(rom) and
                  (side/'initial.srm').read_bytes()==menus.driver.batteries()['roll4'],'Wrong replay')
        result=trace(a,b,mode)
        scratch=None
        count=labels=0
        for frame,sell,rows in screens(mode,base):
            def data(folder,suffix):
                return (folder/f'{frame}.{suffix}').read_bytes()
            party=data(a,'party')
            check(len(party)==1280 and party==data(b,'party'),'Changed party')
            check(len(data(a,'video'))==1056 and data(a,'video')==data(b,'video'),'Changed sprites or CGRAM')
            wallet(mode,frame,party)
            v=bytearray(data(a,'vram'))
            if frame==(2235 if mode=='sale' else 1980):
                scratch=None  # Native Balm help reuses these tiles.
            if scratch:
                v[0x7100:0x7200]=scratch
            if rows:
                paint(v,base,rows,sell)
                scratch=v[0x7100:0x7200]
            check(len(v)==65536 and v==data(b,'vram'),f'{mode} unexpected VRAM at {frame}')
            if 855<=frame<=(2835 if mode=='sale' else 2985):
                pics=[Image.open(p/f'{frame}.png').convert('RGB')for p in (a,b)]
                labels+=ink(mode,frame,image,pics,rows)
            count+=1
        report[mode]=dict(result,scenes=count,fields=labels)
    return report


def gallery(root=ROOT/'recheck',base=None,image=None,*,source=None,label='Cinnamon'):
    import json
    from PIL import Image
    if base is None:
        base=menus.source()
    if image is None:
        image=apply(base)
    report=dict(control=r.sha(base),trial=r.sha(image),layout=layout(base),routes=verify(root,base,image,source=source))
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shop equipment preview</title><style>
body{max-width:1060px;margin:auto;padding:3%;background:#142536;color:#fff6e1;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:18px}
img{width:100%;image-rendering:pixelated}figure{margin:0}a,small{color:#a9e6d2}
h1,h2{font:38px Georgia}h2{margin:1.4em 0 .4em;font-size:28px}p{max-width:76ch}
figcaption{margin:.6em 0}</style>
<main><small>PRIVATE COMPARISON / CINNAMON</small><h1>Shop equipment preview</h1>
<p>The tens digit moves six pixels toward the units digit. The value ends at the same column.
The shield keeps room for its percent sign. Each crop links to its complete emulator frame.</p>''']
    for route,f,title in [('scan',1455,'Buy · weapon attack 28'),('scan',1560,'Buy · defense 14 and 6'),
                          ('scan',1875,'Buy · shield defense 10 and evade 40%'),
                          ('scan',2775,'Sell · defense 32 and 20'),
                          ('shields',2880,'Sell · no defense value and 99% evade'),
                          ('sale',1335,'Quantity of two before cancellation'),
                          ('sale',2685,'Selling a Dragon Scale Coat'),
                          ('sale',2835,'After the sale · 6,499'),
                          ('sale',3975,'Inventory after leaving the shop')]:
        page.append(f'<h2>{title}</h2><section>')
        for side,label in [('control','Cinnamon · 16 px'),('trial','Compact · 10 px')]:
            src=path=f'{route}/{side}/{f}.png'
            if route!='sale':
                src=f'{route}/{side}/{f}-detail.png'
                with Image.open(root/path) as pic:
                    pic.crop((0,304,240,416)).save(root/src)
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img src="{src}" alt="{title} · {label}"></a></figure>')
        page.append('</section>')
    page.append('''<p>The replay loads a two-person save, opens catalog 2 through the menu dispatcher,
and supplies the bag contents. Controller input handles the purchases, cancellation, sale and return to Inventory.
The three paired routes check 60 visible stat fields, 93 snapshots and 10,983 matching gameplay states.
The extra transfers finish by scanline 242. <a href="results.json">Verification details</a></p></main></html>''')
    (root/'index.html').write_text(''.join(page).replace('CINNAMON',label.upper()).replace('Cinnamon ·', 'Control ·'))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
