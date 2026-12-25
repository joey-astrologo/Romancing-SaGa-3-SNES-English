"""Private refresh of the menu atlas on entry to Skills after Equipment."""
from . import hemlock_alias_digits as d, tech_categories as category
from .remaster import check

r=d.r
ROOT=d.names.ROOT/'categories'


def source():
    return d.apply(d.names.apply(d.names.CART.read_bytes()))


def edits(base):
    check(r.sha(base)==d.SHA,'Expected alias trial with digit spacing')
    code=d.names.name_entry.assemble('hemlock_categories')
    at=0x5da200
    check(len(code)<256 and base[at:at+len(code)]==base[at-0x400000:at-0x400000+len(code)],
          'Occupied refresh mirror')
    check(base[0x53d5f:0x53d64]==bytes.fromhex('a9038d7f3d') and
          base[0x5dfc92:0x5dfc9f]==bytes(13) and
          base[0x5dfcc0:0x5dfcc2]==bytes.fromhex('d010'),'Unexpected Skills dispatch')
    # The C0 branch at 5D:FCC0 normally dispatches non-cost requests
    # through FCD2 to FCB0. A16 still holds $372a. A compare and a
    # not-taken branch replace a redundant absolute load of that word.
    return [(0x53d5f,bytes.fromhex('2200a25dea')),(at,code),
            (0x5dfc92,bytes.fromhex('c9c006 f004 5cb3fc5d 5c40a25d')),(0x5dfcc1,bytes([0xd0]))]


def apply(base):
    result=d.names.yew.join(base,base,edits(base))
    check(r.sha(result)==SHA,'Changed category cartridge')
    return result


SHA='055d9bc0efa5303a4953a749ba946a10562e279a9ae70c1ad6f72f3cf921e43f'


def replay(root,base,image):
    check(image==apply(base) and r.sha(image)==SHA,'Unexpected repair')
    _replay(root,base,image)


def _replay(root,base,image):
    seed=d.names.batteries()['roll4']
    with d.ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(d.names.capture,root/route/side,rom,seed,driver='hemlock_categories.lua')
              for route in ('equipment','direct') for side,rom in (('before',base),('after',image))]
        for job in jobs:
            job.result()
    from . import larch_costs
    larch_costs.nested(root/'six',base,image)


def screen(a,b,f,*,cursor=None):
    from PIL import Image,ImageChops
    file=f'{f}.png' if cursor is None else f'{f}.row.png'
    old,new=[Image.open(p/file).convert('RGB') for p in (a,b)]
    check(old.size==new.size==(512,448),'Skills menu dimensions')
    diff=ImageChops.difference(old,new)
    for i,label in enumerate(category.LABELS):
        top=30+i*32
        color=(8,8,8) if i<9 else (0,0,255)
        expected={(x,2*y+j) for x,y in category.latin.compose(label,category.batch.FONT)[0] for j in (0,1)}
        actual={(x,y) for y in range(32) for x in range(64) if new.getpixel((320+x,top+y))==color}
        check(expected==actual,'Incorrect displayed label '+label)
        if cursor is None and i>=5:
            diff.paste(0,(320,top,384,top+32))
    if cursor is not None:
        check(r.sha(new.crop((262,46+32*cursor,274,58+32*cursor)).tobytes())[:16]==category.HAND,
              'Wrong cursor at '+str(f))
    box=(40,22,88,88)
    if cursor is not None and diff.crop(box).getbbox():
        phases={Image.open(a/f'{n}.row.png').convert('RGB').crop(box).tobytes()
                for n in range(1200,2011,90) if n!=f}
        check({old.crop(box).tobytes(),new.crop(box).tobytes()}<=phases,'Unknown walking pose')
        diff.paste(0,box)
    check(diff.getbbox() is None,f'Changed surrounding screen at {f}')


def verify(root,base,image):
    check(apply(base)==image and r.sha(image)==SHA,'Unexpected category patch')
    return _verify(root,base,image)


def _verify(root,base,image):
    data=category.pack()[0]
    seed=d.names.batteries()['roll4']
    result={}
    for route,frame in [('equipment',1652),('direct',1142)]:
        a,b=(root/route/side for side in ('before','after'))
        for p,sha in ((a,r.sha(base)),(b,r.sha(image))):
            check((p/'sha256.txt').read_text()==sha and
                  (p/'initial.srm').read_bytes()==seed==(p/'final.srm').read_bytes(),'Wrong ROM or SRAM')
        old,new=[r.read_trace(p) for p in (a,b)]
        def event(records,key):
            return [(f,v) for f,k,v in records if k==key]
        check(event(old,'done')==event(new,'done')==[(3360,'3360')],'Incomplete replay')
        check(event(old,'state')==event(new,'state') and len(event(new,'state'))==2681,'Changed game state')
        draw=lambda rows:[(f,v.split()[:-2]) for f,v in event(rows,'draw')]
        check(draw(old)==draw(new),'Changed actor names')
        light=lambda rows:[(f,v.rsplit(' ',1)[0]) for f,v in event(rows,'beam')]
        x,y=light(old),light(new)
        check(len(x)==len(y) and [(i,j) for i,j in zip(x,y) if i!=j]==
              [((frame,'15 244'),(frame,'15 255'))],'Unexpected blanking shift')
        plans=[]
        for records in (old,new):
            plans.append([(f,v.split()[0],*v.split()[3:]) for f,v in event(records,'dma')])
        extra=(frame,'5DA279','6800','D7F600','06C0')
        check(plans[1].count(extra)==1 and plans[0]==[x for x in plans[1] if x!=extra],
              'Unexpected DMA request')
        check([(f,int(v.split()[1])) for f,v in event(new,'dma') if v.startswith('5DA279')]==
              [(frame,229)],'Repair transfer outside expected blank')
        if route=='equipment':
            check((1120,'C5F4A3','6BE0','7E2B28','0500') in plans[0],'Missing Equipment upload')
        for f in [300,*range(720,3361,60)]:
            v=bytearray((a/f'{f}.vram').read_bytes())
            if route=='equipment' and 1680<=f<=2760:
                check(v[0x6800:0x6be0]==data[:0x3e0] and v[0x6be0:0x6ec0]!=data[0x3e0:],
                      'Unexpected lower category contents')
                v[0x6800:0x6ec0]=data
            check(len(v)==65536 and v==(b/f'{f}.vram').read_bytes(),'Changed VRAM at '+str(f))
            check((a/f'{f}.party').read_bytes()==(b/f'{f}.party').read_bytes(),'Changed party')
        if route=='equipment':
            for f in (1680,1740):
                screen(a,b,f)
        else:
            for i in range(10):
                screen(a,b,1200+90*i,cursor=i)
        result[route]=dict(states=2681,frames=46,original_dma=len(plans[0]),extra=extra,
                           unblank=[244,255],rows=10)
    result['six']=six(root/'six',base,image)
    return result


def gallery(root=ROOT):
    base=source()
    return _gallery(root,verify(root,base,apply(base)))


def _gallery(root,report):
    import json
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Skills after Equipment</title><style>
body{background:#142632;color:#f0e8cc;max-width:1070px;padding:3%;margin:auto;font:17px/1.5 system-ui}
h1{font:40px Georgia}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,395px),1fr));gap:20px}
a,small{color:#b4e4d5}figure{margin:0}img{image-rendering:pixelated;width:100%}</style>
<main><small>MENU CHECK / EQUIPMENT TO SKILLS</small><h1>Restoring the lower five rows</h1>
<p>Equipment reuses the graphics for Spear, Bow, Martial, Ward and Forget. Opening Skills now reloads the lettering before the categories appear. Both runs use the same save and button presses.</p>''']
    for route,file,title in [('equipment','1680.png','Souffle after Equipment'),
                             ('direct','2010.row.png','Katarina, straight to Skills')]:
        page.append(f'<h2>{title}</h2><section>')
        for side in ('before','after'):
            path=route+'/'+side+'/'+file
            page.append(f'<figure><figcaption>{side.title()}</figcaption><a href="{path}"><img src="{path}" alt="{title} {side}"></a></figure>')
        page.append('</section>')
    page.append('<p><a href="results.json">Paired checks</a></p></main></html>')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def six(root,base,image):
    from . import larch_costs
    a,b=[root/s/'forget' for s in ('base','costs')]
    for p,rom in ((a,base),(b,image)):
        check((p/'sha256.txt').read_text().strip()==r.sha(rom),'Wrong six-member run')
    old,new=[(p/'trace.tsv').read_bytes() for p in (a,b)]
    check(old==new and old.splitlines()[-1].split()==[b'15110',b'done',b'0'],'Changed game event')
    old,new=[(p/'live.bin').read_bytes() for p in (a,b)]
    size=5796
    check(len(old)==1481*size and old==new,'Changed live menu state')
    for i in range(1481):
        f=13620+i
        expected=bytes([15,17,110] if f<14311 else [15,110] if f<14731 else [15,110,17])
        check(old[i*size+0x237:i*size+0x23f]==expected.ljust(8,b'\xff') and
              old[i*size+0x319]==6,'Forget or relearn changed')
    old,new=[(p/'drawing.tsv').read_text().splitlines() for p in (a,b)]
    changes=[(x.split()[:2],x[-4:],y[-4:]) for x,y in zip(old,new) if x!=y]
    check(len(old)==len(new) and changes==[(['13621','C543BD'],'0001','3B01'),
          (['13622','C5F4F1'],'0204','0604')] and all(x[:-4]==y[:-4] for x,y in zip(old,new)),
          'Unexpected display register differences')
    old,new=[larch_costs._beam(p,13400,15100) for p in (a,b)]
    check([(f,y,new[f][0]) for f,(y,h) in old.items() if new[f][0]!=y]==[(13622,244,255)],
          'Late transfer')
    return dict(frames=1481,bytes=size*1481,unblank=[244,255],changed_high_bytes=changes)
