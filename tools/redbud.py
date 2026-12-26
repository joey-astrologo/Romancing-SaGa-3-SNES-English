"""Follow-up on Rosehip. Rebase the policy and diplomacy layer for combined tests."""
from . import rosehip as prev, hibiscus_policy as policy, yew
from .remaster import check

q,r=prev.q,prev.r
ROOT=r.WORK/'redbud'


def council():
    parent=prev.read()
    source=policy.parent()
    data=policy.event(source)
    check(q.validate_layer(prev.p.read(),source,data)==1644,'Unexpected policy size')
    check(r.sha(yew.join(source,source,data['edits']))==policy.SHA,'Changed policy study')
    for pc,raw in q.reader(prev.p.read()):
        check(parent[pc:pc+len(raw)]==raw,'Different shared reader')
    check(set(data['events']).isdisjoint(n for item in prev.fields() for n in item['events']),
          'Replaced earlier translation')
    cart=yew.join(parent,source,data['edits'])
    verify_markers(cart,[*prev.fields(),data])
    return cart


def verify_markers(cart,fields):
    check(all(start>>16==0x4d for start,end in fields[-1]['events'].values()),'Different new bank')
    marks=[pc for item in fields for pc in item['marks'] if pc>>16==0x4d]
    bitmap=dict(q.edits(prev.p.read(),marks))[q.TABLE]
    check(cart[q.TABLE:q.TABLE+q.SIZE]==bitmap,'Incorrect combined marker bytes')
    return marks


def fields():
    from . import hibiscus_military as army
    return [*prev.fields(),policy.event(policy.parent()),army.event(council())]


def build():
    from . import hibiscus_military as army, pansy_check as battle
    parent=prev.read()
    government=council()
    control=army.build(government)
    check(r.sha(control)==army.SHA,'Different military composition')
    b=battle.p
    check(r.sha(b.apply(b.parent()))==battle.run.SHA,'Different Yarmouth study')
    trial=b.apply(control)
    # Compare against each original source in the opposite order.
    reverse=yew.join(parent,b.parent(),b.edits(b.parent()))
    reverse=yew.join(reverse,policy.parent(),policy.event(policy.parent())['edits'])
    check(yew.join(reverse,government,army.event(government)['edits'])==trial,'Ordering conflict')
    return control,trial


SHA='27adfedeb9eee76e651d4f5af7762e00f39e1125faea7ad51a0fad7a2f9f24c0'
FINAL=ROOT/SHA[:8]


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Different Redbud')
    return image


def pilot():
    from . import pansy_check as battle
    from concurrent.futures import ThreadPoolExecutor
    before,cart=build()
    check(r.sha(cart)==SHA,'Different combined trial')
    FINAL.mkdir(parents=True)
    (FINAL/'test.sfc').write_bytes(cart)
    qc=prev.qc
    with ThreadPoolExecutor(3)as pool:
        fight=pool.submit(battle.run.record,FINAL/'battle',before,cart)
        probe=pool.submit(qc.run.probe,FINAL/'bank',cart)
        controls=pool.submit(prev.routes.capture,FINAL/'routes',cart,1)
        probe.result()
        marks=verify_markers(cart,fields())
        print('markers',len(marks),qc.probes(FINAL/'bank',SHA,marks),flush=True)
        fight.result()
        print('battle',[battle.digest(FINAL/'battle',tag)for tag in ('control','trial')],flush=True)
        controls.result()
        print('controls',prev.routes.verify(FINAL/'routes',cart),flush=True)


def record():
    from concurrent.futures import ThreadPoolExecutor
    from . import sycamore, kalmia_probes
    cart=read()
    check((FINAL/'battle/trial/cold/field.tsv').read_bytes().count(b'\n')==54350 and
          (FINAL/'routes/workshop/trial/field.tsv').read_bytes()==
          (prev.p.FINAL/'workshop/trial/field.tsv').read_bytes(),'Cold pilot required')
    with ThreadPoolExecutor(2) as pool:
        a=pool.submit(sycamore.save_matrix,FINAL,cart)
        b=pool.submit(kalmia_probes.edges,FINAL/'edges',cart)
        a.result()
        b.result()


def safety():
    import json
    cart=read()
    data=fields()
    result=prev.p.l.iris.check_matrix(FINAL,cart,SHA,data)
    prior=json.loads((prev.ROOT/'verified.json').read_text())['safety']
    result['high_edges']=prev.qc.run.k.check_edges(FINAL/'edges',cart)
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=132,probes=539141)),
          'Changed compatibility matrix')
    check((FINAL/'edges/routes.bin').read_bytes()==(prev.p.FINAL/'edges/routes.bin').read_bytes(),
          'Unexpected bank 55 edge changes')
    marks=verify_markers(cart,data)
    check(len(marks)==1331 and prev.qc.probes(FINAL/'bank',SHA,marks)==74184,'Invalid marker routing')
    return result
