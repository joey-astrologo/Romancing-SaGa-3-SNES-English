"""Verify the guarded throne and battle changes before staging."""
import argparse
import json
from . import jonquil as j,sundew_stage as prior
from . import hibiscus_gates_check as throne,sundew_robin_check as combat
from .remaster import check

s,r,folder,root,patch=j.s,j.r,j.FINAL,j.ROOT,prior.patch
LAYERS=dict(government=j.gate.SHA,robin=j.speech.SHA)


def entries():
    return [dict(records=list(j.gate.RECORDS),events=sorted([0x915,*j.gate.OFFSETS]))]


def images():
    joined=j.build()
    check(joined[-1]==j.read(),'Different Jonquil build')
    for key,b in zip(('government','robin'),joined):
        check((folder/(key+'.sfc')).read_bytes()==b,'Changed '+key)
    return joined[0],joined[-1]


def speech(base,cart,*,publish=False):
    path=folder/'speech'
    run=combat.publish if publish else combat.verify
    data=run(path,base,cart,parent=folder/'parent')
    count=combat.positions(folder/'phases',base,cart,palace=path/'palace')
    check(count==27 and data['cpu']==24 and sum(v['visible']for v in data['cases'].values())==416,
          'Changed speech or palace checkpoints')
    check((path/'index.html').read_text()==combat.gallery(path) and
          json.loads((path/'results.json').read_text())==json.loads(json.dumps(data)),'Changed Robin report')
    return dict(data,positions=count)


def previous(cart):
    recent=json.loads((s.ROOT/'verified.json').read_text())
    menu=prior.prior.prior.menu.verify(folder,cart,j.SHA)
    policy=prior.prior.prior.council.joined(folder/'policy',cart,j.SHA)
    army=prior.prior.prior.army.joined(folder/'military',cart,j.SHA)
    dev=s.v.dev.joined(folder/'development',cart,j.SHA)
    for name,data,key in [('menu',menu,'sha256'),('policy',policy,'sha256'),
                          ('military',army,'trial'),('development',dev,'trial')]:
        check(json.loads(json.dumps(data))==dict(recent[name],**{key:j.SHA}),'Changed '+name)
    return dict(menu=menu,policy=policy,military=army,development=dev)


def focused():
    base,cart=images()
    data=j.fields()
    marks=s.v.prev.verify_markers(cart,data)
    info=data[-1]
    check(len(marks)==4307 and sorted([*info['events'],*info['redirected']])==entries()[0]['events'],
          'Wrong marks or dispatch list')
    active=throne.joined(folder/'government',cart,j.SHA,development=False)
    check(active['visits']==91 and list(active['records'])==entries()[0]['records'],'Missing government trials')
    guards=throne.cpu.verify(folder/'guard',cart,info)
    check(guards['probes']==3667 and guards['active']==12,'Different guards')
    baseline=throne.verify()
    check(baseline['trial']==j.gate.SHA,'Missing independent trial')
    outpost=j.fight.verify(folder/'outpost',cart)
    checks=s.v.repair.verify(folder/'repair',cart,j.SHA,marks)
    recent=json.loads((s.ROOT/'verified.json').read_text())
    check(checks==dict(recent['repair'],sha256=j.SHA),'Changed Thomas or custom names')
    routes=s.v.prev.prev.routes.verify(folder/'routes',cart)
    check(routes==recent['controls'],'Changed previous palace or workshop')
    return dict(government=active,guard=guards,outpost=outpost,repair=checks,controls=routes,
                speech=speech(base,cart),**previous(cart))


def verify():
    source=r.rom_bytes()
    cart=j.read()
    encoded=patch.encode(source,cart,j.SHA)
    check(r.sha(encoded)==j.IPS and patch.apply(source,encoded)==cart,'Different Jonquil patch')
    result=focused()
    return dict(source=r.sha(source),parent=s.SHA,sha256=j.SHA,patch=j.IPS,layers=LAYERS,
                fields=entries(),safety=j.safety(),**result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    result=verify()
    (root/'verified.json').write_text(json.dumps(result,indent=2)+'\n')
    if args.stage:
        print(*patch.export(r.rom_bytes(),j.read(),j.SHA,'Jonquil'),sep='\n')
    print(result['safety']['saves'])
