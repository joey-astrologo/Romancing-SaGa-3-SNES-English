"""Check the additional 4D reader against Primrose on the CPU and the screen."""
from itertools import product
import json
from . import quince_run as run, kalmia_check as kc, hibiscus_help_check as hc
from .fennel_preview import header,pic
from .remaster import check

q,r,ROOT=run.q,run.r,run.ROOT
p=q.p
EDGES=(0,0x57ff,0x5800,0x5801,0x8248,0x8fff,0xfffe,0xffff)
MODES=(0,15,16,256)
CASES=[*product(range(256),EDGES,MODES),*product([0xef],range(0x892c,0x899e),MODES)]
PIN='5aff9ec45b55eb567529fca954dfc595b66f2f424b7939ebc097cd7feb43eb22'


def probes(path,digest,marks,*,kitchen=False,upper=(),expanded=()):
    original=ROOT/'before'
    check((original/'sha256.txt').read_text()==p.SHA and (path/'sha256.txt').read_text()==digest,'Mixed probes')
    before=(original/'routes.bin').read_bytes()
    data=(path/'routes.bin').read_bytes()
    check(r.sha(before)==PIN and len(data)==len(before)==len(CASES)+65536,'Wrong CPU sweep')
    marks=set(marks)
    upper=set(upper)
    check(all(q.FIRST<=a<q.STOP for a in marks),'Invalid 4D address')
    want=bytearray(b'0'*65536)
    for a in marks:
        want[a&65535]=49
    check(data[len(CASES):]==want,'Unexpected 4D cursor')
    dirs=(p.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    banks={int(line.split()[1],16)for line in dirs}
    check(banks=={0x42,0x43,0x44,0x53,0x55,0xef,0xfa,0xfb,0xfc},'Changed active banks')
    ref,trial=[(d/'edges.tsv').read_text().splitlines()for d in (original,path)]
    check(len(ref)==len(trial)==len(CASES),'Short CPU trace')
    for i,(bank,at,mode) in enumerate(CASES):
        key=f'{bank:02X} {at:04X} {mode} '
        expected=(int(mode<16 and 0x4d0000+at in marks)if bank==0x4d else before[i]-48)
        if bank in (0x73,0x75):
            expected=int(mode<16 and (bank<<16|at) in expanded)
        if bank==0x4f:
            expected=int(mode<16 and 0x4f0000+at in upper)
        check(data[i]==48+expected and trial[i].startswith(key+f'{expected} {int(bank==0x4d)} ') and
              ref[i].startswith(key+f'{before[i]-48} 0 '),'Wrong bank, depth or answer '+key)
        if bank in banks:
            delta=int(trial[i].split()[-1])-int(ref[i].split()[-1])
            if kitchen and bank==0x55 and at==0x8fff and mode<16:
                # Only Lotan's unused bank-55 fallback takes the extra 16 clocks.
                # lotan_check additionally guards the selectors and the full interval.
                check(expected==0,'Active fallback')
                delta-=16
            check(delta in (-40,0,40),'Changed active CPU timing '+key+str(delta))
    return len(data)


def pages():
    info=p.h.event(p.l.read())
    frames=screens=0
    offset=0x4d8248-p.h.FIRST
    for key,route,button in run.help_run.matrix():
        tape,shots=run.help_run.plan(route,button,True)
        a,b=run.help_run.JOINED/key,ROOT/'help'/key
        pairs=[hc.panel.trace(path,dig,tape,shots)[0]for path,dig in ((a,p.SHA),(b,run.TEST))]
        k=p.h.CALLS[route.caller]
        lo,hi=info['events'][k]
        old,new=pairs
        for x,y in zip(old,new):
            pc=int(x[5],16)
            expected=x[5:7]
            if lo<=pc<hi:
                check(int(x[6],16)==hi&65535,'Unexpected original Help limit')
                expected=[f'{pc+offset:06X}',f'{(hi+offset)&65535:04X}']
            check(y[:13]==x[:5]+expected+x[7:13] and x[14]==y[14],'Changed Help frame '+key+' '+x[0])
        waits=info['pauses'][k]
        check(hc.waits(old,waits)==hc.waits(new,[pc+offset for pc in waits]),'Changed pause')
        for tick in [*shots,len(tape)]:
            left,right=[path/f't{tick}.png'for path in (a,b)]
            check(left.read_bytes()==right.read_bytes(),'Help pixels changed')
            if tick in (137270,137540):
                hc.ink(hc.pixel(right),p.h.PAGES[k][int(tick>137270)])
            screens+=1
        frames+=len(new)
    return dict(routes=len(run.help_run.matrix()),frames=frames,screens=screens)


def cold(cart):
    total=0
    for tag,(tape,shots) in [('yarmouth',p.l.kalmia_run.inputs('cold',True)),('workshop',p.w.inputs()[1:])]:
        old,new=[folder/tag/'trial'for folder in (p.FINAL,ROOT)]
        kc.read(new,r.sha(cart),tape,shots,0)
        kc.read(old,p.SHA,tape,shots,0)
        for name in ['field.tsv',*[f't{tick}.png'for tick in [*shots,len(tape)]]]:
            check((old/name).read_bytes()==(new/name).read_bytes(),'Changed '+tag+' '+name)
        total+=len(tape)
    return total


def verify():
    base=p.read()
    cart=q.build(base)
    example,marks=q.relocate(base)
    check(r.sha(cart)==run.SHA and (ROOT/'test.sfc').read_bytes()==cart and
          r.sha(example)==run.TEST and len(set(marks))==165,'Changed bank trial')
    counts=[probes(ROOT/key,sha,pc)for key,sha,pc in [('empty',run.SHA,()),('full',run.SHA,range(q.FIRST,q.STOP)),
                                                     ('example',run.TEST,marks)]]
    evidence=run.k.azalea_routes.evidence
    check(evidence(p.FINAL/'safety/routing',p.SHA)==evidence(ROOT/'routing',run.SHA)and
          (p.FINAL/'edges/routes.bin').read_bytes()==(ROOT/'edges/routes.bin').read_bytes(),'Changed old selectors')
    return dict(parent=p.SHA,empty=run.SHA,relocated=run.TEST,candidate_bytes=sum(b-a for a,b in q.free(base)),
                samples=counts,ef_checks=len(CASES)-8192,edges=run.k.check_edges(ROOT/'edges',cart),
                cold=cold(cart),help=pages())


def report(d):
    out=[header('More room for dialogue','PRIVATE TRIAL').replace('FENNEL','QUINCE'),
         f"""<aside>Two copies of the same six Help pages test the extra space. These pages are already
         translated in Primrose and count once toward progress.</aside>
         <p>The new reader has {d['candidate_bytes']:,} candidate bytes across several gaps.
         Each allocation needs its own checks. All {d['help']['screens']} screenshots from 14 assisted
         visits matched, including the surrounding graphics. Both A and B advanced on the same frames.</p>"""]
    for key,title in [('main','General'),('military','Military'),('domestic','Domestic')]:
        out.append(f'<h2>{title}</h2>')
        for t in (137270,137540):
            out.append('<section>'+''.join(pic(ROOT,path/(key+'-a')/f't{t}.png',tag)
                       for path,tag in [(run.help_run.JOINED,'Primrose · 55'),(ROOT/'help','Trial · 4D')])+'</section>')
    out.append(f"""<h2>Regression checks</h2>
        <p>The first trial added 54 master clocks on an older path used by script 5F4. The revised reader
        keeps the bit test local. All {d['ef_checks']} address and depth checks for that script match the
        old result and timing within one memory refresh. Mesen tested all 65,536 cursor positions with an
        empty map, a full map and 165 real markers.</p>
        <p>From power on, the two controller routes to Pidona and Yarmouth match Primrose for all
        {d['cold']:,} inputs, memory hashes and recorded screenshots with the new reader installed.</p>
        <a href="results.json">Verification data</a> · <a href="../../primrose/index.html">Primrose</a></main></html>""")
    return '\n'.join(out)


if __name__=='__main__':
    d=verify()
    (ROOT/'results.json').write_text(json.dumps(d,indent=2)+'\n')
    (ROOT/'index.html').write_text(report(d))
    print(d)
