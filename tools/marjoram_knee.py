"""Controller proof of the additional mastery message and the three prior ones."""
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from . import fennel_knee as k, marjoram_knee_frames as vf
from .remaster import check

f,m,r=k.f,k.m,k.r
ROOT=r.WORK/'marjoram-knee'
ISOLATED=ROOT/'isolated'
JOINED=ROOT/'joined'
REFERENCE=f.FINAL/'mastery'
TITLES={'thomas':((25565,'Shadow Weave'),),'khalid':((71712,'Lightspeed'),(71752,'Blunt Strike'))}
COUNT={'thomas':100,'khalid':72,'Luna':52,'WWWWWWWW':47}
SIDES=('control','trial')


def apply(control):
    """Apply the five changes only if the inherited writers and resources match."""
    original=f.read()
    edits=k.edits(original)
    for lo,hi in [(a,b)for a,b,_ in m.MARKS]+[(0x3d2860,0x3d286a),(0x20d008,0x20d1c8)]:
        check(control[lo:hi]==original[lo:hi],f'Changed mastery dependency at {lo:06X}')
    for address in (0x5eee6f,0x5ef808,0x5ef870,0x60d008,0x60d0e8):
        check(address.to_bytes(3,'little')not in control,f'New reference to {address:06X}')
    return m.q.s.anise.join(control,original,edits)


def replay(root,control,trial,*,workers=3):
    """Record from power-on. The isolated replay also records the unmodified timing."""
    check(apply(control)==trial,'Unexpected Knee Split overlay')
    isolated=r.sha(control)==k.BASE
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(m.capture,root,trial,route)for route in TITLES]
        for name in k.NAMES:
            for side,image in zip(SIDES,(control,trial)):
                jobs.append(pool.submit(vf.capture,root/name/side,image,name))
            if isolated:
                jobs.append(pool.submit(vf.capture,root/name/'anchor',f.read('no_mastery'),name))
        for task in jobs:
            task.result()


def _files(folder):
    return {p.name for p in folder.iterdir() if p.suffix in ('.bin','.tsv','.png','.z','.json')
            and p.stem not in {str(t)for t in m.SHOTS} and p.name not in vf.FILES}


def _same(ref,folder,key,source,target):
    for path,digest in ((ref,source),(folder,target)):
        check((path/'sha256.txt').read_text().strip()==digest,'Mismatched '+key+' recording')
    names=_files(ref)
    check(len(names)==COUNT[key] and names==_files(folder),'Incomplete '+key+' files')
    signature=sha256()
    for name in sorted(names):
        data=m.q.a.SAME((ref,folder),name)
        signature.update(name.encode()+b'\0'+sha256(data).digest())
    return dict(files=len(names),digest=signature.hexdigest())


def _pictures(root,route):
    """Extract the actual trial frames from the Snes9x capture."""
    chosen=dict(TITLES[route])
    out={}
    with TemporaryDirectory()as tmp:
        for t,raw in m.q.n.z.stream(root/route/'screens.z',114688,m.FRAMES[route]):
            if t in chosen:
                file=Path(tmp)/f'{t}.png'
                m.q.n.z.gate.a.CORE.png(file,raw,256,224,512,2)
                data=file.read_bytes()
                check(data==(REFERENCE/'trial'/route/file.name).read_bytes(),'Changed '+chosen[t])
                out[t]=data
    check(set(out)==set(chosen),'Missing mastery pictures')
    return out


def _ellen(root,control,trial):
    info=k.verify(k.ROOT,f.read(),k.apply(f.read()))
    for name,t in zip(k.NAMES,k.START):
        for side,reference,current in zip(SIDES,(k.BASE,k.SHA),(control,trial)):
            result=_same(k.ROOT/name/side,root/name/side,name,reference,r.sha(current))
            info[name][side]=result
        anchor=ISOLATED/name/'anchor'
        _same(k.ROOT/name/'anchor',anchor,name,f.DIGESTS['no_mastery'],f.DIGESTS['no_mastery'])
        adjusted=root/name/'trial'
        info[name]['motion']=vf.verify(anchor,root/name/'control',adjusted,name)
        k._phase((anchor,adjusted),name,t)
        k._letters(root/name/'control',adjusted)
    return info


def _report(root,ellen,info,pictures):
    def shot(data,label):
        return (f'<figure><figcaption>{label}</figcaption><img alt="{label}" '
                f'src="data:image/png;base64,{b64encode(data).decode()}"></figure>')
    html=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>Mastery notices · Knee Split</title><style>
body{max-width:1070px;margin:3% auto;padding:1em;background:#12222a;color:#e9f1ef;font:17px/1.5 system-ui}
code{overflow-wrap:anywhere}figure{margin:0}h2{color:#93dabe}figcaption{margin:0 0 .5em}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}img{width:100%;image-rendering:pixelated}
@media(max-width:600px){section{grid-template-columns:1fr}}
</style><h1>Ellen learns Knee Split</h1>
<p>Both names use controller input from power-on. The English notice restores the earlier
Dill timing through frame 37,000. It uses the Steam text with one clear pixel before the exclamation mark.</p>''']
    for name in k.NAMES:
        row=info['ellen'][name]
        html.append(f"<h2>{name} · frame {row['shot']:,}</h2><section>")
        for side,label in zip(SIDES,('Original title','English title')):
            html.append(shot((ellen/name/side/'mastery.png').read_bytes(),label))
        motion=row['motion']
        html.append(f"</section><p>The title appears from frame {motion['start']:,} through "
                    f"{motion['end']:,}. All {row['records']:,} sampled party records match Dill.</p>")
    html.append('''<p>We compared every frame from 25,000 through 37,000 against a control without
the earlier mastery hook. Each opening differs only during the 44 frames of the translated notice.
With Luna, 452 later frames that previously differed now match. With WWWWWWWW, the original
one-frame party discrepancy had no visible effect.</p>''')
    html.append('''<h1>Three earlier notices</h1>
<p>All 748 detailed frames match Fennel. The pictures on the right come from the new replay.</p>''')
    for route,titles in TITLES.items():
        for t,title in titles:
            html.append(f'<h2>{route.title()} · {title} · frame {t:,}</h2><section>')
            html.append(shot((REFERENCE/'trial'/route/f'{t}.png').read_bytes(),'Fennel'))
            html.append(shot(pictures[route][t],'With Knee Split'))
            html.append('</section>')
    html.append(f"<p>Control <code>{info['control']}</code></p><p>Trial <code>{info['trial']}</code></p></html>")
    return '\n'.join(html)


def verify(root,control,trial,*,write=False):
    """Prove the accepted field records and all four titles against prior cold runs."""
    check(apply(control)==trial,'Incorrect Marjoram Knee Split comparison')
    report=dict(control=r.sha(control),trial=r.sha(trial))
    ellen=root
    report['ellen']=_ellen(ellen,control,trial)
    old=m.verify(REFERENCE,f.read('no_mastery'),f.read())
    pictures={}
    for route in TITLES:
        current=_same(REFERENCE/'trial'/route,root/route,route,k.BASE,report['trial'])
        report[route]=dict(current,**old[route])
        pictures[route]=_pictures(root,route)
    html=_report(root,ellen,report,pictures)
    target=root/'index.html'
    path=root/'results.json'
    if write:
        target.write_text(html)
        path.write_text(json.dumps(report,indent=2)+'\n')
    check(path.read_text()==json.dumps(report,indent=2)+'\n' and target.read_text()==html,
          'Stale masteries gallery or summary')
    return report


def standalone(*,write=False):
    parent=f.read()
    return verify(ISOLATED,parent,k.apply(parent),write=write)


def joined(*,write=False):
    from . import marjoram
    return verify(JOINED,marjoram.read('story'),marjoram.read(),write=write)
