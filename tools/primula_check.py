"""Run exhaustive 4F Mesen sweeps and compare the same three Help entries in two banks."""
from itertools import product
from concurrent.futures import ThreadPoolExecutor
from . import primula as u, quince_check as qc
from .remaster import check
r,p,run,hc=u.r,u.q.p,qc.run,qc.hc
ROOT=u.ROOT/'final'
SHA='4d58a7802746a27e2c5d7d4bb7f1045e615253916234c3bdd84d31961c96f498'
TEST='01cdacbc6a2f0caf544edc7cc565136e29f3774b94eb133b17e727d7b77b0eb7'
EDGES=(0,0xfff,0x1000,0x1001,0x83c8,0x8fff,0xfffe,0xffff)
CASES=[*product(range(256),EDGES,qc.MODES),*product([0xef],range(0x892c,0x899e),qc.MODES)]


def images():
    parent=u.j.read()
    empty=u.build(parent)
    example,marks=u.relocate(parent)
    check(r.sha(empty)==SHA and r.sha(example)==TEST,'Changed Primula images')
    full=u.q.yew.join(empty,empty,[(u.TABLE,b'\xff'*u.SIZE)])
    return dict(before=parent,empty=empty,example=example,full=full),marks


def record():
    carts,_=images()
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(run.probe,ROOT/tag,image,fixture='primula.lua')for tag,image in carts.items()]
        for key,route,button in run.help_run.matrix():
            tape,shots=run.help_run.plan(route,button,True)
            for tag in ('before','example'):
                jobs.append(pool.submit(run.help_run.t.capture,ROOT/tag/'help'/key,carts[tag],tape,shots,
                                        route.mode,probes=(136565,136625)))
        for job in jobs:
            job.result()


def probes(path,digest,marks,*,expanded=()):
    old=ROOT/'before'
    check((old/'sha256.txt').read_text()==u.j.SHA and (path/'sha256.txt').read_text()==digest,'Mixed probes')
    before=(old/'routes.bin').read_bytes()
    data=(path/'routes.bin').read_bytes()
    check(r.sha(before)==PIN and len(data)==len(before)==len(CASES)+65536 and
          before[-65536:]==b'0'*65536,'Wrong CPU baseline')
    marks=set(marks)
    expanded=set(expanded)
    check(all(u.FIRST<=a<u.STOP for a in marks),'Invalid 4F address')
    want=bytearray(b'0'*65536)
    for a in marks:
        want[a&65535]=49
    check(data[len(CASES):]==want,'Unexpected 4F cursor')
    ref,trial=[(d/'edges.tsv').read_text().splitlines()for d in (old,path)]
    check(len(ref)==len(trial)==len(CASES),'Short CPU trace')
    for i,(bank,at,mode)in enumerate(CASES):
        key=f'{bank:02X} {at:04X} {mode} '
        expected=(int(mode<16 and 0x4f0000+at in marks)if bank==0x4f else before[i]-48)
        if bank in (0x73,0x75):
            expected=int(mode<16 and (bank<<16|at) in expanded)
        check(data[i]==48+expected and trial[i].startswith(key+f'{expected} {int(bank==0x4f)} ') and
              ref[i].startswith(key+f'{before[i]-48} 0 '),'Wrong CPU entry '+key)
        if bank in (0x42,0x43,0x44,0x4d,0x53,0x55,0xef,0xfa,0xfb,0xfc):
            delta=int(trial[i].split()[-1])-int(ref[i].split()[-1])
            check(delta in (-40,0,40),'Changed active CPU timing '+key+str(delta))
    return len(data)


def pages():
    info=p.h.event(p.l.read())
    frames=screens=0
    offset=0x4f83c8-p.h.FIRST
    for key,route,button in run.help_run.matrix():
        tape,shots=run.help_run.plan(route,button,True)
        a,b=ROOT/"before"/"help"/key,ROOT/"example"/'help'/key
        pairs=[hc.panel.trace(path,dig,tape,shots)[0]for path,dig in ((a,u.j.SHA),(b,TEST))]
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


PIN='4c78c7e548bcf5f0dd4616ae8545b1eafc9fc8109f5e2ed32c485d7d1e4b693a'


def verify():
    carts,marks=images()
    found={}
    for name,m in [('empty',()),('example',marks),('full',range(u.FIRST,u.STOP))]:
        found[name]=dict(probes=probes(ROOT/name,r.sha(carts[name]),m),hits=len(m))
    return dict(sha256=SHA,example=TEST,bytes=sum(y-x for x,y in u.free(carts['before'])),
                sweeps=found,help=pages())


def render():
    from .fennel_preview import header,pic
    out=[header('More space for field dialogue','PRIVATE STORAGE TRIAL').replace('FENNEL','PRIMULA'),
         '''<aside><strong>55,416 bytes available in bank 4F</strong>
         <p>An isolated test moved three translated Help entries to the new bank.
         Select a picture for a closer look. All 84 pairs match across 14 assisted visits,
         including the two buttons used at the pauses. This adds no new dialogue to the count.</p>
         <a href="results.json">Machine checks</a> · <a href="../../jonquil/index.html">Current baseline</a></aside>
         <h2>Government Help</h2>''']
    for key,route,button in run.help_run.matrix():
        if button!=8:
            continue
        out.append('<h3>'+key[:-2].capitalize()+' · '+format(p.h.CALLS[route.caller],'03X')+'</h3>')
        for tick in (137270,137540):
            out.append('<section>'+''.join(pic(ROOT,ROOT/tag/'help'/key/f't{tick}.png',title)
                       for tag,title in [('before','Jonquil · 55'),('example','Primula trial · 4F')])+'</section>')
    return ''.join(out)+'''<h2>Checks</h2>
    <p>Each Mesen trial exercised every cursor in bank 4F, all 256 bank numbers at eight offsets
    and four depths, and the old EF script. The empty map returned zero hits, the three Help entries
    returned 165 and the full map returned 61,440. The assisted Snes9x routes covered 27,720 frames
    per cartridge. We checked script bounds, both waits, controls and return to play.</p></main>'''


if __name__=='__main__':
    import json
    result=verify()
    (ROOT/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    (ROOT/'index.html').write_text(render())
    print(result)
