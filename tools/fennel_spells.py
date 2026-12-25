"""Fennel spell timings, compared with Dill and two independent overlays."""
import json
from concurrent.futures import ThreadPoolExecutor
import shutil
from . import fennel as f, dill_spells as prior
from .remaster import check

m,r=prior.matrix,f.r
ROOT=f.FINAL/'spells'
CONTROL=f.ROOT/'five'
CASES=('assisted/ae','assisted/af','dim/d1','dim/d2','dim/d3','list/d3')
CHANGES='981f82b223d0c21005a1a2409dd2dd2513ffaeddaeb68bd66b66b718c4df83fc'
SAMPLES=('gate.tsv','slots.tsv','dp-C23813.bin','dp-C23817.bin','light.tsv')


def images():
    return dict(dill=f.d.read(),story=f.read('story'),rows=f.read('no_mastery'),fixed=f.read())


def record(folder=CONTROL):
    jobs=[]
    for tag,image in images().items():
        base=folder/tag
        base.mkdir(parents=True)
        (base/'test.sfc').write_bytes(image)
        shutil.copyfile(m.REFERENCE/'start.mss',base/'start.mss')
        jobs.extend((base/k,image,dict(m.jobs())[k]) for k in CASES)
    def capture(job):
        path,image,script=job
        m.titles.m.art.spell_menu.capture(path,image,script=script)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(capture,jobs))


def difference(a,b,name):
    if name=='light.tsv':
        return m.blanking(a,b)[1]
    left,right=a.read_bytes(),b.read_bytes()
    if name.startswith('dp-'):
        check(len(left)==len(right)==256 and left[:250]+left[251:]==right[:250]+right[251:],
              'Unexpected direct page change')
        return [(250,left[250],right[250])]
    x,y=left.splitlines(),right.splitlines()
    check(name in ('slots.tsv','gate.tsv') and len(x)==len(y)>0 and
          all(u.rsplit(b' ',1)[0]==v.rsplit(b' ',1)[0] for u,v in zip(x,y)),
          'Changed command frame or registers')
    return [(i,u.split()[-1].decode(),v.split()[-1].decode()) for i,(u,v)in enumerate(zip(x,y))if u!=v]


def controls():
    changed={}
    builds=images()
    for tag,image in builds.items():
        base=CONTROL/tag
        check((base/'test.sfc').read_bytes()==image and
              (base/'start.mss').read_bytes()==(m.REFERENCE/'start.mss').read_bytes(),'Wrong timing control')
    for case in CASES:
        old,new=prior.FOLDER/case,ROOT/case
        for tag,image in builds.items():
            ref=old if tag in ('dill','story') else new
            sample=CONTROL/tag/case
            m.w.captured(sample,r.sha(image))
            files=lambda path:{v.name for v in path.iterdir()if v.suffix in ('.bin','.tsv','.srm')or v.name=='speech.png'}
            check(files(ref)==files(sample) and 'frames.bin'in files(ref),'Incomplete control')
            m.w._match(ref,sample,sorted(files(ref)))
        for name in SAMPLES:
            a,b=old/name,new/name
            if a.is_file() and a.read_bytes()!=b.read_bytes():
                changed[case+'/'+name]=difference(a,b,name)
    check(r.sha(json.dumps(changed,sort_keys=True).encode())==CHANGES,'Changed Fennel clock differences')
    return changed


def audit():
    diffs=controls()
    check((prior.FOLDER/'test.sfc').read_bytes()==f.d.read() and
          {p.parent.relative_to(ROOT).as_posix() for p in ROOT.rglob('sha256.txt')}=={k for k,_ in m.jobs()},
          'Wrong Dill image or incomplete Fennel matrix')
    def match(old,new,files):
        case=new.relative_to(ROOT).as_posix()
        before=prior.FOLDER/case
        m.w.captured(before,f.d.SHA)
        # Every field must agree with Beech on Dill, and with Dill on Fennel
        # except for the previously checked interrupt bytes and timestamps.
        m.w._match(old,before,files)
        m.w._match(before,new,[k for k in files if case+'/'+k not in diffs])
        if (new/'light.tsv').exists() and case+'/light.tsv' not in diffs:
            m.w._match(before,new,['light.tsv'])
    report=m.audit(ROOT,candidate=f.SHA,match=match)
    report['dill_changes']=diffs
    return report


def verify():
    report=audit()
    check(report['brightness']=='d95fb483de87f2b3f8af6302868ca5925f9822d1443aa05261df0ed8fdbdb564',
          'Changed Fennel brightness timing')
    return report


def gallery():
    evidence=verify()
    stats=m.render(ROOT,evidence)
    page=ROOT/'index.html'
    marker='<h1>Spells in battle</h1>'
    html=page.read_text().replace('Chestnut','Fennel').replace('CHESTNUT','FENNEL')
    check(html.count(marker)==1,'Missing spell heading')
    note=('<p>Compared with Dill, 28 writes moved within the same blank scanlines. '
          'Six additional sets of four replays isolated the command timing. '
          'The totals below use the older Beech reference.</p>')
    page.write_text(html.replace(marker,marker+note))
    return stats
