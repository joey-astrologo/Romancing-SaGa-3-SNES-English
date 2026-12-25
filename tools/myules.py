"""Exercise both Myules branches on the same private ExHiROM image."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import myules_chase as first, myules_second as second, myules_pub as pub, catalpa
from .remaster import check

r=first.r
ROOT=r.WORK/'myules/combined'
PARTS=(pub,first,second)
COUNTS=(69,22,100)
EVENTS=((0x4cd,)*4+(0x4d1,), (0x8be,0x8d3,0x8d4,0x8d5), (0x8ce,*range(0x8d6,0x8dc)))


def scenes(base):
    """Return only the added text and pointers. Keep the gate bank intact."""
    events={}
    marks=set()
    old=set(first.p.x.markers(base))
    check(len(old)==1832,'Wrong pre-Myules directory')
    for part,count,ids in zip(PARTS,COUNTS,EVENTS):
        info=part.compile_event(base)
        slots=info['events']
        extra=set(info['marks'])
        check(set(slots)==set(ids) and events.keys().isdisjoint(slots)
              and len(ids)==len(part.LINES) and len(extra)==count and
              extra.isdisjoint(old|marks) and set(info['bits'])==old|extra
              and all(any(lo<=pc<hi for lo,hi in slots.values())for pc in extra),
              'Unexpected Myules chapter')
        events.update(slots)
        marks.update(extra)
    ranges=sorted(events.values())
    check(len(events)==13 and len(marks)==191 and all(left[1]<=right[0]for left,right in zip(ranges,ranges[1:])),
          'Shared Myules boundary or marker')
    return dict(events=events,marks=sorted(marks),bits=sorted(old|marks))


def build(base):
    info=scenes(base)
    image=base
    for part in PARTS:
        image=catalpa.add_scene(image,base,part)[0]
    check(first.p.x.markers(image)==info['bits'] and all(image[hi]==0 for n,(lo,hi) in info['events'].items() if n!=0x4cd),
          'Wrong Myules terminators or bitmap')
    return image


SHA='05a57bac0c929e87a3b11ffe14efe46edac0daf4838f63ef5b99866792e34f1a'


def record(root,image):
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    def run(part,path,modes):
        part.capture(path/'cold',image)
        for mode in modes:
            if part is first:
                part.capture(path/mode,image,mode)
            else:
                part.capture(path/str(mode),image,mode,path/'cold/entry.bin')
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(first.p.probes,root,image),
              pool.submit(run,second,root/'second',(*range(8),*(f'tap{i}'for i in second.PULSES))),
              pool.submit(run,pub,root/'pub',('other','cancel',*pub.PULSES)),
              pool.submit(run,first,root/'first',first.MODES[1:])]
        for job in jobs:
            job.result()


def match_route(reference,rows,kind,mode,first_rows,second_rows):
    """Compare active pointers with the matching isolated speaker on each frame."""
    check(len(reference)==len(rows),'Truncated chase recording')
    for before,after in zip(reference,rows):
        tick=int(before[0])
        check(before[:5]==after[:5] and before[7:12]==after[7:12] and before[13:]==after[13:],
              f'Changed chase state at {tick}')
        want=before[5:7]
        if kind=='second' and 19651<=tick<19814:
            want=first_rows[tick][5:7]
        elif kind=='second' and 20135<=tick<=20137:
            check(before[1]=='8BE' and before[6]=='47D7','Wrong return via 8BE')
            want=[f'{int(before[5],16)-0xfc47ab+first.START:06X}','593A']
        elif kind=='first' and tick>=19814:
            want=second_rows[tick][5:7]
        check(after[5:7]==want,f'{kind} {mode} wrong script at {tick}')


def verify(root=ROOT,*,candidate=SHA):
    image=(root/'test.sfc').read_bytes()
    base=first.SOURCE.read_bytes()
    check(r.sha(image)==candidate,'Wrong Myules image')
    if candidate==SHA:
        check(image==build(base),'Changed Myules build')
    info=scenes(base)
    with first.patch.object(first.p,'compile_event',return_value=info):
        routing=first.p.verify_probes(root,base,image)
    counts={}
    def pictures(d,ref,others=None):
        names=json.loads((d/'core.json').read_text())['captures'].values()
        for key in names:
            if d.parent.name=="first" and key=="again":
                continue  # Checked against the full earlier frame and standalone foreground.
            folder,name=(others or {}).get(key,(ref,key))
            check((folder/(name+'.png')).read_bytes()==(d/(key+'.png')).read_bytes(),
                  'Unexpected screen '+str(d/key))
        return len(names)
    total=0
    for mode in ('cold','other','cancel',*pub.PULSES):
        d=root/'pub'/str(mode)
        ref=pub.ROOT/'evidence'/('Katarina-trial' if mode=='cold' else str(mode)+'-trial')
        rows=pub.read(d,candidate,mode)
        check(rows==pub.read(ref,pub.SHA,mode),'Changed pub result '+str(mode))
        total+=pictures(d,ref)
        counts['pub-'+str(mode)]=len(rows)
    a=first.ROOT/'trial/cold'
    b=second.ROOT/'evidence/edit/cold'
    first_rows=first.read(a,first.SHA,'cold')
    second_rows=second.read(b,second.SHA,'cold')
    for kind,part,modes in (('first',first,first.MODES),
                           ('second',second,('cold',*map(str,range(8)),*(f'tap{i}'for i in second.PULSES)))):
        for mode in modes:
            d=root/kind/mode
            ref=(a if kind=='first' else b).parent/mode
            rows=part.read(d,candidate,mode)
            match_route(part.read(ref,part.SHA,mode),rows,kind,mode,first_rows,second_rows)
            if kind=='first':
                # The cursor flashes at 19,865 and is dark on the 19,882 reference.
                # Compare text separately and pin the complete earlier frame.
                from . import grant_check
                check(r.sha((d/'again.png').read_bytes())=='add601924a56db67670dd6d988eac477422bb6007db04d1b3119768100cf2bee'
                      and grant_check.foreground(d/'again.png')==grant_check.foreground(b/'again.png'),
                      'Changed second greeting or cursor')
                other={}
                check(rows[-1][1]=='8CE','Missing next encounter')
            else:
                other={'first':(a,'girl'),'response':(a,'wait')}
            total+=pictures(d,ref,other)
            counts[kind+'-'+mode]=len(rows)
    return dict(sha256=candidate,routing=routing,records=counts,frames=sum(counts.values()),pictures=total)


def write(root=ROOT,*,candidate=SHA):
    from html import escape
    from os.path import relpath
    report=verify(root,candidate=candidate)
    def link(path):
        check(path.is_file(),'Missing Myules evidence '+str(path))
        return escape(relpath(path,root),quote=True)
    def pair(title,path,shot):
        old=pub.ROOT/'evidence/Katarina-control' if path=='pub' else second.ROOT/'evidence/base/cold'
        images=[]
        for side,folder in (('Dogwood',old),('Myules',root/path/'cold')):
            src=link(folder/(shot+'.png'))
            images.append(f'<figure><figcaption>{side}</figcaption><a href="{src}"><img src="{src}" alt="{side} · {title}"></a></figure>')
        return '<h2>'+title+'</h2><section>'+''.join(images)+'</section>'
    body=f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Myules · Two paths</title>
<style>body{{font:17px/1.5 system-ui;background:#101f28;color:#faf5e4;max-width:1050px;margin:auto;padding:4%}}
h1{{font:normal clamp(2.6rem,6vw,4.4rem) Georgia}}h2{{margin-top:2em}}a,figcaption{{color:#ace4d9}}
section{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:1em}}
figure{{margin:0}}img{{width:100%;image-rendering:pixelated}}figcaption{{margin:0 0 .5em}}
p{{max-width:80ch}}strong{{color:#fdcf8b}}</style><main>
<small>ROMANCING SAGA 3 &nbsp; / &nbsp; PRIVATE TEST &nbsp; / &nbsp; MYULES</small>
<h1>Into the pub or down the stairs?</h1>
<p>Katarina leaves Loanne and takes two routes from the same starting point. Both run from power on.
The new image contains <strong>16 Steam records across 13 scripts</strong>.
Select any screenshot to view it at its original size.</p>
<p><a href="#stairs">Jump to the stairs</a> · <a href="{link(pub.ROOT/'evidence/index.html')}">All pub choices</a>
· <a href="{link(first.ROOT/'index.html')}">First replies by character</a> · <a href="results.json">Measurements</a></p>
{pair('Traveling Myules','pub','menu')}
{pair('A clue about Pidona','pub','rumor')}
<p>The first successful tap follows the start of the wait by three frames in both versions.
The English clue takes 12 more frames to appear.</p>
<div id="stairs">{pair('Tatyana catches up','second','response')}</div>
{pair('She catches Katarina again','second','reply')}
<p>The two exchanges retain the original waits for Katarina. Julian’s second answer takes three extra frames.
The <a href="{link(root/'second/cold/third.png')}">third exchange</a> is still in Japanese.</p>
<h2>Checks on the combined image</h2><p>{len(report["records"])} recordings cover {report["frames"]:,} sampled frames
and {report["pictures"]} pictures. This total includes repeated openings, checkpoint replays and assisted branches.
Only the controller runs count toward natural story coverage.</p></main></html>'''
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text(body)
    return report
