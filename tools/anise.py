"""Join translated route events and guarded companion and combat titles on Clove."""
from . import anise_road as road, anise_menu as menu, anise_peck as peck
from .remaster import check

c,r=road.clove,road.r
ROOT=r.WORK/'anise/field'
join=c.s.redwood.yew.join


def images():
    base=road.parent()
    events=[item for ev in road.PAGES for item in road.event(base,ev)['edits']]
    labels=peck.combined_edits(base)
    roster=menu.edits(base)
    check(r.sha(join(base,base,labels))==peck.SHA and r.sha(join(base,base,roster))==menu.SHA,
          'Changed Anise component')
    layers=dict(road=events,names=labels,roster=roster)
    edits=events+labels+roster
    trial=join(base,base,edits)
    files=dict(test=trial)
    for key,layer in layers.items():
        before=join(base,base,[rec for k,v in layers.items() if k!=key for rec in v])
        check(join(before,base,layer)==trial,'Unexpected overlap in '+key)
        files['no-'+key]=before
    check(menu.apply(road.images()['test'])==road.build(join(menu.apply(base),base,labels))==trial,
          'Conflicting overlay order')
    return files


def prepare(root=ROOT):
    group=images()
    check({k:r.sha(v) for k,v in group.items()}==DIGESTS,"Unexpected Anise images")
    root.mkdir(parents=True,exist_ok=True)
    for key,img in group.items():
        path=root/(key+'.sfc')
        if not path.exists():
            with path.open('xb') as f:
                f.write(img)
        check(path.read_bytes()==img,'Existing cartridge mismatch')
    return {k:r.sha(v) for k,v in group.items()}


DIGESTS={
    'test':'490cefeebbb75d6a1d31bb6379014919e1edf7d1455dcc08c21c198eae4066f2',
    'no-road':'884846634d97eeaddf5c5acb764cce37508d1d618c53974a3b30e654716394d1',
    'no-names':'902a7bfdd04dacaea532af2e2d715d175b8c84fae62c3836efafe3bb499cd4ca',
    'no-roster':'0cc305a2d59802d56299f4805b0475d5cf4b61330e53e99458b1bb0ed2fb94aa'}
SHA=DIGESTS['test']


def read(key='test',root=ROOT):
    data=(root/(key+'.sfc')).read_bytes()
    check(r.sha(data)==DIGESTS[key],'Unknown Anise cartridge')
    return data


def route_record(root=ROOT):
    from concurrent.futures import ThreadPoolExecutor
    from . import throne_promise as probe
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(road.record,root/'route'/key,img,'read-full')
              for key,img in [('base',road.parent()),('test',read(root=root))]]
        jobs.append(pool.submit(probe.probes,root,read(root=root)))
        for job in jobs:
            job.result()


def scenes(base):
    town=c.scenes(base)
    for ev in road.PAGES:
        info=road.event(road.parent(),ev)
        check(ev not in town['events'] and set(info['marks']).isdisjoint(town['bits']),'Conflicting Anise event')
        town['marks'].extend(info['marks'])
        town['bits']=sorted(town['bits']+info['marks'])
        town['events'].update(info['events'])
    check(len(town['events'])==54 and len(town['bits'])==3056,'Missing Anise events')
    return town


def lettering(folder):
    from . import grant_check, latin
    tested={}
    for ev,y,frames in [(0x4e1,87,(75352,75418,75482)),(0x4cc,23,(123027,123085))]:
        lines=[]
        for frame,new in zip(frames,road.PAGES[ev][3]):
            # A completely filled line advances the cursor by itself.
            lines=(lines+list(new))[-(3 if road.a.batch.width(new[-1])>208 else 4):]
            wanted={(16+x,y+dy+16*i) for i,row in enumerate(lines)
                    for x,dy in latin.compose(row,road.a.batch.FONT)[0]}
            pixels=grant_check.foreground(folder/f't{frame}.png')
            actual={(i%256,i//256)for i,v in enumerate(pixels) if v}
            check(wanted==actual,f'Unexpected English ink on frame {frame}')
            tested[frame]=len(actual)
    return tested


def street(left,right):
    from PIL import Image
    pics=[]
    for folder,sha in ((left,'d8fc1d665a840a6c5d371f876ece80f49b9369efd97a276f20ab0bf910982f3b'),
                       (right,'4897423f7ef5b22b628f12385bcc4f490dbe5a3160509342cf8f1f70f19309ec')):
        path=folder/'t137415.png'
        check(r.sha(path.read_bytes())==sha,'Changed final street picture')
        with Image.open(path) as pic:
            pics.append(pic.convert('RGB'))
    diffs=[(i%256,i//256) for i,(x,y) in enumerate(zip(*(p.getdata() for p in pics))) if x!=y]
    check(len(diffs)==803 and all((200<=x<=215 and (88<=y<=111 or 118<=y<=143))
          or (137<=x<=150 and 182<=y<=209) for x,y in diffs),'Unexpected street change')
    return len(diffs)


def route_check(root=ROOT):
    import json
    t=road.t
    tape=road.readable(t.tape())
    check(len(tape)==t.STOP and r.sha(tape)=='8ca058535558885414cd9f1ba48d76a9f9ef0a70f6daabb4091a8de22267a977',
          'Different controller recording')
    left,right=[root/'route'/key for key in ('base','test')]
    scenes=dict((idx,(ev,area)) for idx,ev,area in t.SCENES)
    scenes[123115]=scenes.pop(123085)
    scenes[131950]=scenes.pop(131650)
    for folder,cart,trace,states in (
            (left,c.RESTORED,'c3335139446a532fc719faa1b3b6933275d4dc50051f5446cff9859b7d35f3fb',
             '8bae26ad0f0cec18743a1f65f797e21607aacfc4244705c5e266523b16e740a9'),
            (right,SHA,'f6aa9f8806abe1edaba9be31eacb25cbe08686de9f9570a47c0456f172288dfb',
             '45c8d086002668dca1770cbd4cd830520870c756c0dd305dfa2acfb7b040c45b')):
        meta=json.loads((folder/'core.json').read_text())
        check((folder/'sha256.txt').read_text()==cart and meta['frames']==t.STOP
              and meta['route']=='field-thomas' and meta['core']=='Snes9x'
              and meta['captures']=={str(i):f't{i}'for i in road.SHOTS},'Incomplete Thomas footage')
        check(r.sha((folder/'field.tsv').read_bytes())==trace,'Changed Thomas recording')
        raw=[]
        for i in sorted(road.RAM):
            buf=(folder/f'w{i}.bin').read_bytes()
            if i in t.RAM:
                t.check_ram(i,buf)
            raw.append(buf)
        check(r.sha(b''.join(raw))==states,'Changed snapshots')
    victory=[]
    money=[]
    waits={k:[] for k in ('5356BD','53573A','536104','5361CD')}
    with (left/'field.tsv').open() as old,(right/'field.tsv').open() as new:
        for tick,key in enumerate(tape):
            x,y=next(old).split(),next(new).split()
            check(len(x)==len(y)==15 and int(y[0])==tick and int(y[-1])==key
                  and x[:5]+x[7:13]+x[14:]==y[:5]+y[7:13]+y[14:],f'Gameplay changed at {tick}')
            if x[5:7]!=y[5:7]:
                check(y[1] in ('4CC','4E1'),'Unexpected script change')
            if tick in scenes:
                check(tuple(y[1:3])==scenes[tick],'Missed scene')
            if tick>=36999:
                if y[1]=='B45':
                    victory.append(tick)
                if not money or money[-1][1]!=int(y[11]):
                    money.append((tick,int(y[11])))
            if y[5] in waits:
                waits[y[5]].append(tick)
        check(not old.read() and not new.read(),'Excess trace data')
    check(tuple(victory)==t.RESULTS and tuple(money)==t.PURSE and y[1:5]==['531','000','216','168'],
          'Changed Thomas route')
    check(list(waits.values())==[list(range(a,b+1)) for a,b in
          ((75295,75360),(75390,75420),(123011,123030),(123078,123090))],'Changed confirmation window')
    changed=[i for i in road.SHOTS if (left/f't{i}.png').read_bytes()!=(right/f't{i}.png').read_bytes()]
    check(changed==[75352,75418,75482,123027,123047,123058,123085,t.STOP],'Unexpected screenshot change')
    return dict(sha256=SHA,frames=t.STOP,controls=r.sha(tape),money=money,victories=victory,
                street=street(left,right),ink=lettering(right),changed=changed,samples=len(raw))


def reunion(root,left,right):
    """Bind the short palace run to the longer paired Archanoid video."""
    for folder,key,cart in [(left,'control',DIGESTS['no-names']),(right,'trial',SHA)]:
        source=root/'combat'/key/'khalid'
        check((source/'sha256.txt').read_text().strip()==cart and
              (source/'field.tsv').read_bytes().startswith((folder/'field.tsv').read_bytes()),
              'Different palace and combat recordings')
    before,after=[(d/'field.tsv').read_text().splitlines() for d in (left,right)]
    changes=[]
    for x,y in zip(before,after):
        if x!=y:
            a,b=x.split(),y.split()
            check(len(a)==len(b)==14 and a[:12]+a[13:]==b[:12]+b[13:],'Changed Khalid gameplay')
            changes.append(int(a[0]))
    check(len(before)==len(after)==11734 and len(changes)==1139 and (changes[0],changes[-1])==(53368,57215),
          'Unexpected Archanoid text buffer interval')
