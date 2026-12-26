"""Compare all CPU decisions and the relocated government Help messages."""
from itertools import product
from struct import unpack
from . import larkspur_pool_run as run,hibiscus_help_check as hc,lotan_check
from .remaster import check

p,ROOT=run.p,run.ROOT
b,r=p.b,p.r
EDGES=(0,1,0x3d02,0x3fff,0x4000,0x402b,0x7f82,0x7fff,0x8000,0x82ab,0xc302,0xbfff,0xc000,0xc62b,0xfffe,0xffff)
MODES=(0,15,16,256)
CASES=tuple(product(range(256),EDGES,MODES))+tuple(product((0xef,),range(0x892c,0x899e),MODES))
COUNT=len(CASES)+131072
QUARTER=0x4000


def trace(folder,sha,*,installed=None):
    if installed is None:
        installed=sha!=b.SHA
    check((folder/'sha256.txt').read_text()==sha,'Mixed CPU proofs')
    data=(folder/'routes.bin').read_bytes()
    clocks=unpack(f'<{COUNT}H',(folder/'clocks.bin').read_bytes())
    rows=(folder/'edges.tsv').read_text().splitlines()
    check(len(data)==COUNT and not set(data)-{48,49} and len(rows)==len(CASES),'Incomplete probes')
    for i,(bank,at,mode)in enumerate(CASES):
        entered=int(bank==0x75)+2*int(bank==0x73 and installed)
        check(rows[i]==f'{bank:02X} {at:04X} {mode} {data[i]-48} {entered} {clocks[i]}','Unexpected branch '+rows[i])
    return data,clocks


def probes(folder,digest,marks,*,reference=ROOT/'before'):
    ref,old=trace(reference/'cpu',b.SHA)
    data,clocks=trace(folder/'cpu',digest)
    points=set(marks)
    expected=bytearray(b'0'*65536)
    for pc in points:
        check(p.FIRST<=pc<p.STOP,'Marker outside 73')
        expected[pc-p.FIRST]=49
    check(ref[-65536:]==b'0'*65536 and data[-65536:]==expected,'Different 73 markers')
    check(data[-131072:-65536]==ref[-131072:-65536],'Different 75 markers')
    # A refresh can occur in one measurement and fall outside its pair.
    for i in range(len(CASES),len(CASES)+65536):
        check(clocks[i]-old[i]in (-40,0,40),'Changed 75 timing')
    for i,(bank,at,mode)in enumerate(CASES):
        if bank==0x73:
            check(ref[i]==48 and data[i]==(expected[at]if mode<16 else 48),'Wrong depth or wrap')
        else:
            check(ref[i]==data[i],'Different prior marker')
            rejected=bank%2 and 0x56<=bank<0xef and bank!=0x75
            forwarded=bank!=0xe1 or (0x6000<=at<0x8000 and data[i]==48)
            extra=38 if rejected and forwarded else 0
            check(clocks[i]-old[i]-extra in (-40,0,40),f'Changed timing {bank:02X}:{at:04X}')
    return dict(probes=len(data),hits=len(points),legacy=ref[-131072:-65536].count(b'1'))


def selectors(folder,digest,start=None):
    check((folder/'selector/sha256.txt').read_text()==digest,'Mixed lookup proofs')
    expected=(b.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    lines=(folder/'selector/lookups.tsv').read_text().splitlines()
    if start is not None:
        delta=start-p.c.q.p.h.FIRST
        for n,(lo,end)in p.help_data()['events'].items():
            expected[n]=f'{n:03X}\t73\t{lo+delta&65535:04X}\t{end+delta&65535:04X}\t1'
    check(lines==expected,'Different Help lookup')
    lotan_check.selector(lines)
    return len(lines)


def screens(folder,digest,start,*,reference=ROOT/'before'):
    info=p.help_data()
    offset=0 if start is None else start-p.c.q.p.h.FIRST
    frames=captures=0
    for key,route,button in run.q.help_run.matrix():
        tape,shots=run.q.help_run.plan(route,button,True)
        a,both=reference/'help'/key,folder/'help'/key
        old,new=[hc.panel.trace(path,sha,tape,shots)[0]for path,sha in ((a,b.SHA),(both,digest))]
        k=p.c.q.p.h.CALLS[route.caller]
        lo,end=info['events'][k]
        check(len(old)==len(new),'Wrong Help duration')
        for x,y in zip(old,new):
            pc=int(x[5],16)
            expected=x[5:7]
            if lo<=pc<end:
                check(int(x[6],16)==end&65535,'Unexpected original limit')
                expected=[f'{pc+offset:06X}',f'{(end+offset)&65535:04X}']
            check(y[:13]==x[:5]+expected+x[7:13] and x[14]==y[14]and(offset or x==y),
                  'Changed Help frame '+key+' '+x[0])
        waits=info['pauses'][k]
        check(hc.waits(old,waits)==hc.waits(new,[pc+offset for pc in waits]),'Changed pause')
        for tick in [*shots,len(tape)]:
            left,right=[path/f't{tick}.png'for path in (a,both)]
            check(left.read_bytes()==right.read_bytes(),'Changed Help pixels')
            if tick in (137270,137540):
                hc.ink(hc.pixel(right),p.c.q.p.h.PAGES[k][int(tick>137270)])
            captures+=1
        frames+=len(new)
    return dict(routes=len(run.q.help_run.matrix()),frames=frames,screens=captures)


def verify(root=ROOT):
    result={}
    for tag,(cart,marks)in p.images().items():
        sha=r.sha(cart)
        if tag!='before':
            p.check_reader(cart)
            if tag!='full':
                p.validate(cart,marks)
        data=result[tag]=dict(selectors=selectors(root/tag,sha,p.STARTS.get(tag)))
        if tag!='before':
            data.update(probes(root/tag,sha,marks,reference=root/'before'))
            if tag!='full':
                data.update(screens(root/tag,sha,p.STARTS.get(tag),reference=root/'before'))
    return result


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    html=['<!doctype html><meta charset="utf-8"><title>Field script bank 73</title>',
          f'<style>{STYLE}</style><main><small>INDEPENDENT READER TRIAL</small><h1>Government Help</h1>',
          '<p>The same three messages run in the original bank and at three trial locations. '
          'The first two copies cross bitmap boundaries. All copies retain the player’s original pauses. '
          'Each comparison uses the same buttons at the same time. Click either image to see its original capture.</p>',
          '<aside>These are existing English messages. The test adds no new translations.</aside>']
    for tag,key in (('middle','main-a'),('high','military-b'),('low','domestic-a')):
        route=run.q.help_run.ROUTES[key.split('-')[0]]
        n=p.c.q.p.h.CALLS[route.caller]
        lo=p.help_data()['events'][n][0]
        hi=lo+p.STARTS[tag]-p.c.q.p.h.FIRST
        html.append(f'<h2>Event {n:03X} · {key}</h2>')
        for t in (137270,137540):
            html.extend(['<section>',pic(root,root/'before'/'help'/key/f't{t}.png',f'Daisy · {lo:06X} · {t:,}'),
                         pic(root,root/tag/'help'/key/f't{t}.png',f'Trial · {hi:06X} · {t:,}'),'</section>'])
    return ''.join(html)+'</main>'
