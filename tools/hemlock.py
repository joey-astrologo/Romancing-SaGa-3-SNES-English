"""Combine the two Myules routes with Faye and Sylvan Dart."""
from . import myules, dogwood_sylvan as dart, dogwood_preview as previous, yew
from .remaster import check

r=myules.r
g=previous.g
ROOT=r.WORK/'hemlock/trial'
SHA='e39e6b8f227fac2b8269512ce4c90663956b306c278a3c088e337165b6145a25'


FINAL=ROOT.parent/'balanced'
BALANCED='cd009fe88f64276d37d97d235f51a859445b334560d8ee9756d6b065c29e6b45'


def build(base,*,early=False):
    check(r.sha(base)==previous.SHA,'Expected Dogwood')
    town=myules.build(base)
    faye=dart.f.apply(base)
    battles=dart.balanced(faye) if early else dart.apply(faye)
    image=yew.join(yew.join(town,base,dart.f.edits(base)),faye,dart.edits(faye,early=early))
    other=battles
    for chapter in reversed(myules.PARTS):
        other=myules.catalpa.add_scene(other,base,chapter)[0]
    check(other==image and r.sha(image)==(BALANCED if early else SHA) and r.sha(town)==myules.SHA,
          'Unexpected Hemlock overlap')
    return image


def prepare(root=ROOT):
    image=build(myules.first.SOURCE.read_bytes(),early=root==FINAL)
    root.mkdir(parents=True,exist_ok=True)
    path=root/'test.sfc'
    if not path.exists():
        path.write_bytes(image)
    check(path.read_bytes()==image,'Different Hemlock build')
    return image


def palace_capture(folder=FINAL,*,candidate=BALANCED):
    from . import loanne_gate as gate
    image=(folder/'test.sfc').read_bytes()
    check(r.sha(image)==candidate,'Unexpected palace input')
    root=folder/'palace'
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    def katarina():
        d=root/'Katarina-trial'
        gate.capture(d,image)
        for case in (*gate.EDGE,'party'):
            gate.capture(root/(str(case)+'-trial'),image,case,d/'entry.bin')
    with myules.ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(gate.f.capture,root/'trial',image,candidate=candidate),
              pool.submit(katarina),pool.submit(gate.p.probes,root,image)]
        for job in jobs:
            job.result()


def palace(folder=FINAL,*,candidate=BALANCED,scenes=myules.scenes,compare_battle=None):
    from . import loanne_gate as gate
    root=folder/'palace'
    image=(root/'test.sfc').read_bytes()
    check(r.sha(image)==candidate,'Unexpected palace image')
    total=0
    for case in ('trial','Katarina-trial',*(str(v)+'-trial'for v in (*gate.EDGE,'party'))):
        old,new=gate.JOINED_ROOT/case,root/case
        def files(d):
            return {v.name for v in d.iterdir()if v.suffix in ('.png','.tsv','.json','.bin','.z')}
        check((old/'sha256.txt').read_text().strip()==gate.JOINED and
              (new/'sha256.txt').read_text().strip()==candidate and files(old)==files(new)
              and 'field.tsv' in files(new),'Wrong palace route '+case)
        if case=='trial' and compare_battle:
            compare_battle(old,new)
        for name in files(new):
            if case=='trial' and compare_battle and name in ('boss.tsv','boss.z','field.tsv'):
                continue
            check((old/name).read_bytes()==(new/name).read_bytes(),'Changed '+case+'/'+name)
            total+=int(name.endswith('.png'))
    base=myules.first.SOURCE.read_bytes()
    with myules.first.patch.object(gate.p,'compile_event',return_value=scenes(base)):
        result=gate.p.verify_probes(root,base,image)
    return dict(pictures=total,routing=result)


def tracker():
    return g.previous.story_map.write(FINAL,FINAL/'extra',BALANCED,'Hemlock',throne=True,
                                      audience='myules',palace=FINAL/'palace')


def exits(*,capture=False,root=FINAL,candidate=BALANCED,label="hemlock"):
    from . import ash_roam as roam
    folder=root/'exits'
    result={}
    with myules.first.patch.object(roam,'CARTS',{**g.CARTS,label:(root,candidate)}):
        if capture:
            with myules.ThreadPoolExecutor(2)as pool:
                tasks=[pool.submit(roam.capture,folder,(label,i),count=120,split=True)for i in (0,5,6)]
                for task in tasks:
                    task.result()
        for i in (0,5,6):
            old=g.NEW if i==5 else g.ROOT
            left=roam.samples(old/'exits',i,'chestnut',count=120,split=True)
            right=roam.samples(folder,i,label,count=120,split=True)
            check(left==right,'Different forest outcome for item '+str(i))
            result[i]=roam.counts([roam.pair(a,b)for a,b in zip(left,right)])
    return result
