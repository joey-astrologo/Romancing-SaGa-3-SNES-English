"""Check the two forge messages alongside the Clove door and shop changes."""
from . import nutmeg_forge as forge
from .remaster import check

r=forge.r
ROOT=r.WORK/'clove-forge'
IMAGES=r.WORK/'clove/trial'


def composition(control,trial):
    from . import clove
    previous=forge.base()
    check((r.sha(control),r.sha(trial)) in ((clove.DIGESTS['no-forge'],clove.SHA),
            (clove.FINAL_DIGESTS['no-forge'],clove.RESTORED)),'Wrong Clove pair')
    patch=forge.edits(previous,proposal=True)
    join=forge.joined.nutmeg.s.redwood.yew.join
    check(r.sha(join(previous,previous,patch))==forge.SHA,'Forge reference changed')
    check(len(control)==len(trial)==8<<20 and join(control,previous,patch)==trial,
          'Clove differs outside the two forge hooks, text, code or checksum')
    return r.sha(control),r.sha(trial)


def images(path=IMAGES):
    control,trial=[(path/name).read_bytes()for name in ('no-forge.sfc','test.sfc')]
    composition(control,trial)
    return control,trial


def replay(root=ROOT,*,path=IMAGES):
    for side,image in zip(('control','trial'),images(path)):
        forge.capture(root/side,image)


def verify(root=ROOT,*,path=IMAGES):
    control,trial=images(path)
    result=dict(control=r.sha(control),trial=r.sha(trial),source=forge.source(trial),routes={})
    seed=forge.driver.batteries()['roll4']
    for mode in forge.MODES:
        left,right=[root/side/mode for side in ('control','trial')]
        for path,cart in ((left,control),(right,trial)):
            check((path/'sha256.txt').read_text()==r.sha(cart) and (path/'initial.srm').read_bytes()==seed,
                  'Mismatched Clove capture')
        result['routes'][mode]=forge.trace(left,right,mode)
        for frame in range(958,969):
            forge.snapshot(left,right,mode,frame,True,initial=True)
        for frame in forge.SCENES[mode]:
            forge.snapshot(left,right,mode,frame,True)
    return result


def gallery(root=ROOT,*,path=IMAGES):
    import json
    report=verify(root,path=path)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clove · Forge messages</title><style>
body{max-width:1080px;margin:auto;padding:3%;background:#10283c;color:#fff6e1;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:24px}
img{width:100%;image-rendering:pixelated}figure{margin:0}a,small{color:#a9e6d2}
h1,h2{font:38px Georgia}h2{margin:1.4em 0 .4em;font-size:28px}p{max-width:78ch}
figcaption{margin:.6em 0}</style>
<main><small>CLOVE / PAIRED MESEN CAPTURES</small><h1>Forge messages</h1>
<p>Both cartridges include the same shop digits and door dialogue. The fixture supplies the shop, funds,
materials and unlock flag. Controller input then handles the original purchase and cancellation steps.</p>''']
    rows=[
        ('empty',1035,'Before any weapons unlock',
         '“Preparing stock.” translates the original ただいま準備中です. This line has no matching local Steam text.'),
        ('ready',1035,'Falchion · material required',
         'Steam system 807 supplies “required.” The number at the right counts Crescent Blades already owned.'),
        ('ready',1485,'Checking the price',
         'The quote reserves a zero-count slot. The three blades and 5,000 aurums remain available.'),
        ('ready',1635,'After canceling',
         'The material requirement returns. The player still owns all three blades.'),
        ('ready',1935,'After buying one Falchion',
         'The shop takes one blade and 2,000 aurums. Two blades and 3,000 aurums remain.')]
    for mode,f,title,description in rows:
        page.append(f'<h2>{title}</h2><p>{description}</p><section>')
        for side,label in [('control','Original forge messages'),('trial','Clove · English forge messages')]:
            path=f'{side}/{mode}/{f}.png'
            page.append(f'<figure><figcaption>{label} · frame {f}</figcaption><a href="{path}"><img src="{path}" alt="{title} · {label}"></a></figure>')
        page.append('</section>')
    page.append('''<p><a href="results.json">Recorded checks and cartridge fingerprints</a></p></main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    return report
