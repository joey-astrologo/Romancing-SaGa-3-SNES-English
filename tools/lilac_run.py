"""Walk to the dungeon, return to Katarina's room and play through arrest."""
from concurrent.futures import ThreadPoolExecutor
from . import cumin_walk_sisters, throne_promise, lilac as q
from .remaster import check

i,t=q.i,q.i.t
ROOT=q.ROOT/'final'
SHA='56e5a912e5b8e779b100e3e9300becf77d0edd7c082af1b4055805f535791e1e'
STATE='176e027067c2f49b243634bfc11739a3c4636c9f7d41d18f0f9d0b6728b60464'
LO=10520
DOWN=t.t.STAIRS+'d230 l255 w80 r55 d170 l115 w155 d60 '
KEY='a3 w100 a3 w105 a3 w90 '
HALL='r45 d25 r76 u145 '
CELLS='r79 u32 w90 a3 w65 d24 r78 u55 w90 a3 w80 d27 r82 u55 w80 a3 w90 a3 w75 d28 u40 w100 a3 w45 '
RETURN=('d28 l271 d130 l74 u80 w150 l48 u25 r80 w135 r76 u174 r190 u230 r140 w160 '
        'r20 d43 l106 d222 r80 u54 w130')
OUT='l16 d136 w30 l224 d140 l75 u65 l48 u28 r76 w160'
PATHS=('hide','leave','carry','cabinet')
PAGES=(10690,10799,11380,11692,12019,12111,12350)
moves=cumin_walk_sisters.moves


def schedule(path):
    check(path in PATHS,'Unknown dungeon route')
    approach=t.t.approach()
    off=0
    if path=='cabinet':
        gear,_,_,off=t.carry('right')
        approach=gear[:7799+off]+approach[7799:]
    take=KEY if path!='leave'else 'w304 '
    doors=CELLS if path!='carry'else 'r237 w50 '
    tape=approach+moves(DOWN+take+HALL+doors+RETURN)
    delay=len(tape)-9150
    hidden=path in ('hide','cabinet')
    if hidden:
        tape+=i.ordinary()[9150:11426]+moves(OUT)
    else:
        tape+=i.ordinary()[9150:12400]
    pages=PAGES if hidden else PAGES[:2] if path=='carry'else (11380,11692,12019)
    later=(11157,11186,11400,11600)if hidden else (11400,12068,12245)
    shots=[n+off for n in (10530,*pages)]+[n+delay for n in later]
    samples=[off+n for n in (10530,10603,10719,10720,10721,10722,10820,11250,11910,12061,12062,12063,12350)]
    samples.extend(n+delay for n in (9150,10900,11122,11123,11400))
    return tape,shots,samples,off,delay


def record(root=ROOT):
    base=q.parent()
    image=q.build(base)
    check(q.r.sha(image)==SHA,'Wrong Lilac')
    root.mkdir(parents=True,exist_ok=True)
    with (root/'test.sfc').open('xb')as f:
        f.write(image)
    with ThreadPoolExecutor(5)as pool:
        jobs=[]
        for tag,cart in [('control',base),('trial',image)]:
            jobs.append(pool.submit(throne_promise.probes,root/tag,cart))
            for path in PATHS:
                tape,shots,samples,off,_=schedule(path)
                jobs.append(pool.submit(t.t.walk.capture,root/tag/path,cart,tape,shots,ram=samples,
                                        checkpoints=[7700 if off else t.LO,LO+off]))
        for job in jobs:
            job.result()


# Change time spent reading one prompt. This also changes the phase of the
# guard's patrol, so check every door and return to movement on both runs.
TAPS=(10706,10814,11399,11714,12041,12134,12380)


def pace(tap,delta):
    check(tap in TAPS and delta in (-40,65),'Wrong key pause')
    tape=schedule('hide')[0]
    start=tap+min(delta,0)
    check(tape[start:tap]==bytes([255])*(tap-start) and tape[tap:tap+3]==bytes([8])*3,'Not a confirm tap')
    data=tape[:start]+bytes([255])*max(0,delta)+tape[tap:12420]
    # Capture each full message just before the corresponding button.
    shots=[n-10+(delta if n>=tap else 0)for n in TAPS]
    samples=[10721+(delta if tap<=10706 else 0),12063+(delta if tap<=12041 else 0)]
    return data,shots,samples


def extra(root=ROOT):
    state=root/'trial/hide/s10520.bin'
    check(q.r.sha(state.read_bytes())==STATE,'Different stair checkpoint')
    with ThreadPoolExecutor(5)as pool:
        cart=(root/'test.sfc').read_bytes()
        check(q.r.sha(cart)==SHA,'Wrong Lilac trial')
        jobs=[pool.submit(t.t.walk.capture,root/'ordinary',cart,i.ordinary(),t.LONG_SHOTS,
                          checkpoints=[11824],ram=t.LONG_SAMPLES)]
        for tag,image in [('control',q.parent()),('trial',cart)]:
            for tap in TAPS:
                for delta in (-40,65):
                    tape,shots,samples=pace(tap,delta)
                    d=root/'pace'/tag/f'{tap}{delta:+d}'
                    jobs.append(pool.submit(t.t.walk.capture,d,image,tape,shots,state=state,ram=samples))
        for job in jobs:
            job.result()


def adjusted(cart):
    from . import fennel_input
    tape=bytearray(i.ordinary())
    check(tape[12288:12297]==bytes([255])*5+bytes([8])*4,'Unknown original B59 button')
    for n,key in fennel_input.town(cart).items():
        if n>=12288:
            tape[n]=255 if key is None else key
    return bytes(tape)


def pidona(root=ROOT):
    image=(root/'test.sfc').read_bytes()
    t.t.walk.capture(root/'pidona',image,adjusted(image),t.LONG_SHOTS,
                     checkpoints=[11824],ram=t.LONG_SAMPLES)
    for tag,cart,folder,tape in [('control',q.parent(),i.FINAL/'trial/ordinary',i.ordinary()),
                                 ('trial',image,root/'pidona',adjusted(image))]:
        t.t.walk.capture(root/'pause'/tag,cart,tape[:12320],[12288],state=folder/'s11824.bin')


def palace():
    return schedule('hide')[0]+moves('r76 u174 r62 u60 w150')


def meeting(root=ROOT):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for tag,image in [('control',q.parent()),('trial',(root/'test.sfc').read_bytes())]:
            d=root/'meeting'/tag
            jobs.append(pool.submit(t.t.walk.capture,d,image,palace(),[18600,18730],
                                    state=root/tag/'hide/s10520.bin',checkpoints=[18620],ram=[18623,18730]))
        for job in jobs:
            job.result()


def rescue(root=ROOT):
    tape=schedule('carry')[0]
    t.t.walk.capture(root/'rescue',(root/'test.sfc').read_bytes(),tape[:16770],[16440,16645,16738],
                     state=root/'trial/carry/s10520.bin')
