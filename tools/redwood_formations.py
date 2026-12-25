"""Other party sizes in the field formation menu."""
from . import redwood_formation as pair
from .remaster import check

r=pair.r
ROOT=r.WORK/'redwood-formations'


def seeds():
    one=(pair.skill.redwood.ROOT/'safety/saves/snes9x-save-elm/final.srm').read_bytes()
    six=(r.WORK/'ridge2/forest-save/save/final.srm').read_bytes()
    check(r.sha(one)=='846602819fd53aeed25429ba11804aac72a2e1905a74fc822032b7763cf06179' and
          r.sha(six)=='2b63ad93613334876b1b147e1fa076b64fc322c8eb09518e79eb8aa65045b366','Saved party mismatch')
    return {'one':one,'six':six,**{f'n{i}':six for i in range(3,7)}}


def source():
    return pair.apply((pair.skill.ROOT/'test.sfc').read_bytes())


def capture(root,image,mode):
    driver=pair.skill.skill.d.names
    driver.capture(root,image,seeds()[mode],driver='redwood_formations.lua')


WIDTHS={7:(104,176),8:(120,192),9:(136,200)}
EXTEND={3:(80,144),4:(48,120),5:(88,160),6:(32,104),8:(48,120)}
NUMBERS={1:[31],3:[24,25,26],4:[16,17,18,19],5:list(range(11))}


def reference(base):
    with pair.closing(pair.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("SELECT id,en FROM strings WHERE category='system' AND id BETWEEN 285 AND 289").fetchall()
    titles={i-284:text for i,text in rows}
    check(titles=={n:f'{n}-Person Form: ' for n in range(1,6)},'Steam heading changed')
    labels=pair.menu.formations(base)
    records={}
    for n,slots in NUMBERS.items():
        for slot in slots:
            raw=base[0x3d0000+10*slot:0x3d000a+10*slot]
            j=count=0
            while j<10 and raw[j]!=0x50:
                j+=1+(raw[j]<0x24)
                count+=1
            records[slot]=(n,labels[slot],titles[n]+labels[slot],max(7,count),1+(raw[0]<0x24))
    return records


def edits(base):
    import struct
    check(r.sha(base)==pair.SHA,'Expected the isolated two-member pair')
    check(base[0x5a7000:0x5ae000]==base[0x1a7000:0x1ae000]==r.rom_bytes()[0x1a7000:0x1ae000],
          'Occupied formation mirror')
    code=pair.menu.name_entry.assemble('redwood_formations')
    check(len(code)<=1024,'Formation routine extent')
    index=bytearray(320)
    clocks=bytearray(320)
    art=bytearray()
    for slot,(count,label,heading,cells,skip) in reference(base).items():
        left,wide=WIDTHS[cells]
        pointer=0x7800+len(art)
        art.extend(pair.packet(label,left))
        next_ptr=0x7800+len(art)
        art.extend(pair.packet(heading,wide))
        struct.pack_into('<HHHHBB',index,slot*10,pointer,next_ptr,2*left-1,2*wide-1,count,skip)
        # Account for the omitted glyph and each additional 16-pixel strip.
        extra=int(skip==2)*3
        delay=1466-93*(cells-7)+extra+int(cells==9)
        heading=1055-93*(cells-7)+extra+49*(cells==9)
        short,wide=EXTEND.get(slot,(0,0))
        # Each extra tile needs another 8 stores. The setup and cap
        # together use the time of approximately 58 loop iterations.
        def adjustment(width,goal):
            return 58+round((goal-width)*1.9) if width else 0
        struct.pack_into('<HHHHH',clocks,slot*10,delay,heading-adjustment(wide,176),
                         short*2,wide*2,delay+2-adjustment(short,104))
    check(len(art)<=0x6800,'Too many formation tiles')
    out=[(0x5a7000,code),(0x5a7400,index),(0x5a7600,clocks),(0x5a7800,art)]
    for pc in pair.HOOKS:
        check(base[pc:pc+4]==bytes.fromhex('2280a25d'),'Unexpected two-member hook')
        out.append((pc,bytes.fromhex('2200705a')))
    return sorted(out)


def apply(base):
    return pair.skill.redwood.yew.join(base,base,edits(base))


def cycle(root,base,trial,modes=('n6','n4','n3','six','one','n5')):
    driver=pair.skill.skill.d.names
    with pair.skill.skill.d.ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(driver.capture,root/m/s,cart,seeds()[m],driver='redwood_cycle.lua')
              for m in modes for s,cart in [('base',base),('trial',trial)]]
        for job in jobs:job.result()


SHA='660491b0f0542b34fea94f75ea4df944b0d0322362ac71d768c3638e35a82e1f'
# WRAM 09FA..FC contain the interrupted return address. Pin both sides.
INTERRUPTS={
    'one':'14786f0ca13c965e0de145708e017645dc42bae6b37df84d4736915e2b617cd5',
    'six':'5fc525c06286fcb9b264a36ae9fc9adde956c5d3ab066b1dde511e99d466e2e3',
    'n3':'2411947b83314af3b6cd31a02f2df0ef1520e0e2f37a67bccd1246dbb0d8448f',
    'n4':'bb698771335d6f237e46183696f5a4ea8497476084342513e46469e92ec90612',
    'n5':'bbef9e76c114b8bf032aaa58359917aefc161997e4f850df23c1121ca72e9a59',
    'n6':'64a8a508bb799e1ae493bbbd42cb307a1df09e00599c77992d27e12650802a9e',
    'normal':'e041fd9cf3d9bbbe8f0a9ae11f82c507e3a895dc03c4c0c0106d0d22b09df039',
    'other':'fcd42f28469f8f15f7e9b8cd7ba6695a962454fb132ad1ab23ee194224cdb673'}
# Slot order, active at entry, successive controller selections,
# expected beam writes, expected before/after menu calls, assisted state.
CASES={
    'one':([31],31,[31],2734,8,None),
    'six':([0,2,9,10],10,[0],2643,22,None),
    'n3':([24,25,26],24,[25,26,24],4340,38,'3 18 0000'),
    'n4':([16,17,18,19],16,[17,18,19,16],5160,58,'4 10 0000'),
    'n5':([0,2,9,10],0,[2,9,10,0],5142,58,'5 00 0000'),
    'n6':(list(range(11)),10,list(range(11)),10927,310,'6 0A E0FF')}


def replay(root=ROOT/'final'):
    base=source()
    trial=apply(base)
    check(r.sha(trial)==SHA,'Unexpected trial')
    cycle(root,base,trial)
    for m in pair.INTERRUPTS:
        pair.capture(root/m/'trial',trial)


def controls(a,b,m):
    two=m in pair.INTERRUPTS
    seed=pair.skill.skill.d.names.batteries()['roll4'] if two else seeds()[m]
    for p,sha in [(a,pair.SHA),(b,SHA)]:
        check((p/'sha256.txt').read_text()==sha and (p/'initial.srm').read_bytes()==
              seed==(p/'final.srm').read_bytes(),'Wrong save or trial')
    data=[r.read_trace(p)for p in (a,b)]
    def events(k):
        return [[(f,w) for f,c,w in entries if c==k] for entries in data]
    if two:
        beams,stages,fixture,last,states=(4952 if m=='normal' else 4895),18,None,3360,2681
    else:
        rows,_,choices,beams,stages,fixture=CASES[m]
        last=1800+450*len(choices)
        states=last-679
    for k,count in [('state',states),('beam',beams),('done',1)]:
        old,new=events(k)
        if k=='beam':
            old,new=[[(f,w.rsplit(' ',1)[0])for f,w in side] for side in (old,new)]
        check(old==new and len(old)==count and old[-1][0]<=last,m+' '+k)
    check(events('fixture')==([[(710,fixture)]]*2 if fixture else [[],[]]),'Unexpected assist')
    old,new=events('staging' if two else 'stage')
    check(len(old)==len(new)==stages,m+' stage count')
    irq=bytearray()
    delta=[]
    observed=[]
    for (f,w),(g,x) in zip(old,new):
        s,t=w.split(),x.split()
        i=8 if two else 9
        check(f==g and s[:i]+s[i+2:]==t[:i]+t[i+2:],m+' registers')
        delta.append(abs(1364*(int(s[i])-int(t[i]))+int(s[i+1])-int(t[i+1])))
        stem=f'{f}-{s[0].lower()}'
        if two:
            check((a/(stem+'.bin')).read_bytes()==(b/(stem+'.bin')).read_bytes(),m+' staging')
        else:
            stem+='-'+s[6].lower()
            if s[0]=='C2E672' and f<1380:
                observed.append(int(s[5],16))
        u,v=[(p/(stem+'.dp')).read_bytes() for p in (a,b)]
        check(len(u)==len(v)==256 and u[:250]+u[253:]==v[:250]+v[253:],m+' direct page')
        irq.extend(u[250:253]+v[250:253])
    if not two:
        check(observed==[10*i for i in rows],m+' wrong formation records')
    check(r.sha(irq)==INTERRUPTS[m],m+' interrupt positions')
    check(max(delta)<1364,'Excessive scanline drift')
    return dict(states=states,beam_writes=beams,stages=stages,max_clock_delta=max(delta))


def surface(v,start,item,full=False,bottom=False):
    """Independently reconstruct the native strips, borders and touched tile halves."""
    _,label,heading,cells,_=item
    width=WIDTHS[cells][int(full)]
    mask=pair.packet(heading if full else label,width)
    for i in range(int(bottom),2):
        at=start+i*512
        v[at-16:at]=bytes.fromhex('fc85fc86'*4)
        v[at:at+2*width]=mask[2*i*width:2*(i+1)*width]
    if start==0x4240:
        # Find the native right border in the original top edge.
        first=v.index(bytes.fromhex('c0c0f030f808fc04'),0x4048,0x4200)
        right=0x4048+width*2
        check(first<=right and (right-first)%16==0,'Original border')
        if first<right:
            for x in range(first,right,16):
                v[x:x+8]=v[x+1528:x+1536]=bytes.fromhex('ffffff00ff00ffff')
            v[right:right+8]=bytes.fromhex('c0c0f030f808fc04')
            v[right+1528:right+1536]=bytes.fromhex('fc04f808f030c0c0')
            for x in (right+504,right+1016):
                v[x:x+16]=bytes.fromhex('fc84'*8)
    return heading if full else label,width


def pixels(a,b,f,labels):
    # Mesen may sample moving sprites one frame apart. Prove surrounding
    # graphics directly in VRAM, OAM and CGRAM, then check the actual lettering.
    from PIL import Image
    for ext,size in [('oam',544),('palette',512)]:
        x,y=[(p/f'{f}.{ext}').read_bytes() for p in (a,b)]
        if ext=='oam' and a.parent.name=='n6' and f in (6630,6750):
            # The engine reuses part of the tenth row for hidden sprites
            # on exit. Prove every byte including their disabled Y values.
            for side,data in ((a,x),(b,y)):
                expected=bytearray((side/'6330.vram').read_bytes()[0x6c40:0x6d00])
                expected[1::4]=bytes([240])*48
                check(data[320:512]==expected and data[532:]==bytes(12),'Stale sprite slots')
            check(len(x)==len(y)==544 and x[:320]+x[512:]==y[:320]+y[512:],'Changed sprites')
        else:
            check(x==y and len(x)==size,'Changed '+ext)
    with Image.open(b/f'{f}.png') as image, Image.open(a/f'{f}.png') as old:
        new=image.convert('RGB')
        check(new.size==old.size,'Changed resolution')
    for row,(text,width) in enumerate(labels):
        y0=7 if row==0 else 31+16*(row-1)
        ink=pair.menu.latin.compose(text,pair.menu.batch.FONT)[0]
        outline={(x+i,y+j)for x,y in ink for i,j in ((1,0),(0,1),(-1,0),(0,-1))}-ink
        for shape,color in ((ink,222),(outline,24)):
            pts={(x,y)for x in range(width)for y in range(16)
                 if new.getpixel((x+32,y+y0))==(color,)*3}
            check(pts==shape,f'{f} wrong Bold glyphs in '+text)


def verify(root=ROOT/'final'):
    base=source()
    check(r.sha(apply(base))==SHA,'Changed build')
    ref=reference(base)
    report={}
    for m,(rows,initial,choices,_,_,_) in CASES.items():
        a,b=[root/m/s for s in ('base','trial')]
        result=controls(a,b,m)
        last=1800+450*len(choices)
        frames={900:initial,1380:initial,last-120:choices[-1],last:choices[-1]}
        for i,slot in enumerate(choices):
            frames[1680+i*450]=frames[1830+i*450]=slot
        for f,slot in sorted(frames.items()):
            tag=f'{m} {f}'
            party=(a/f'{f}.party').read_bytes()
            check(len(party)==1280 and party[0x322]==slot and
                  party==(b/f'{f}.party').read_bytes(),'Formation state '+tag)
            v=bytearray((a/f'{f}.vram').read_bytes())
            labels=[]
            if 1380<=f<last-120:
                if m=='one' and f==1830:
                    surface(v,0x4840,ref[31],bottom=True)
                elif m=='one' or f==1380 or (f-1830)%450==0:
                    labels.append(surface(v,0x4240,ref[slot],full=True))
                    labels.extend(surface(v,0x4840+i*1024,ref[row])for i,row in enumerate(rows))
                else:
                    labels.append(surface(v,0x4240,ref[slot]))
            elif f>=last-120 and m=='n6':
                # Last list row is outside the area refreshed on returning to the field.
                surface(v,0x7040,ref[10])
            check(len(v)==65536 and v==(b/f'{f}.vram').read_bytes(),'VRAM '+tag)
            pixels(a,b,f,labels)
        report[m]=dict(result,slots=rows,choices=choices,snapshots=len(frames))
    for m in pair.INTERRUPTS:
        a,b=pair.ROOT/'balanced'/m/'trial',root/m/'trial'
        report[m]=dict(controls(a,b,m),slots=[29,30],choices=[29+int(m=='other')],snapshots=46)
        for f in [300,*range(720,3361,60)]:
            for suffix in ('party','vram'):
                name=f'{f}.{suffix}'
                check((a/name).read_bytes()==(b/name).read_bytes(),m+' '+name)
    return report


def gallery(root=ROOT/'final'):
    import json
    result=verify(root)
    names=reference(source())
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Formation menus across party sizes</title><style>
body{max-width:1080px;margin:auto;padding:3%;background:#112932;color:#fff6e1;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:22px}
img{width:100%;image-rendering:pixelated}figure{margin:0}strong,a,small{color:#a9e6d2}
h1,h2{font:38px Georgia}h2{margin:2em 0 .5em;font-size:30px}p{max-width:78ch}
summary{cursor:pointer}figcaption{margin:.8em 0}</style>
<main><small>REDWOOD / FIELD MENU</small><h1>Formation menus across party sizes</h1>
<p>Each pair shows the same selection in the existing menu and the English trial.
Names and captions use the complete Steam wording and the approved Bold font.
The active formation in a party of six still has five members.</p>
<p><a href="../../redwood-formation/balanced/index.html">Two members with Souffle</a>
 · <a href="results.json">Checks by route</a></p>''']
    def show(mode,frame,title):
        page.append(f'<h3>{title}</h3><section>')
        for side,label in [('base','Before'),('trial','After')]:
            path=f'{mode}/{side}/{frame}.png'
            page.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img loading="lazy" src="{path}" alt="{label} · {title}"></a></figure>')
        page.append('</section>')
    for mode,title in [('six','Six members · ordinary save'),('one','Solo · ordinary save'),
                       ('n3','Three members · assisted roster'),('n4','Four members · assisted roster'),
                       ('n5','Five members · assisted roster'),('n6','Six members · assisted unlocks')]:
        rows,start,steps,*_=CASES[mode]
        page.append(f'<h2>{title}</h2>')
        if mode=='n6':
            page.append('<p>The controller visits all eleven choices after setting the unlock flags. Five short Japanese names need extra room in English. Their active labels use the same frame width as Free For All. The Dragon is the largest extension.</p>')
        show(mode,1380,names[start][2])
        if mode=='one':continue
        for i,slot in enumerate(steps):
            if mode=='n6' and slot==6:
                show(mode,1680+450*i,'The Dragon · active label')
                show(mode,1830+450*i,names[slot][2])
        page.append('<details><summary>See each selection and return to the list</summary>')
        for i,slot in enumerate(steps):
            show(mode,1680+450*i,names[slot][1])
            show(mode,1830+450*i,names[slot][2])
        page.append('</details>')
    page.append('</main></html>')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
