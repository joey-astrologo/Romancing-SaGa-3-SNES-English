"""Optional party HP and LP for translated dessert aliases."""
from concurrent.futures import ThreadPoolExecutor
from . import hemlock_aliases as names, party_digits
from .remaster import check

r=names.r
ROOT=names.ROOT/'compact'


def edits(base):
    check(r.sha(base)==names.SHA,'Expected the eight English aliases')
    check(base[0x5e7000:0x5e7000+0x100]==names.name_entry.assemble('party_digits')[:256] and
          base[0x5e7056:0x5e7058]==b'\xb0\x40' and base[0x5e709a:0x5e70ba]==bytes(32) and
          base[0x5e710a:0x5e710d]==bytes.fromhex('204070'),'Unexpected party renderer')
    check(all(names.tiles(s)[384:]==bytes(128) for s in names.NAMES),'Digit slots occupied')
    code=names.name_entry.assemble('hemlock_alias_digits')
    check(len(code)==32,'Changed compact selector extent')
    return [(0x5e7057,b'\x42'),(0x5e709a,code)]


def apply(base):
    return names.yew.join(base,base,edits(base))


def replay(root,base,image):
    check(image==apply(base),'Unrecognized compact trial')
    seeds=names.batteries()
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(names.capture,root/m,image,seeds[m]) for m in names.MODES]
        for job in jobs:
            job.result()


SHA='0fe5f3502ca05f2d9d193a0562a63a04ea73db3f365608f9fc7a551ae072294c'


def remap(previous,f,cart,hp,lp):
    """Name tail and all copies of the second member’s status tiles."""
    v=bytearray(previous)
    active=840<=f<=2760 or f==3240
    if active:
        check(v[0x11e0:0x1260]==bytes(128),'Overlapping alias')
        v[0x11e0:0x1260]=party_digits.tiles(cart,hp)+party_digits.tiles(cart,lp)
    if active or f in (3300,3360):
        for pos in ((0x8a4e,0x924e,0xb24e) if active else (0x8a4e,0x924e)):
            check(v[pos:pos+16]==bytes.fromhex('a6210020b621b4210020a821ac21aa21'),'Original HP/LP')
            for start in (pos-116,pos-52):
                v[start:start+4]=b'\x00 '*2
            v[pos:pos+16]=bytes.fromhex('a6211e2120210020a821222124210020')
            for offset in (66,72):
                v[pos+offset:pos+offset+2]=bytes(2)
    return bytes(v)


def pixels(a,b,f):
    from PIL import Image,ImageChops
    for d in (0,1,-1,2,-2,3,-3):
        control,trial=(Image.open(p/f'{f+d}.png').convert('RGB') for p in (a,b))
        diff=ImageChops.difference(control,trial)
        if names.SHOTS[f]==110:
            ink=lambda im,x,w:party_digits.foreground(im,x,144,w,(8,8,8))
            check(ink(control,192,16)==ink(trial,176,16),'Changed LP label')
            for x,y in ((144,128),(208,192)):
                previous=ink(control,x,32)
                check(previous and {(i-4-6*(i//16),j) for i,j in previous}==ink(trial,y,48),
                      'Changed HP/LP digit shape or pitch')
            diff.paste(0,(128,144,240,158))
        if diff.getbbox() is None:
            return d
    raise ValueError(f'Unexplained compact difference at {b} {f}')


def verify(root,base,image,*,matrix=names.ROOT/'matrix'):
    check(image==apply(base) and r.sha(image)==SHA,'Expected the compact layer')
    results={}
    for mode,seed in names.batteries().items():
        a,b=matrix/mode/'trial',root/mode
        slot=names.slot_id(mode)
        alias=33<=slot<=40
        before=names.traces(a,names.SHA,seed,slot,translated=alias)
        after=names.traces(b,SHA,seed,slot,translated=alias)
        for x,y,label in zip(before,after,('state','display','dispatch')):
            check(x==y,f'Changed {mode} {label}')
        for f in [300,*range(720,3361,60)]:
            party=(a/f'{f}.party').read_bytes()
            check(len(party)==1280 and party==(b/f'{f}.party').read_bytes(),'Changed party')
            v=(a/f'{f}.vram').read_bytes()
            hp,lp=int.from_bytes(party[150:152],'little'),party[152]&127
            if alias and f>=720:
                check((hp,lp)==(65,10),'Changed saved HP or LP')
                v=remap(v,f,base,hp,lp)
            check(len(v)==65536 and v==(b/f'{f}.vram').read_bytes(),f'{mode} {f} VRAM')
        shifts={f:pixels(a,b,f) if alias else names.pixels(a,b,f,None,set(),set()) for f in names.SHOTS}
        results[mode]=dict(states=len(after[0]),brightness=len(after[1]),frames=46,images=shifts)
    return results


def gallery(root=names.ROOT):
    import json
    base=names.CART.read_bytes()
    trial=names.apply(base)
    result=dict(names=names.verify(root/'matrix',base,trial),digits=verify(root/'compact',trial,apply(trial)))
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tatyana in the party</title><style>
body{max-width:1120px;margin:auto;background:#152733;color:#efe5cf;font:17px/1.5 system-ui;padding:3%}
h1{font:42px Georgia}h2{color:#f6d291}a,small{color:#9ce3ce}summary{cursor:pointer}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:16px}
figure{margin:0}img{image-rendering:pixelated;width:100%}p{max-width:76ch}</style>
<main><small>MYULES / MENU TRIAL</small><h1>Tatyana in the party</h1>
<p>Souffle comes from the controller-only recruitment. The other seven rolls use assisted recruitment.
Each panel starts with a fresh boot and the matching game save. The English labels use the Steam spellings.
All eight fit without shortening.</p>
<p>Each pair shows the original menu and the English name with the same ten-pixel HP and LP spacing as Katarina.
The older Skills list loses some category labels after Equipment. The separate repair is outside this comparison.</p>
<p><a href="results.json">Verification results</a></p>''']
    def pair(mode,f,label):
        page.append('<section>')
        for k,side in ((f'matrix/{mode}/control','Before'),(f'compact/{mode}','After')):
            file=f'{k}/{f}.png'
            page.append(f'<figure><figcaption>{side} · {label}</figcaption><a href="{file}"><img src="{file}" loading="lazy" alt="{side} {label}"></a></figure>')
        page.append('</section>')
    for mode in ('roll4','roll1',*[m for m in names.MODES if m not in ('roll4','roll1')]):
        row=result['names'][mode]
        title=row['name'] or 'Neighbor check'
        page.append(f'<h2 id="{mode}">{title} · ID {row["id"]}</h2>')
        if not row['name']:
            page.append('<p>Assisted boundary case. The probe sets the adjacent ID after reload. Both menus must keep the original name and spacing.</p>')
        pair(mode,1080,'Party and status')
        page.append(f'<a href="matrix/{mode}/trial/1080.png">Name only, original number spacing</a>')
        if mode in ('roll4','roll1'):
            pair(mode,1200,'Equipment')
        page.append('<details><summary>More screens</summary>')
        for f,label in ((1200,'Equipment'),(1680,'Skills'),(2280,'Spells'),(3000,'Formation'),(3240,'Return')):
            if f!=1200 or mode not in ('roll4','roll1'):
                pair(mode,f,label)
        page.append('</details>')
    (root/'index.html').write_text(''.join(page)+'</main></html>')
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
