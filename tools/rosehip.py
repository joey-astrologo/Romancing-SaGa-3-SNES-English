"""Join the Order, advisors and Yarmouth battle on the Quince reader."""
from concurrent.futures import ThreadPoolExecutor
from . import quince_check as qc, pidona_order as order, hibiscus_advisors as advisors
from . import oleander_check as fight, oleander_routes as routes, yew
from .remaster import check

q,p,r=qc.q,qc.p,qc.r
ROOT=r.WORK/'rosehip'
PARENT=p.SHA
COMMANDS='04bb364190dc8378f32ca6e8a099efcb60dc36c8608931b7a93d1f577b26d963'


def fields():
    return [*p.fields(),advisors.event(p.read()),order.event(q.build(p.read()))]


def layers():
    base=p.read()
    space=q.build(base)
    check(r.sha(space)==qc.run.SHA,'Different reader')
    item=order.event(space)
    check(q.validate_layer(base,space,item)==3836,'Unexpected Order allocation')
    old=order.parent()
    check(r.sha(old)==order.PARENT and item['edits']==order.event(old)['edits'],'Different Order edits')
    for at,raw in item['edits']:
        check(space[at:at+len(raw)]==old[at:at+len(raw)],'Changed Order area')
    edits=advisors.event(base)['edits']
    battle=fight.q.edits(base)
    check(r.sha(yew.join(base,base,edits))==advisors.SHA and
          r.sha(yew.join(base,base,battle))==COMMANDS,'Changed component')
    return {'order':item['edits'],'advisors':edits,'commands':battle}


def build():
    base=p.read()
    space=q.build(base)
    data=layers()
    for at,raw in data['advisors']+data['commands']:
        check(base[at:at+len(raw)]==space[at:at+len(raw)],'Overlap with Quince')
    combined=yew.join(space,space,data['order']+data['advisors']+data['commands'])
    control=yew.join(space,space,data['advisors']+data['order'])
    check(fight.q.apply(control)==combined,'Battle order changed')
    reverse=yew.join(space,space,data['commands']+data['advisors'])
    check(yew.join(reverse,space,data['order'])==combined,'Order-dependent trial')
    return control,combined


SHA='559cf4399b127e708ea5dc2accb964ace89b2d6e04d4f76cac43c4ba68038f31'
FINAL=ROOT/SHA[:8]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Changed Rosehip')
    return cart


def pilot():
    before,cart=build()
    check(r.sha(cart)==SHA,'Changed trial')
    FINAL.mkdir(parents=True)
    (FINAL/'test.sfc').write_bytes(cart)
    with ThreadPoolExecutor(3)as pool:
        battle=pool.submit(fight.run.record,FINAL/'battle',before)
        markers=pool.submit(qc.run.probe,FINAL/'bank',cart)
        chambers=pool.submit(routes.capture,FINAL/'routes',cart,1)
        markers.result()
        qc.probes(FINAL/'bank',SHA,fields()[-1]['marks'])
        battle.result()
        print(fight.publish(FINAL/'battle',before),flush=True)
        chambers.result()
        print(routes.verify(FINAL/'routes',cart),flush=True)


def record():
    from . import sycamore, kalmia_probes
    cart=read()
    check((FINAL/'battle/results.json').is_file()and
          (FINAL/'routes/workshop/trial/field.tsv').read_bytes()==
          (p.FINAL/'workshop/trial/field.tsv').read_bytes(),'Cold pilot required')
    with ThreadPoolExecutor(2) as pool:
        a=pool.submit(sycamore.save_matrix,FINAL,cart)
        b=pool.submit(kalmia_probes.edges,FINAL/'edges',cart)
        a.result()
        b.result()


def safety():
    import json
    cart=read()
    data=fields()
    result=p.l.iris.check_matrix(FINAL,cart,SHA,data)
    prior=json.loads((p.ROOT/'verified.json').read_text())['safety']
    result['high_edges']=qc.run.k.check_edges(FINAL/'edges',cart)
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=104,probes=539141)),
          'Changed compatibility matrix')
    check((FINAL/'edges/routes.bin').read_bytes()==(p.FINAL/'edges/routes.bin').read_bytes(),
          'Unexpected bank 55 edge changes')
    expected=dict(q.edits(p.read(),data[-1]['marks']))[q.TABLE]
    check(cart[q.TABLE:q.TABLE+q.SIZE]==expected,'Unexpected 4D flags')
    return result
