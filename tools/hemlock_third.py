"""Separate recruitment experiment. Hemlock remains at the second encounter."""
from . import hemlock as h, myules_third as third
from .remaster import check

r=h.r
ROOT=h.FINAL.parent/'third'
SHA='f66b76e60b1a9513f853fb3a73389f57aa8846a6a2b2e85ec552c7464a386bbf'


def build(base):
    check(r.sha(base)==h.BALANCED,'Wrong Hemlock parent')
    third.references(base)
    result,study=h.myules.catalpa.add_scene(base,third.SOURCE.read_bytes(),third)
    check(r.sha(result)==SHA and third.p.x.markers(study)==third.p.x.markers(result),
          'Changed live name trial')
    return result


def record_more(root,image):
    check(r.sha(image)==SHA and (root/'cold/sha256.txt').read_text().strip()==SHA,'Missing natural route')
    def replays():
        for mode in third.MODES[1:]:
            third.capture(root/mode,image,mode,root/'cold/entry.bin')
    with h.myules.ThreadPoolExecutor(2)as pool:
        jobs=(pool.submit(replays),pool.submit(third.p.probes,root,image))
        for job in jobs:
            job.result()


def record(root,base):
    image=build(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    third.capture(root/'cold',image)
    record_more(root,image)


def verify(root=ROOT):
    base=(h.FINAL/'test.sfc').read_bytes()
    image=build(base)
    check((root/'test.sfc').read_bytes()==image,'Wrong follow-up')
    trial=third.verify()
    with third.patch.object(third.p,'compile_event',return_value=third.compile_event(base)):
        routing=third.p.verify_probes(root,base,image)
    counts={}
    for mode in third.MODES:
        before=third.ROOT/'paired/edit'/mode
        after=root/mode
        rows=third.read(after,SHA,mode)
        def files(path):
            return {f.name for f in path.iterdir()if f.suffix in ('.tsv','.bin','.json','.png')}
        names=files(before)
        check(names==files(after) and 'field.tsv' in names,'Missing third contact evidence')
        for name in names:
            check((before/name).read_bytes()==(after/name).read_bytes(),f'Changed {mode}/{name}')
        counts[mode]=dict(frames=len(rows),pictures=len(list(after.glob('*.png'))))
    return dict(sha256=SHA,reference=trial['sha256'],routing=routing,
                steam=trial['lines'],events=trial['events'],records=counts)


def write(root=ROOT):
    import json
    from html import escape
    from os.path import relpath
    v=verify(root)
    def shot(folder,t,label):
        path=folder/f't{t}.png'
        check(path.is_file(),'Missing recruitment screen')
        url=escape(relpath(path,root),quote=True)
        return f'<figure><figcaption>{escape(label)}</figcaption><a href="{url}"><img alt="{escape(label)}" src="{url}"></a></figure>'
    rows=[]
    for t,title in ((20390,'The live word for friends'),(21590,'The name she gives Katarina')):
        rows.append('<h2>'+title+'</h2><section>'+shot(third.ROOT/'paired/base/cold',t,'Japanese · Myules control')
                    +shot(root/'cold',t,'English · Hemlock with third encounter')+'</section>')
    rows.append('<h2>Eight possible names</h2><p>The test selects each roll in turn. The game still reads and stores each name.</p><section>')
    for i,name in enumerate(third.ALIASES):
        rows.append(shot(root/f'roll{i}',21590,name))
    rows.append('</section><h2>Refusal</h2><p>The Mikhail check changes the speaker flag. Katarina stays on screen. The girl leaves and the party stays at one.</p><section>')
    for t in (20690,20736):
        rows.append(shot(root/'2',t,'Mikhail · assisted'))
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tatyana · recruitment trial</title><style>body{background:#11252b;color:#fff5dc;max-width:1080px;margin:auto;padding:3%;font:17px/1.5 system-ui}
section{display:grid;gap:1.25em;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr))}img{image-rendering:pixelated;width:100%}
h1{font:normal 3em Georgia}figure{margin:0}small,a,figcaption{color:#9fe4cf}p{max-width:72ch}</style>
<main><small>MYULES &nbsp; / &nbsp; SEPARATE EXPERIMENT</small><h1>What do you go by?</h1>
<p>The first two pairs follow Katarina from power on. On this route she meets Souffle and the party grows from one to two.
The other seven aliases and the refusal are assisted tests. The staged Hemlock ROM still has the third exchange in Japanese.</p>'''
    (root/'index.html').write_text(page+''.join(rows)+'</section><p><a href="results.json">Verification results</a></p></main></html>')
    (root/'results.json').write_text(json.dumps(v,indent=2)+'\n')
    return v
