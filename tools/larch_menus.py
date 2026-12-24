"""Private Larch checks against the seven recorded Yew Defense scenarios."""
from concurrent.futures import ThreadPoolExecutor
from . import yew_defense as defense, larch, stack_digits
from .remaster import check

r=defense.r
gear=defense.gear
digits=defense.digits
ROOT=r.WORK/'larch-menus'
CART=larch.ROOT/'full/test.sfc'
SHA='f35a29351c7f0e08aed11466bec3b92d6ce537f9d6db0e0a091c3d3222855df6'
CASES=('julian','normal','limits/wide','wide','bag','switch','group')
ADDITIONAL=('normal','restore')


def _counts(path,image):
    path.parent.mkdir(parents=True,exist_ok=True)
    digits.target.pine.join.skills.creation_cedar.capture(path,image,2,driver='stack_watch.lua')


def capture(root,image):
    check(r.sha(image)==SHA,'Wrong Larch menu image')
    tasks=[(gear.capture if mode in gear.MODES else defense.assist,root/mode/'trial') for mode in CASES]
    tasks.extend((digits.capture,root/'single'/m/'trial') for m in ADDITIONAL)
    tasks.append((_counts,root/'counts'))
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(fn,path,image) for fn,path in tasks]
        jobs.append(pool.submit(_counts,root/'counts-control',defense.apply(defense.original())))
        for job in jobs:
            job.result()


# Pin individual recordings from the verified 8ff3c99d candidate. Hash only
# machine observations. Walking animation can differ in the PNG snapshots.
EXPECTED={
    'julian':'0da2565a994aa8e79d72ec6961399976ac2508e06a049966a5e4237d1b734c5e',
    'normal':'82fee961782d7b63ced61ca1dcf02e5bb6de1cd802bed5acc4e814105d6a4b92',
    'limits/wide':'b7bca3c3d98e08caf4c1b6ac87393dae2ce8e49ccd755226102488444aa90df1',
    'wide':'4d2d7f2395fb773fd37e3d14d471b20ef13e740f418dda64850b0f4f30a0ec10',
    'bag':'0bab440cff4c3b5113822a960ad1109bdff0f9fd578ce15a8e6c21a25266995e',
    'switch':'759a042de37fd1470020e0030630530e2dca13b6dd178329c92514625cdc5a6b',
    'group':'1f24c1cd36e08640428ed2c3565d939b1b46349b1e1334ec12f156203b822593',
}


def observations(path):
    files=sorted(f for f in path.iterdir() if f.suffix in
                 ('.tsv','.party','.bin','.map','.stage','.live','.vram'))
    return ''.join(f.name+' '+r.sha(f.read_bytes())+'\n' for f in files).encode()


def _inputs(path,digest,*,julian=False):
    file='sha256.txt' if julian else 'image.sha256'
    check((path/file).read_text().strip()==digest and (path/'initial.srm').read_bytes()==r.fills()['FF'],
          f'Wrong cartridge or save at {path}')


def _matched(root,mode,image):
    control=defense.ROOT/mode/'trial'
    trial=root/mode/'trial'
    _inputs(control,defense.SHA,julian=mode=='julian')
    _inputs(trial,SHA,julian=mode=='julian')
    old=observations(control)
    check(r.sha(old)==EXPECTED[mode],f'Unexpected Yew Defense evidence for {mode}')
    check(old==observations(trial),f'Changed Larch machine observations for {mode}')
    # Re-run the original formatter and screenshot checks with Larch's
    # glyphs against the earlier native-spacing reference.
    native,_=defense._folders(defense.ROOT,mode)
    _inputs(native,gear.SHA,julian=mode=='julian')
    fn=defense._inventory if mode in defense.BAGS else defense._equipment
    return fn(mode,native,trial,image)


def _inventory(root,mode,image):
    """Check both left party digits and all seven right-side attributes."""
    old=larch.yew.ROOT/'digits/pairs'/mode/'trial'
    trial=root/mode/'trial' if mode in defense.BAGS else root/'single'/mode/'trial'
    _inputs(old,gear.CONTROL)
    _inputs(trial,SHA)
    check(digits.joined.joined_history(mode,trial)==digits.joined.joined_history(mode,old),
          'Changed inventory states')
    check((old/'values.bin').read_bytes()==(trial/'values.bin').read_bytes() and
          (trial/'values.bin').stat().st_size==603*56,'Changed compact attributes')
    for f in range(8100,10441,30):
        a,b=[(p/f'{f}.bin').read_bytes() for p in (old,trial)]
        check(len(a)==1280 and a==b,'Changed Inventory snapshot')
    count=2 if mode in defense.BAGS else 1
    for f in (8100,9600,10110):
        a,b=[(p/f'{f}.vram').read_bytes() for p in (old,trial)]
        check((a if f==8100 else defense._video('switch',f,a))==b,'Unexpected Inventory video change')
        digits.joined.party_screen(trial,image,f,count)
    _inputs(old.parent/'base',larch.yew.BASE)
    packet,_=digits._values(old.parent/'base',trial)
    visible=range(9510,9661,30) if mode=='group' else digits.target.PANELS
    titles=digits.target.sources(image)
    for f in visible:
        pos=(f-9087)*56
        shot=digits.target.status_panel.screenshot(trial,str(f))
        digits._screen(image,shot,packet[pos:pos+56])
        if mode!='group' and (f<=9480 or f==9600):
            actor=(trial/f'{f}.bin').read_bytes()
            slot=int(mode=='switch' and f>=9450)
            digits.target.check_panel(image,titles,actor[128*slot:],shot)
    check(digits._beam(trial)[0]<=258,'Late Inventory display')
    return dict(primary=603,panels=len(visible),party_rows=3*count)


def _counts_check(path,image):
    """Re-open the bag on all 99 legal quantities and compare visible digits."""
    _inputs(path,SHA)
    old=stack_digits.ROOT/'trial'
    _inputs(old,stack_digits.SHA)
    known=path.parent/'counts-control'
    _inputs(known,defense.SHA)
    check(observations(path)==observations(known),'Changed defense quantity trace or beam')
    rows=stack_digits.states(path)
    check(rows==stack_digits.states(old),'Changed original quantity state')
    check(rows[-1]==(11940,'done','11940') and
          [t for t,k,_ in rows if k=='state']==list(range(8130,11941)),
          'Missing quantity frame')
    bags=[(t,list(map(int,v.split()))) for t,k,v in rows if k=='bag']
    check(bags==[(8280+270*i,[1+(8*i+j)%99 for j in range(8)]) for i in range(13)],
          'Missing stack boundary')
    atlas=b''.join(stack_digits.tiles(image,n) for n in range(100))
    check(atlas==image[0x5e1000:0x5e4200],'Unexpected quantity font')
    for page,(_,values) in enumerate(bags):
        panel=digits.target.status_panel.screenshot(path,str(page))
        original=digits.target.status_panel.screenshot(old,str(page))
        # Icon and text area begins right of the animated pointing hand.
        box=(296,46,512,302)
        check(original.crop(box).tobytes()==panel.crop(box).tobytes(),'Changed quantity or item name')
        for row,n in enumerate(values):
            top=46+32*row
            expected={(483-10*i+x,top+2*y+h) for i,c in enumerate(reversed(str(n)))
                      for x,y in digits.digits.glyph(image,int(c)) for h in range(2)}
            actual={(x,y) for x in range(464,496) for y in range(top,top+32)
                    if panel.getpixel((x,y))==(8,8,8)}
            check(expected==actual,f'Wrong quantity {n} at page {page+1}')
    lines=stack_digits.beam(path)
    check(len(lines)==3799 and all(225<=y<262 for y in lines.values()) and
          all(lines[8168+270*i]==252 for i in range(13)),'Changed bag upload timing')
    return dict(pages=len(bags),slots=sum(len(row) for _,row in bags),states=3811)


def verify(root,image):
    check(r.sha(image)==SHA and image==larch.combined(gear.ROM.read_bytes()),'Wrong full Larch image')
    before=defense.apply(defense.original())
    check(image[0x50000:0x60000]==before[0x50000:0x60000] and
          image[0x5c0000:0x600000]==before[0x5c0000:0x600000],
          'Changed field menu code or graphics')
    tests={case:_matched(root,case,image) for case in CASES}
    figures={case:_inventory(root,case,image) for case in digits.target.CASES}
    return dict(sha256=SHA,compared=defense.SHA,menus=tests,figures=figures,
                counts=_counts_check(root/'counts',image))


def gallery(root=ROOT):
    report=verify(root,CART.read_bytes())
    menus=report['menus']
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Larch · Equipment and Inventory</title>
<style>body{background:#111d25;color:#f0f3ef;max-width:1056px;margin:auto;padding:2vw;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:1fr 1fr;gap:1.25rem}p{max-width:80ch}
figure{margin:0}figcaption{color:#efcc83;font-weight:bold}img{display:block;width:100%;image-rendering:pixelated}
@media(max-width:680px){section{grid-template-columns:1fr}}</style>
<main><h1>Larch · Equipment and Inventory</h1>
<p>The seven repeated runs match the earlier menu prototype in video memory, character data and timing.
Every image below is from Larch. Open any image to inspect the original frame.</p><section>''']
    for label,caption,path in (
        ('Julian’s party','Thomas has one active magic school.','julian/trial/13770'),
        ('Katarina’s gear','The selector opens the equipment list.','normal/trial/8160'),
        ('Armor removed','The Silk Shirt returned to the bag. Both defenses are now zero.','normal/trial/8880'),
        ('Display limits','Assisted two-digit defense values, colors and two magic schools.','limits/wide/trial/8040'),
        ('Twig of Life','The test starts with low LP. Both columns show the red warning.','single/restore/trial/9150'),
        ('After recovery','The item restores LP. The second attempt consumes one item.','single/restore/trial/9600'),
        ('Skill Salts','Assisted Julian selected as the second recipient.','switch/trial/9450'),
        ('Barrier Stone','Two members recover in sequence.','group/trial/9630'),
        ('Single-digit stacks','Prepared item quantities from one to eight.','counts/0'),
        ('Stack limit','The last page tests 97, 98 and 99, then wraps to one.','counts/12')):
        out.append(f'<figure><figcaption>{label}</figcaption><a href="{path}.png"><img src="{path}.png" '
                   f'alt="{label}"></a>{caption}</figure>')
    out.append(f'''</section><p>Seven paired routes · {sum(x["states"] for x in menus.values()):,} matched state samples ·
{sum(x["snapshots"] for x in menus.values())} full video snapshots compared.
Separate checks cover four Inventory scenarios and 104 stack slots.</p>
<p>Control <code>{defense.SHA[:8]}</code> · Larch <code>{SHA[:8]}</code></p></main></html>''')
    dest=root/'index.html'
    dest.write_text('\n'.join(out))
    return dest
