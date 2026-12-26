"""Verify the paired Verbena evidence before staging the private build."""
import argparse
import json
from . import verbena as v, redbud_stage as prior
from .remaster import check

patch,r,root=prior.patch,v.r,v.ROOT
PATCH='d05da3207376a0f7e8ad10b73f6cc3fcdb551aac21007587967c43200006aae5'
LAYERS=dict(house=v.HOUSE,repair=v.repair.SHA,development=v.dev.h.SHA,attacks=v.fight.w.SHA)


def entries():
    return [dict(records=list(v.house.o.SOURCES),events=sorted(set(int(x[0],16)for x in v.house.ENDS.values()))),
            dict(records=list(v.dev.h.RECORDS),events=list(range(0x931,0x935)))]


def battle_page():
    return v.fight.gallery(v.FINAL/'battle').replace('Before · Redbud','Before · original titles').replace(
        'After · wider title','After · Verbena').replace(
        'Lightspeed still has its separate Japanese speech bubble.',
        'The separate right-aligned Lightspeed title is still in Japanese.')


def old_menus(cart):
    recent=json.loads((v.prev.ROOT/'verified.json').read_text())
    old=prior.menu.verify(v.FINAL,cart,v.SHA)
    check(old==dict(recent['menu'],sha256=v.SHA),'Changed advisors or Help')
    policy=prior.council.joined(v.FINAL/'policy',cart,v.SHA)
    check(policy==dict(recent['policy'],sha256=v.SHA),'Changed policy')
    army=prior.army.joined(v.FINAL/'military',cart,v.SHA)
    check(json.loads(json.dumps(army))==dict(recent['military'],trial=v.SHA),'Changed military')
    return dict(menu=old,policy=policy,military=army)


def focused():
    without,control,cart=v.build()
    check(cart==v.read() and r.sha(without)==v.WITHOUT and r.sha(control)==v.CONTROL,'Wrong images')
    data=v.fields()
    marks=v.prev.verify_markers(cart,data)
    check(len(marks)==2567 and all(sorted(d['events'])==ids['events'] for d,ids in zip(data[-2:],entries())),
          'Different marker map or script list')
    repair=v.repair.verify(v.FINAL/'repair',cart,v.SHA,marks)
    check(repair==dict(json.loads((v.repair.ROOT/'results.json').read_text()),sha256=v.SHA),'Changed Thomas route')
    house=v.FINAL/'house'
    story=v.house.verify(house,reference=house,image=cart,control=without)
    check(story==dict(pairs=7,ticks=39258,panels=28,video=3108,marks=497)and
          (house/'index.html').read_text()==v.house.gallery(house,'Before'),'Changed household')
    battle=v.fight.verify(v.FINAL/'battle',control,cart)
    check(json.loads(json.dumps(battle))==json.loads((v.FINAL/'battle/results.json').read_text())and
          battle['cold']['frames']==54350,'Changed Warbat recordings')
    dev=v.dev.joined(v.FINAL/'development',cart,v.SHA)
    check(len(dev['visits'])==53 and dev['frames']==90630 and dev['screens']==318 and dev['marks']==739,
          'Wrong development trace')
    routes=v.prev.prev.routes.verify(v.FINAL/'routes',cart)
    check(routes==dict(palace_pairs=10,workshop=12,panels=97),'Changed earlier recordings')
    return dict(house=story,repair=repair,battle=battle,development=dev,controls=routes,**old_menus(cart))


def verify():
    source=r.rom_bytes()
    image=v.read()
    encoded=patch.encode(source,image,v.SHA)
    check(r.sha(encoded)==PATCH and patch.apply(source,encoded)==image,'Wrong Verbena IPS')
    checks=focused()
    return dict(source=r.sha(source),parent=v.prev.SHA,sha256=v.SHA,patch=PATCH,layers=LAYERS,
                fields=entries(),safety=v.safety(),**checks)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=verify()
    (root/'verified.json').write_text(json.dumps(report,indent=2)+'\n')
    (v.FINAL/'battle/index.html').write_text(battle_page())
    if args.stage:
        print(*patch.export(r.rom_bytes(),v.read(),v.SHA,'Verbena'),sep='\n')
    print(report['safety']['saves'])
