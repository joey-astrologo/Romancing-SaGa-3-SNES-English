"""Combine the throne, compact lists and centered battle spells on Laurel."""
from concurrent.futures import ThreadPoolExecutor
import shutil
from . import laurel, laurel_palace as throne, holly_center as center, larch_levels as levels
from .remaster import check

h=laurel.holly
r=h.r
ROOT=r.WORK/'hawthorn'
join=h.larch.yew.join


def images():
    parent=laurel.build()
    scene=throne.build(parent)
    check(r.sha(scene)==throne.SHA,"Unexpected throne trial")
    old=levels.original()
    menus=levels.edits(old)
    price=laurel.costs_trial()
    check(r.sha(price)==laurel.COSTS_TRIAL,"Unexpected uncorrected list")
    fixed=levels.reader(price)
    check(r.sha(fixed)==levels.JOINED and r.sha(join(fixed,old,menus))==levels.FINAL,
          "Unexpected cost correction")
    out=bytearray(fixed)
    h.larch.juniper_merge.overlay(out,parent,scene,throne.AREAS)
    base=h.larch.yew.ash.pine.join.banner.checksum(out)
    source=center.parent.CART.read_bytes()
    for module in (center.parent,center.short,center):
        edits=module.edits(source)
        source,base=join(source,source,edits),join(base,source,edits)
        check(r.sha(source)==module.SHA,"Unexpected spell trial")
    return base,join(base,old,menus)


EARLY_BASE='a289c0d722a1b3e5f11d97fd0f69d272ad9167e3f9a4d9a13f2a74e6db75ab5e'
EARLY='0e3dbb60b0ea610a1761026cef438f0cddb7cb2d3f7c01ca59dd19fb1f5f5aa8'


FIRST_BASE='8a714d890e41667b727dd9146254e78e1ef9fab484b983d1c0ed28de893092bb'
FIRST='3d75debf2546b1a022eb2cb0dbc978868e8cd62093cc444b129fa21d7a4f3287'


BASE='6f7d4b1ea4e6852db57ee1b665913253fdfdb54bbe2b28419b9b2e083a03b1ff'
SHA='4a032320cf440bfb4d5dc188ae6453dd23a159f7ebefc5bd3da99b92d8faffab'


def first_guard(image):
    # Widths below seven already return via the BCC at EA:0F66. Seven
    # follows Cedar. Only eight should enter the new spell checks.
    check(image[0x2a0ee0:0x2a0eeb]==bytes.fromhex('08c22048a580c90700d07b') and
          image[0x2a0f55:0x2a0f5d]==bytes.fromhex('c22068285c40e1ff') and
          image[0x2a0f66:0x2a0f6c]==bytes.fromhex('90ef5c80a35b') and
          image[0x3fe140:0x3fe14b]==bytes.fromhex('08c22048a5aac9c002d023') and
          image[0x5ba380:0x5ba385]==bytes.fromhex('c90800d05b') and
          image[0x5ba3e4:0x5ba400]==bytes(28),'Changed width dispatch')
    # A and P are already saved in the same order and width as FF:E140.
    # Skip the redundant restore and re-save. The two branches balance
    # the time to FF:E144, which reloads A and compares before using flags.
    return join(image,image,[(0x5ba384,b'\x63'),(0x5ba3e8,bytes.fromhex('80005ceea35b5c44e1ff'))])


def width_guard(image):
    # Reuse the original saved A and P for actors other than Thomas.
    # FF:E144 loads A and compares before using flags. This bypasses
    # the restore and save at EA:0F55 and FF:E140 for an equivalent stack.
    first_guard(image)
    check(image[0x5ba3d6:0x5ba3dd]==bytes.fromhex('a29c04cad0fdfa'),
          'Changed spell delay')
    # Two NOPs keep the ordinary path on schedule. For Thomas, reload
    # width and balance this test against five iterations of the delay.
    gate=bytes.fromhex('a59e c97915 f006 eaea 5c44e1ff a580 8000 c90800 4c80a3')
    return join(image,image,[(0x2a0f69,bytes.fromhex('e8a35b')),
                             (0x5ba3d7,b'\x97'),(0x5ba3e8,gate)])


def build():
    pair=images()
    check(tuple(map(r.sha,pair))==(EARLY_BASE,EARLY),"Wrong Hawthorn")
    fixed=tuple(map(width_guard,pair))
    check(tuple(map(r.sha,fixed))==(BASE,SHA),"Wrong width correction")
    return fixed


def extra(root,image):
    tasks=[]
    for k in (*center.LABELS,*center.short.ROWS,*(n for n in center.parent.ROWS if n not in center.LABELS),
              *h.magic.ROWS,*h.magic.parent.ROWS):
        driver=('holly_short' if k in center.short.ROWS else 'holly_center' if k in center.LABELS
                else 'larch_strips' if k in center.parent.ROWS else 'larch_magic')
        for mode in center.short.yew.SCENES:
            tasks.append((root/mode/f'{k:02x}',driver+'.lua'))
    tasks.extend((root/f'{k:02x}','ash_actions.lua')for k in h.magic.a.PINS)
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(levels.costs.spell_menu.capture,path,image,script=script) for path,script in tasks]
        for job in jobs:
            job.result()


def capture(root):
    base,image=build()
    root.mkdir(parents=True)
    shutil.copytree(throne.ROOT/'evidence/control',root/'throne/control')
    with ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(h.campaign,root,image,candidate=SHA,prepared=True,spell_checks=extra),
              pool.submit(h.additional,root,image,candidate=SHA),
              pool.submit(throne.capture,root/'throne/trial',image,candidate=SHA),
              pool.submit(levels.replay,root/'levels',base,image)]
        for job in jobs:
            job.result()
    throne.capture(root/'throne/samples/trial',image,candidate=SHA,checkpoint=root/'throne/trial/entry.bin')
    shutil.copytree(throne.ROOT/'evidence/samples/control',root/'throne/samples/control')


def check_spell(d,k,scene,*,candidate=SHA):
    check((d/scene/f'{k:02x}'/'sha256.txt').read_text().strip()==candidate,'Wrong trial spell')
    if k in center.LABELS:
        return center.compare(center.ROOT,k,scene,trial=d)
    if k in center.short.ROWS:
        return center.short.compare(center.ROOT,k,scene,trial=d)
    return center.parent.compare(center.parent.PAIR,k,scene,trial=d,candidate=candidate)


def spells(root,*,candidate=SHA):
    d=root/'magic'
    water=center.ROOT/'trial/c0'
    before,after=[(folder/'clocks.tsv').read_text().splitlines()for folder in (h.magic.ROOT/'trial/c0',water)]
    delta=[(x.split()[1],int(y.split()[2])-int(x.split()[2]))for x,y in zip(before,after)if x!=y]
    check(delta==[('C2CC1E',772),('C2CC37',760)] and len(before)==len(after)
          and all(x.split()[:2]+x.split()[3:]==y.split()[:2]+y.split()[3:] for x,y in zip(before,after)),
          'Different Water of Life timing')
    original=h.magic_panels(root,candidate=candidate,water=(water,center.SHA))
    cases=[check_spell(d,k,mode,candidate=candidate) for k in (*center.parent.ROWS,*center.short.ROWS)
           for mode in center.short.yew.SCENES]
    return dict(previous=original,cases=cases,frames=sum(row['frames']for row in cases),
                commands=original['previous']+(len(cases)+len(original['rows']))//3)


ROUTES={'laurel':(laurel.ROOT/'clean',laurel.SHA),'hawthorn':(ROOT/'actor',SHA)}


def mobility(root,*,capture=False):
    from . import ash_roam as walk
    from unittest.mock import patch
    with patch.dict(walk.CARTS,ROUTES,clear=True):
        if capture:
            with ThreadPoolExecutor(3)as pool:
                jobs=[pool.submit(walk.capture,root,(side,i)) for i in range(8)for side in ROUTES]
                for job in jobs:
                    job.result()
        results=walk.verify(root)
    return dict(counts=walk.counts([v for pairs in results.values()for v in pairs]),pairs=results)


def items(root,image):
    # Two early Mesen logs contain a second terminal callback. Require
    # the exact original controller and memory traces from a fresh run.
    repeats={}
    for case in ('depetrifier','supreme'):
        early=(root/case/'trace.tsv').read_bytes()
        if early.endswith(b'10149\tdone\t10149\n'):
            d=root.parent/'retry'/case
            check(early==(d/'trace.tsv').read_bytes()+b'10149\tdone\t10149\n','Unexpected extra frame')
            repeats[case]=d
    return h.larch.yew.items.cypress.verify_battles(root,image,candidate=SHA,repeats=repeats)


def encounters(root,candidate):
    from . import forest_outcome as fo
    check(candidate==SHA,'Wrong forest cartridge')
    result=[]
    for i in range(8):
        a,b=[d/'forest'/str(i) for d in (laurel.ROOT/'clean',root)]
        row=fo.compare(fo.record(a,laurel.SHA,i),fo.record(b,SHA,i),i)
        diff=sorted(key for key in fo.forest.frames(i,True,None).values()
                    if (a/(key+'.png')).read_bytes()!=(b/(key+'.png')).read_bytes())
        check(diff==(['back','later','roaming'] if i else []),'Changed before leaving Inventory')
        row['changed']=diff
        result.append(row)
    check([x['next_delta'] for x in result]==[0,94,-276,None,-112,-276,170,None],
          'Unexpected subsequent encounters')
    return dict(frames=sum(x['frames']for x in result),runs=result)


def verify(root):
    base,image=build()
    report=laurel.story(root,image,candidate=SHA,compare_items=encounters)
    report['throne']=throne.verify_pair(root/'throne',candidate=SHA)
    report['samples']=throne.checkpoints(root/'throne',report['throne']['differences'])
    report['magic']=spells(root)
    report['items']=items(root,image)
    report['menus']=levels.verify(root/'levels',base,image)
    report['safety']=h.safety(root,image,candidate=SHA,throne=True)
    report['exits']=mobility(root.parent/'exits')
    return report


def split_exits(root,*,capture=False):
    from . import ash_roam as walk
    from unittest.mock import patch
    result={}
    with patch.dict(walk.CARTS,ROUTES,clear=True):
        if capture:
            with ThreadPoolExecutor(3)as pool:
                jobs=[pool.submit(walk.capture,root,(side,i),count=120,split=True)
                      for i in (3,7)for side in ROUTES]
                for job in jobs:
                    job.result()
        for i in (3,7):
            a,b=[walk.samples(root,i,side,count=120,split=True) for side in ROUTES]
            pairs=[walk.pair(x,y)for x,y in zip(a,b)]
            result[i]=dict(counts=walk.counts(pairs),pairs=pairs)
    return result


def gallery(root,report):
    import os,json
    from html import escape
    check(report['sha256']==report['safety']['routing']['sha256']==SHA and
          report['throne']['boss']==6684 and report['magic']['commands']==36 and
          report['safety']['saves']['reloads']==27,'Incomplete evidence')
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Hawthorn · Romancing SaGa 3</title><style>
body{margin:auto;max-width:1130px;padding:3vw;color:#edf3ea;background:#101e24;font:17px/1.55 system-ui}
h1,h2,h3,summary{font-family:Georgia;color:#ffe2aa;font-weight:normal}h1{font-size:clamp(3em,9vw,6em);margin:0}
h2{font-size:2rem;margin:1.8em 0 .5em;border-top:1px solid #446167;padding-top:1em}
p{max-width:76ch}a,small{color:#96e0cd}nav{display:flex;flex-wrap:wrap;gap:1.3em}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em;margin:1em 0}img{display:block;width:100%;image-rendering:pixelated}
figure{margin:0}figcaption{margin:.5em 0}summary{cursor:pointer;font-size:1.25rem}details{padding:.5em 0}
@media(max-width:680px){section{grid-template-columns:1fr}}code{overflow-wrap:anywhere}
</style><small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE 8 MiB TEST</small><h1>Hawthorn</h1>
<nav><a href="#spells">Battle spells</a><a href="#palace">The throne</a><a href="#menus">Menu figures</a>
<a href="../../story-map/hawthorn/index.html">Story coverage</a><a href="#checks">Tests and limits</a></nav>
<h2 id="spells">Sparkling Mist and Flashfire</h2>
<p>The new signs match your choice exactly. Both have 40 pixels of space at either end and three pixels before the exclamation mark. These are captures from Mesen. Select any picture to open the original.</p>''']
    def pair(left,right,first,second):
        page.append('<section>')
        for f,title in ((left,first),(right,second)):
            check(f.is_file(),'Missing image '+str(f))
            path=escape(os.path.relpath(f,root))
            page.append(f'<figure><figcaption>{escape(title)}</figcaption><a href="{path}"><img alt="{escape(title)}" loading="lazy" src="{path}"></a></figure>')
        page.append('</section>')
    for k in center.LABELS:
        part=f'assisted/{k:02x}/speech.png'
        name=center.parent.ROWS[k][0]
        pair(center.parent.PAIR/'trial'/part,root/'magic'/part,'Previous trial · '+name,'Hawthorn · '+name)
    page.append('''<h3>15 additional commands and announcements</h3>
<p>The last trial covered 21 of 42 spells. This one reaches 36. All use Thomas’s first command position. The tests substitute spell IDs and provide enough MP and enemy HP to see each cast. They also check the six-MP and disabled versions.</p>''')
    for k,(name,*_)in {**center.parent.ROWS,**center.short.ROWS}.items():
        page.append('<details><summary>'+escape(name)+'</summary>')
        source=(center.ROOT if k in center.short.ROWS else center.parent.PAIR)/'control'
        for mode,file in [('list','command'),('assisted','speech'),('dim','command')]:
            part=f'{mode}/{k:02x}/{file}.png'
            label={'list':'Six MP','assisted':'Assisted cast','dim':'Zero MP'}[mode]
            pair(source/part,root/'magic'/part,'Earlier · '+label,'Hawthorn · '+label)
        page.append('</details>')
    page.append('''<h2 id="palace">The throne of Loanne</h2>
<p>Khalid reaches the throne room after meeting Katarina. The three Steam speeches take nine reading stops. One extra press advances the longer English introduction. The live words Loanne and Godwin have five-pixel gaps.</p>''')
    for i in range(1,10):
        pair(root/f'throne/control/throne{1 if i==2 else i}.png',root/f'throne/trial/throne{i}.png',
             'Laurel · '+('Same opening window' if i==2 else 'Japanese scene'),f'Hawthorn · Stop {i} of 9')
    pair(root/'throne/trial/strike.png',root/'throne/trial/after.png','Hawthorn · Battle','Hawthorn · After victory')
    page.append('''<h2 id="menus">Skills and Spells</h2>
<p>Defense, attributes and levels use ten-pixel spacing. The comparison cartridge already has compact costs. The <a href="../../larch-costs/index.html">earlier cost study</a> shows the original spacing. The combined build uses the corrected transfer routine.</p>''')
    for key,frame,title in [('skills',13530,'Skills'),('spells',13830,'Spells'),('spells',14460,'Squall'),('wide',13560,'Boundary values · assisted')]:
        d=root/'levels'/key
        pair(d/f'base/{frame}.png',d/f'trial/{frame}.png','Costs only · '+title,'Hawthorn · '+title)
    page.append('''<h2 id="checks">What the tests establish</h2>
<p>All 6,684 battle frames and party records agree. Of 85 temporary memory differences, 82 show adjacent values a frame apart. The other three intermediate values remain unexplained. All agree at the next refresh.</p>
<p>The first fight, items and party agree for all eight item routes. Later roaming varied on seven. In 128 paired menu exits, enemies made contact within the observation window 107 times on Laurel and 100 times on Hawthorn. These runs share checkpoints and cannot establish a general encounter rate.</p>
<p>Three emulator cores passed 27 reloads. This remains a partial translation. Use separate saves. The later thank-you scene, padded clock and final six battle spells are separate trials. Physical testing of this image is pending.</p>
<nav><a href="results.json">Recorded checks</a><a href="../../../docs/hawthorn.md">Rebuild and notes</a>
<a href="../../laurel/clean/index.html">Earlier gallery</a></nav>''')
    page.append(f'<p><code>{SHA}</code></p></html>')
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(page))


def stage(image):
    from pathlib import Path
    import tempfile,os
    check(r.sha(image)==SHA,'Expected verified Hawthorn')
    path=r.WORK/'hawthorn-hardware/RS3-Hawthorn-ExHiROM.sfc'
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        with tempfile.TemporaryDirectory(dir=path.parent)as tmp:
            candidate=Path(tmp)/path.name
            candidate.write_bytes(image)
            check(candidate.read_bytes()==image,'Changed cartridge')
            os.link(candidate,path)
    check(path.read_bytes()==image,'Existing file differs')
    return path


if __name__=='__main__':
    import argparse
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    task=parser.add_mutually_exclusive_group(required=True)
    task.add_argument('--capture',type=Path)
    task.add_argument('--recheck',type=Path)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    root=(args.capture or args.recheck).resolve()
    if args.capture:
        capture(root)
    result=verify(root)
    gallery(root,result)
    if args.stage:
        print(stage((root/'test.sfc').read_bytes()))
