"""Reproduce the rejected battle combination. This module has no staging operation."""
import json
from . import bluebell as b, jonquil_battle_check as combat
from . import hibiscus_shadow_check as room, hibiscus_gates_check as throne
from .remaster import check

r,c,j,root,folder=b.r,b.c,b.j,b.ROOT,b.FINAL


def changed(path,control):
    check((path/'sha256.txt').read_text().strip()==b.SHA and
          (control/'sha256.txt').read_text().strip()==c.SHA,'Wrong palace files')
    a,z=[(p/'field.tsv').read_bytes().splitlines()for p in (control,path)]
    check(len(a)==len(z),'Truncated palace recording')
    ticks=[]
    for line,other in zip(a,z):
        if line!=other:
            x,y=line.split(),other.split()
            check(len(x)==len(y)==15 and x[:13]+x[14:]==y[:13]+y[14:],'Gameplay change in palace')
            ticks.append(int(x[0]))
    check(ticks==list(range(27211,27437)),'Changed timing diagnostic')
    return dict(frames=len(a),first=ticks[0],last=ticks[-1],different=len(ticks))


def verify():
    cart=b.read()
    base=(folder/'control.sfc').read_bytes()
    check(b.build()==(base,(folder/'combat.sfc').read_bytes(),cart),'Changed Bluebell or controls')
    path=folder/'battle'
    data=combat.verify(path,base,cart)
    check(json.loads((path/'results.json').read_text())==json.loads(json.dumps(data)) and
          (path/'index.html').read_text()==combat.gallery(path),'Wrong Yarmouth report')
    doors=room.joined(folder/'shadow',cart,b.SHA)
    guard=room.cpu.verify(folder/'shadow/guard',cart)
    gov=throne.joined(folder/'government',cart,b.SHA,development=False,bedroom=True)
    palace={key:changed(folder/'routes'/key,c.FINAL/'routes'/key)for key in ('route','fight')}
    return dict(parent=c.SHA,sha256=b.SHA,battle=data,room=doors,guard=guard,government=gov,
                palace=palace,safety=b.safety(),outpost=j.fight.verify(folder/'outpost',cart))


if __name__=='__main__':
    (root/'diagnostic.json').write_text(json.dumps(verify(),indent=2)+'\n')
