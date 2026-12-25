"""Exercise the combined candidates, keeping both entrance choices private."""
from . import saffron as s, saffron_pidona as port, saffron_actions as battle, saffron_menu as equipment
from .remaster import check
a,r=s.a,s.r
ROOT=s.ROOT/'town'


def images(layout,*,early=False):
    base=s.clean()
    initial=s.build(layout)
    story=port.joined(initial,timed=not early)
    if not early:
        story=victory_first(story)
    titles=battle.edits(base)
    check(r.sha(equipment.apply(base))==equipment.SHA,'Changed equipment overlay')
    no_menu=a.join(story,base,titles)
    no_battle=equipment.apply(story)
    trial=equipment.apply(no_menu)
    check(a.join(no_battle,base,titles)==trial,'Equipment and battle changes collide')
    return dict(test=trial,story=story,no_menu=no_menu,no_battle=no_battle)


def capture(layout,root=s.ROOT/'timed'):
    from . import throne_promise
    group=images(layout)
    path=root/layout
    path.mkdir(parents=True,exist_ok=True)
    for key,data in group.items():
        file=path/(key+'.sfc')
        if not file.exists():
            with file.open('xb')as f:
                f.write(data)
        check(file.read_bytes()==data,'Changed Saffron trial image')
        print(layout,key,r.sha(data),flush=True)
    image=group['test']
    s.record(path/'journey',image,'town')
    throne_promise.probes(path,image)
    base=s.road.parent()
    extra=s.events(base)+[s.victory.compile_event(a.read(),paired=True),port.event(port.parent(),timed=True)]
    print(layout,s.castle.verify_probes(path,base,image,additional=extra),flush=True)


def victory_first(image):
    """Let a successful 4E2 name lookup bypass the Pidona fallback."""
    old,to_victory,to_port=map(bytes.fromhex,('5c2a2154','5c00425e','5cb0195d'))
    head=0x5d1067
    check(image[head:head+4]==to_port and
          image.count(to_victory,port.CODE,port.CODE+128)==1 and
          image.count(old,s.victory.CODE,s.victory.CODE+224)==1,'Changed name chain')
    second=image.index(to_victory,port.CODE,port.CODE+128)
    third=image.index(old,s.victory.CODE,s.victory.CODE+224)
    return a.join(image,image,[(head,to_victory),(second,old),(third,to_port)])


TIMED=s.ROOT/'timed'
DIGESTS={'A':'20b79fbe3bdb5ad5bb637c4f465c685d9175e5f9841a981a0932dfbc2a43b7af',
         'C':'164746d2b01ec4ab43655c1b33fd4229278473b5e7e7d276a2754857970066c3'}


def scenes(base,layout):
    town=a.c.scenes(base)
    parent=s.road.parent()
    audience=s.castle.compile_visit(parent,native=True)
    entries=[s.castle.gate_info(s.castle.gate(parent,layout)),
             dict(marks=audience['marks'],events={0x4d9:(s.castle.VISIT,audience['limit'])}),
             *s.events(parent),s.victory.compile_event(a.read(),paired=True),port.event(port.parent(),timed=True)]
    for info in entries:
        check(set(info['events']).isdisjoint(town['events']) and
              set(info['marks']).isdisjoint(town['bits']),'Overlapping Saffron scripts')
        town['events'].update(info['events'])
        town['marks'].extend(info['marks'])
        town['bits']=sorted(town['bits']+info['marks'])
    check(len(town['events'])==58 and len(town['bits'])==3475,'Incomplete castle campaign')
    return town


def roster_pair(layout,root=TIMED):
    trial=(root/layout/'test.sfc').read_bytes()
    check(r.sha(trial)==DIGESTS[layout],'Unknown integrated image')
    before=a.read('no-roster')
    edits=a.menu.edits(before,clean=True)
    control=a.join(trial,s.clean(),[(pc,before[pc:pc+len(data)]) for pc,data in edits])
    check(a.menu.apply(control,clean=True)==trial,'Changed companion overlay')
    return control,trial


TRACES={'A':'fb5e01cfacb6dedc9b3ae01643bf5cfafc8f216786e1c54b8998161821e971e0',
        'C':'cdf402df09630e92f617b1fb18a31371105de7f15df28f0c6cf1425be44ac708'}


def outside(control,trial):
    from PIL import Image
    def pixels(folder):
        with Image.open(folder/'t137415.png')as im:
            check(im.size==(256,224),'Wrong street size')
            return list(im.convert('RGB').getdata())
    changes={(i%256,i//256)for i,(x,y) in enumerate(zip(pixels(control),pixels(trial)))if x!=y}
    check(len(changes)==751,'Unexpected pedestrian motion')
    for x1,x2,y1,y2,count in [(138,152,141,169,320),(154,167,123,146,220),(172,185,184,202,211)]:
        check(sum(x1<=x<=x2 and y1<=y<=y2 for x,y in changes)==count,'Unexpected street change')
    return len(changes)


def verify(layout,root=TIMED):
    from . import saffron_castle as castle
    folder=root/layout
    journey=folder/'journey'
    control=s.ROOT/'paired/control'
    digest=DIGESTS[layout]
    built=images(layout)
    image=built['test']
    check(r.sha(image)==digest and all((folder/(key+'.sfc')).read_bytes()==data for key,data in built.items()),
          'Unknown town build or unpaired control')
    check(r.sha((control/'field.tsv').read_bytes())==castle.BASELINE and
          r.sha((journey/'field.tsv').read_bytes())==TRACES[layout],'Unexpected journey')
    castle.recording(journey,digest,s.SHOTS+s.castle.VISIT_PAGES+s.PIDONA)
    base=s.road.parent()
    extra=s.events(base)+[s.victory.compile_event(a.read(),paired=True)]
    visit=s.castle.compile_visit(base,native=True)
    gate=s.castle.gate_info(image)
    result=castle.compare(control,journey,gate,visit,extra,pidona=True)
    routing=s.castle.verify_probes(folder,base,image,additional=extra+[port.event(port.parent(),timed=True)])
    check(routing==dict(slots=3072,bank53=3475,bank55=391,samples=229379),'Incomplete dispatch')
    for k in s.SHOTS+s.castle.VISIT_PAGES:
        if k!=s.t.STOP:
            src=f't{k}.png'
            check((journey/src).read_bytes()==(s.ROOT/'castle'/layout/src).read_bytes(),f'Changed castle route at {k}')
    for stamp,lines,x,y in [(121858,port.PAGES[58118][0],56,15),(121888,port.PAGES[58118][1],56,15),
                             (122968,port.PAGES[58167][0],64,39)]:
        port.ink(journey,stamp,[line.replace('Thomas','Luna') for line in lines],x,y)
        src=f't{stamp}.png'
        check((journey/src).read_bytes()==(port.ROOT/'timed'/src).read_bytes(),'Greeting picture changed')
    heroes=a.menu.verify_heroes(folder/'startup',*roster_pair(layout,root))
    check(all(v==dict(different=0,states=960,screens=6)for v in heroes.values()),'Companion restart changed')
    return dict(**result,sha256=digest,heroes=heroes,routing=routing,street=outside(control,journey))


def read(root,layout):
    image=(root/'test.sfc').read_bytes()
    check(r.sha(image)==DIGESTS[layout],'Wrong Saffron layout')
    return image


def record_job(job,layout,root=TIMED):
    from . import anise_suite as previous
    path=root/layout
    image=read(path,layout)
    digest=DIGESTS[layout]
    if job=='campaign':
        previous.s.record_previous_on(path,image,digest)
        previous.s.dispatch_on(path,image,digest)
    elif job=='town':
        previous.s.record_town(path,image,probes=False)
    elif job=='quest':
        previous.n.clue.pair(path/'clue/edit',image)
        for mode in previous.n.rooms.MODES:
            previous.n.rooms.capture(path/'rooms/edit',image,mode,'edit')
    elif job=='spells':
        previous.prior.prev.spells.capture(path/'spells',image,candidate=digest,workers=2)
    elif job=='safety':
        previous.prior.prev.sycamore.save_matrix(path,image)
        previous.s.redwood.record_batteries(path/'batteries',image)
    else:
        raise ValueError(job)
