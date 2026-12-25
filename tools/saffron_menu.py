"""Anise Equipment totals, item previews and counts. Keep signed changes intact."""
from concurrent.futures import ThreadPoolExecutor
import json
import re
from . import anise, anise_menu as menu, chestnut_equipment as gear, cinnamon_shop as shop
from .remaster import check

r=menu.r
ROOT=r.WORK/'saffron-menu'
MODES=(*gear.MODES,'shoulder')
START=0x65d000


def base():
    image=menu.apply(anise.read('no-roster'),clean=True)
    check(r.sha(image)==menu.CLEAN,'Expected the guarded Anise build')
    return image


def edits(image):
    check(len(image)==8<<20 and image[START:START+0xcc0]==image[0x25d000:0x25dcc0]==
          r.rom_bytes()[0x25d000:0x25dcc0],'Equipment bank occupied')
    check(not re.search(rb'[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf].[\xd0-\xdc]\x65',image,re.S),
          'New direct Equipment reference')
    for a,b,digest in (
        (0x56714,0x56970,'4b276e6d9365b29c8bc401822b34d168f627a743050973fadbe2ecb37e0e3ae2'),
        (0x5cba8,0x5cc4d,'6a4bce0de7a8ee8fb0118586cc7a9859d4377caea8ca101b6e03bab8a80835f9'),
        (0x56a48,0x5713d,'a7a8e390ff0624a63061bcfd5dfc4a42c20df1424bb5f0af161656a07dd66010')):
        check(r.sha(image[a:b])==digest,'Changed numeric or preview routine')
    code=bytearray(gear.name_entry.assemble('chestnut_equipment'))
    atlas=gear.ash_digits.atlas(image)
    restored=gear.restore(image)
    check(r.sha(code)=='d3e5ac10a00dc310d824df33982481292b0dd7b36b98bf30831a24cafbcfa49e'
          and r.sha(restored)=='ca482947b1c63d47dc0a800d73612b42fbde7edd8a5a26e277c6d0e4652aa30f' and atlas==image[0x5db6c0:0x5dbb80]
          and image[0x52e7f]==0x6b and image[0x5df8ec:0x5df8f8]==bytes.fromhex('4bf4f6f8f47e2e5ca8cbc560'),
          'Different atlas or packet builder')
    # The old 5D:D000 reader location now holds the Pidona inn and ferry.
    # Move the complete unsigned layer together with its local C5:CBA8 call.
    code[2:4]=bytes.fromhex('00d8')
    code[0x40]=0x65
    for offset in (0xc4,0xd3):
        code[offset:offset+2]=bytes.fromhex('80d1')
    render=gear.name_entry.assemble('saffron_menu')
    check(render[:12]==bytes.fromhex('4bf48ad1f47e2e5ca8cbc560') and len(render)<=128,
          'Changed formatter return or shield cache overflow')
    code[0x12e]=0x61  # BNE at D12D branches from D12F to D190.
    chunks=[(START,bytes(code)),(START+0x180,render),(START+0x200,restored),(START+0x800,atlas)]
    for p,before,after in (
        (0x56989,'bd47f020a66a60','5c00d165eaeaea'),
        (0x5593c,'a954858d','2200d065'),
        (0x55c10,'20e569201c3d','2210d065eaea'),
        (0x5591a,'201467a904','2260d065ea'),
        *((q,'8610201467','2266d065ea') for q in (0x55ad4,0x55b56,0x55bee)),
        *((q,'640f20a8cb','22a0d065ea') for q in (0x56bbe,0x56d27,0x56d92,0x56ebd,0x56edf)),
        (0x5e0029,'5cd963c5','5ca6d065')):
        check(image[p:p+len(before)//2]==bytes.fromhex(before),f'Changed hook {p:06X}')
        chunks.append((p,bytes.fromhex(after)))
    return sorted(chunks)


def apply(image):
    return gear.yew.join(image,image,edits(image))


def capture(folder,image):
    folder.parent.mkdir(parents=True,exist_ok=True)
    if 'shop' in folder.parts:
        menu.h.capture(folder,image,menu.seeds()[37],driver='saffron_menu.lua')
    else:
        gear.creation_cedar.capture(folder,image,0,driver='saffron_menu.lua')


SHA='db140a8ebf8959259c8de9cf293ce5f61a08e3d9f1d2190b50865ecc3d894355'
SHIELDS=('guard','last')
ROUTES=MODES+SHIELDS
SLOTS=((8,22),(8,24),(22,21),(22,23),(21,21),(21,23),*((29,i)for i in range(3,18,2)))


def video(before,image):
    check(len(before)==65536 and before[0x4320:0x47e0]==gear.restore(image),'Changed heading atlas')
    shifted=bytearray(before)
    shifted[0x4320:0x47e0]=gear.ash_digits.atlas(image)
    refs={}
    for x,y in SLOTS:
        start=0xa800+64*y+2*x
        if x in (21,22) and before[start-2:start]!=bytes.fromhex('2a20'):
            continue
        if before[start+2] not in range(2,39,4) or before[start+3]!=0x20:
            continue
        for col,delta in [(0,0x2c),(1,0x54)]:
            p=start+col*2
            if not col and before[p:p+2]==b'\0 ':
                continue
            tile=before[p]
            check(tile in range(2,39,4) and before[p+64]==tile+2 and
                  before[p+1]==before[p+65]==0x20,'Invalid stock number')
            shifted[p]+=delta
            shifted[p+64]+=delta
            refs[x+col,y]=(tile,tile+delta)
    return bytes(shifted),refs


def pixels(left,right,frame,refs):
    from PIL import Image
    sources=[(p/f'{frame}.vram').read_bytes()for p in (left,right)]
    inks=[]
    for (x,y),numbers in refs.items():
        old,new=[gear._mask(src,x,y,num)for src,num in zip(sources,numbers)]
        shift=(5 if numbers[1]-numbers[0]==0x2c else -1)-int(numbers[0]==30)
        check({(i+shift,j)for i,j in old}==new,'Unexpected digit movement')
        inks.append((old,new,21<=x<=23))
    colors={(8,8,8),(8,8,132)}
    def match(a,b):
        for old,new,tint in inks:
            if any(a.getpixel(p) not in colors for p in old) or any(b.getpixel(p) not in colors for p in new):
                return False
            if any(b.getpixel(p)in colors for p in old-new)or any(a.getpixel(p)in colors for p in new-old):
                return False
            for p in old|new:
                a.putpixel(p,b.getpixel(p))
            if tint:
                for x,y in old^new:
                    p=(x+1,y)
                    if not x%2 or p in old|new:
                        continue
                    clear,blue=(a.getpixel(p),b.getpixel(p))if (x,y)in old else (b.getpixel(p),a.getpixel(p))
                    level=min(31,(clear[2]>>3)+15)
                    if blue!=(*clear[:2],(level<<3)|(level>>2)):
                        return False
                    a.putpixel(p,b.getpixel(p))
        return a.tobytes()==b.tobytes()
    variants=(0,-1,1,-2,2)
    for j in variants:
        target=right/f'{frame+j}.png'
        if not target.exists():
            continue
        b=Image.open(target).convert('RGB')
        choices=variants
        if frame==8040 and left.parent.name=='shoulder':
            choices=sorted(range(-12,13),key=abs)
        if 'phase' in left.parts and frame in (8640,9150):
            choices=sorted(range(-6,7),key=abs)
        for i in choices:
            original=left/f'{frame+i}.png'
            if not original.exists():
                continue
            a=Image.open(original).convert('RGB')
            if a.size==b.size and match(a,b):
                return frame+i,frame+j
    raise ValueError(f'Unexpected field pixels at {right}/{frame}')



def sources():
    from contextlib import closing
    import sqlite3
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        names=db.execute("""SELECT slot,decoded,unity_ja,archive_en,unity_en FROM slots
                         WHERE category='items' AND slot in (80,81,87,95,169) ORDER BY slot""").fetchall()
    labels={n:word for n,decoded,ja,en,word in names if decoded==ja and en==word}
    check(labels=={80:'Small Shield',81:'Great Shield',87:"Archfiend's Shield",
                   95:'Wondrous Bangle',169:'Silk Shirt'},'Changed Steam names')
    return labels


def cases(mode):
    end=10620 if mode=='bag' else 9420
    samples=set(range(7950,end+1,30))|set(range(7980,7997))
    frames=samples|set(range(8068,8095))|set(range(8789,8821))
    shots=(8040,8100,8160,8220,8280,8340,8400,8550,8640,8760,8880,9000,9150,9270,9420)
    if mode=='bag':
        shots=(8040,8130,8430,8520,8880,9150,9600,9900,10110,10200,10440,10620)
    elif mode=='shoulder':
        frames.update(f for i in range(8130,8610,60)for f in range(i,i+25))
        shots=(8040,8100,*range(8160,8640,60),8760,8880,9150,9420)
    return sorted(samples),sorted(frames),shots


def draw_check(path,mode,control):
    old,new=(r.read_trace(path/k) for k in ('control','trial'))
    check(all(k not in ('source','complete','unknown')for _,k,_ in old),'Occupied Equipment bank')
    frames=[f for f,v in gear._draw(old,'C5593C')]+[8792] if mode!='bag' else []
    sources=[(f,'65D800 65D041'if f!=8792 else '65D200 65D041')for f in frames]
    check([(f,v)for f,k,v in new if k=='source']==sources and
          [(f,int(v))for f,k,v in new if k=='complete']==[(f,1216*i)for i,f in enumerate(frames,1)]
          and all(k!='unknown' for _,k,_ in new),'Unexpected atlas transfer')
    def number(frame,at):
        v=(path/'control'/f'{frame}.vram').read_bytes()
        return int(gear.ash_digits._attribute(v[at:at+4]+v[at+64:at+68])[0])

    if mode in SHIELDS:
        for frame,slot in ((8100,80),(8220,87),(8280,81),(8340,95)):
            for row,edge,value in shop.fields(control,slot):
                check(edge==112 and number(frame,0xad6a+128*row)==value,'Wrong shield value')
            v=(path/'control'/f'{frame}.vram').read_bytes()
            check((v[0xad6a:0xad6e]==bytes.fromhex('d423d823'))==(slot in (87,95))
                  and v[0xadee:0xadf0]==bytes.fromhex('e023'),'Changed Evade or percent label')
        observed=[(f,int(v[6],16))for f,v in gear._draw(old,'C5CBA8')if v[1]in ('6d2b','6d96')]
        check(observed==[(8078,10),(8078,40),(8190,0),(8250,16),(8250,40),(8310,99)],
              'Wrong shield sequence')
        check([f for f,v in gear._draw(old,'C56989')if f>=8370]==
              ([]if mode=='last' else [8370,8679]),'Missing terminal shield')
    if mode=='shoulder':
        states=[(f,int(v.split()[6],16))for f,k,v in old if k=='state' and 8070<=f<8790]
        moves=[(f,slot)for i,(f,slot)in enumerate(states)if i and slot!=states[i-1][1]]
        check(moves==[(8131+60*i,v)for i,v in enumerate(gear.SHOULDER[1:])],'Incorrect L/R wrap')
        for i,n in enumerate(gear.SHOULDER):
            buf=(path/'control'/f'{8100+i*60}.party').read_bytes()
            actor=buf[128*n]
            check(actor==gear.HEROES[n] and buf[0x319]==6,'Unexpected actor')
            items=buf[n*128+71:n*128+79]
            if n:
                start=0x3e0600+48*actor+31
                check(items==control[start:start+8],'Different starting gear')
            attack=control[0x3e0001+items[0]*4]&127
            defense=[min(99,sum(control[0x3e0180+9*(item-96)+d] for item in items[4:] if item!=255))
                     for d in (0,2)]
            check([number(8100+i*60,at) for at in (0xad6c,0xad90,0xae10)]==[attack,*defense],
                  'Incorrect shoulder preview')
    return len(frames)


def selector(path):
    """Verify the six-sprite selector independently of screenshot delivery."""
    folder=path.parent/'phase/full/shoulder'
    left,right=folder/'control',folder/'trial'
    for side in ('control','trial'):
        for file in ('image.sha256','trace.tsv','beam.tsv','9150.party','9150.vram'):
            check((path/side/file).read_bytes()==(folder/side/file).read_bytes(),
                  'Changed selector playback')
    for frame in range(9138,9163):
        name=f'{frame}.ppu'
        data=(left/name).read_bytes()
        check(len(data)==65536+544+512 and data==(right/name).read_bytes(),f'Changed selector video at {frame}')
        if frame==9150:
            check(data[:65536]==(left/'9150.vram').read_bytes(),'Changed selector map')
    ticks=sorted(range(9138,9163),key=lambda f:abs(f-9150))
    for offset in (0,-1,1,-2,2):
        for f in ticks:
            if f+offset in ticks and (left/f'{f}.png').read_bytes()==(right/f'{f+offset}.png').read_bytes():
                return f,f+offset
    raise ValueError('No matching complete selector screenshot')


def verify_case(path,control,image,mode):
    left,right=path/'control',path/'trial'
    for d,b in [(left,control),(right,image)]:
        check((d/'image.sha256').read_text().strip()==r.sha(b),'Incorrect menu cartridge')
    report=gear._timing(left,right,mode,False)
    report['transfers']=draw_check(path,mode,control)
    samples,frames,shots=cases(mode)
    for f in samples:
        a,b=[(p/f'{f}.party').read_bytes()for p in (left,right)]
        check(len(a)==1280 and a==b,'Changed inventory or party')
        if mode in SHIELDS:
            check(a[0x47:0x4b]==bytes([80,87,81,95]),'Changed shields')
    if mode!='bag':
        check((right/'8040.party').read_bytes()[0x4b]==169 and
              (right/'8760.party').read_bytes()[0x4b]==(255 if mode in ('normal','guard')else 169),
              'Unexpected armor removal')
    poses={}
    phase=[]
    ppu=0
    for frame in frames:
        before,after=[(d/f'{frame}.vram').read_bytes()for d in (left,right)]
        refs={}
        if mode!='bag' and 8078<=frame<8794:
            before,refs=video(before,control)
        check(len(before)==65536 and before==after,f'{mode} VRAM mismatch at {frame}')
        if frame in shots:
            if mode=='shoulder' and frame==9150 and (path.parent/'phase/full/shoulder').exists():
                poses[frame]=selector(path)
                ppu=25
                continue
            try:
                poses[frame]=pixels(left,right,frame,refs)
            except ValueError:
                if (mode,frame)not in [('limits',8640),('shoulder',9150)]:
                    raise
                ref=path.parent/'phase'/mode/'control'
                for key in ('image.sha256','trace.tsv','beam.tsv',f'{frame}.party',f'{frame}.vram'):
                    check((left/key).read_bytes()==(ref/key).read_bytes(),'Different independent control')
                poses[frame]=pixels(ref,right,frame,refs)
                phase.append(frame)
    return dict(**report,video=len(frames),party=len(samples),poses=poses,phase=phase,selector_ppu=ppu)


def shop_case(root,control,image,mode):
    folder=root/'shop'/mode
    phase=root/'phase/shop'/mode
    left,right=(folder/name for name in ('control','trial'))
    recordings={}
    for side,cart in [('control',control),('trial',image)]:
        repeats=(root/'phase').glob(f'*/shop/{mode}/{side}')
        recordings[side]=[folder/side,phase/side,*(p for p in repeats if (p/'sha256.txt').exists())]
        for d in recordings[side]:
            check((d/'sha256.txt').read_text()==r.sha(cart) and
                  (d/'initial.srm').read_bytes()==menu.seeds()[37],'Wrong store battery')
            check((folder/side/'trace.tsv').read_bytes()==(d/'trace.tsv').read_bytes(),
                  'Changed independent store replay')
    original=r.read_trace(left)
    # These five old JSR addresses are now the operand or padding of JSL.
    # Capture the same C5:CBA8 inputs directly on both images.
    hidden=('C56BC0','C56D29','C56D94','C56EBF','C56EE1')
    old=[row for row in original if row[1]!='draw' or row[2][:6] not in hidden]
    new=r.read_trace(right)
    check(len(old)==len(new) and new[-1]==(4380,'done','4380') and
          len(original)-len(old)=={'scan':27,'sale':11,'shields':28}[mode],'Missing shop call')
    clocks=[]
    for (f,k,v),(g,j,w)in zip(old,new):
        check(f==g and k==j and k not in ('unknown','source','complete'),'Unexpected store packet')
        if k=='draw':
            x,y=v.split(),w.split()
            check(x[:-2]==y[:-2],'Changed preview')
            elapsed=((int(y[-2])-int(x[-2]))*1364+int(y[-1])-int(x[-1]))%(262*1364)
            check(elapsed<1200,'Unexpected shop delay')
            clocks.append(elapsed)
        elif k=='beam':
            level,line,a=v.split()
            level2,line2,b=w.split()
            check((level,line)==(level2,line2)and abs(int(a)-int(b))<=24,'Changed display timing')
        else:
            check(v==w,'Changed store state, digits or transfer')
    count=sum(k=='state'for _,k,_ in new)
    check(count==3661,'Missing shop states')
    shots={}
    for frame,_,_ in shop.screens(mode,control):
        for ext,length in [('vram',65536),('video',1056),('party',1280)]:
            file=f'{frame}.{ext}'
            data=(left/file).read_bytes()
            check(len(data)==length and data==(right/file).read_bytes(),f'Shop {file} changed')
            if ext=='party':
                shop.wallet(mode,frame,data)
        def png(path,i):
            return (path/f'{i}.png').read_bytes()
        if png(left,frame)==png(right,frame):
            shots[frame]=frame
            continue
        # After leaving the store the actors animate in Inventory and the
        # party menu. Require the same full screen on a matching tick.
        check(frame<780 or frame>(3060 if mode=='sale' else 3150),'Shop text changed')
        match=None
        for i in (0,-1,1,-2,2,-3,3):
            def variants(side):
                return {png(d,frame+i) for d in recordings[side] if (d/f'{frame+i}.png').exists()}
            if variants('control') & variants('trial'):
                match=frame+i
                break
        check(match is not None,f'Unmatched store animation {mode} {frame}')
        shots[frame]=match
    return dict(states=count,formatter=sum(k=='formatter'for _,k,_ in new),delay=max(clocks),
                uploads=sum(k=='upload'for _,k,_ in new),screens=shots)


def replay(root,control,image):
    check(apply(control)==image,'Unknown Equipment layer')
    pairs=[(root/mode/side,rom)for mode in ROUTES for side,rom in [('control',control),('trial',image)]]
    pairs.append((root/'phase/limits/control',control))
    pairs+=[(root/'phase/full/shoulder'/side,rom)for side,rom in [('control',control),('trial',image)]]
    pairs+=[(dir_/'shop'/mode/side,rom) for dir_ in (root,root/'phase')for mode in shop.ROUTES
            for side,rom in [('control',control),('trial',image)]]
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(lambda job:capture(*job),pairs))
    capture(root/'phase/single/shop/shields/trial',image)


def verify(root,control,image):
    check(apply(control)==image,'Different Equipment build')
    return dict(control=r.sha(control),trial=r.sha(image),items=sources(),
                equipment={mode:verify_case(root/mode,control,image,mode)for mode in ROUTES},
                shop={mode:shop_case(root,control,image,mode)for mode in shop.ROUTES})


def gallery(root,control,image):
    report=verify(root,control,image)
    (root/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Equipment · 10-pixel digits</title>
<style>
body{max-width:1090px;margin:2rem auto;padding:0 1rem;background:#121822;color:#f0eee8;font:17px/1.45 system-ui}
h1,h2,strong,a{color:#ffd887}h2{margin:2.2rem 0 .3rem;font-size:1.2rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px}
figure{margin:0}figcaption{margin:0 0 .5rem}img{display:block;width:100%;image-rendering:pixelated}
small{color:#bad4e3}p{max-width:88ch}
</style><h1>Equipment · 10-pixel digits</h1>
<p>Look at the spacing between the two digits in each total, preview and item count.
The red and blue changes keep their original signs and spacing. Click a frame for its full capture.</p>
<p>The first pair uses controller input from a new game. The other examples supply equipment,
test values or extra characters to exercise the same menu routines.</p>''']
    for mode,frame,title in (
        ('normal',8220,'Greatsword · weapon attack 10'),
        ('guard',8100,'Small Shield · defense 10 and evasion 40%'),
        ('guard',8220,"Archfiend’s Shield · zero evasion"),
        ('last',8340,'Wondrous Bangle · 99% evasion with no numeric defense'),
        ('shoulder',8400,'Switching characters · Mikhail'),
        ('limits',8550,'Wide values · 98 and 77 total defense, 10 and 99 items'),
        ('limits',8640,'Removal preview · signed decreases retain the original spacing'),
        ('last',8880,'Return from the shield preview · restored party menu')):
        row=report['equipment'][mode]
        page.append(f'<h2>{title}</h2><section>')
        for label,side,f in zip(['Before','Compact digits'],['control','trial'],row['poses'][frame]):
            prefix='phase/' if side=='control' and frame in row['phase'] else ''
            file=f'{prefix}{mode}/{side}/{f}.png'
            page.append(f'<figure><figcaption><strong>{label}</strong> · {f}</figcaption>'
                        f'<a href="{file}"><img alt="{title} · {label}" src="{file}"></a></figure>')
        page.append('</section>')
    page.append(f'''<p>Seven menu pairs and three shop pairs checked. The verifier compares all
65,536 bytes of each VRAM sample and the full screenshots, including sprites.
<a href="checks.json">Read the results</a>.</p><small>Control {report["control"][:12]} ·
Trial {report["trial"][:12]}</small></html>''')
    (root/'index.html').write_text('\n'.join(page))
    return report
