"""Cold boots and complete battle streams for the palace enemy panels."""
from concurrent.futures import ThreadPoolExecutor
from . import dahlia as d
from .remaster import check

m,r=d.m,d.r
ROOT=d.ROOT/'paired'
TAGS=('control','slim','roomy')


def image(tag):
    check(tag in TAGS,'Unknown panel')
    base=d.parent()
    return base if tag=='control'else d.build(base,tag=='roomy')


def schedule():
    keys,shots,ram,states=m.schedule()
    extra=[22035,22235,22435,23100]
    return keys,sorted(shots+extra),ram+extra,states


def victory(path,cart):
    keys,shots,ram,states=schedule()
    m.t.walk.capture(path/'route',cart,keys,shots,checkpoints=states,ram=ram)
    m.prior.capture(path/'fight',cart,path/'route/s21790.bin',keys)


def cold(root=ROOT,tags=TAGS):
    with ThreadPoolExecutor(5)as pool:
        jobs=[]
        for tag in tags:
            cart=image(tag)
            path=root/tag
            path.mkdir(parents=True)
            (path/'test.sfc').write_bytes(cart)
            if tag!='control':
                jobs.append(pool.submit(m.q.q.f.capture,path/'khalid',cart))
            jobs.append(pool.submit(victory,path,cart))
        for job in jobs:
            job.result()


def upper(folder,cart):
    folder.mkdir(parents=True)
    shortcuts=d.s.wait.a.b.shortcuts
    (folder/'start.mss').write_bytes((shortcuts.center.CONTROL/'start.mss').read_bytes())
    shortcuts.spell_menu.capture(folder/'assist',cart,script='dahlia.lua',last=13210,tavern_hold=5850)


def extra(root=ROOT,tags=('control','roomy')):
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for tag in tags:
            path=root/tag
            cart=(path/'test.sfc').read_bytes()
            check(cart==image(tag),'Wrong trial')
            jobs.append(pool.submit(upper,path/'upper',cart))
            jobs.append(pool.submit(d.s.capture,path,cart,'thomas'))
            for mode in ('lower','wrong','native'):
                jobs.append(pool.submit(d.n.q._mesen,path/mode,cart,'nutmeg_ogre.lua'))
            for case in ('target','back','cancel'):
                jobs.append(pool.submit(m.q.m.capture,path/case,cart,case,path/'route/s21790.bin'))
        for job in jobs:
            job.result()
