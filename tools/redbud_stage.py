"""Check the three Redbud changes on the same cartridge before private export."""
import argparse
import json
from . import redbud as t, expanded_patch as patch, hibiscus_advisors_join as menu
from . import hibiscus_policy_join as council, hibiscus_military_check as army, pansy_check as battle
from .remaster import check

r,root=t.r,t.ROOT
PATCH='cca8899db364c2709dcf3de62115454b1b5da34b40a0a1e71db839a70683ec2d'
LAYERS=dict(policy=t.policy.SHA,council=council.SHA,military=army.m.SHA,names=battle.run.SHA)


def entries():
    return [dict(records=t.policy.RECORDS,events=list(t.policy.NATIVE)),
            dict(records=army.m.RECORDS,events=army.m.CODES)]


def gallery(result):
    return (battle.gallery(t.FINAL/'battle',result).replace(' / PANSY / ',' / REDBUD / ')
            .replace('Before · Oleander','Before · Redbud without the names')
            .replace('After · Pansy','After · Redbud'))


def focused():
    cart=t.read()
    control,image=t.build()
    check(cart==image,'Changed Redbud')
    old=t.prev.routes.verify(t.FINAL/'routes',cart)
    check(old==dict(palace_pairs=10,workshop=12,panels=97),'Changed earlier route')
    names=battle.verify(t.FINAL/'battle',control,image)
    check(names==json.loads((t.FINAL/'battle/results.json').read_text()) and
          names['trial']==t.SHA and names['cold']==54350,'Different square battle')
    help_cases=menu.verify(t.FINAL,cart,t.SHA)
    check(help_cases==dict(json.loads((t.prev.ROOT/'verified.json').read_text())['menu'],sha256=t.SHA),
          'Advisor or help regression')
    policy=council.joined(t.FINAL/'policy',cart,t.SHA)
    check(policy==dict(parent=council.SHA,sha256=t.SHA,assisted=74,taps=10,frames=131640,
                       screens=552,records=t.policy.RECORDS),'Missing policy evidence')
    military=army.joined(t.FINAL/'military',cart,t.SHA)
    check(len(military['visits'])==24 and military['frames']==43200 and military['screens']==147 and
          military['records']==army.m.RECORDS and military['disabled']==[54385] and
          military['marks']==462,'Incomplete military evidence')
    return dict(controls=old,menu=help_cases,battle=names,policy=policy,military=military)


def verify():
    source=r.rom_bytes()
    image=t.read()
    encoded=patch.encode(source,image,t.SHA)
    check(r.sha(encoded)==PATCH and patch.apply(source,encoded)==image,'Wrong Redbud IPS')
    checks=focused()
    return dict(source=r.sha(source),parent=t.prev.SHA,sha256=t.SHA,patch=PATCH,layers=LAYERS,
                fields=entries(),safety=t.safety(),**checks)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    report=verify()
    (root/'verified.json').write_text(json.dumps(report,indent=2)+'\n')
    (t.FINAL/'battle/index.html').write_text(gallery(report['battle']))
    if args.stage:
        print(*patch.export(r.rom_bytes(),t.read(),t.SHA,'Redbud'),sep='\n')
    print(report['safety']['saves'])
