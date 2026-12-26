"""Combine the Pidona workshop, government Help and Defend returns on Lobelia."""
from concurrent.futures import ThreadPoolExecutor
from . import lobelia as l, pidona_workshop_run as w, hibiscus_help as h, narcissus as n, yew
from .remaster import check

r=l.r
ROOT=r.WORK/'primrose'
FINAL=ROOT/'trial'
PARENT=l.SHA
RESTORES='a6e5a6df0aa92571015195c4fe0823ae276929bb73388e936b1e783af932dd23'
LAYERS={'workshop':w.SHA, 'help':h.SHA, 'returns':RESTORES}


def layers():
    base=l.read()
    original=w.w.parent()
    edits={'workshop':w.w.event(original)['edits'], 'help':h.event(base)['edits'], 'returns':n.edits(base)}
    for key,rows in edits.items():
        parent=original if key=='workshop' else base
        check(r.sha(yew.join(parent,parent,rows))==LAYERS[key],'Different source for '+key)
        for at,data in rows:
            check(parent[at:at+len(data)]==base[at:at+len(data)],'Conflict at '+hex(at))
    return edits


def build():
    base=l.read()
    groups=layers()
    flat=yew.join(base,base,[row for layer in groups.values() for row in layer])
    reverse=base
    for layer in reversed(list(groups.values())):
        reverse=yew.join(reverse,base,layer)
    check(flat==reverse,'Order-dependent image')
    for pc in w.w.ISLANDS:
        check(flat[pc-8:pc+9]==base[pc-8:pc+9],'Changed referenced mirror')
    return flat


def fields():
    return [*l.fields(),w.w.event(w.w.parent()),h.event(l.read())]


SHA='2efd2de3668996806e56b911de04b3b2af9b7a8ba8dcd328f4201b65e27e0a26'


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Changed Primrose')
    return image


def routes():
    cart=build()
    check(r.sha(cart)==SHA,'Changed trial')
    FINAL.mkdir(parents=True)
    (FINAL/'test.sfc').write_bytes(cart)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(l.kalmia_run.cold,FINAL/'yarmouth',cart),
              pool.submit(w.record,FINAL/'workshop',cart)]
        for job in jobs:
            job.result()
    return compare()


def compare():
    from . import kalmia_check as k
    image=read()
    shop=FINAL/'workshop/trial'
    ref=w.ROOT/'trial'
    _,tape,shots=w.inputs()
    k.read(shop,SHA,tape,shots,0)
    k.read(ref,w.SHA,tape,shots,0)
    for name in ['field.tsv',*[f't{i}.png' for i in [*shots,len(tape)]]]:
        check((shop/name).read_bytes()==(ref/name).read_bytes(),'Workshop mismatch '+name)
    y=FINAL/'yarmouth'
    check(k.joined(y,image)==54350 and (y/'trial/field.tsv').read_bytes()==
          (k.ROOT/'trial/field.tsv').read_bytes(),'Changed inn or backup fight')
    return dict(pidona=len(tape),yarmouth=54350)


def branches():
    cart=read()
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(w.record,FINAL/'workshop',cart,True,key)
              for key in (*w.VOICES,*w.PIRATES,'decline','slow')]
        for job in jobs:
            job.result()


def encounter_parent():
    base=l.read()
    edits=layers()
    return yew.join(base,base,edits['workshop']+edits['help'])


def battle():
    from . import narcissus_check as nc
    before=encounter_parent()
    check(n.apply(before)==read(),'Battle overlay mismatch')
    root=FINAL/'battle'
    nc.run.record(root,before)
    return nc.publish(root,before)


def record():
    from . import sycamore, kalmia_probes
    check(build()==read(),'Changed joined layers')
    compare()
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(sycamore.save_matrix,FINAL,read()),
              pool.submit(kalmia_probes.edges,FINAL/'edges',read()),
              pool.submit(battle)]
        for job in jobs:
            job.result()


def safety():
    from . import kalmia_probes
    import json
    cart=read()
    result=l.iris.check_matrix(FINAL,cart,SHA,fields())
    prior=json.loads((l.ROOT/'verified.json').read_text())['safety']
    result['high_edges']=kalmia_probes.check_edges(FINAL/'edges',cart)
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=86)),
          'Changed compatibility matrix')
    check((FINAL/'edges/routes.bin').read_bytes()==(l.FINAL/'edges/routes.bin').read_bytes(),
          'Unexpected dispatcher change')
    return result
