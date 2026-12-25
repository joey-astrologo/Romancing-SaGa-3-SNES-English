"""Integrate Katarina's hair and the Masquerade confession against Beech."""
from . import beech as b,throne_confession as event
from .remaster import check

r=b.r
ROOT=r.WORK/'chestnut'
HAIR='61f45314d44c60558e562689ca84e2b81590b959a2f92d076df46e13524bf5d3'
SHA='8220234944612cca16e63b83153d3ebd019b41a549d0bb833c1699383b4a35d4'


def combine(image):
    check(r.sha(image)==b.FINAL,'Expected Beech')
    hair,isolated=b.c.add_scene(image,event.h.SOURCE.read_bytes(),event.h)
    check(r.sha(hair)==HAIR and isolated==event.SOURCE.read_bytes(),'Unexpected hair study')
    merged,_=b.c.add_scene(hair,isolated,event)
    check(r.sha(merged)==SHA,'Unexpected confession')
    return hair,merged


def record(root,image):
    base=event.SOURCE.read_bytes()
    check(r.sha(image)==SHA,'Unexpected Chestnut')
    event.record(root,base,image,candidate=SHA)
    return verify(root,image)


def verify(root,image):
    base=event.SOURCE.read_bytes()
    check(r.sha(image)==SHA and image==(root/'test.sfc').read_bytes(),'Wrong shared event replay')
    return dict(sha256=SHA,controller=event.verify_pair(root,base,candidate=SHA),
                routes=event.verify_branches(root,base,candidate=SHA),
                routing=event.verify_probes(root,base,image))


def names(root,image,*,candidate=SHA):
    from concurrent.futures import ThreadPoolExecutor
    check(r.sha(image)==candidate,'Unexpected name study')
    path=root/'hair'
    path.mkdir(exist_ok=True)
    h=event.h
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(h.branch,path/(route+'-'+key),image,root/'trial/address.bin',
                          route,candidate=candidate,name=key if key!='trial' else None)
              for route in h.f.BRANCHES for key in ('trial',*h.EDITS)]
        for job in jobs:
            job.result()


def check_names(root,*,candidate=SHA):
    h=event.h
    checked={}
    # Replay up to B63 against the earlier verified wording including each
    # edit's complete RAM hash. The next speaker uses the new program counter.
    parent=h.ROOT/'final'
    h.verify_edits(parent,h.SOURCE.read_bytes())
    h.verify_branches(parent,h.SOURCE.read_bytes())
    for route in h.f.BRANCHES:
        cut=(76924 if route=='B61' else 76926)-h.t.ENTRY
        standard=root/'hair'/(route+'-trial')
        current=h.read(standard,candidate,route)
        for key in ('trial',*h.EDITS):
            case=route+'-'+key
            d=root/'hair'/case
            old=h.read(parent/case,h.SHA,route)
            new=h.read(d,candidate,route)
            check(old[:cut]==new[:cut] and new[cut][5]=='555D90','Changed hair dialogue')
            for picture in ('after.png','talk.png','sister.png'):
                check((d/picture).read_bytes()==(parent/case/picture).read_bytes(),'Unexpected '+picture)
            check((d/'farewell.png').read_bytes()==(standard/'farewell.png').read_bytes(),
                  'Edited name affected the confession')
            check(all(x[:9]==y[:9] and x[10:12]==y[10:12] and x[13]==y[13]
                      for x,y in zip(current[cut:],new[cut:])),'Changed event, RNG or party')
            depth=2+int(route=='B60-nested')
            live=[row for row in new[cut:]if int(row[8])==depth]
            check(len(live)==7 and all(v[9].startswith(event.ITEM.hex())for v in live),
                  'Missing Masquerade during name test')
            checked[case]=dict(before=cut,live=int(live[0][0]))
    return checked


EXILE='abde59114ee99dfde3e6cbdb253a732717df22ea4de8a3c51cffb4f3d4f35f2d'


def exile(image):
    from . import throne_exile as x
    check(r.sha(image)==SHA,'Expected confession')
    result,_=b.c.add_scene(image,x.SOURCE.read_bytes(),x)
    check(r.sha(result)==EXILE,'Unknown B6B')
    return result


def check_exile(root,image,*,candidate=EXILE):
    from . import throne_exile as x
    base=x.SOURCE.read_bytes()
    check(r.sha(image)==candidate and image==(root/'test.sfc').read_bytes(),'Mismatched B6B replay')
    return dict(sha256=candidate,controller=x.verify_pair(root,base,candidate=candidate),
                branches=x.verify_branches(root,base,candidate=candidate),
                routing=x.verify_probes(root,base,image))


def continuity(root,first):
    """Join recordings only on a frame and full state both studies share."""
    h=event.h
    from . import throne_exile as x
    counts={}
    for route in h.f.BRANCHES:
        key=route+'-trial'
        left=h.read(first/key,SHA,route,stamps=event.STAMPS)
        right=h.read(root/key,EXILE,route,stamps=x.STAMPS)
        stop=next(i for i,row in enumerate(right)if row[1]=='B6B')
        check(stop>0 and left[:stop]==right[:stop],'Confession changed before the answer')
        check((first/key/'sister.png').read_bytes()==(root/key/'after.png').read_bytes(),'Changed second page')
        edited=h.read(root/'hair'/key,EXILE,route)
        # The shorter name fixture deliberately leaves the first page open.
        # The complete run presses A on frame 77200.
        press=event.TAPS[-2]-h.t.ENTRY
        pc=event.compile_event(event.SOURCE.read_bytes())['stops'][0]
        check(edited[:press]==right[:press] and edited[press][:12]==right[press][:12]
              and all(int(row[5],16)==pc for row in edited[press:])
              and int(right[press+1][5],16)==pc+1,'Confession pause changed')
        counts[route]=stop
    return counts


def interfaces(image):
    from . import sycamore_profile_fixed as p,battle_shortcuts as shortcuts
    check(r.sha(image)==EXILE,'Expected exile')
    centered=shortcuts.CART.read_bytes()
    old=b.portrait.apply(b.portrait.cart())
    def layer(parent,study,source):
        edits=study.edits(source)
        check(r.sha(b.c.m.s.h.join(source,source,edits))==study.SHA,'Changed interface')
        return b.c.m.s.h.join(parent,source,edits)
    with_profile=layer(image,p,old)
    combined=layer(with_profile,shortcuts,centered)
    check(combined==layer(layer(image,shortcuts,centered),p,old),'Overlapping interfaces')
    return with_profile,combined


PROFILE='25558c5f8a4b2551e061d101aee557feaf0662aae1eeceaaac6c3b62870ea536'
COMBINED='7dbee234b0eb92ee89974fe1381b08514f9735c41aa13481a993023f45f965af'


def inputs():
    p,v=interfaces((ROOT/'exile/test.sfc').read_bytes())
    check(r.sha(p)==PROFILE and r.sha(v)==COMBINED,'Unexpected Chestnut interface build')
    return p,v


def commands(root,*,capture=False):
    from . import battle_shortcuts as s
    if capture:
        for side,rom in zip(('control','trial'),inputs()):
            s.record(root/side,rom)
    return {case:s.compare(root,case,parent=PROFILE,candidate=COMBINED) for case in s.CASES}


def steering(root):
    from . import sycamore_profile_fixed as p
    import json
    expected=p.verify_steering(p.ROOT,p.first.cart())
    for slot,i in p.CASES:
        for label,sha in (('control',EXILE),('trial',COMBINED)):
            path=f'routes/{label}-{slot}-{i}.json'
            left=json.loads((p.ROOT/path).read_text())
            right=json.loads((root/path).read_text())
            check(right==dict(left,sha256=sha),'Changed selection or seed '+path)
    return expected


def profiles(root):
    from . import sycamore_profile as study
    base=(ROOT/'exile/test.sfc').read_bytes()
    image=inputs()[1]
    for side in ('control','trial'):
        (root/side).mkdir(parents=True)
    with b.c.m.ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(b.c.funds.creation_cedar.capture,root/side/key,rom,
                          12 if key=='None' else i,driver='sycamore_profile.lua')
              for i,key in enumerate(study.ROUTES)for side,rom in (('control',base),('trial',image))]
        for job in jobs:
            job.result()
    study.age.grove.profile.seeds(root,base,image)
    study.age.abc(root,base,image)


def check_profile(root,*,gallery=False):
    from . import sycamore_profile_fixed as p
    base=(ROOT/'exile/test.sfc').read_bytes()
    trial=inputs()[1]
    result=p.verify(root,base,trial,parent=EXILE,candidate=COMBINED)
    if gallery:
        p.gallery(root,base,parent=EXILE,candidate=COMBINED)
    return result


def palace_gallery(root):
    from . import throne_exile as x
    import os
    first=ROOT/'first'
    joins=continuity(root,first)
    check_names(root,candidate=EXILE)
    verify(first,(first/'test.sfc').read_bytes())
    check_exile(root,(root/'test.sfc').read_bytes())
    def frame(path,caption):
        check(path.is_file(),'Missing capture '+str(path))
        return f'<figure><figcaption>{caption}</figcaption><img loading="lazy" alt="{caption}" src="{os.path.relpath(path,root)}"></figure>'
    page=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Chestnut · The Masquerade</title><style>
body{background:#111c27;color:#f6f1e8;font:17px/1.5 system-ui;margin:auto;padding:3vw;max-width:1080px}
h1,h2{color:#ffdfaa;font:2.2em Georgia}h1{font-size:clamp(2.6rem,7vw,5rem);margin:.3em 0}
h2{padding-top:1em;border-top:1px solid #415866}p{max-width:76ch}a,small,figcaption{color:#9fddcc}
img{width:100%;display:block;image-rendering:pixelated}figure{margin:0}figcaption{margin:.4em 0}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:1rem}
nav{display:flex;gap:1em;flex-wrap:wrap}</style>
<small>ROMANCING SAGA 3 &nbsp; / &nbsp; CHESTNUT &nbsp; / &nbsp; PALACE STUDY</small>
<h1>The Masquerade</h1>
<p>These scenes follow the same palace checkpoint on three assisted branches. The controls show the preceding build at each step. The English captures span two trials. On each route their entire recorded state agrees up to the start of Mikhail’s answer.</p>
<nav><a href="#B61">Monika’s view</a><a href="#B60">Second caller</a><a href="#B60-nested">Nested call</a>
<a href="#names">Katarina’s name</a></nav>''']
    for route,label in (('B61','Monika’s view'),('B60','Second caller'),('B60-nested','Nested call')):
        page.append(f'<h2 id="{route}">{label}</h2><p>The two recordings match for {joins[route]:,} frames before the reply.</p>')
        for title,left,right,keys in (
                ('The haircut',event.h.ROOT/'final',root/'hair',('after','talk','sister')),
                ('The confession',first,first,('talk','sister')),
                ('Mikhail’s answer',root,root,('talk','sister','farewell'))):
            page.append('<h3>'+title+'</h3>')
            for key in keys:
                page.append('<section>'+frame(left/(route+'-control')/(key+'.png'),'Previous dialogue')+
                            frame(right/(route+'-trial')/(key+'.png'),'English')+'</section>')
    page.append('<h2 id="names">Edited names</h2><p>Each name runs on all three paths. The assisted edit ends before the sword is named.</p><section>')
    for name in event.h.EDITS:
        page.append(frame(root/'hair'/('B61-'+name)/'after.png',name))
    page.append('</section></html>')
    (root/'index.html').write_text('\n'.join(page))


PROMISE='ba72fc3062a81b635db9ff63e7c234073f50bf00e04f42f054f94efffdfdff91'


def promise(image):
    from . import throne_promise as p
    check(r.sha(image)==COMBINED,'Unexpected starting image')
    trial,_=b.c.add_scene(image,p.SOURCE.read_bytes(),p)
    check(r.sha(trial)==PROMISE,'Unverified promise build')
    return trial


def katarina(root,image,*,candidate=PROMISE):
    from . import throne_promise as p
    import shutil
    check(r.sha(image)==candidate,'Wrong Katarina cartridge')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    shutil.copytree(p.ROOT/'sample/Katarina-control',root/'Katarina-control')
    p.kat(root/'Katarina-trial',image,candidate=candidate)


RESTORED='435fca6b531eb061feb479d579572d11a62b5f45798411222ae9b59897ed6d2a'
FINAL='f0f64a8df08271f716f37561d506ed5eb5f16f565f3bebb82eaf8da81d7642b5'
TRIAL=ROOT/'joined'


def release_images():
    from . import battle_response as actions,sycamore_events as events
    base=promise(inputs()[1])
    x=events.apply(base)
    full=actions.join(x)
    check(r.sha(x)==RESTORED and r.sha(full)==FINAL and full==events.apply(actions.join(base)),
          'Different last two layers')
    events.verify_dictionary(base,full)
    return x,full

# FINAL is the rejected first panel merge. Keep it for the timing regression.
GUARD='b360c603343652550dd79469c043e7b7294fbffcb8602d909d33835c8e054d6f'
CHECKED=ROOT/'guard'
