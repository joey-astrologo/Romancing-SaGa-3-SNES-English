"""Paired Caper panels, button returns and extended Caraway input comparisons."""
from concurrent.futures import ThreadPoolExecutor
from . import caper_commands as c
from .remaster import check

r,walk=c.r,c.q.walk
ROOT=c.ROOT/'verified'
L,I,S,K='Longbow','Id Break','Shadow Weave','Knee Split'
V,D,A,B='Rapid Volley','Demilune','Artful Slash','Brusque Slice'
# Key, hero, input frame, changed rows, native cells and total rows.
PANELS={
    'first':('thomas',14477,{2:B},4,3),
    'skills':('thomas',16070,{2:B,3:A},5,4),
    'hunting':('thomas',17927,{1:S},4,2),
    'short':('ellen',15890,{1:S},4,2),
    'sword':('ellen',18684,{4:D},5,5),
    'new':('ellen',20453,{1:S,2:V},5,3),
    'below':('sarah',23691,{1:V,2:S},5,3),
    'pass':('ellen',138800,{1:S,2:V},5,3),
    'last':('ellen',138895,{2:V,3:I},7,4),
}
CANCEL={'first':2,'skills':3,'short':1,'below':2,'new':2,'last':3,'sword':4,'fifth':4}
ROUTES={'thomas':(0,25070),'sarah':(0,25070),'ellen':(0,25070),'snow':(132000,141000)}


def snapshot():
    ref=c.ROOT/'survey/ellen'
    check((ref/'sha256.txt').read_text().strip()==c.q.SHA and
          ref.with_suffix('.keys').read_bytes()==c.parent.route('ellen')[0] and
          (ref/'field.tsv').read_bytes()==(c.parent.ROOT/'ellen/trial/field.tsv').read_bytes(),
          'Unmatched checkpoint')
    return ref/'s132000.bin'


def inputs(case):
    if case in ROUTES:
        start,stop=ROUTES[case]
        h='ellen' if case=='snow' else case
        keys=c.parent.route(h)[0][:stop]
        shots=sorted(n for hero,n,*_ in PANELS.values()if hero==h and start<n<=stop)
        return keys,shots+[stop],snapshot() if start else None
    hero,at,*_=PANELS[case] if case!='fifth' else ('thomas',40853)
    row=CANCEL[case]
    keys=c.parent.route(hero)[0][:at]
    buttons=[5]*row+[11 if case in ('last','fifth') else 10,0]
    keys+=b''.join(bytes([k])*4+b'\xff'*56 for k in buttons)
    start=132000 if at>132000 else 32000 if at>32000 else 22000 if at>22000 else 12000
    return keys[:-17],[len(keys)-77,len(keys)-17],c.ROOT/'survey'/hero/f's{start}.bin'


def record(root=ROOT):
    base=c.image()
    trial=c.build(base)
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(6)as pool:
        jobs=[]
        for case in (*ROUTES,*CANCEL):
            keys,shots,state=inputs(case)
            for side,img in [('trial',trial),('control',base)]:
                jobs.append(pool.submit(walk.capture,root/case/side,img,keys,shots,state=state))
        for job in jobs:
            job.result()


if __name__=='__main__':
    record()


def extended(root=c.ROOT/'diagnostic'):
    cart=c.build(c.image())
    def run(h):
        walk.capture(root/h,cart,c.parent.route(h)[0][:65000],checkpoints=(25070,37000))
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(run,('ellen','sarah','thomas')))


def survey(root=c.ROOT/'survey'):
    base=c.image()
    def run(h):
        keys=c.parent.route(h)[0]
        walk.capture(root/h,base,keys,checkpoints=range(12000,len(keys),10000))
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(run,('ellen','sarah','thomas')))


SITES={'thomas':42073,'sarah':43175,'ellen':29323}


def transition_spec(h,side):
    tick=SITES[h]
    trial=side=='trial'
    lo=(25070 if trial else 22000)if h=='ellen'else(37000 if trial else 32000)
    ref=c.ROOT/('diagnostic'if trial else 'survey')/h
    ticks=[tick+i for i in (-20,-2,-1,0,1,2,20,21,22,115,117,200)]
    return ref,lo,tick+351,ticks


def transitions(root=c.ROOT/'transition'):
    base=c.image()
    cart=c.build(base)
    def run(pair):
        h,side=pair
        ref,lo,hi,ticks=transition_spec(h,side)
        walk.capture(root/h/side,cart if side=='trial' else base,c.parent.route(h)[0][:hi],
                     state=ref/f's{lo}.bin',ram=ticks)
    with ThreadPoolExecutor(6)as pool:
        list(pool.map(run,[(h,side)for h in SITES for side in ('control','trial')]))
