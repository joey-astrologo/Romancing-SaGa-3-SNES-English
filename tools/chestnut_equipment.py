"""Compact Equipment numbers on a separate restored Chestnut copy."""
from . import ash_digits, creation_cedar, font, name_entry, regression as r, yew
from .remaster import check

PARENT=r.WORK/'chestnut/restored/test.sfc'
BASE='435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a'
ROOT=r.WORK/'chestnut-equipment'

def restore(image,closer=False):
    data=bytearray(0x540 if closer else 0x4c0)
    ptr=0x3df8ff+24
    for i in range(len(data)//64):
        size=1+(image[ptr]<0x50)
        base=font.source(int.from_bytes(image[ptr:ptr+size],'big'))
        data[i*64:(i+1)*64:2]=image[base:base+16]+image[base+128:base+144]
        ptr+=size
    return bytes(data)

def signs(image):
    source=image[0x2dbfc0:0x2dc040]
    out=bytearray(128)
    for i in range(0,128,32):
        for j in range(i,i+16,2):
            bits=(source[j]<<8)+source[j+16]
            check(bits&15==0,"Sign clips")
            out[j],out[j+16]=divmod(bits>>4,256)
    return bytes(out)


def edits(image,closer=False):
    check(r.sha(image)==BASE,'Wrong Equipment parent')
    code=name_entry.assemble('chestnut_equipment',defines=['CLOSER'] if closer else [])
    check(len(code)<=512 and image[0x5dd000:0x5de000]==image[0x1dd000:0x1de000],'Occupied mirror')
    check(ash_digits.atlas(image)==image[0x5db6c0:0x5dbb80],'Changed digit source')
    chunks=[(0x5dd000,code),(0x5dd200,restore(image,closer))]
    if closer:
        chunks.append((0x5dd800,ash_digits.atlas(image)+signs(image)))
        for pc in (0x56933,0x56956):
            check(image[pc]==0x84 and image[pc+7]==3,'Changed signs')
            chunks.extend([(pc,b'\x7e'),(pc+7,b'\0')])
    for p,before,after in (
        (0x56989,'bd47f020a66a60','5c00d15deaeaea'),
        (0x5593c,'a954858d','2200d05d'),
        (0x55c10,'20e569201c3d','2210d05deaea'),
        (0x5591a,'201467a904','2260d05dea'),
        *((q,'8610201467','2266d05dea') for q in (0x55ad4,0x55b56,0x55bee)),
        *((q-2,'640f20a8cb','22a0d05dea') for q in (0x56bc0,0x56ebf,0x56ee1,0x568f6,0x5691a)),
        (0x5e0029,'5cd963c5','5ca6d05d')):
        check(image[p:p+len(before)//2].hex()==before,f'Wrong hook {p:06x}')
        chunks.append((p,bytes.fromhex(after)))
    return sorted(chunks)

def apply(image,closer=False):
    trial=yew.join(image,image,edits(image,closer))
    check(r.sha(trial)==(CLOSER if closer else SHA),'Unexpected Equipment digest')
    return trial


SHA='829a359b5d3fc5d048f65b0bd43b5a687d44911d48fc992c0a5526dc9a51f67e'
CLOSER='ba36a9049f9fc8545054bb785a79ae0a5751cd8e3d89d4d2069c601495e7d3e7'


def compare_signs(root=ROOT/'pairs',*,write=True):
    from PIL import Image
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<title>Equipment · Compare the signs</title>
<style>
body{background:#151720;color:#f1e8d0;font:17px/1.45 system-ui;max-width:1150px;margin:28px auto;padding:0 16px}
h1,h2,strong{color:#ffdf8a}h2{font-size:18px;margin:26px 0 4px}
section{display:grid;grid-template-columns:1fr 1fr;gap:16px}
figure{margin:0}img{width:100%;image-rendering:pixelated}
figcaption{margin:0 0 4px}p{max-width:90ch}
</style><h1>Equipment · Compare the plus and minus signs</h1>
<p>Both columns use the same fixed 10-pixel spacing between digits. A keeps the original sign position.
B moves the sign four screen pixels to the right, closer to the amount of change.
Click either crop for the full Mesen capture.</p>
<p>The first two rows show Katarina’s Silk Shirt compared with Leather Armor, then removal.
The last two supply deliberately large display values to check the available space.
These examples do not change the character’s actual stats.</p>''']
    gaps={}
    for mode,span in [('normal','One digit'),('limits','Two digits · display test')]:
        left,right=(root/mode/side for side in ('trial','closer'))
        for side,sha in [(left,SHA),(right,CLOSER)]:
            check((side/'image.sha256').read_text().strip()==sha,'Wrong sign comparison')
        for frame,caption,c in [(8550,'blue increases',(0,0,255)),(8640,'red decreases',(255,0,0))]:
            page.append(f'<h2>{span} · {caption}</h2><section>')
            a,b=[Image.open(p/f'{frame}.png').convert('RGB') for p in (left,right)]
            before=a.crop((32,344,224,414))
            after=b.crop((32,344,224,414))
            expected=before.copy()
            for y in (350,382):
                mark=(160-32,y-344,176-32,y+32-344)
                tile=before.crop(mark)
                blank=Image.open(left/'8220.png').convert('RGB').crop((160,y,176,y+32))
                for i in range(16):
                    for j in range(32):
                        if tile.getpixel((i,j))==c:
                            check(i<12,'Comparison sign clips')
                            blank.putpixel((i+4,j),c)
                expected.paste(blank,mark)
            check(expected.tobytes()==after.tobytes(),'Unexpected shift in signed comparison')
            for p,crop,label in [(left,before,'A · Fixed'),(right,after,'B · Four pixels closer')]:
                path=f'{mode}/{p.name}/{frame}'
                if write:
                    crop.save(root/(path+'-signs.png'))
                widths=[]
                for y in (6,38):
                    active=[i for i in range(128,176) if any(crop.getpixel((i,j))==c for j in range(y,y+32))]
                    widths.append(min(i for i in active if i>=144)-max(i for i in active if i<144)-1)
                gaps[path]=widths
                page.append(f'<figure><figcaption><strong>{label}</strong> · gaps of {widths[0]} and {widths[1]} px</figcaption>'
                            f'<a href="{path}.png"><img src="{path}-signs.png" alt="{span} {caption} {label}"></a></figure>')
            page.append('</section>')
    if write:
        (root/'signs.html').write_text('\n'.join(page))
    return gaps


MODES=('normal','limits','weapon','bag')


def capture(path,image):
    path.parent.mkdir(parents=True,exist_ok=True)
    creation_cedar.capture(path,image,0,driver='chestnut_equipment.lua')


def replay(root,base,*,modes=MODES):
    from concurrent.futures import ThreadPoolExecutor
    a,b=apply(base),apply(base,True)
    check((r.sha(a),r.sha(b))==(SHA,CLOSER),'Unexpected Equipment trials')
    with ThreadPoolExecutor(2) as pool:
        jobs=[]
        for mode in modes:
            for side,image in [('control',base),('trial',a),('closer',b)]:
                jobs.append(pool.submit(capture,root/mode/side,image))
        for job in jobs:
            job.result()


def _video(before,image,closer):
    """Predict the exact tile replacements on both rows of the gear map."""
    check(len(before)==65536 and before[0x4320:0x47e0]==restore(image),'Missing heading cells')
    data=bytearray(before)
    cells=ash_digits.atlas(image)+(signs(image) if closer else b'')
    data[0x4320:0x4320+len(cells)]=cells
    refs={}
    for x,y in [(8,22),(8,24),(22,21),(22,23),*((29,i) for i in range(3,18,2)),(10,22),(10,24)]:
        k=0xa800+64*y+2*x
        if x==10:
            if before[k:k+2] not in (b'\x84\x27',b'\x88\x2b'):
                continue
            if closer:
                for j in (k,k+64):
                    value=int.from_bytes(before[j:j+2],'little')
                    data[j:j+2]=(value-0x306).to_bytes(2,'little')
            if before[k+4] in range(2,39,4):
                x+=1
                k+=2
        if before[k+2] not in range(2,39,4):
            continue
        for j,shift in ((k,0x2c),(k+2,0x54)):
            n=before[j]
            if n not in range(2,39,4):
                continue
            check(before[j+64]==n+2 and before[j+1]==before[j+65],'Changed lower numeral')
            data[j]+=shift
            data[j+64]+=shift
            refs[(x+(j-k)//2,y)]=(n,n+shift,before[j+1])
    return bytes(data),refs


def _mask(v,x,y,tile):
    start=0x4000+16*tile
    return {(16*x+i,16*y-2+2*j+h) for j in range(16) for i in range(16)
            if v[start+32*(j//8)+16*(i//8)+2*(j%8)]&(128>>(i%8)) for h in range(2)}


def _pixels(left,right,f,refs,closer,offset=0):
    from PIL import Image
    # Reference the exact two tile masks independently. A moving sprite
    # can be one capture ahead. Use whole neighboring frames only.
    a,b=[(p/f'{f}.vram').read_bytes() for p in (left,right)]
    if closer:
        for y in (22,24):
            j=0xa800+64*y+20
            if a[j] in (0x84,0x88):
                refs[(10,y)]=(a[j]+768,b[j],a[j+1]&0xfc)
    masks=[]
    colors={0x20:{(8,8,8)},0x24:{(0,0,255)},0x28:{(255,0,0)}}
    for (x,y),(old,new,pal) in refs.items():
        ink=colors[pal]
        if x in (22,23):
            ink=ink|{(8,8,132)}
        masks.append((_mask(a,x,y,old),_mask(b,x,y,new),ink))
    trial=Image.open(right/f'{f+offset}.png').convert('RGB')
    for i in (0,-1,1,-2,2):
        path=left/f'{f+i}.png'
        if not path.exists():
            continue
        original=Image.open(path).convert('RGB')
        if original.size!=trial.size:
            continue
        if any(any(original.getpixel(p) not in ink for p in old) or
               any(trial.getpixel(p) not in ink for p in new) for old,new,ink in masks):
            continue
        for old,new,ink in masks:
            check(all(trial.getpixel(p) not in ink for p in old-new),'Stale original numeral')
            check(all(original.getpixel(p) not in ink for p in new-old),'Unexpected covered text')
            for p in old|new:
                original.putpixel(p,trial.getpixel(p))
            # The detail window blue overlay is applied to an even pixel
            # when its odd neighbor on the left is clear. Only the blue
            # component changes, by 15 palette steps with saturation.
            for x,y in old^new:
                p=(x+1,y)
                if x%2!=1 or x//16 not in (22,23) or p in old|new:
                    continue
                old_rgb=original.getpixel(p)
                new_rgb=trial.getpixel(p)
                clear,tinted=(old_rgb,new_rgb) if (x,y) in old else (new_rgb,old_rgb)
                b=min(31,(clear[2]>>3)+15)
                check(tinted==clear[:2]+(b*8+(b>>2),),'Unexpected detail shadow')
                original.putpixel(p,new_rgb)
        if original.tobytes()==trial.tobytes():
            return (i,offset)
    if not offset:
        for i in (1,-1,2,-2):
            if (right/f'{f+i}.png').exists():
                matched=_pixels(left,right,f,refs,closer,offset=i)
                if matched is not None:
                    return matched
    else:
        return None
    raise ValueError(f'Changed pixels at {right}/{f}')


def _draw(rows,pc):
    return [(f,v.split()) for f,k,v in rows if k=='draw' and v.startswith(pc)]


def _timing(left,right,mode,closer):
    old,new=[r.read_trace(p) for p in (left,right)]
    states=lambda trace:[(f,v) for f,k,v in trace if k=='state']
    frames=states(old)
    end=10620 if mode=='bag' else 9420
    check(frames==states(new) and [f for f,_ in frames]==list(range(7800,end+1)) and
          old[-1]==new[-1]==(end,'done',str(end)),'Changed input, state, control or field timing')
    for pc in ('C5F959','C5CBA8','C5D818','C56714','C569E5','C5593C','C53D1C','C55C10'):
        def sequence(rows):
            return [(f,v[1] if pc in ('C5F959','C5D818') else '',v[2:8],v[8:10],v[12])
                    for f,v in _draw(rows,pc)]
        expected=sequence(old)
        if pc=='C5F959' and closer and mode in ('normal','limits'):
            for f,ret,args,_,_ in expected:
                if f==8499:
                    check(ret=='5a4f' and args[4]=='0388','Changed trailing sign')
                    args[4]='0082'
        if pc=='C5D818' and closer and mode in ('normal','limits'):
            for f,ret,args,_,_ in expected:
                if ret in ('6948','696b'):
                    # D84E advances the tile id by four after writing it.
                    check(args[4] in ('0388','038c'),'Unexpected sign pointer')
                    args[4]=f'{int(args[4],16)-0x306:04x}'
        check(expected==sequence(new),f'Changed native call {pc}')
    def uploads(rows):
        return [(f,v[10],v[11]) for f,v in _draw(rows,'C5F4AF')]
    entry_frames=[8077]
    if mode=='shoulder':
        entry_frames.extend(f+1 for f,v in _draw(old,'C5593C') if f>8076)
        check(len(entry_frames)==9,'Missing shoulder redraws')
    if mode=='bag':
        check(uploads(old)==uploads(new) and len(uploads(old))==11,'Changed Inventory DMA')
    else:
        check(not uploads(old) and uploads(new)==[(f,'2190','0540' if closer else '04c0')
              for f in (*entry_frames,8793)],'Wrong graphic transfers')
    def beam(path):
        return [tuple(map(int,row.split())) for row in (path/'beam.tsv').read_text().splitlines()]
    before,after=beam(left),beam(right)
    check([(f,v) for f,y,x,v in before]==[(f,v) for f,y,x,v in after]
          and len(before)==(5220 if mode=='bag' else 2820),'Changed blank transitions')
    check([(f,y,v) for f,y,x,v in before if y<225]==[(f,y,v) for f,y,x,v in after if y<225],
          'Changed active scanline')
    ends=[y for f,y,x,v in after if f in (*entry_frames,8793) and v==15]
    check(len(ends)==len(entry_frames)+1 and all(225<=y<262 for y in ends),'Late Equipment DMA')
    return dict(states=len(frames),waits=len(_draw(old,'C5F959')),blank=ends)


def _selector_pose(path,right):
    # All six portraits animate independently. Resolve their capture phase
    # against whole original frames, without excluding any portrait regions.
    from PIL import Image
    reference=path.parent/'phase/shoulder/control'
    old=path/'control'
    check((reference/'image.sha256').read_text().strip()==BASE and
          (reference/'trace.tsv').read_bytes()==(old/'trace.tsv').read_bytes(),
          'Changed independent selector control')
    for i in (0,-1,1,-2,2):
        trial=Image.open(right/f'{8040+i}.png').convert('RGB').tobytes()
        if Image.open(reference/f'{8040+i}.png').convert('RGB').tobytes()==trial:
            return i,i
    # A neighboring full pose can occur at a different presentation
    # time. The independent recording covers 12 frames on either side.
    for control in (old,reference):
        for i in (0,-1,1,-2,2):
            trial=Image.open(right/f'{8040+i}.png').convert('RGB').tobytes()
            for f in sorted(range(8028,8053),key=lambda t:abs(t-8040)):
                candidate=control/f'{f}.png'
                if candidate.exists() and Image.open(candidate).convert('RGB').tobytes()==trial:
                    return f-8040,i
    raise ValueError('Unexpected pre-equipment pose')


def verify_pair(path,image,mode,*,closer=False):
    left,right=path/'control',path/('closer' if closer else 'trial')
    for side,digest in ((left,BASE),(right,CLOSER if closer else SHA)):
        check((side/'image.sha256').read_text().strip()==digest,'Wrong run')
    report=_timing(left,right,mode,closer)
    end=10620 if mode=='bag' else 9420
    samples=set(range(7950,end+1,30))|set(range(7980,7997))
    video=samples|set(range(8068,8095))|set(range(8789,8821))
    shots=((8040,8130,8430,8520,8880,9150,9600,9900,10110,10200,10440,10620) if mode=='bag' else
           (8040,8160,8220,8280,8340,8400,8550,8640,8760,8880,9000,9150,9270,9420))
    if mode=='shoulder':
        video.update(f for q in range(8130,8610,60) for f in range(q,q+25))
        shots=(8040,8100,*range(8160,8640,60),8760,8880,9150,9420)
    for n in samples:
        a,b=[(p/f'{n}.party').read_bytes() for p in (left,right)]
        check(len(a)==1280 and a==b,f'Changed party/inventory at {n}')
    if mode!='bag':
        check((right/'8040.party').read_bytes()[0x4b]==169 and
              (right/'8760.party').read_bytes()[0x4b]==(255 if mode=='normal' else 169),
              'Wrong Silk Shirt state')
    poses={}
    for n in sorted(video):
        a,b=[(p/f'{n}.vram').read_bytes() for p in (left,right)]
        refs={}
        if mode!='bag' and 8078<=n<8794:
            a,refs=_video(a,image,closer)
        check(len(b)==65536 and a==b,f'Changed VRAM at {n}')
        if n==8040 and mode=='shoulder':
            poses[n]=_selector_pose(path,right)
        elif n in shots:
            poses[n]=_pixels(left,right,n,refs,closer)
    report.update(video=len(video),party=len(samples),poses=poses)
    return report


def shop_pair(root,base):
    from . import shop_digits
    shop_digits.capture(root/'shop',base,apply(base,True),modes=('buy',))


def verify_shop(root):
    from . import shop_prompts
    left,right=(root/'shop'/k/'buy' for k in ('control','trial'))
    for key,sha in ((left,BASE),(right,CLOSER)):
        check((key/'sha256.txt').read_text().strip()==sha,'Wrong shop proof')
    trace=r.read_trace(left)
    check(trace==r.read_trace(right) and len(trace)==1098,'Changed quote or purchase timing')
    shop_prompts.verify_trace('buy',[row for row in trace if row[1]!='blank'])
    for name in ('cancel','two','shop','repeat','list','bought','quote'):
        check((left/(name+'.png')).read_bytes()==(right/(name+'.png')).read_bytes(),
              'Changed shop preview '+name)
    return len(trace)


def verify(root,base):
    check(r.sha(base)==BASE,'Wrong Equipment parent')
    return {side:{mode:verify_pair(root/mode,base,mode,closer=(side=='closer'))
                  for mode in MODES} for side in ('trial','closer')}


def gallery(root=ROOT/'pairs'):
    compare_signs(root)
    lines=['''<!doctype html><html lang="en"><meta charset="utf-8">
<title>Equipment · Compact numbers</title><style>
body{background:#151720;color:#f1e8d0;font:16px/1.5 system-ui;max-width:1580px;margin:28px auto;padding:0 16px}
h1,h2,strong,a{color:#ffdf8a}h2{font-size:18px}
section{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
figure{margin:0}img{width:100%;image-rendering:pixelated}
figcaption{margin:0 0 4px}p{max-width:90ch}
</style><h1>Equipment · Compact numbers</h1>
<p><a href="signs.html">Compare A and B with enlarged signs</a> · <a href="shoulder.html">Switch characters with L and R</a></p>
<p>Each column shows a separate Mesen run. The first uses Chestnut.
A and B bring the digits closer. B also shifts the comparison signs four pixels right.
Click any image for the original capture.</p>''']
    for mode,f,title in [('normal',8220,'Greatsword · 10 attack'),
                         ('normal',8550,'Compare Leather Armor · +6 and +1'),
                         ('normal',8640,'Remove the Silk Shirt · −3 and −3'),
                         ('normal',8760,'After removal · zero defense'),
                         ('limits',8550,'Display test · 10 and 99 in the item list'),
                         ('limits',8640,'Display test · −99 and −10'),
                         ('normal',8880,'Return to the party'),
                         ('normal',9150,'Next command · Skills'),
                         ('bag',9600,'Inventory regression · assisted supplies')]:
        lines.append(f'<h2>{title}</h2><section>')
        for side,label in [('control','Chestnut · 16 px'),('trial','A · 10 px, fixed signs'),
                           ('closer','B · 10 px, closer signs')]:
            src=f'{mode}/{side}/{f}.png'
            lines.append(f'<figure><figcaption>{label}</figcaption><a href="{src}"><img src="{src}" alt="{title}"></a></figure>')
        lines.append('</section>')
    landing=root/'index.html'
    landing.write_text('\n'.join(lines))
    return landing


SHOULDER=(0,1,2,3,4,5,0,5,0)
HEROES=(7,0,1,2,4,5)


def replay_switch(root,base):
    replay(root,base,modes=('shoulder',))
    capture(root/'phase/shoulder/control',base)


def verify_switch(root,base):
    """Both sign choices exercise shoulder wrapping in the same live menu."""
    from . import party_names
    check(r.sha(base)==BASE,'Wrong Equipment parent')
    path=root/'shoulder'
    report={s:verify_pair(path,base,'shoulder',closer=s=='closer') for s in ('trial','closer')}
    left=path/'control'
    rows=r.read_trace(left)
    states=[(f,int(v.split()[6],16)) for f,k,v in rows if k=='state' and 8070<=f<8790]
    moves=[(f,slot) for i,(f,slot) in enumerate(states) if i and slot!=states[i-1][1]]
    check(moves==[(8131+60*i,v) for i,v in enumerate(SHOULDER[1:])],'Incorrect L/R wrap')
    check([f for f,v in _draw(rows,'C5593C')]==list(range(8076,8557,60)),
          'Unexpected redraws during shoulder switching')
    panels=[]
    for step,slot in enumerate(SHOULDER):
        f=8100+60*step
        actors=(left/f'{f}.party').read_bytes()
        v=(left/f'{f}.vram').read_bytes()
        hero=actors[slot*128]
        check(actors[0x319]==6 and hero==HEROES[slot],'Wrong switched actor')
        gear=actors[slot*128+71:slot*128+79]
        if slot:
            start=0x3e0600+48*hero+31
            check(gear==base[start:start+8],'Changed class equipment')
        check(gear[0]<96 and all(i==255 or i>=96 for i in gear[4:]),'Expected weapon and armor')
        attack=base[0x3e0001+gear[0]*4]&127
        defenses=[min(99,sum(base[0x3e0180+9*(item-96)+d] for item in gear[4:] if item!=255))
                  for d in (0,2)]
        def number(k):
            return int(ash_digits._attribute(v[k:k+4]+v[k+64:k+68])[0])
        check([number(k) for k in (0xad6c,0xad90,0xae10)]==[attack,*defenses],
              'Wrong actor attack or defense')
        panels.append((f,party_names.NAMES[hero],attack,*defenses))
    report['panels']=panels
    return report


def switch_gallery(root,base):
    report=verify_switch(root,base)
    lines=['''<!doctype html><html lang="en"><meta charset="utf-8">
<title>Equipment · Shoulder buttons</title>
<style>body{background:#151720;color:#f1e8d0;font:16px/1.5 system-ui;max-width:1520px;margin:28px auto;padding:0 16px}
section{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}h1,h2,a{color:#ffdf8a}
figure{margin:0}img{width:100%;image-rendering:pixelated}p{max-width:90ch}</style>
<h1>Equipment · Shoulder buttons</h1>
<p>The test supplies five additional party slots with the game’s starting equipment.
Controller input moves through six actors with R, wraps to Katarina, returns to Mikhail with L and wraps again with R.
The two compact versions use the same digits. Their signs differ only during item comparison.</p>
<p><a href="signs.html">Compare plus and minus placement</a></p>''']
    for i,(f,name,atk,physical,magic) in enumerate(report['panels']):
        key='Open' if i==0 else 'L' if i==7 else 'R'
        lines.append(f'<h2>{key} · {name} · Attack {atk} · Physical {physical} · Magic {magic}</h2><section>')
        for side,label in [('control','Chestnut'),('trial','A · Fixed signs'),('closer','B · Closer signs')]:
            src=f'shoulder/{side}/{f}.png'
            lines.append(f'<figure><figcaption>{label}</figcaption><a href="{src}"><img src="{src}" alt="{name}"></a></figure>')
        lines.append('</section>')
    result=root/'shoulder.html'
    result.write_text('\n'.join(lines))
    return result
