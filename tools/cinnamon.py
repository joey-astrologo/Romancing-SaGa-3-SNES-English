"""Test Pidona street, Formation lists and Caldawing together over Sequoia."""
from . import sequoia as s, pidona_street as street, redwood_caldawing as bird
from . import redwood_formations as lists
from .remaster import check

r=s.r
ROOT=r.WORK/'cinnamon/trial'


def images():
    game=s.checked()
    join=s.redwood.yew.join
    formation=lists.source()
    menu=lists.edits(formation)
    check(r.sha(join(formation,formation,menu))=='660491b0f0542b34fea94f75ea4df944b0d0322362ac71d768c3638e35a82e1f',
          'Changed Formation list')
    actions=bird.CART.read_bytes()
    lower=bird.edits(actions)
    check(r.sha(join(actions,actions,lower))==bird.SHA,'Changed enemy label')
    def add(rom):
        return s.redwood.h.myules.catalpa.add_scene(rom,street.SOURCE.read_bytes(),street)[0]
    def names(rom):
        return join(rom,actions,lower)
    def formations(rom):
        return join(rom,formation,menu)
    original=formations(game)
    town=add(original)
    result=names(town)
    check(result==formations(add(names(game)))==add(names(original)),'Overlapping additions')
    return {'test':result,'no-bird':town,'no-street':names(original),'no-list':add(names(game))}


def prepare(root=ROOT):
    files=images()
    root.mkdir(parents=True,exist_ok=True)
    for key,image in files.items():
        target=root/(key+'.sfc')
        if not target.exists():
            with target.open('xb') as f:
                f.write(image)
        check(target.read_bytes()==image,'Another build at '+str(target))
    return files


SHA='d878ac645c298d3ae15efaa3371d8ca82ffa980ce7f30c72e6954580c9bf1a51'
CONTROLS={'no-street':'ad8c7c9a90b8f0189fb9c22d33c1cd89fc9b5345741c65b7bbde34e3eba00672',
          'no-list':'40753b1bed9be1e744bb2b5b42182238abad603aa5a83cc8d462d2f72204fac5',
          'no-bird':'de23b74e86e4f01761ef4d2de3df31b23307b893ddfe5efe06756e36b18c4567'}


def checked(root=ROOT):
    files=images()
    check({k:r.sha(v) for k,v in files.items()}==dict(CONTROLS,test=SHA)
          and all((root/(k+'.sfc')).read_bytes()==v for k,v in files.items()),'Changed Cinnamon cartridge')
    return files


def record(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    from . import sequoia_formations as menu
    files=checked(root)
    trial=files['test']
    check(menu.apply(files['no-list'])==trial,'Different Formation layer')
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(street.record,root/'street',files['no-street'],trial,
                          parent=CONTROLS['no-street'],candidate=SHA),
              pool.submit(menu.capture,root/'formation',trial)]
        for job in jobs:
            job.result()


FIXED=ROOT.parent/'fixed'
REPAIR='e245e2ffe25c9815d84ebae3094ef1fc60bca7581ad0deb7f496dd894e3237e0'


def corrected():
    from . import sequoia_formations as menu
    files=checked()
    result={k:menu.repair(image) for k,image in files.items() if k!='no-list'}
    image=result['test']
    check(r.sha(image)==REPAIR and s.redwood.h.myules.catalpa.add_scene(result['no-street'],
          street.SOURCE.read_bytes(),street)[0]==image,'Changed header composition')
    bird.pair_images(result['no-bird'],image)
    return result


def prepare_fixed(root=FIXED):
    from . import sequoia_formations as menu
    files=corrected()
    root.mkdir(parents=True,exist_ok=True)
    for label,image in files.items():
        path=root/(label+'.sfc')
        if not path.exists():
            with path.open('xb') as f:
                f.write(image)
        check(path.read_bytes()==image,'Conflicting image')
    menu.capture(root/'formation',files['test'])
    check(menu.verify(root/'formation',files['test'])['corrected'],'Missing header fix')


def street_checks(root,base,image):
    from unittest.mock import patch
    ref=street.ROOT/'paired'
    original=street.verify()
    source=street.SOURCE.read_bytes()
    check(s.redwood.h.myules.catalpa.add_scene(base,source,street)[0]==image
          and (root/'test.sfc').read_bytes()==image,'Changed Pidona parent')
    info=street.compile_event(source)
    prior=set(street.p.x.markers(base))
    check(prior.isdisjoint(info['marks']) and len(prior)==2540,'Occupied street markers')
    info['bits']=sorted(prior.union(info['marks']))
    with patch.object(street.p,'compile_event',return_value=info):
        routing=street.p.verify_probes(root,base,image)
    for tick in (None,*street.TAPS):
        for key,rom in [('base',base),('edit',image)]:
            name=key if tick is None else f'tap{tick}/{key}'
            right=street.read(root/name,r.sha(rom),key,tick)
            left=street.read(ref/name,street.PARENT if key=='base' else street.SHA,key,tick)
            check(left==right,'Changed district recording '+name)
            for t in (street.SHOTS if tick is None else street.TAP_SHOTS):
                photo=name+f'/t{t}.png'
                check((root/photo).read_bytes()==(ref/photo).read_bytes(),'Changed Pidona picture '+photo)
    check(street.ink(root)==original['ink'],'Changed directions')
    return dict(original,sha256=r.sha(image),parent=r.sha(base),routing=routing)


def record_street(root=FIXED):
    base,image=[(root/(name+'.sfc')).read_bytes() for name in ('no-street','test')]
    check(r.sha(image)==REPAIR and s.redwood.h.myules.catalpa.add_scene(base,street.SOURCE.read_bytes(),street)[0]==image,
          'Wrong Pidona pair')
    street.record(root/'street',base,image,parent=r.sha(base),candidate=REPAIR)
    return street_checks(root/'street',base,image)


def verify():
    from . import sequoia_formations as menu
    files=corrected()
    for k,value in files.items():
        check((FIXED/(k+'.sfc')).read_bytes()==value,'Different Cinnamon repair')
    raw={k:(ROOT/(k+'.sfc')).read_bytes() for k in ('test','no-bird','no-street')}
    before=menu.verify(ROOT/'formation',raw['test'])
    after=menu.verify(FIXED/'formation',files['test'])
    check(not before['corrected'] and after['corrected'],'Missing header comparison')
    battle=bird.verify(ROOT/'bird',raw['no-bird'],raw['test'])
    phases=bird.verify_light(bird.ROOT/'light',raw['no-bird'],raw['test'])
    first=street_checks(ROOT/'street',raw['no-street'],raw['test'])
    second=street_checks(FIXED/'street',files['no-street'],files['test'])
    check(dict(first,parent=second['parent'],sha256=second['sha256'])==second,'Street evidence changed')
    return dict(sha256=REPAIR,before=before,after=after,street=second,battle=battle,phases=phases)


def gallery():
    import json
    result=verify()
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cinnamon · Pidona and Formation</title><style>body{background:#112a2c;color:#ffeed3;margin:auto;padding:3%;max-width:1080px;font:17px/1.55 system-ui}
h1,h2{font:normal 2em Georgia}h1{font-size:clamp(3em,7vw,5em);margin:.2em 0}a,small,figcaption{color:#8cddca}
section{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr))}p{max-width:78ch}
figure{margin:0}img{width:100%;image-rendering:pixelated}</style><main>
<small>PRIVATE STUDY / MENU AND STREET RECORDINGS</small><h1>Cinnamon</h1>
<p>The two-person heading could stay Japanese after Equipment and Skills. The game read a second byte beside the party count, so a party of two looked like 0x6E02. Only the low byte is needed. All ten menu routes passed after the repair.</p>''']
    for title,left,right in [
            ('After Equipment and Skills','../trial/formation/skills/equipment/after/2940','formation/skills/equipment/after/2940'),
            ('House Claudius','street/base/t26100','street/edit/t26100'),
            ('The Royal Palace','street/base/t26930','street/edit/t26930')]:
        page.append('<h2>'+title+'</h2><section>')
        for key,path in [('Before',left),('After',right)]:
            check((FIXED/(path+'.png')).is_file(),'Missing '+path)
            page.append(f'<figure><figcaption>{key}</figcaption><a href="{path}.png"><img src="{path}.png" alt="{title} {key}"></a></figure>')
        page.append('</section>')
    page.append('''<p>The directions keep Steam’s pause. The guard accepts input two frames later. Both recordings end at the same frame with matching game state.</p>
<p><a href="../../sequoia-formations/index.html">All party sizes</a> · <a href="../trial/bird/index.html">Caldawing before the header repair</a> · <a href="results.json">Measurements</a></p>
<p>This study is separate from the Sequoia hardware file. Repeat the full battle and save checks on the corrected image before staging.</p></main></html>''')
    (FIXED/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    (FIXED/'index.html').write_text(''.join(page))
