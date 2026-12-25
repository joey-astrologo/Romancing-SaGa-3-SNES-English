"""Compact ages in the two pages following name entry."""
from . import sycamore_digits as funds, digits_spruce as ages, creation_grove as grove
from .remaster import check
r=funds.r
ROOT=r.WORK/'sycamore-age'


def cart():
    return funds.apply(funds.CART.read_bytes())


def atlas(image):
    data=bytearray(1024)
    for index,n in enumerate(ages.AGES):
        hero=grove.prompt.ACTORS[index]
        pos=grove.vale.ROSTER+4*index
        check(image[pos+1:pos+3]==bytes([hero,n]),'Changed age')
        width=int.from_bytes(image[0x3d9e02+grove.vale.TITLES[index]*10:0x3d9e04+grove.vale.TITLES[index]*10],'little')
        check(0<width<=192,'Title overflow')
        for x,y in ages.layout(image,n):
            data[hero*128+(x//16)*64+32*(y//8)+16*((x//8)%2)+2*(y%8)]|=128>>(x%8)
    return bytes(data)


def edits(image):
    check(r.sha(image)==funds.SHA,'Expected compact Funds')
    check(image[0x5c2b00:0x5c3100]==image[0x1c2b00:0x1c3100],'Occupied age mirror')
    code=grove.name_entry.assemble('sycamore_age')
    check(len(code)<512,'Age code overflow')
    return [(0x590cc,bytes.fromhex('22602b5c eaeaeaea')),
            (0x59190,bytes.fromhex('22902b5c eaeaeaea')),
            (0x26e1b6,bytes.fromhex('8201')),
            (0x26e1bd,bytes.fromhex('22002b5c 8006')),
            (0x5c2b00,code),(0x5c2d00,atlas(image))]


def apply(image):
    result=funds.sycamore.h.join(image,image,edits(image))
    check(r.sha(result)==SHA,"Changed age cartridge")
    return result


ROUTES=(*grove.prompt.ROUTES,'wide','cycle')


def replay(root,base,image,*,driver='sycamore_age.lua'):
    for side in ('control','trial'):
        (root/side).mkdir(parents=True)
    with funds.ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(funds.creation_cedar.capture,root/side/key,rom,i,driver=driver)
              for i,key in enumerate(ROUTES)
              for side,rom in [('control',base),('trial',image)]]
        for j in jobs:
            j.result()
    grove.profile.seeds(root,base,image)
    abc(root,base,image)


SHA='614daa58fa357199f46f410b956907218537289bd18a376903c6f84773c132f7'


def check_route(root,base,image,i,*,prompt_clocks=()):
    import json
    pair=tuple(root/d/ROUTES[i] for d in ('control','trial'))
    slot=4 if i==9 else 0 if i==10 else min(i,7)
    actor=grove.prompt.ACTORS[slot]
    for d,rom in zip(pair,(base,image)):
        digest=r.sha(rom)
        check((d/'image.sha256').read_text().strip()==digest,'Wrong cartridge capture')
        if i<8:
            data=json.loads((d/'snes9x.json').read_text())
            check(data['core']=='Snes9x' and data['frames']==850 and data['sha256']==digest and
                  data['state']=={'850':{'seed':grove.profile.SEEDS[i],'hero':actor}},'Changed opening seed')
    left,right=map(r.read_trace,pair)
    last=1430 if i==9 else 1315 if i==10 else 850
    if prompt_clocks:
        # Match before and after with the observed prompt-reader time difference.
        right=[(f,k,f'C59743 {int(v.split()[1])-prompt_clocks[4]}')
               if k=='clock' and v.startswith('C59743 ') else (f,k,v) for f,k,v in right]
    check(left==right and left[-1]==(last,'done',str(last)),f'Changed {ROUTES[i]} schedule')
    if i<8:
        check([(f,v) for f,k,v in right if k=='seed']==[(770,'4F')],'Unexpected setup seed')
    if i==9:
        for p in pair:
            check((p/'1370.party').read_bytes()[0x300:0x308]==b'\xfc'*8,'Wrong wide name')
    frames=(1280,1340,1370) if i==9 else (680,890,1190,1220,1280,1315) if i==10 else (580,680,716,745)
    for f in frames:
        funds._same(pair,f'{f}.party')
    return pair,slot,actor,frames


def _page(pair,name,actor,age,image):
    from PIL import Image, ImageChops
    a,b=[Image.open(d/(name+'.png')).convert('RGB') for d in pair]
    check(a.size==b.size==(512,448),'Wrong setup resolution')
    diff=ImageChops.difference(a,b)
    if name.startswith(('stars','weapons')):
        source=set()
        for i,c in enumerate(str(age)):
            start=ages.DIGITS+64*int(c)
            source.update((16*i+x,y) for y in range(16) for x in range(16)
                          if image[start+32*(y//8)+16*(x//8)+2*(y%8)] & (128>>(x%8)))
        for shot,ink in ((a,source),(b,ages.layout(image,age))):
            actual={(x,y) for x in range(32) for y in range(32)
                    if shot.getpixel((128+x,62+y))==(8,8,8)}
            check(actual=={(x,2*y+j) for x,y in ink for j in (0,1)},f'Wrong {age} on {name}')
        diff.paste(0,(128,62,160,94))
    if diff.getbbox():
        grove.check_pose(a,b,diff,actor,name)
    check(not diff.getbbox(),f'Unexpected {name} difference {diff.getbbox()}')


def verify(root,base,image):
    import struct
    check(image==apply(base) and r.sha(image)==SHA,'Expected age trial')
    shots=snapshots=0
    for i,key in enumerate(ROUTES):
        pair,slot,actor,frames=check_route(root,base,image,i)
        control,trial=[(p/'reader.tsv').read_text().splitlines() for p in pair]
        check(len(control)==len(trial)>=8,'Missing reader trace')
        for a,b in zip(control,trial):
            x,y=a.split(),b.split()
            check(x[:2]+x[3:]==y[:2]+y[3:],'Changed age packet')
            delta=int(y[2])-int(x[2])
            expected={'C59198':-6,'C591DD':74}.get(x[1],0) if i==9 else 0
            check((delta in (-14,0,8,12) if x[1]=='C58AD0' else delta==expected),f'Changed {key} clock at {x[1]}')
        for frame in frames:
            v,w=[(p/f'{frame}.vram').read_bytes() for p in pair]
            expect=bytearray(v)
            check(len(v)==65536 and not any(v[0x7c60:0x7ce0]),'Occupied title padding')
            expect[0x7c60:0x7ce0]=image[0x5c2d00+actor*128:0x5c2d80+actor*128]
            if frame!=580:
                for pos in (0xa09a,0xa0da,0xa1fa,0xa23a):
                    struct.pack_into('<2H',expect,pos,0x2000,0x2000)
                struct.pack_into('<2H',expect,0xa110,0x23c6,0x23ca)
                struct.pack_into('<2H',expect,0xa150,0x23c8,0x23cc)
            check(expect==w,f'Unexpected {key} VRAM at {frame}')
            snapshots+=1
        names=['stars','weapons','profile']
        if i<9:
            names+=['keyboard']
        if i==8:
            names+=['no','roster']
        if i==10:
            names=[value for frame,value,_ in r.read_trace(pair[0]) if value not in ('sram','done')]
        for name in names:
            _page(pair,name,actor,ages.AGES[slot],image)
            shots+=1
    verify_abc(root,base,image)
    return dict(shots=shots,snapshots=snapshots,routes=len(ROUTES))


def abc(root,base,image):
    with funds.ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(grove.player_check.battle,root/side/'abc',rom,
                          field=True,english=True,tavern_hold=5850,arrival=True)
              for side,rom in [('control',base),('trial',image)]]
        for job in jobs:
            job.result()


def verify_abc(root,base,image,*,ages_changed=True):
    import json
    from PIL import Image, ImageChops
    pair=tuple(root/d/'abc' for d in ('control','trial'))
    funds._same(pair,'core.json')
    result=json.loads((pair[0]/'core.json').read_text())
    check(result['frames']==10460 and result['state']['10460']['player']==grove.player_check.ABC,
          'Missing ABC field visit')
    for d,digest in zip(pair,(r.sha(base),r.sha(image))):
        check((d/'image.sha256').read_text().strip()==digest,'Wrong ABC image')
    for name in grove.player_check.ENGLISH_SHOTS.values():
        if name=='profile' and ages_changed:
            a,b=[Image.open(d/'profile.png').convert('RGB') for d in pair]
            check(ImageChops.difference(a,b).getbbox()==(131,34,157,44),'Changed ABC setup')
        else:
            funds._same(pair,name+'.png')


def gallery(root,*,portrait=False):
    title='Portrait HP and LP' if portrait else 'Character ages'
    summary=('Party menu spacing with LP one slot to the left. The right panel keeps the original numbers.'
             if portrait else 'Star and weapon choices use the roster’s ten-pixel spacing. The title and yr stay in place.')
    parts=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Character setup</title><style>
body{{max-width:1100px;margin:auto;padding:3vw;background:#101c27;color:#f3f6fb;font:17px/1.5 system-ui}}
h1,h2{{line-height:1.15}}h2{{margin:1.6em 0 .55em}}header,section{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
header{{position:sticky;top:0;background:#101c27;padding:.7em 0;z-index:2;color:#abcaff}}
header b+b,a{{color:#7ce4c3}}img{{width:100%;image-rendering:pixelated}}
.crop{{overflow:hidden;position:relative;aspect-ratio:224/42;background:#091a23}}
.crop img{{position:absolute;top:-23.80952%;left:-14.28571%;width:228.57143%}}
</style><h1>{title}</h1><p>{summary} Open a screenshot for the original Mesen capture.</p>
<header><b>Before · 16 pixels</b><b>After · 10 pixels</b></header>''']
    for key in (*ROUTES[:8],'wide','cycle'):
        names=('profile',) if portrait else ('starsBack','weaponsFinal') if key=='cycle' else ('stars','weapons')
        for name in names:
            caption={'wide':'Sarah as WWWWWWWW','cycle':'Julian after cycling both lists'}.get(key,key)
            label='Confirmation' if portrait else 'Star of destiny' if name.startswith('stars') else 'Signature weapon'
            parts.append(f'<h2>{caption} · {label}</h2><section>')
            for side in ('control','trial'):
                src=f'{side}/{key}/{name}.png'
                pic=f'<img alt="{caption} {label} {side}" src="{src}">'
                parts.append(f'<a href="{src}"><div class="crop">{pic}</div>{pic if key in ("Julian","wide","Monika") else ""}</a>')
            parts.append('</section>')
    parts.append('</html>')
    (root/'index.html').write_text('\n'.join(parts))
