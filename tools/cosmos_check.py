"""Validate every consumed byte and replay Mikhail's Help menu in both halves."""
from itertools import product
import json
from . import cosmos_run as pilot, quince_check as qc
from .remaster import check

u,run,hc=pilot.u,pilot.run,qc.hc
p,r,ROOT=u.q.p,u.r,pilot.ROOT
EDGES=(0,1,0x3c80,0x7fff,0x8000,0x9828,0xfffe,0xffff)
CASES=[*product(range(256),EDGES,qc.MODES),*product([0xef],range(0x892c,0x899e),qc.MODES)]


def probes(folder,digest,marks,*,extra=()):
    if isinstance(digest,(bytes,bytearray)):
        digest=r.sha(digest)
    old=ROOT/'before'
    check((folder/'sha256.txt').read_text()==digest and(old/'sha256.txt').read_text()==u.n.SHA,'Mixed images')
    ref,data=[(d/'routes.bin').read_bytes()for d in (old,folder)]
    check(len(data)==len(ref)==len(CASES)+65536 and ref[-65536:]==b'0'*65536,'Bad reference')
    points=set(marks)
    expected=bytearray(b'0'*65536)
    for pc in points:
        check(u.FIRST<=pc<u.STOP,'Marker outside 75')
        expected[pc-u.FIRST]=49
    check(data[-65536:]==expected,'Changed marker hits')
    lines,other=[(d/'edges.tsv').read_text().splitlines()for d in (old,folder)]
    check(len(other)==len(lines)==len(CASES),'Incomplete edge probes')
    for i,(bank,at,depth)in enumerate(CASES):
        key=f'{bank:02X} {at:04X} {depth} '
        hit=int(depth<16 and (u.FIRST+at)in points)if bank==0x75 else ref[i]-48
        if bank==0x73:
            hit=int(depth<16 and 0x730000+at in extra)
        check(lines[i].startswith(key+f'{ref[i]-48} 0 ')and other[i].startswith(key+f'{hit} {int(bank==0x75)} ')
              and data[i]==48+hit,'Different CPU path '+key)
        if bank<0x56 or bank>=0xef:
            check(int(other[i].split()[-1])-int(lines[i].split()[-1])in (0,40,-40),'CPU time changed '+key)
    return dict(probes=len(data),hits=len(points))


def screens(tag,digest,start):
    info=p.h.event(p.l.read())
    offset=start-p.h.FIRST
    frames=captures=0
    for key,route,button in run.help_run.matrix():
        tape,shots=run.help_run.plan(route,button,True)
        a,b=ROOT/'before/help'/key,ROOT/tag/'help'/key
        old,new=[hc.panel.trace(folder,sha,tape,shots)[0]for folder,sha in ((a,u.n.SHA),(b,digest))]
        k=p.h.CALLS[route.caller]
        lo,hi=info['events'][k]
        check(len(old)==len(new),'Wrong Help duration')
        for x,y in zip(old,new):
            pc=int(x[5],16)
            expected=x[5:7]
            if lo<=pc<hi:
                check(int(x[6],16)==hi&65535,'Unexpected original limit')
                expected=[f'{pc+offset:06X}',f'{(hi+offset)&65535:04X}']
            check(y[:13]==x[:5]+expected+x[7:13] and x[14]==y[14],'Changed Help frame '+tag+' '+key+' '+x[0])
        waits=info['pauses'][k]
        check(hc.waits(old,waits)==hc.waits(new,[pc+offset for pc in waits]),'Changed pause')
        for tick in [*shots,len(tape)]:
            left,right=[path/f't{tick}.png'for path in (a,b)]
            check(left.read_bytes()==right.read_bytes(),'Changed Help pixels')
            if tick in (137270,137540):
                hc.ink(hc.pixel(right),p.h.PAGES[k][int(tick>137270)])
            captures+=1
        frames+=len(new)
    return dict(routes=len(run.help_run.matrix()),frames=frames,screens=captures)


def verify():
    images=u.images()
    results={key:probes(ROOT/key,r.sha(image),marks)for key,(image,marks)in images.items()if key!='before'}
    for tag,start in [('lower',0x753c80),('upper',0x759828)]:
        results[tag].update(screens(tag,r.sha(images[tag][0]),start))
    return results


if __name__=='__main__':
    result=verify()
    (ROOT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
