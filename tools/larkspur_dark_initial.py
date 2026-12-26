"""Exercise Monika's initial just before the 4B0 call, including old name bytes."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
import sys
from . import larkspur_dark_check as c
from .remaster import check

s,u,r=c.s,c.u,c.r
START,END=151742,152050
STATE='78c92d4ffcfed8071767ccc1305ca953b1391a3a8dec730e2c0aa88b8e4f03d1'
BEFORE='26da076b7a22281e99a54cc570fd81b609188f9997025d00c3f5ed712fa9a5a4'
CASE={chr(65+i):u.v.q.names.encoded(6,chr(65+i)+'bc')for i in range(26)}
LEGACY={'lower':b'\x51'+b'\x50'*7,'pad':b'\x50'*8,'zero':b'\0'+b'\x50'*7,
        'legacy':s.h('20dd')+b'\x50'*6,'other':u.v.q.names.encoded(0,'stock')}
CASES={**CASE,**LEGACY}


def worker(digest,path,opts,key):
    def setup(t,ptr):
        if t==START:
            check(r.sha(ctypes.string_at(ptr,131072))==BEFORE,'Changed name checkpoint')
            ctypes.memmove(ptr+0xf300,CASES[key],8)
        if t<151763 or t>151900:
            check(ctypes.string_at(ptr+0xef00,2)==s.h('19f3'),'Late scratch restoration')
        else:
            check(ctypes.string_at(ptr+0xef00,2)in(s.h('19f3'),s.h('00f3')),'Changed pointer')
    u.walk.worker(digest,path,opts,before_sample=setup)


def tape():
    return u.plan('monika',True)[0][:END]


def capture(folder,cart,state,key):
    data=tape()
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:out.write(data)
    opts=dict(lo=START,state=str(state.resolve()),shots=[END],
              ram=[START,151900,END-1],checkpoints=[],sha=r.sha(data))
    u.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),key,
                            module='tools.larkspur_dark_initial')


def record(root,cart,*,cases=CASES):
    save=root/'trial/monika/stock'/f's{START}.bin'
    check(r.sha(save.read_bytes())==STATE,'Changed syllable checkpoint')
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(capture,root/'initial'/k,cart,save,k)for k in cases]
        for j in jobs:j.result()


def verify(root=s.FINAL):
    info=s.event(s.parent())
    seen=set()
    reference=(root/'trial/monika/stock'/f'w{START}.bin').read_bytes()
    check(r.sha(reference)==BEFORE and r.sha((root/'trial/monika/stock'/f's{START}.bin').read_bytes())==STATE,
          'Wrong syllable state')
    for k,raw in CASES.items():
        folder=root/'initial'/k
        rows=c.field.kc.read(folder,s.SHA,tape(),[],START)
        memory=(folder/f'w{START}.bin').read_bytes()
        check(memory==reference[:0xf300]+raw+reference[0xf308:]and rows[0][13]==r.sha(memory),'Wrong initial fixture')
        ram=(folder/f'w{END-1}.bin').read_bytes()
        check(ram[0xef00:0xf30c]==memory[0xef00:0xf30c]and ram[0xf30e:0xfb00]==memory[0xf30e:0xfb00]and
              (ram[0xf30c]-memory[0xf30c])*60+ram[0xf30d]-memory[0xf30d]==END-1-START,
              'Unrestored data')
        values={int(z[5],16)for z in rows}
        check(int(rows[-1][5],16)==info['waits'][47713,0],'Wrong syllable return')
        if k in LEGACY:
            check(info['fallback']in values and info['restore']not in values,'Missing native fallback')
        else:
            check(values.intersection(info['initials'].values())=={info['initials'][raw[0]]}and
                  info['restore']in values and info['fallback']not in values,'Wrong first letter')
            c.ink(folder,END,'monika',k+'bc',c.pages('monika')[END])
        seen.update(values)
    return seen


if __name__=='__main__':
    worker(*sys.argv[1:])
