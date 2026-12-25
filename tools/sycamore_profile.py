"""Right-side character creation profile on Sycamore."""
from . import sycamore_portrait as portrait, ash_digits as pair, digits_rowan as wp
from .remaster import check
age=portrait.age
r=age.r
ROOT=r.WORK/'sycamore-profile'
DELAYS=(129,129,132,135,120,120,137,124)


def cart():
    return portrait.apply(portrait.cart())


def graphics(image):
    data=wp.lp.tiles(image,(10,10))
    for mp in (0,5):
        tiles=wp.tiles(image,(mp,mp))
        check(tiles[:64]+tiles[192:]==bytes(128),'Wide MP value')
        data+=tiles[64:192]
    return data


def edits(image):
    check(r.sha(image)==portrait.SHA,'Expected portrait trial')
    check(image[0x5db6c0:0x5dbb80]==pair.atlas(image),'Changed digit source')
    body=bytearray(image[0x23f460:0x23f94c])
    code=age.grove.name_entry.assemble('sycamore_profile')
    starts=[i for i in range(len(code)) if code[i:i+3]==bytes.fromhex('20ecf8')]
    check(len(starts)==8,'Changed command readers')
    for pc,target in zip((0xf52e,0xf549,0xf56e,0xf585,0xf5a8,0xf5bf,0xf5e2,0xf694,0xf756,0xf7ef,0xf8a7,0xf8bd),
                         [*starts[1:],0,0,0,0,0]):
        x=pc-0xf460
        check(body[x:x+3]==bytes.fromhex('204af8' if pc==0xf52e else '20ecf8'),'Changed stat call')
        body[x+1:x+3]=(0xfa00+target).to_bytes(2,'little')
    check(len(code)<=0x500 and all(image[0x3e0605+48*i]==10 for i in range(8)),'Changed starting life points or code size')
    for x,y in ((0x5c3234,0x5c323e),(0x5c3840,0x5c3a50),(0x5cf460,0x5cff00)):
        check(image[x:y]==image[x-0x400000:y-0x400000],'Occupied profile mirror')
    return [(0x52a12,bytes.fromhex('2200fb5c60')),
            (0x23fa37,bytes.fromhex('2260f45c')),
            (0x5c322b,bytes.fromhex('ad00f0 29ff00 0a aa bf403a5c aa ca d0fd fa 28 6b')),
            (0x5c3840,graphics(image)),(0x5c3a40,b''.join(i.to_bytes(2,'little') for i in DELAYS)),
            (0x5cf460,bytes(body)),(0x5cfa00,code)]


def apply(image):
    return age.funds.sycamore.h.join(image,image,edits(image))


def _images(base,image,overlay,parent,candidate):
    if overlay:
        from . import sycamore_profile_fixed as fixed
        if parent is not None or candidate is not None:
            check((r.sha(base),r.sha(image))==(parent,candidate),'Wrong joined profile pair')
            # The caller verifies composition of the independent layers. Guard
            # every replacement span in the two captures.
            plain=cart()
            for pos,data in fixed.edits(plain):
                check(base[pos:pos+len(data)]==plain[pos:pos+len(data)] and
                      image[pos:pos+len(data)]==data,'Wrong joined profile edit')
            return parent,candidate
        check(fixed.apply(base)==image,'Wrong fixed overlay')
        return portrait.SHA,fixed.SHA
    check(parent is None and candidate is None and apply(base)==image and r.sha(image)==SHA,
          'Wrong profile trial')
    return portrait.SHA,SHA


def replay(root,base,image,*,overlay=False,parent=None,candidate=None):
    _images(base,image,overlay,parent,candidate)
    for side in ('control','trial'):
        (root/side).mkdir(parents=True)
    with age.funds.ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(age.funds.creation_cedar.capture,root/side/key,rom,
                          12 if key=='None' else i,driver='sycamore_profile.lua')
              for i,key in enumerate((*age.ROUTES,'None')) for side,rom in
              (('control',base),('trial',image))]
        for job in jobs:
            job.result()
    age.grove.profile.seeds(root,base,image)
    age.abc(root,base,image)


PAIRS=((21,4),(28,4),*((21,y) for y in range(12,26,2)),*((29,y) for y in range(12,26,2)))
POINTS=((19,6,(0,0x2e8,0x2ec)),(25,6,(0x2f0,0x2f4)),(28,6,(0x2f8,0x2fc)),
        (21,8,(0,0x300,0x304)),(25,8,(0x308,0x30c,0)),
        (21,10,(0,0,0x310)),(25,10,(0x314,0,0)))


def rebuild(image,v,actor):
    """Expect the whole VRAM from a control, including unused backgrounds."""
    from struct import pack_into,unpack_from
    check(len(v)==65536,'Short profile snapshot')
    h,life,weapon,magic=unpack_from('<4H',actor,22)
    check(h<1000 and life==0x0a0a and weapon%257==0 and weapon//257<100
          and magic in (0,0x0505),'Unexpected starting values')
    lp=(10,10)
    pts=(weapon//257,)*2
    mp=(magic//257,)*2
    data=pair.atlas(image)+wp.hp.tiles(image,h)+wp.lp.tiles(image,lp)+wp.tiles(image,pts)+wp.tiles(image,mp)[64:192]
    check(len(data)==1984,'Wrong atlas size')
    out=bytearray(v)
    out[0x29c0:0x3180]=data
    for x,y,tiles in POINTS:
        p=0x9000+y*64+2*x
        for j,n in enumerate(tiles):
            pack_into('<H',out,p+2*j,0x2000+n)
            pack_into('<H',out,p+64+2*j,0x2000+n+(2 if n else 0))
    for x,y in PAIRS:
        p=0x9000+y*64+2*x
        old=v[p:p+4]+v[p+64:p+68]
        if old==bytes.fromhex('0020')*4:
            check(x==29 and y>=22,'Missing value')
            continue
        text,color=pair._attribute(old)
        a=color+(0x296+4*int(text[0])+2 if len(text)==2 else 0)
        b=color+0x2c0+4*int(text[-1])
        pack_into('<2H',out,p,a,b)
        pack_into('<2H',out,p+64,a+(2 if len(text)==2 else 0),b+2)
    return bytes(out)


def compare_ink(a,b,image,actor,original,hero=0):
    from PIL import ImageChops
    from struct import unpack_from
    h,life,weapon,magic=unpack_from('<4H',actor,22)
    specs=[(wp.hp.BOX,wp.hp.layout(image,h),16)]
    for section,values,boxes in ((wp.lp,(10,10),wp.lp.BOXES),(wp,(weapon//257,)*2,wp.BOXES),
                                (wp,(magic//257,)*2,((336,158,384,190),(400,158,448,190)))):
        for i,n in enumerate(values):
            specs.append((boxes[i],section.layout(image,n,bool(i)),0))
    ink=(8,8,8)
    diff=ImageChops.difference(a,b)
    def field(box,expected):
        region=b.crop(box)
        actual={(i,j):region.getpixel((i,j)) for j in range(32) for i in range(region.width)
                if region.getpixel((i,j)) in wp.lp.COLORS}
        check(actual==expected,f'Profile pixels at {box} extra {list(actual.keys()-expected.keys())[:3]}, missing {list(expected.keys()-actual.keys())[:3]}')
        diff.paste(0,box)
    for box,pixels,off in specs:
        field(box,{(x+off,y*2+k):ink for x,y in pixels for k in (0,1)})
    for x,y in PAIRS:
        p=0x9000+y*64+2*x
        old=original[p:p+4]+original[p+64:p+68]
        if old==bytes.fromhex('0020')*4:
            continue
        field((16*x,16*y-2,16*x+32,16*y+30),pair.pixels(image,old))
    if diff.getbbox():
        age.grove.check_pose(a,b,diff,hero,'profile')
    check(not diff.getbbox(),f'Changed profile outside digits {diff.getbbox()}')


SHA='26256fd8088638eeafa4e8cf79b321fb20d58165fe101ee61242950350ea21d9'
ROUTES=(*age.ROUTES,'None')
INDICES=(0,8,9,18,27,36,1,2,3,4,5,6,7)
VARIANTS=('funds','ages','portrait','profile')


def _steer(index,slot=0):
    """Use only buttons and inspect WRAM once the opening has begun."""
    from . import core_boot as c
    from unittest.mock import patch
    import ctypes
    from pathlib import Path
    def sample(ptr):
        return dict(seed=ctypes.string_at(ptr+10,1)[0],
                    actor=ctypes.string_at(ptr+0xf000,128).hex(),
                    sel=ctypes.string_at(ptr+0xf308,2).hex())
    std=c.button
    star,wpn=divmod(index,9)
    def select(frame,_):
        if 300<=frame<304 and slot>=4:
            return c.DOWN
        if 375<=frame<375+slot%4*30 and (frame-375)%30<4:
            return c.DOWN
        if frame<690:
            return std(frame,'field-julian')
        if frame%30>=4:
            return None
        if frame<690+star*30:
            return c.DOWN
        if frame<720+star*30:
            return c.A
        if frame<720+(star+wpn)*30:
            return c.DOWN
        return c.A
    stamp=850+30*(star+wpn)
    with patch.dict(c.NATURAL,{'creation':{stamp:'opening'}}),patch.object(c,'button',select),\
         patch.object(c,'opening_state',sample):
        c.run(r.CORES/'snes9x_libretro.dylib',Path.cwd()/'test.sfc',r.fills()['FF'],'creation')


def steering(root):
    import json,os,subprocess,sys
    from pathlib import Path
    from tempfile import TemporaryDirectory
    import PIL
    out=root/'steering'
    out.mkdir(parents=True)
    first=age.cart()
    second=age.apply(first)
    third=portrait.apply(second)
    images=dict(zip(VARIANTS,(first,second,third,apply(third))))
    def run(job):
        key,i=job
        with TemporaryDirectory(dir=out) as path:
            p=Path(path)
            (p/'test.sfc').write_bytes(images[key])
            env=dict(os.environ,HOME=path,RS3_CORES=str(r.CORES),
                     PYTHONPATH=os.pathsep.join((str(r.ROOT),str(Path(PIL.__file__).parents[1]))))
            subprocess.run([sys.executable,'-B','-m','tools.sycamore_profile',str(i)],
                           cwd=p,env=env,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            record=json.loads((p/'core.json').read_text())
            record['sha256']=r.sha((p/'test.sfc').read_bytes())
            (out/f'{key}-{i}.json').write_text(json.dumps(record,indent=2))
    with age.funds.ThreadPoolExecutor(2) as pool:
        list(pool.map(run,[(key,i) for i in INDICES for key in VARIANTS]))


def verify_steering(root,*,require_match=True):
    import json
    results=[]
    for i in INDICES:
        star,weapon=divmod(i,9)
        states=[]
        for key,digest in zip(VARIANTS,(age.funds.SHA,age.SHA,portrait.SHA,SHA)):
            data=json.loads((root/'steering'/f'{key}-{i}.json').read_text())
            stamp=850+30*(star+weapon)
            check(data['sha256']==digest and data['core']=='Snes9x' and data['frames']==stamp
                  and data['captures']=={str(stamp):'opening'},'Changed steering proof')
            sample=data['state'][str(stamp)]
            check(bytes.fromhex(sample['sel'])==bytes((star,weapon))
                  and len(bytes.fromhex(sample['actor']))==128,'Wrong setup selection')
            states.append(sample)
        check(states[0]==states[1]==states[2],'Earlier compact trials diverged')
        check(states[0]['actor']==states[3]['actor'],'Changed starting character')
        if require_match:
            check(states[0]==states[3],f'Changed seed for Julian {star}/{weapon}')
        results.append((star,weapon,states[0]['seed'],states[3]['seed']))
    return results


if __name__=='__main__':
    import sys
    _steer(*map(int,sys.argv[1:]))


def _display(folder,final,size):
    advance=5 if final==1370 else 0
    raw=[line.split() for line in (folder/'display.tsv').read_text().splitlines()]
    check([(int(frame)-final-advance,int(line),int(n)) for tag,frame,line,_,n in raw if tag=='dma']
          ==[(-23,225,512),(-20,225,640),(-18,225,704),(-17,225,size)],'Changed prompt uploads')
    bright=[(int(f)-final,int(line),int(v)) for tag,f,line,_,v in raw if tag=='bright']
    check([(f,v) for f,_,v in bright]==[(i,v) for i in range(-26,0 if final==1315 else 1) for v in (128,15)],
          'Changed brightness or missing visible frame')
    check(all(225<=y<=258 for _,y,_ in bright),'Video upload overrun')
    return next(y for f,y,v in bright if f==-17+advance and v==15)


def verify(root,base,image,*,overlay=False,parent=None,candidate=None):
    import json
    from PIL import Image,ImageChops
    digests=_images(base,image,overlay,parent,candidate)
    if overlay:
        clocks={'C59743':(28406,28434)}
    else:
        clocks={'C5973D':(-14,14,28),'C59743':(16342,16346,16356,16370)}
    stats=[]
    snapshots=shots=0
    for i,key in enumerate(ROUTES):
        paths=[root/side/key for side in ('control','trial')]
        last={'wide':1370,'cycle':1315,'None':775}.get(key,745)
        hero=age.grove.prompt.ACTORS[4 if key=='wide' else 0 if i>9 else i]
        for path,digest in zip(paths,digests):
            check((path/'image.sha256').read_text().strip()==digest,'Wrong profile capture')
            if i<8:
                data=json.loads((path/'snes9x.json').read_text())
                check(data['core']=='Snes9x' and data['frames']==850 and data['sha256']==digest and
                      data['state']=={'850':{'seed':age.grove.profile.SEEDS[i],'hero':hero}},'Changed opening')
        left,right=map(r.read_trace,paths)
        end={'wide':1430,'cycle':1315}.get(key,850)
        check(len(left)==len(right) and left[-1]==(end,'done',str(end)),'Incomplete route')
        for x,y in zip(left,right):
            if x==y:
                continue
            op,clk=x[2].split()
            new,at=y[2].split()
            delta=int(at)-int(clk)
            check(x[:2]==y[:2] and x[1]=='clock' and op==new and
                  delta in clocks.get(op,()),
                  'Unrecognized timing change')
        if i<8:
            check([(f,v) for f,k,v in left if k=='seed']==[(770,'4F')],'Changed Mesen seed')
        lines=[_display(p,last,n) for p,n in zip(paths,(1088,3072))]
        for f in range(last-25,last+1):
            age.funds._same(paths,f'actor{f}.bin')
        actor=(paths[0]/f'actor{last}.bin').read_bytes()
        check(len(actor)==128 and actor[0]==hero,'Unexpected actor')
        for f in {'wide':(1280,1340,1370),'cycle':(680,890,1190,1220,1280,1315),
                  'None':(775,)}.get(key,(580,680,716,745)):
            v,w=[(p/f'{f}.vram').read_bytes() for p in paths]
            check(len(v)==65536 and (rebuild(base,v,actor) if f==last else v)==w,'Incorrect VRAM')
            if key!='None':
                age.funds._same(paths,f'{f}.party')
            snapshots+=1
        if key=='wide':
            check((paths[1]/'1370.party').read_bytes()[0x300:0x308]==bytes([0xfc])*8,'Missing wide name')
        if key=='None':
            check(actor[28:30]==b'\x05\x05','Missing magic')
        for p in paths[0].glob('*.png'):
            name=p.stem
            if name.startswith(('walk','pose','step','opening','selection')):
                continue
            a,b=[Image.open(d/p.name).convert('RGB') for d in paths]
            check(a.size==b.size==(512,448),'Wrong setup size')
            if name in ('profile','no'):
                compare_ink(a,b,base,actor,v,hero)
            else:
                diff=ImageChops.difference(a,b)
                if diff.getbbox():
                    age.grove.check_pose(a,b,diff,hero,name)
                check(not diff.getbbox(),f'Unexpected {name} difference')
            shots+=1
        stats.append((key,actor[22:30].hex(),lines))
    check(shots==64 and snapshots==46,"Missing paired confirmation evidence")
    age.verify_abc(root,base,image,ages_changed=False)
    return dict(values=stats,shots=shots,snapshots=snapshots)


def gallery(root,*,routes=None):
    trials=verify_steering(root,require_match=False) if routes is None else []
    page=['''<!doctype html><meta charset="utf-8"><title>Character setup · right panel</title>
    <style>body{background:#101824;color:#eee;font:17px system-ui;margin:2em auto;max-width:1080px}
    .pair{display:grid;grid-template-columns:1fr 1fr;gap:12px}img{width:100%;image-rendering:pixelated}
    .crop{position:relative;overflow:hidden;aspect-ratio:256/396}.crop img{position:absolute;width:200%;
    left:-100%;top:-5.05%}a{color:#89ccea}strong{color:#ffcd72}td,th{padding:4px 12px;text-align:left}</style>
    <h1>Character setup · compact right panel</h1>
    <p><strong>Private visual test. Extra Julian inputs changed the opening seed in Snes9x.</strong>
    All eight default selections and the typed ABC battle control matched. <a href="#timing">Timing details</a>.</p>
    <p>The left example keeps the existing 16-pixel spacing on the right panel. The right example uses
    10 pixels. Click any view for the complete emulator frame.</p>''']
    if routes is not None:
        page[0]=page[0].replace('Private visual test. Extra Julian inputs changed the opening seed in Snes9x.',
                    'Fixed overlay. All 34 tested Snes9x selections match the original opening seed and actor.')
    for key in ('Julian','None','Khalid','wide','cycle',*ROUTES[1:3],*ROUTES[4:9]):
        label={'None':'Julian · no weapon, 5/5 Spell','wide':'Eight typed W characters',
               'cycle':'Julian · cycled choices','decline':'Katarina · decline route'}.get(key,key)
        page.append(f'<h2>{label}</h2><div class="pair">')
        for side,legend in (('control','A · Original right panel'),('trial','B · Compact right panel')):
            src=f'{side}/{key}/profile.png'
            page.append(f'<div><h3>{legend}</h3><a href="{src}"><div class="crop"><img src="{src}" alt="{label} {legend}"></div></a></div>')
        page.append('</div>')
    page.append('<h2 id="timing">Opening seed after Julian input changes</h2><p>Star and weapon are zero-based list positions. The three prior trials agreed on all 13 routes. The starting actor matched across all four trials.</p><table><tr><th>Star</th><th>Weapon</th><th>Funds, Ages, Portrait</th><th>Right panel</th></tr>')
    for star,weapon,a,b in trials:
        value=f'<strong>{b:02X}</strong>' if a!=b else f'{b:02X}'
        page.append(f'<tr><td>{star}</td><td>{weapon}</td><td>{a:02X}</td><td>{value}</td></tr>')
    if routes is not None:
        page[-1]='<h2 id="timing">Opening checks</h2><p>The actor, selected options and starting seed agree for every row. List positions start at zero.</p><table><tr><th>Actor</th><th>Star</th><th>Weapon</th><th>Seed on both</th></tr>'
        for hero,star,weapon,seed in routes:
            page.append(f'<tr><td>{hero}</td><td>{star}</td><td>{weapon}</td><td>{seed:02X}</td></tr>')
    (root/'index.html').write_text('\n'.join(page+['</table>']))
