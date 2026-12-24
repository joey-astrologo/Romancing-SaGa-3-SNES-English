"""Two defenses and seven level fields on Yew's two recipient panels."""
from . import yew_equipment as gear
from .remaster import check

digits=gear.digits
r=gear.r
ROOT=r.WORK/'yew-defense'
LEVELS=(0x5df756,0x5df7ef)
DEFENSES=(0x5df8a7,0x5df8bd)
GUARD=0x5dfb80


def original():
    return gear.apply(gear.ROM.read_bytes())


def edits(image):
    check(r.sha(image)==gear.SHA,'Expected Yew Equipment')
    code=digits.target.name_entry.assemble('yew_defense')
    check(len(code)<=32 and image[GUARD:GUARD+32]==image[GUARD-0x400000:GUARD-0x400000+32],
          'Level fallback space occupied')
    result=[(GUARD,code)]
    for pc in LEVELS+DEFENSES:
        check(image[pc:pc+3]==bytes.fromhex('20ecf8'),f'Unexpected formatter at {pc:06x}')
        result.append((pc,bytes.fromhex('2080fb' if pc in LEVELS else '2000fa')))
    return sorted(result)


def apply(image):
    out=bytearray(image)
    for pc,data in edits(image):
        out[pc:pc+len(data)]=data
    result=digits.target.pine.join.banner.checksum(out)
    check(r.sha(result)==SHA,'Changed Yew defense build')
    return result


SHA='8ff3c99d1206e08773c7c8dbca23a3e1d7a7f9886f8e545011b762c76487c65e'


def assist(path,image):
    path.parent.mkdir(parents=True,exist_ok=True)
    digits.target.pine.join.skills.creation_cedar.capture(path,image,0,driver='yew_defense.lua')


FIELDS=(0x912a,0x9138,*range(0x933a,0x96ba,128))
BOXES=((336,62),(448,62),*((464,190+i*32) for i in range(7)))
LIMITS='limits/wide'
BAGS=('switch','group')
EMPTY=b'\x00 '*4
OUTSIDE=(bytes.fromhex('2a2002202c200420'),bytes.fromhex('6620162068201820'))


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(base)==image and r.sha(image)==SHA,'Unexpected defense image')
    with ThreadPoolExecutor(2) as pool:
        for mode in (*gear.MODES,LIMITS,*BAGS):
            runner=gear.capture if mode in gear.MODES else assist
            jobs=[pool.submit(runner,root/mode/tag,rom) for tag,rom in (('base',base),('trial',image))]
            for job in jobs:
                job.result()


def _packet(v):
    return b''.join(v[j:j+4]+v[j+64:j+68] for j in FIELDS)


def _remap(cell,i,*,limits=False):
    if i>=7 and cell==EMPTY:
        return cell
    if limits and i in (2,3) and cell==OUTSIDE[i-2]:
        return cell
    return digits.mapped(cell)


def _video(mode,f,old):
    check(len(old)==65536,'Truncated video memory')
    start=13440 if mode=='julian' else 7980
    if f<start+6 or (mode=='normal' and f>=9150):
        return old
    out=bytearray(old)
    for i,j in enumerate(FIELDS):
        if f==start+6 and i<2:
            continue
        cell=old[j:j+4]+old[j+64:j+68]
        result=_remap(cell,i,limits=mode==LIMITS)
        out[j:j+4]=result[:4]
        out[j+64:j+68]=result[4:]
    return out


def _check_shot(image,mode,left,right,frame,packet):
    from PIL import ImageChops
    a,b=[digits.target.status_panel.screenshot(p,str(frame)) for p in (left,right)]
    diff=ImageChops.difference(a,b)
    diff.paste(0,(32,26,112,422 if mode in ('wide',LIMITS,'julian','switch','group') else 98))
    for i,(x,y) in enumerate(BOXES):
        cell=packet[8*i:8*i+8]
        if cell==EMPTY or cell in OUTSIDE:
            continue
        expected=digits.pixels(image,cell)
        box=(x,y,x+32,y+32)
        area=b.crop(box)
        actual={(u,v):area.getpixel((u,v)) for u in range(32) for v in range(32)
                if area.getpixel((u,v)) in digits.target.digits.lp.COLORS}
        check(actual==expected,f'Wrong digit pixels on {mode} {frame} at {x},{y}')
        diff.paste(0,box)
    if mode=='group':
        for box in (*digits.target.digits.lp.BOXES,*digits.target.digits.wp.BOXES,*digits.target.digits.BOXES):
            diff.paste(0,box)
        for j in range(2):
            diff.paste(0,(192,80+64*j,224,94+64*j))
    check(not diff.getbbox(),f'Unexpected neighbor change on {mode} at {frame}, {diff.getbbox()}')


def _inputs(mode,left,right):
    filename='sha256.txt' if mode=='julian' else 'image.sha256'
    for folder,digest in ((left,gear.SHA),(right,SHA)):
        check((folder/filename).read_text().strip()==digest and (folder/'initial.srm').read_bytes()==r.fills()['FF'],
              'Unexpected replay digest or initial save')
    for name in ('trace.tsv','states.tsv') if mode=='julian' else ('trace.tsv',):
        a=(left/name).read_bytes()
        if mode=='switch' and name=='trace.tsv':
            # Same frame and input loop, one line earlier after the upload.
            key=b'9395\tpanel\tC57891 00 00 00 0000 0000 15FF 06C0 0025\n'
            check(a.count(key)==1,'Unexpected switch poll')
            a=a.replace(key,key.replace(b'0025',b'0024'))
        check(a and a==(right/name).read_bytes(),f'Changed trace on {mode}')
    def beam(path):
        return [(t,y,v) for t,y,h,v in (tuple(map(int,line.split())) for line in (path/'beam.tsv').read_text().splitlines())]
    logs=beam(left)
    count={'normal':2820,'wide':1620,LIMITS:1620,'julian':1414,'bag':5220,'group':1206,'switch':1206}[mode]
    check(len(logs)==count and logs==beam(right),f'Changed blanking line on {mode}')
    return len(logs)


def _equipment(mode,left,right,image):
    route='wide' if mode==LIMITS else mode
    states=gear._states(route,left)
    first=13430 if mode=='julian' else 7800
    check([int(x.split()[0]) for x in states]==list(range(first,gear.LIMITS[route]+1)),'Missing state')
    picks=([13500+i*90 for i in range(7)] if mode=='julian' else
           [8040+i*90 for i in range(7)] if route=='wide' else [8040,8880] if route=='normal' else [8040])
    frames=gear._frames(route)
    for f in frames:
        a,b=[(p/f'{f}.vram').read_bytes() for p in (left,right)]
        check(_video(mode,f,a)==b,f'Unexpected video difference at {mode} {f}')
        old,new=[(p/f'{f}.party').read_bytes() for p in (left,right)]
        check(len(old)==1280 and old==new,'Changed party or item record')
        if f not in picks:
            continue
        packet=_packet(a)
        _check_shot(image,mode,left,right,f,packet)
        index=picks.index(f)%6 if route in ('wide','julian') else 0
        actor=new[index*128:]
        defense=[int(digits._attribute(packet[i:i+8])[0]) for i in (0,8)]
        expected=[0,0]
        for item in actor[75:79]:
            if item!=255:
                check(item>=96,'Expected armor')
                for i in range(2):
                    expected[i]=min(99,expected[i]+image[0x3e0180+9*(item-96)+2*i])
        if mode==LIMITS:
            expected=[[99,99],[0,9],[10,19],[88,8],[7,50],[98,42]][index]
        check(defense==expected,'Unexpected displayed defense')
        levels=list(actor[37:42])+[x for x in actor[42:48] if x][:2]
        for i in range(7):
            cell=packet[16+i*8:24+i*8]
            if i>=len(levels):
                check(cell==EMPTY,'Unexpected magic level')
            elif levels[i]>=100:
                check(mode==LIMITS and i in (0,1) and cell==OUTSIDE[i],'Changed fallback level')
            else:
                check(int(digits._attribute(cell)[0])==levels[i],'Changed weapon or magic level')
    return dict(states=len(states),snapshots=len(frames),panels=len(picks))


def _inventory(mode,left,right,image):
    digits.joined.joined_history(mode,right)
    for f in range(8100,10441,30):
        a,b=[(p/f'{f}.bin').read_bytes() for p in (left,right)]
        check(len(a)==1280 and a==b,'Changed inventory item or actor')
    for f in (8100,9600,10110):
        a,b=[(p/f'{f}.vram').read_bytes() for p in (left,right)]
        check(len(a)==65536 and (a if f==8100 else _video(mode,f,a))==b,'Changed Inventory VRAM')
    values=[(p/'values.bin').read_bytes() for p in (left,right)]
    check(len(values[0])==603*56 and values[0]==values[1],'Changed Inventory primary attributes')
    a,b=[(p/'levels.bin').read_bytes() for p in (left,right)]
    check(len(a)==len(b)==603*72,'Missing shared map frames')
    first=9491 if mode=='group' else 9095
    for f in range(9087,9690):
        for i in range(9):
            pos=72*(f-9087)+8*i
            cell=a[pos:pos+8]
            if f<first+(i<2):
                check(cell==bytes(8),'Premature level map')
                expected=cell
            else:
                expected=_remap(cell,i)
            check(expected==b[pos:pos+8],f'Wrong Inventory timing at {f}')
    for ext,n in (('stage',53),('live',192 if mode=='group' else 0)):
        files=list(left.glob('*.'+ext))
        check(len(files)==n and all(p.read_bytes()==(right/p.name).read_bytes() for p in files),
              'Changed Inventory graphics transfer')
    if mode=='group':
        for f in range(9485,9677):
            old,new=[(p/f'{f}.map').read_bytes() for p in (left,right)]
            check(len(old)==len(new)==640,'Truncated recovery map')
            expected=bytearray(old)
            if f>=9492:
                for i in FIELDS[:2]:
                    j=i-0x9080
                    value=digits.mapped(old[j:j+4]+old[j+64:j+68])
                    expected[j:j+4],expected[j+64:j+68]=value[:4],value[4:]
            check(expected==new,'Changed group recovery points')
    picks=(9510,9540,9570,9600,9630,9660) if mode=='group' else (9150,9450,9600)
    for f in picks:
        pos=(f-9087)*72
        _check_shot(image,mode,left,right,f,a[pos:pos+72])
    return dict(states=2641,snapshots=3,panels=len(picks),consecutive=603)


def _folders(root,mode):
    left=root/mode/'base'
    if mode in gear.MODES and not left.exists():
        left=gear.ROOT/mode/'trial'
    return left,root/mode/'trial'


def verify(root,base,image):
    check(apply(base)==image and r.sha(image)==SHA,'Wrong Yew defense result')
    result={}
    for mode in (*gear.MODES,LIMITS,*BAGS):
        left,right=_folders(root,mode)
        events=_inputs(mode,left,right)
        fn=_inventory if mode in BAGS else _equipment
        result[mode]=dict(**fn(mode,left,right,image),brightness=events)
    return result


def gallery(root=ROOT):
    from os.path import relpath
    base=original()
    results=verify(root,base,apply(base))
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Defense and levels · Equipment and Inventory</title>
<style>body{background:#111d25;color:#f0f3ef;max-width:1056px;margin:auto;padding:2vw;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}p{max-width:80ch}
figure{margin:0}figcaption{color:#efcc83;font-weight:bold}
img{display:block;width:100%;image-rendering:pixelated}
.zoom{overflow:hidden;aspect-ratio:240/75}.zoom img{width:213.333333%;transform:translate(-51.5625%,-8.928571%)}
.level{overflow:hidden;aspect-ratio:120/232;max-width:300px;margin:auto}
.level img{width:426.666667%;transform:translate(-73.4375%,-41.071429%)}
@media(max-width:680px){section.full{grid-template-columns:1fr}}</style>
<main><h1>Defense and levels</h1>
<p>The two defense totals and the numbers next to the level icons now use the same spacing as the seven attributes.
The first comparisons follow Julian’s party with controller input alone. Select an image to see the original frame.</p>''']
    for mode,f,title,style in (
        ('julian',13770,'Thomas · Physical and magic defense','zoom'),
        ('julian',13770,'Thomas · Five weapons and one magic school','full'),
        ('julian',13860,'Khalid · Two defense totals','full'),
        ('normal',8880,'Katarina · Silk Shirt removed','full'),
        (LIMITS,8040,'Display test · Five weapons and two schools','level'),
        (LIMITS,8040,'Display test · Defense at 99','full'),
        ('switch',9450,'Inventory · Selecting a second recipient','full'),
        ('group',9630,'Inventory · Barrier Stone recovery','full')):
        out.append(f'<h2>{title}</h2>')
        if mode==LIMITS:
            out.append('<p>Assisted values exercise two-digit widths and both school icons. The colored attributes use the earlier spacing on both images.</p>')
        if mode in BAGS:
            out.append('<p>This assisted route uses a prepared bag and a second party member. The game handles item use and recovery.</p>')
        out.append(f'<section class="{"full" if style=="full" else "crop"}">')
        for d,tag in zip(_folders(root,mode),('Before · 16 px','After · 10 px')):
            path=relpath(d/f'{f}.png',root)
            out.append(f'<figure><figcaption>{tag} · {f}</figcaption><a href="{path}">'
                       f'<div class="{style}"><img src="{path}" alt="{tag} · {title}"></div></a></figure>')
        out.append('</section>')
    out.append(f'''<p>{sum(v["states"] for v in results.values()):,} matching state samples ·
{sum(v["snapshots"] for v in results.values())} complete video comparisons ·
{sum(v.get("consecutive",0) for v in results.values()):,} consecutive Inventory frames.
Control <code>{gear.SHA[:8]}</code> · trial <code>{SHA[:8]}</code>.</p></main></html>''')
    page=root/'index.html'
    page.write_text('\n'.join(out))
    return page
