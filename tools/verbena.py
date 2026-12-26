"""Combine the kitchen adjustment with House Claudius, development and Warbat titles."""
from concurrent.futures import ThreadPoolExecutor
from . import lotan_check as repair, pidona_house_check as house
from . import hibiscus_development_check as dev, redbud_wave_check as fight
from .remaster import check

prev,r=repair.t,repair.r
ROOT=r.WORK/'verbena'
HOUSE='5ae28cc38bebd210b2d604b6502822d455fc278eb71b212ff0ae23461c41768c'


def fields():
    return [*prev.fields(),house.o.event(house.o.parent()),dev.h.event(prev.read())]


def build():
    b=prev.read()
    family=house.o.rebase(b)
    check(r.sha(family)==HOUSE,'Changed Claudius')
    hx=house.o.event(house.o.parent())['edits']
    dx=dev.h.event(b)['edits']
    rx=repair.a.edits(b)
    join=prev.yew.join
    check(r.sha(join(b,b,dx))==dev.h.SHA and r.sha(join(b,b,rx))==repair.SHA and
          r.sha(fight.w.apply(b))==fight.w.SHA,'Changed study')
    control=join(family,b,dx+rx)
    final=fight.w.apply(control)
    without=join(fight.w.apply(b),b,dx+rx)
    check(join(without,b,hx)==final,'Order-dependent build')
    return without,control,final


def pilot(root):
    from . import pansy_check
    without,control,cart=build()
    print('house control, attack control, trial',*[r.sha(b)for b in (without,control,cart)],flush=True)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    def family():
        for enabled,image in [(False,without),(True,cart)]:
            for key in house.u.ALL:
                house.u.record(root/'house',image,enabled,key)
        print('house',house.verify(root/'house',reference=root/'house',image=cart,control=without),flush=True)
    def battle():
        path=root/'battle'
        fight.run.record(path,control,cart)
        print('fight',[pansy_check.digest(path,tag)for tag in ('control','trial')],flush=True)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(f,*args)for f,args in [(family,()),(battle,()),(repair.a.record,(root/'repair',cart)),
            (dev.capture,(root/'development',cart)),(prev.prev.routes.capture,(root/'routes',cart,1))]]
        for job in jobs:
            job.result()


FINAL=ROOT/'trial'
SHA='613cb6295109b94597b9e955bdbdde18b4bf6309d13cb7ca70dc55864a0dc150'
WITHOUT='86fe5b00c58e2c54e34a6b0474f9828dd2fe50b149f9eda0c8f638c7cfb7af9a'
CONTROL='531b28d44b54bb078a8835309b5a7ade143e960187ef9b7af808a6f68b9027d8'


def read():
    image=(FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA,'Changed Verbena trial')
    return image


def record():
    from . import sycamore,kalmia_probes,pansy_check
    b=read()
    for tag,pin in zip(('control','trial'),fight.PINS):
        check(pansy_check.digest(FINAL/'battle',tag)==pin,'Missing cold battle')
    check(repair.thomas(FINAL/'repair',SHA)['frames']==137415,'Missing Thomas walk')
    with ThreadPoolExecutor(2)as pool:
        a=pool.submit(sycamore.save_matrix,FINAL,b)
        if not (FINAL/'bank').exists():
            prev.prev.qc.run.probe(FINAL/'bank',b)
        c=pool.submit(kalmia_probes.edges,FINAL/'edges',b)
        a.result()
        c.result()


def safety():
    import json
    b=read()
    data=fields()
    result=prev.prev.p.l.iris.check_matrix(FINAL,b,SHA,data,kitchen=True)
    result['high_edges']=prev.prev.qc.run.k.check_edges(FINAL/'edges',b)
    prior=json.loads((prev.ROOT/'verified.json').read_text())['safety']
    check(result==dict(prior,routing=dict(prior['routing'],sha256=SHA,added=142)),
          'Changed compatibility matrix')
    check((FINAL/'edges/routes.bin').read_bytes()==(prev.FINAL/'edges/routes.bin').read_bytes(),
          'Unexpected bank 55 edge changes')
    check((FINAL/'bank/routes.bin').read_bytes()==(FINAL/'repair/probe/routes.bin').read_bytes(),
          'The independent bank recordings differ')
    return result


def menus():
    from . import hibiscus_advisors_join as menu, hibiscus_policy_join as policy, hibiscus_military_check as army
    b=read()
    menu.record(FINAL,b)
    army.capture(FINAL/'military',b)
    policy.capture(FINAL/'policy',b)
