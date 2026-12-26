"""Check the three-core save matrix against the approved two-digit clock."""
import json
from PIL import Image, ImageChops
from . import elm_preview as elm, laurel_clock as clock, savegame, slot_check as slots
from .remaster import check

r=clock.r
ROOT=r.WORK/'sycamore-saves'
SOURCE=r.WORK/'sycamore/first'
SHA='57f66300da8915457b67f86c8165714931004334998433011382e14f4b511818'
APPROVED='3003275a7ec2e7f191b6d7f6c18d9961a95ef6bbd8fbc40554770780240d6b4d'
JUNIPER='3614487cf55ff44a6c673fb4ab2b2f9fc9303bd0ca86d6efef356d6c853ef4bc'
COMMANDS='473f60784d08cef117f89546904ed2d9de904650d4ff83d295c2e4fd0bd41b5f'


def approved():
    """Pin every reused B screenshot independently of a new capture."""
    root=clock.ROOT
    refs={}
    for core in r.LIBRETRO:
        for route,labels in (('write',('menu','slots','saved')),('read',('load',))):
            for label in labels:
                refs[core,label]=root/core/'B'/route/(label+'.png')
    for label in ('before','menu',*slots.COUNTS):
        refs['multi',label]=root/'B/slots'/(label+'.png')
    refs['multi','load']=root/'B/load/load.png'
    for folder in {path.parent for path in refs.values()}:
        check((folder/'image.sha256').read_text().strip()==clock.SHA,'Wrong reference clock image')
    files=sorted(str(p.relative_to(root)) for p in refs.values())
    manifest=''.join(name+' '+r.sha((root/name).read_bytes())+'\n' for name in files)
    check(len(files)==27 and r.sha(manifest.encode())==APPROVED,'Changed approved clock reference')
    return refs


def _screen(path):
    with Image.open(path) as shot:
        check(shot.format=='PNG','Unexpected image type')
        return f'{shot.width}x{shot.height} '+r.sha(shot.convert('RGB').tobytes())


def _labels(game,folder,refs,key,core,clock_refs):
    """Check the whole image on all routes, including legacy and room views."""
    labels=set(game['captures'].values())
    check({f.stem for f in folder.glob('*.png')}==labels,'Wrong save screenshots')
    for label in labels:
        path=folder/(label+'.png')
        if key=='elm' and (core,label) in clock_refs:
            check(path.read_bytes()==clock_refs[core,label].read_bytes(),f'Changed B screenshot {folder.name}/{label}')
        else:
            kind='j' if key=='japanese' else 'b'
            expected=label+'-'+kind if label in ('prompt','options') else label
            check(_screen(path)==refs[expected],f'Changed screenshot {folder.name}/{label}')
        if key!='japanese' and label in ('menu','slots','saved','load'):
            for x,y in slots.name_fields(label):
                elm.player_check.letters(path,x,y,'Katarina',core,proportional=True)
    return len(labels)


def matrix(root,carts,refs):
    """Use the original references except for approved clock and door profiles."""
    from . import marjoram_hall,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin,azalea_run,iris_pilot,lobelia,primrose,rosehip,redbud,verbena,sundew,jonquil,crocus,bluebell,heather,aster,petunia,anemone,nigella,lavatera,flax,calendula,alyssum,carnation,delphinium,periwinkle,dianthus,fuchsia,geranium,tulip,violet,zinnia,daisy,lily,amaranth,acacia,moss,purslane,tamarind,hyssop,bergamot,gentian,cardoon,cassava,cherimoya,pomelo,chamomile
    door_trial=r.sha(carts[elm.VERSIONS[1]]) in (marjoram_hall.m.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA,cumin.SHA,azalea_run.SHA,iris_pilot.SHA,lobelia.SHA,primrose.SHA,rosehip.SHA,redbud.SHA,verbena.SHA,sundew.SHA,jonquil.SHA,crocus.SHA,bluebell.SHA,heather.SHA,aster.SHA,petunia.SHA,anemone.SHA,nigella.SHA,lavatera.SHA,flax.SHA,calendula.SHA,alyssum.SHA,carnation.SHA,delphinium.SHA,periwinkle.SHA,dianthus.SHA,fuchsia.SHA,geranium.SHA,tulip.SHA,violet.SHA,zinnia.SHA,daisy.SHA,lily.SHA,amaranth.SHA,acacia.SHA,moss.SHA,purslane.SHA,tamarind.SHA,hyssop.SHA,bergamot.SHA,gentian.SHA,cardoon.SHA,cassava.SHA,cherimoya.SHA,pomelo.SHA,chamomile.SHA)
    if door_trial:
        marjoram_hall.verify()
    states=json.loads((r.TEST/'savegame.json').read_text())
    juniper=json.loads((r.TEST/'maple-slots.json').read_text())
    screens=writes=loads=0
    for label,key,core,source in slots.matrix(elm.VERSIONS):
        folder=root/label
        check((folder/'image.sha256').read_text()==r.sha(carts[key]),'Wrong save image '+label)
        game=json.loads((folder/'core.json').read_text())
        initial,final=[(folder/(s+'.srm')).read_bytes() for s in ('initial','final')]
        route='load' if source else 'save'
        if source:
            writer=source.split('-')[0]
            check(initial==(root/source/'final.srm').read_bytes(),'Wrong save transfer '+label)
            loads+=1
        else:
            writer=core
            writes+=1
        door=door_trial and key==elm.VERSIONS[1] and route=='load'
        savegame.verify_state(game,core,'japanese' if key=='japanese' else 'english',route,door=door)
        savegame.verify_bytes(initial,final,route,states[writer]['save']['sram'],
                              game['sram'] if not source and core!='bsnes' else None)
        baseline=dict(states[core][route])
        if door:
            baseline['hall']=_screen(marjoram_hall.ROOT/core/'phase/hall.png')
        if key=='juniper':
            baseline.update(juniper[core])
        screens+=_labels(game,folder,baseline,key,core,refs)
    check((writes,loads,screens)==(9,27,171),'Incomplete save matrix')
    return dict(writes=writes,reloads=loads,screens=screens)


def _multiple(root,carts,refs):
    old,new=[root/key for key in elm.VERSIONS]
    for folder in (old,new):
        check((folder/'image.sha256').read_text()==r.sha(carts[folder.name]),'Wrong three-file writer')
    report=json.loads((new/'core.json').read_text())
    final=(new/'final.srm').read_bytes()
    caps={**savegame.WRITE,**{str(f):v for f,v in slots.slot_session.EXTRA.items()}}
    check(report['captures']==caps and report['frames']==11490,'Incomplete three-file replay')
    for folder in (old,clock.ROOT/'B/slots'):
        check(json.loads((folder/'core.json').read_text())==report and
              (folder/'final.srm').read_bytes()==final,'Changed overwrites or final save')
    slots.verify_transitions(report['sram'],final)
    slots.verify_fields(new)
    for key in caps.values():
        check((new/(key+'.png')).read_bytes()==refs['multi',key].read_bytes(),
              'Changed three-file panel '+key)
    check((root/'slot-3/load.png').read_bytes()==refs['multi','load'].read_bytes(),
          'Changed three-file Continue screen')
    return final


def _renamed(path,original,fields):
    """Match every changed pixel to a specific stroke gained or lost on Snes9x."""
    with Image.open(original) as a,Image.open(path) as b:
        old,new=a.convert('RGB'),b.convert('RGB')
    check(old.size==new.size==(512,224),'Wrong edited name resolution')
    expected=set()
    for x,y in fields:
        elm.player_check.letters(original,x,y,'Katarina',proportional=True)
        elm.player_check.letters(path,x,y,'ABC',proportional=True)
        prior=elm.player_check.pixels(old,x,y,'snes9x')
        current=elm.player_check.pixels(new,x,y,'snes9x')
        expected.update((x+i,y+j) for i,j in prior^current)
    diff=ImageChops.difference(old,new)
    changed={(i%512,i//512) for i,rgb in enumerate(diff.getdata()) if rgb!=(0,0,0)}
    check(changed==expected,'Changed clock or adjacent pixels beside ABC on '+str(path))


def _names(root,refs):
    elm.name_entry.verify_save(root/'names')
    for route,labels in (('save',('menu','slots','saved')),('load',('load',))):
        for label in labels:
            _renamed(root/'names'/route/(label+'.png'),refs['snes9x',label],slots.name_fields(label))
    for label in ('menu',*slots.COUNTS):
        # The extended controller sequence is already back in the menu
        # when the first post-save shot is taken.
        fields=slots.name_fields('menu' if label=='saved' else label)
        _renamed(root/'saves/abc'/(label+'.png'),refs['multi',label],fields)


def verify(root,parent,trial,commands,versions=elm.VERSIONS,*,candidate=SHA):
    """Equivalent call shape to slot_check.verify, rooted at safety/."""
    check(versions==elm.VERSIONS and r.sha(parent[1])==JUNIPER and r.sha(commands)==COMMANDS
          and r.sha(trial[0])==r.HASHES['japanese'] and r.sha(trial[1])==candidate,
          'Unexpected Sycamore save inputs')
    refs=approved()
    from . import catalpa,beech
    if candidate in (catalpa.SHA,*beech.compact_profiles()):
        refs=catalpa.save_panels(root,trial[1],refs,candidate=candidate)
    carts=slots.images(parent,trial,versions)
    result=matrix(root/'saves',carts,refs)
    final=_multiple(root/'saves',carts,refs)
    _names(root,refs)
    slots.verify_restarts(root,trial[1],commands,final,versions[1])
    _restart_pixels(root/'saves',refs['multi','load'])
    return dict(result,overwrite_pairs=1,three_file_restarts=6)


def capture_phases(root=ROOT):
    """Observe extra frames on approved B. Preserve the existing route and state samples."""
    root=root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    driver=(r.TEST/'laurel_time.lua').read_text()
    sample="if frame%30==0 then save('.png',emu.takeScreenshot()) end"
    end="if frame==10200 then"
    check(driver.count(sample)==driver.count(end)==1,'Changed clock sampler')
    extra="""if frame>=7945 and frame<=10205 and (frame%30<=5 or frame%30>=25) then
            save('.png',emu.takeScreenshot())
        end
        if frame==10205 then"""
    script=root/'clock_frames.lua'
    script.write_text(driver.replace(sample,'').replace(end,extra))
    image=clock.images()[2]
    check(r.sha(image)==clock.SHA,'Wrong B trial')
    clock.time.levels.digits.target.pine.join.skills.creation_cedar.capture(
        root/'wide',image,0,driver=script)


def _animation_fields(frame):
    if frame>=10080:
        return [(85,84,91,91)]  # Field torch.
    if any(first<=frame<=last for first,last in ((8100,8370),(8520,8850),(9000,9330),(9480,9930))):
        return [(46,y,88,y+64) for y in (72,168,264,360)]+[(406,88,409,100)]
    return [(66,32,96,96)]  # Main menu actor.


def _phase(reference,trial,frames,n):
    """Reconstruct each change from complete neighboring B captures, pixel for pixel."""
    expected=Image.open(reference).convert('RGB')
    actual=Image.open(trial).convert('RGB')
    check(expected.size==actual.size==((256,224) if n>=10080 else (512,448)),'Wrong Mesen resolution')
    nearby=[Image.open(frames/f'{n+i}.png').convert('RGB') for i in range(-3,4)]
    matches=[i-3 for i,im in enumerate(nearby) if im.tobytes()==actual.tobytes()]
    for box in _animation_fields(n):
        if expected.crop(box).tobytes()==actual.crop(box).tobytes():
            continue
        choices=[p.crop(box) for p in nearby if p.size==actual.size]
        check(any(p.tobytes()==expected.crop(box).tobytes() for p in choices),
              f'Unknown B pose at {n} {box}')
        picked=next((p for p in choices if p.tobytes()==actual.crop(box).tobytes()),None)
        check(picked is not None,f'Unknown Sycamore pose at {n} {box}')
        expected.paste(picked,box)
    check(expected.tobytes()==actual.tobytes(),f'Changed save pixels at {n}')
    return 'whole' if matches else 'separate'


def verify_phases(reference,trial,*,candidate=SHA,frames=ROOT/'wide'):
    """Approve only demonstrated B poses with matching clocks, state and video RAM."""
    for folder,digest in ((reference,clock.SHA),(frames,clock.SHA),(trial,candidate)):
        check((folder/'image.sha256').read_text().strip()==digest and
              (folder/'initial.srm').read_bytes()==b'\xff'*8192,'Wrong clock recording')
    for name,count in (('trace.tsv',5116),('beam.tsv',4730)):
        original=(reference/name).read_bytes()
        check(len(original.splitlines())==count and original==(trial/name).read_bytes(),'Changed Sycamore '+name)
        extra=(frames/name).read_bytes().splitlines()
        if name=='trace.tsv':
            check(extra[-1]==b'10205\tdone\t10205' and original.splitlines()[-1]==b'10200\tdone\t10200',
                  'Wrong clock end')
            count-=1
        check(original.splitlines()[:count]==extra[:count],'Changed B reference timing')
    samples={n for n in range(7950,10201) if n%30==0 or 30<=n%120<=48}
    for ext,size in (('party',1280),('vram',65536)):
        for folder in (reference,trial,frames):
            check({int(p.stem) for p in folder.glob('*.'+ext)}==samples,'Incomplete samples')
        for n in samples:
            first,second,control=[(p/f'{n}.{ext}').read_bytes() for p in (reference,trial,frames)]
            check(first==second==control and len(first)==size,f'Changed {ext} at {n}')
    shots=list(range(7950,10201,30))
    for folder in (reference,trial):
        check({int(p.stem) for p in folder.glob('*.png')}==set(shots),'Incomplete clock images')
    check({int(p.stem) for p in frames.glob('*.png')}=={n+j for n in shots for j in range(-5,6)},
          'Missing neighboring frames')
    manifest=''.join(p.name+' '+r.sha(p.read_bytes())+'\n' for p in sorted(reference.glob('*.png')))
    check(r.sha(manifest.encode())=='f357fe3fcc6d7e5dad43815439c6769c8f9bc16092e68688c72c8a48c291ca87',
          'Changed approved B images')
    results=dict(identical=[],whole=[],separate=[])
    for n in shots:
        a,b=(p/f'{n}.png' for p in (reference,trial))
        status='identical' if a.read_bytes()==b.read_bytes() else _phase(a,b,frames,n)
        results[status].append(n)
    return results


FIRST_TWO=('9f3d10848283c967fd233f342d44bfa6ae6cda88e2191cf8430fcad9a4d09c23',
           '820b2bce9a19399922b8575a29ad9ea001224f874e8f7de7cf02d112c7654dfa')


def _restart_pixels(folder,third):
    # B's original continue test selected file three. For the other positions
    # A has the right cursor, sprite poses and all fields except minutes.
    with Image.open(third) as screen:
        approved_b=screen.convert('RGB')
    for i in (1,2,3):
        if i==3:
            expected=approved_b
        else:
            control=clock.time.ROOT/'fixed'/f'load{i}'
            check((control/'image.sha256').read_text()==clock.time.SHA and
                  r.sha((control/'load.png').read_bytes())==FIRST_TWO[i-1],'Wrong A continue reference')
            with Image.open(control/'load.png') as a:
                expected=a.convert('RGB')
            for y in (87,135,183):
                box=416,y,448,y+16
                expected.paste(approved_b.crop(box),box)
        original,mixed=[Image.open(folder/f'{key}-{i}/load.png').convert('RGB') for key in ('slot','file')]
        check(expected.tobytes()==original.tobytes(),f'Wrong file {i} Continue screen')
        # verify_restarts already checks the exact ABC and legacy glyphs.
        # Check that every difference corresponds to one of their strokes.
        changed=set()
        for y in (135,183):
            k,m=[elm.player_check.pixels(pic,96,y,'snes9x') for pic in (original,mixed)]
            changed.update((96+u,y+v) for u,v in k^m)
        diff=ImageChops.difference(original,mixed)
        actual={(j%512,j//512) for j,c in enumerate(diff.getdata()) if c!=(0,0,0)}
        check(actual==changed,f'Stray pixels on mixed file {i}')
