"""Cross-check Cumin with the established save, movement and menu tests."""
from . import cumin as c,sorrel_checks as earlier,sycamore
from .remaster import check

root=c.FINAL
checks={
    'boot':lambda:sycamore.safety(root/'safety',c.read(),audience='cumin'),
    'routing':lambda:earlier.base.probes(build=c),
    'batteries':lambda:earlier.base.batteries(build=c),
    'exits':lambda:earlier.base.prior.prev.exits_on(root,c.SHA,'cumin'),
    'squall':lambda:earlier.prior.prior.squall(build=c),
    'bedroom':lambda:earlier.prior.bedroom(build=c),
    'formation':lambda:earlier.base.formation(build=c),
}


def record_brightness():
    from concurrent.futures import ThreadPoolExecutor
    from . import chestnut_spells as spells
    trials={'sorrel':c.v.read(),'targets':c.targets.apply(c.v.read()),'other':c.read('no_target'),'joined':c.read()}
    def run(pair):
        tag,cart=pair
        folder=c.ROOT/'brightness'/tag
        folder.mkdir(parents=True)
        spells.titles.m.art.spell_menu.capture(folder/'none',cart,script='magnolia_slots.lua',tavern_hold=5850,last=12601)
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(run,trials.items()))


def record_clocks():
    from concurrent.futures import ThreadPoolExecutor
    from . import chestnut_spells as spells
    import shutil
    dest=c.ROOT/'brightness/targets'
    check(not (dest/'start.mss').exists(),'Existing clock replay')
    shutil.copyfile(spells.REFERENCE/'start.mss',dest/'start.mss')
    cart=c.targets.apply(c.v.read())
    def run(case):
        spells.titles.m.art.spell_menu.capture(dest/case,cart,script=dict(spells.jobs())[case])
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(run,('aa','b1','c0','c1')))


def spells():
    import json
    from . import chestnut_spells as m
    before,after=c.v.FINAL/'spells',root/'spells'
    study=c.ROOT/'brightness'
    for tag,pin,reference in [('sorrel',c.v.SHA,before),('other',c.HASHES['no_target'],before),
                              ('targets',c.targets.SHA,after),('joined',c.SHA,after)]:
        sample=study/tag/'none'
        m.w.captured(sample,pin)
        expected=reference/'none'
        def files(d):
            return {f.name for f in d.iterdir()if f.suffix in ('.tsv','.bin','.srm')or f.name=='speech.png'}
        check(files(sample)==files(expected) and {'light.tsv','frames.bin','layer.bin','speech.png'}<=files(sample),
              'Missing Sunshine replay')
        m.w._match(expected,sample,sorted(files(sample)))
    check((study/'targets/start.mss').read_bytes()==(after/'start.mss').read_bytes(),'Wrong target replay origin')
    _,delta=m.blanking(before/'none/light.tsv',after/'none/light.tsv')
    check(len(delta)==36 and c.r.sha(json.dumps(delta).encode())=='2668aac6ee7c15cb4a2a7f6ffd595c5fe8f58e0907a5fc6303bde4e27d916e4c',
          'Unexpected Sunshine brightness')
    old_files={p.relative_to(before)for p in before.rglob('light.tsv')}
    check(old_files=={p.relative_to(after)for p in after.rglob('light.tsv')}and len(old_files)==80 and
          [str(k)for k in old_files if (before/k).read_bytes()!=(after/k).read_bytes()]==['none/light.tsv'],
          'Different brightness trace')
    altered={}
    def match(_,new,names):
        key=new.relative_to(after).as_posix()
        old=before/key
        m.w.captured(old,c.v.SHA)
        if key in ('aa','b1','c0','c1'):
            sample=study/'targets'/key
            m.w.captured(sample,c.targets.SHA)
            m.w._match(sample,new,names)
            a,b=[(d/'clocks.tsv').read_text().splitlines()for d in (old,new)]
            check(len(a)==len(b)and len(a)>0,'Wrong clock sample count')
            shifts=[]
            for x,y in zip(a,b):
                if x!=y:
                    l,r=x.split(),y.split()
                    check(l[:2]+l[3:]==r[:2]+r[3:] and l[1]=='C244DB','Unexpected spell clock difference')
                    shifts.append((int(l[0]),int(r[2])-int(l[2])))
            expected=[(10475,-8)]
            if key in ('aa','b1'):
                expected.extend([(10603,-8),(12995,-8),(13085,-12 if key=='aa'else -8),(13175,-8)])
            check(shifts==expected,'Different draw timing')
            altered[key]=shifts
            names=[f for f in names if f!='clocks.tsv']
        m.w._match(old,new,names)
    check({p.parent.relative_to(after).as_posix()for p in after.rglob('sha256.txt')}=={key for key,_ in m.jobs()},
          'Incomplete spell comparison')
    result=m.audit(after,candidate=c.SHA,match=match)
    check(len(altered)==4,'Missing clock replay')
    return dict(summary=result['summary'],brightness=result['brightness'],clocks=altered,
                sunshine=dict(writes=len(delta),max_clocks=max(abs(x-y)for _,_,x,y in delta)))


def verify():
    import json
    report={key:test() for key,test in checks.items()}
    report.update(sha256=c.SHA,spells=spells())
    check(report['spells']['brightness']=='8e0860627460f6790b10d186896128edc53c77075f3b3684f507832b2e1441a4' and
          report['squall']==dict(logs=43,pictures=65,repeat_differences=31) and
          all(v['pairs']==120 and v['earlier']==v['later']==0 for v in report['exits'].values())
          and set(report['exits'])=={0,5,6},'Changed combined evidence')
    return json.loads(json.dumps(report))


if __name__=='__main__':
    import json
    report=verify()
    (root/'extended.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['sha256'])
