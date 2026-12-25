"""Combined Sorrel experiments. First letter selects growth, second selects dialogue."""
from concurrent.futures import ProcessPoolExecutor,as_completed
from . import sorrel_growth as panels, chervil_scene as scene, chervil_scene_check as visit
from . import coriander_growth_guard as growth
from .remaster import check

c,r,army=panels.c,panels.r,panels.army
PAIRS={'AA':'ef3bf25ad578c30572a3a2ca2858a07692403d534189f16c64584e878159bdbf',
       'AB':'58a8201641b11f562b566b1f313e358411c665eb0195476aa184d5bf4dceff5a',
       'BA':'7a91617cf5fc16d16be4c3e8323da7e2141f64943ad1f4c375d0c623fad12e9f',
       'BB':'4a3112a58e86a58dcb2e1868c64fe4fe1f3db96b9fd4af201bb8bf36696055da'}
QUIET={'A':'27f7cc04f02d78b3f40f1c962fade4271c22c184877aab57313ddb98625a5020',
       'B':'79ca2f8d96ccbb6b16c5d3ac22a0b749f53e38958edee8bd3fb0099f455c334d'}
# Provisional comparisons only, kept in separate directories for each pair.
PAIR='AB'
LAYOUT,CLEAR=PAIR[0],PAIR[1]=='B'
ROOT=r.WORK/'sorrel'/'guarded'/PAIR
FINAL=ROOT/'campaign'
SHA=PAIRS[PAIR]
HASHES=dict(test=SHA,quiet=QUIET[LAYOUT],no_growth=(
    '2b63572479822304ed17e51c4ff90836d61227ac01f5385db2b792a17849a86b' if CLEAR else
    '979637a6d5f59ad83daf9d6bffc44c3e7a6b8544244acccbbd040500cef9ee85'))
TRACE=growth.TRACE[LAYOUT]
WALK='170177779a86120ac33f891399bd32fe7620060d5a72d868d31e1b3fbd08e7b8'
EXTRA_BITMAPS=c.EXTRA_BITMAPS
LOW_MARKS=c.LOW_MARKS
JOBS=('campaign','scene','route','battle','army','spells','saves','batteries','town','quest','bedroom',
      'formation','guest','exits','probes','squall')


def images():
    quiet=growth.apply(army.build(),LAYOUT)
    check(r.sha(quiet)==QUIET[LAYOUT],'Changed growth controls')
    talking=scene.build(c.read(),clear=CLEAR)
    no_growth=army.apply(talking)
    trial=scene.build(quiet,clear=CLEAR)
    check(trial==growth.apply(no_growth,LAYOUT)==army.apply(growth.apply(talking,LAYOUT))and
          r.sha(trial)==SHA,'Conflicting Sorrel edits')
    return dict(test=trial,quiet=quiet,no_growth=no_growth)


def prepare():
    FINAL.mkdir(parents=True,exist_ok=True)
    for name,cart in images().items():
        path=FINAL/(name+'.sfc')
        if not path.exists():
            with path.open('xb')as out:
                out.write(cart)
        check(path.read_bytes()==cart,'Conflicting Sorrel file')


def read(key='test'):
    image=(FINAL/(key+'.sfc')).read_bytes()
    check(r.sha(image)==HASHES[key],'Wrong Sorrel image')
    return image


def scenes(base):
    data=c.scenes(base)
    extra=scene.event(read('quiet'),clear=CLEAR)
    check(len(extra['marks'])==194 and set(data['events']).isdisjoint(extra['events'])and
          set(data['bits']).isdisjoint(extra['marks']),'Overlapping Ellen dialogue')
    data['events'].update(extra['events'])
    for k in ('bits','marks'):
        data[k]=sorted(data[k]+extra['marks'])
    check(len(data['events'])==83 and len(data['bits'])==5975,'Ellen coverage')
    return data


def record(job):
    image=read()
    if job=='army':
        army.record(ROOT/'army',image)
    elif job=='scene':
        control=read('quiet')
        root=ROOT/'ellen'
        visit.f.capture(root/'palace',image,candidate=SHA)
        visit.pub.p.probes(root,image)
        visit.cpu.record(root/'cpu',control,image)
        visit.pub.p.probes(ROOT/'prior',control)
        visit.f.capture(ROOT/'prior/palace',control,candidate=r.sha(control))
        continuation=ROOT/'loanne'
        for key,rom in (('control',control),('trial',image)):
            approach=ROOT/'prior/palace' if key=='control' else root/'palace'
            for mode in ('walk','slow',*visit.EDITS):
                path=continuation/key/mode
                state=approach/'address.bin' if mode=='walk' else continuation/key/'walk/turn.bin'
                visit.pub.h._capture(path,rom,r.sha(rom),key,mode,str(state.resolve()),module='tools.chervil_scene_check')
                check((path/'field.tsv').stat().st_size>0,'Incomplete '+mode)
    elif job=='battle':
        growth.replay(ROOT/'battle',read('no_growth'),image,LAYOUT)
    else:
        c.prev.record_on(job,ROOT,FINAL,read,SHA,'sorrel')


if __name__=='__main__':
    import sys
    prepare()
    with ProcessPoolExecutor(5)as pool:
        tasks={pool.submit(record,job):job for job in sys.argv[1:]or JOBS}
        for result in as_completed(tasks):
            print(tasks[result],result.exception()or 'ok',flush=True)
        for result in tasks:
            result.result()
