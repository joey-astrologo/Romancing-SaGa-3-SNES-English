"""Power-on approach, kept separate from the assisted government choices."""
from concurrent.futures import ThreadPoolExecutor
from . import gardenia_run as run
from .remaster import check

g=run.g
r=g.r
ROOT=g.ROOT/'iris'
IRIS='dfbed6e4fcf10cf4643ee9600195522f1c7ba2ffd87bf4e9ca47313f5452011a'


def images():
    from . import iris_pilot
    cart=(iris_pilot.FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==IRIS and cart==iris_pilot.build(),'Wrong Iris')
    return [('control',g.parent()),('trial',cart)]


def cold(root=ROOT):
    tape,shots,ram=run.t.t.route('yes')
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(run.t.t.t.walk.capture,root/side/'cold',cart,tape,shots,
                          checkpoints=[run.SEAT],ram=shots+list(ram))for side,cart in images()]
        for job in jobs:
            job.result()


def menu(root=ROOT):
    cart=dict(images())['trial']
    state=root/'trial/cold/s136300.bin'
    check(state.read_bytes()==run.STATE.read_bytes(),'Wrong power-on checkpoint')
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for name,case in run.cases():
            tape,shots=run.plan(case)
            jobs.append(pool.submit(run.capture,root/'trial'/name,cart,tape,shots,case.mode,
                                    probes=run.EARLY.get(name,()),state=state))
        for job in jobs:
            job.result()


def verify(root=ROOT,*,standalone=run.ROOT):
    from . import gardenia_check as q
    data=q.verify(standalone)
    tape,shots,ram=run.t.t.route('yes')
    a,b=[root/p/'cold'for p in ('control','trial')]
    for path,sha in zip((a,b),(g.PARENT,IRIS)):
        check((path/'sha256.txt').read_text().strip()==sha and path.with_suffix('.keys').read_bytes()==tape,
              'Wrong power-on capture')
        check((path/f's{run.SEAT}.bin').read_bytes()==run.STATE.read_bytes(),'Wrong seat')
    for f in ('field.tsv','core.json',*[f't{x}.png'for x in (*shots,len(tape))],
              *[f'w{x}.bin'for x in (*shots,*ram,run.SEAT,len(tape)-1)]):
        check((a/f).read_bytes()==(b/f).read_bytes(),'Changed unassisted Julian '+f)
    log=(b/'field.tsv').read_bytes()
    check(r.sha(log)=='eec8f216ae7c75b0880c5fe5d2002e2d8b242c0db210eb27cb29f5504d04524d'
          and len(log.splitlines())==len(tape)==136827,'Unexpected cold field trace')
    for name,case in run.cases():
        path=root/'trial'/name
        old=standalone/'trial'/name
        buttons,captures=run.plan(case)
        q.trace(path,IRIS,buttons,captures)
        for f in ('field.tsv','core.json',*[f't{x}.png'for x in (*captures,len(buttons))]):
            check((path/f).read_bytes()==(old/f).read_bytes(),'Changed Iris menu '+name+'/'+f)
        for i in run.EARLY.get(name,()):
            f=f'w{i}.bin'
            check((path/f).read_bytes()==(standalone/'early-ram/trial'/name/f).read_bytes(),'Changed early RAM')
    return dict(parent=g.PARENT,sha256=IRIS,cold=len(tape),assisted=len(data['cases']),
                frames=data['frames'],screens=data['pictures']//2)


def gallery(data,root=ROOT):
    import json
    from .fennel_preview import STYLE,pic
    check(data['sha256']==IRIS and data['assisted']==39,'Wrong combined evidence')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Iris · Julian at the throne</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / IRIS / PRIVATE EMULATOR TRIAL</small>
<h1>Julian at the throne</h1>
<nav><a href="../paired/index.html">Government menu comparisons</a><a href="results.json">Measurements</a></nav>
<h2>Unassisted from power-on</h2>
<p>Julian reaches the throne through the normal approach. The Azalea and Iris captures agree across all {data['cold']:,} input and RAM samples, including the checkpoint just before the seat.</p>''']
    for tick,label in ((136625,'Julian’s reply'),(136827,'Field control')):
        body.append('<section>')
        for side,title in (('control','Azalea'),('trial','Iris')):
            body.append(pic(root,root/side/'cold'/f't{tick}.png',title+' · '+label))
        body.append('</section>')
    body.append(f'''<h2>Assisted access to government</h2>
<p>Changing the throne flag on the Iris checkpoint opens Mikhail’s work menu with Julian still in the party. Additional changes to funds, policy conditions and ratings expose the conditional menus. All {data['screens']} screenshots and {data['frames']:,} input and RAM samples match the separate Gardenia trial.</p><section>''')
    for name,tick,label in (('military',136836,'Main menu'),('castle-3',137075,'Castle Def.'),
                            ('domestic',136995,'Domestic'),('taxes',136995,'Taxes')):
        body.append(pic(root,root/'trial'/name/f't{tick}.png','Iris · '+label))
    body.append('</section></main></html>')
    (root/'index.html').write_text('\n'.join(body))
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
