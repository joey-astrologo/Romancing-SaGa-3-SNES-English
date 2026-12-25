"""Check both strategy awards on top of the verified Chervil events."""
from concurrent.futures import ThreadPoolExecutor
import json
from .fennel_preview import STYLE,pic
from . import chervil as c, oregano_menu_phase as phase
from .remaster import check

ROOT=c.r.WORK/'sorrel'/'awards'
SHA='1024c8fa4b76c478e2aa2e10541103510d5410a1157d558ab0cca6685f0ad47b'
SPANS=((0x68bc9b,0x68bc9f),(0x68d026,0x68d02a),(0x69a100,0x69fd00),(0x6b1400,0x6bcd01))
REF={'matrix':'candidate','default':'defaults','luna':'corrected'}


def apply(image):
    parent=phase.v.rosemary.read()
    trial=phase.apply(phase.e.apply(phase.v.apply(parent)))
    edits=[(lo,trial[lo:hi])for lo,hi in SPANS]
    join=phase.m.marjoram.yew.join
    check(join(parent,parent,edits)==trial,'Unaccounted strategy edits')
    for lo,hi in ((0x2fd53c,0x2fd549),(0x3d14a0,0x3d14a8),(0x3dc056,0x3dc05a),
                  (0x3dc6c9,0x3dc6c9+len(phase.v.RAW)),(0x30ccd,0x30d30),
                  (0x68bc80,0x68bcd0),(0x68d000,0x68d050)):
        check(image[lo:hi]==parent[lo:hi],'Strategy source differs at '+hex(lo))
    for pc in (0x69a100,0x69a200,0x69a300,0x69be00,0x6b1400,0x6b2800,0x6b2c00,0x6b3000,
               0x6b3400,0x6bc000,0x6bc400,0x6bc402,0x6bcc00):
        check(pc.to_bytes(3,'little')not in image,'Unexpected strategy pointer '+hex(pc))
    return join(image,parent,edits)


def build():
    cart=apply(c.read())
    check(c.r.sha(cart)==SHA,'Unexpected Sorrel awards')
    return cart


def record(folder,cart):
    def run(mode):
        dest=folder/mode
        if mode in ('stock','custom'):
            dest=dest/'candidate'
        phase.record(dest,cart,mode)
    with ThreadPoolExecutor(3)as pool:
        list(pool.map(run,(*REF,'stock','custom')))


def verify(folder,cart):
    counts={}
    for name,ref in {**REF,'stock/candidate':'stock/candidate','custom/candidate':'custom/candidate'}.items():
        a,b=folder/name,phase.ROOT/ref
        check((a/'test.sfc').read_bytes()==cart and c.r.sha((b/'test.sfc').read_bytes())==phase.SHA,
              'Wrong comparison image '+name)
        def evidence(d):
            return {p.name for p in d.iterdir()if p.suffix in ('.tsv','.json','.state','.png')}
        keys=evidence(b)
        check(keys==evidence(a) and 'core.json'in keys,'Missing comparison '+name)
        for key in keys:
            check((a/key).read_bytes()==(b/key).read_bytes(),'Different award replay '+name+'/'+key)
        counts[name]=sum(k.endswith('.png')for k in keys)
    check(counts==dict(matrix=20,default=24,luna=18,**{'stock/candidate':13,'custom/candidate':13}),
          'Missing award pictures')
    rows=(folder/'matrix/samples.tsv').read_text().splitlines()
    check(len(rows)==8430 and sum(row.split()[6]!='-'for row in rows)==2380 and
          {int(row.split()[0])for row in rows}==set(range(34)),'Missing keyboard sample')
    frames=[json.loads((folder/k/'core.json').read_text())['frames']for k in ('default','luna')]
    check(frames==[51630,54318]and (folder/'default/one-a.png').read_bytes()==
          (folder/'matrix/05-Khalid.png').read_bytes(),'Default and typed Khalid disagree')
    return dict(sha256=c.r.sha(cart),pictures=sum(counts.values()),samples=len(rows),frames=frames)


def gallery():
    report=verify(ROOT,build())
    first=phase.v.ROOT/'paired/control'
    second=phase.e.ROOT/'luna/control'
    saved=phase.ROOT/'baseline'
    parts=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Army awards · Sorrel study</title>
<style>{STYLE}</style><main><small>PRIVATE STUDY / SNES9X / NOT IN CHERVIL</small>
<h1>Learning a strategy</h1><p>The first two rows follow the original name from power-on. The third shows the strategy learned with Luna. In this run the second battle teaches a different strategy that still uses Japanese.</p>"""]
    def pair(title,prior,name,shot):
        check(c.r.sha((prior/'test.sfc').read_bytes())==phase.v.PARENT,'Unrelated control')
        parts.append('<h2>'+title+'</h2><section>'+pic(ROOT,prior/(shot+'.png'),'Rosemary')+
                     pic(ROOT,ROOT/name/(shot+'.png'),'Chervil with army awards')+'</section>')
    pair('Khalid wins',first,'default','one-a')
    pair('Rear March',first,'default','one-b')
    pair('Swift March',second,'luna','learned')
    parts.append("""<h2>Edited names</h2><p>We changed the name at a saved checkpoint for these comparisons. The entire frame for typed Khalid matches the one for the default name. The two awards use the same letter spacing.</p>""")
    for i in (5,3,0,7):
        pair(phase.NAMES[i],saved,'matrix',f'{i:02}-'+phase.NAMES[i])
    parts.append(f"""<aside>Both complete recordings, 34 name and strategy combinations and the other nine strategy IDs agree with the separate timing trial. The checks compare {report['pictures']} screenshots, controller logs and saved states.</aside></main></html>""")
    (ROOT/'index.html').write_text(''.join(parts))
    (ROOT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--record']:
        record(ROOT,build())
    print(gallery())
