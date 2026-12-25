"""Cross-check each Rosemary change against dedicated and general replays."""
import json
from PIL import Image,ImageChops
from . import rosemary as z, rosemary_army_checks as army, parsley_checks as previous
from . import parsley_dialogue_check as gates, marjoram_checks as base, story_map, sycamore
from .remaster import check

root,r,p=z.FINAL,z.r,z.parent


def tracker():
    return story_map.write(root,root/'extra',z.SHA,'Rosemary',throne=True,audience='rosemary',palace=root/'palace')


def gate_hold():
    """The separate city tape keeps the menu open until tick 19119."""
    from . import latin,loanne_party as party
    pair=[b.FINAL/'palace/party-trial' for b in (p,z)]
    for folder,digest,side in zip(pair,(p.SHA,z.SHA),('control','trial')):
        ref=z.ROOT/'gates'/('first-'+side)
        check((folder/'sha256.txt').read_text().strip()==digest,'Wrong gate replay')
        for k in ('talk.png','options.png'):
            check((folder/k).read_bytes()==(ref/k).read_bytes(),'Different gate selection')
        rows=(folder/'field.tsv').read_bytes().splitlines()
        sample=(ref/'field.tsv').read_bytes().splitlines()
        check(len(rows)==346 and rows[2:315]==sample[176:489],'Different first choice')
        menu=b'FB3440' if side=='control'else b'536527'
        check(all(row.split()[5]==menu for row in rows[192:]),'Gate selection left early')
    a,b=[json.loads((d/'core.json').read_text())for d in pair]
    for key,entry in a['state'].items():
        entry.update(pc='5364D2'if key=='120'else '536527',end='6547')
    check(a==b,'Changed gate wait')
    before,after=[Image.open(d/'end.png').convert('RGB')for d in pair]
    diff=ImageChops.difference(before,after)
    diff.paste((0,0,0),(46,118,185,152))
    ink={(48+x,119+16*j+y)for j,text in enumerate(party.CHOICES)for x,y in latin.compose(text,party.a.batch.FONT)[0]}
    actual={(i%256,i//256)for i,(red,g,blue)in enumerate(after.getdata())if red==255 and abs(blue-g)<=2}
    check(before.size==after.size==(256,224)and not diff.getbbox()and ink==actual,'Wrong final gate highlight')


def town():
    from . import dill_checks as totals
    gate_hold()
    def files(d):
        return {v.relative_to(d)for v in d.rglob('*')if v.suffix in ('.tsv','.png','.json','.bin','.z')or v.name=='sha256.txt'}
    report={}
    for label,expected in totals.TOTALS.items():
        a,b=p.FINAL/label,root/label
        paths=files(a)
        check(paths==files(b),'Different town evidence '+label)
        runs=frames=0
        for path in paths:
            left,right=(d.joinpath(path).read_bytes()for d in (a,b))
            if path.name=='sha256.txt':
                check((left.strip(),right.strip())==(p.SHA.encode(),z.SHA.encode()),'Incorrect town image')
                continue
            if path.name=='field.tsv':
                check(path.parent/'sha256.txt' in paths,'Unknown town image')
                runs+=1
                frames+=len(right.splitlines())
            if label=='palace':
                if path.as_posix()=='markers53/routes.bin':
                    check(right==(z.ROOT/'gates/markers53/routes.bin').read_bytes(),'Different gate markers')
                    continue
                if path.as_posix()=='trial/battle.tsv':
                    check(right==(root/'routes/reunion/trial/battle.tsv').read_bytes(),'Different palace battle')
                    continue
                if path.parent.name=='party-trial':
                    if path.name=='field.tsv':
                        for first,last in zip(left.splitlines(),right.splitlines()):
                            x,y=first.split(),last.split()
                            check(x[:5]+x[7:12]+x[13:]==y[:5]+y[7:12]+y[13:],'Changed gate state')
                    else:
                        check(path.name in ('talk.png','options.png','end.png','core.json'),'Unknown gate evidence')
                    continue
            check(left==right,'Different city replay '+str(b/path))
        pictures=sum(v.suffix=='.png'for v in paths)
        check((runs,pictures,frames)==expected,'Incomplete city replay')
        report[label]=dict(runs=runs,pictures=pictures,frames=frames)
    return report


def bedroom():
    from . import fennel_route as movie
    proof=previous.bedroom()
    for key in proof['cases']:
        old,new=[v.FINAL/'bedroom'/key for v in (p,z)]
        check((new/'sha256.txt').read_text().strip()==z.SHA,'Incorrect bedroom image')
        def files(d):
            return {v.name for v in d.iterdir()if v.suffix in ('.png','.json','.tsv')}
        names=files(old)
        check(names==files(new),'Incomplete bedroom recordings')
        if key=='normal/monika':
            a,b=[movie.read(d.parent,'monika',digest=sha)for d,sha in ((old,p.SHA),(new,z.SHA))]
            check(a.keys()==b.keys(),'Different Monika duration')
            ref=[]
            for role in ('control','trial'):
                logs=(z.ROOT/'battle'/role/'monika/state.tsv').read_text().splitlines()
                ref.append({int(v[0]):v[-1]for v in (line.split()for line in logs)})
            changed=[]
            for tick,row in a.items():
                if row!=b[tick]:
                    t=tick+movie.OFFSETS['monika']
                    check(row[:-1]==b[tick][:-1] and (row[-1],b[tick][-1])==(ref[0][t],ref[1][t]),
                          'Changed bedroom battle memory')
                    changed.append(t)
            check(tuple(changed)==z.battle.MEMORY,'Different battle lifetime')
            names.remove('field.tsv')
        for name in names:
            check((old/name).read_bytes()==(new/name).read_bytes(),'Changed bedroom '+key+'/'+name)
    return dict(proof,sha256=z.SHA)


def routes():
    """The paired army check covers each renderer. All other samples must match Parsley."""
    from . import magnolia
    result=base.routes(build=p)['routes']
    for name in ('control','trial','slow','reunion','ellen','julian','monika','sarah','thomas'):
        before,after=[b.FINAL/'routes'/name for b in (p,z)]
        def files(d):
            return {v.relative_to(d)for v in d.rglob('*')if v.suffix in ('.png','.tsv','.json','.bin','.z') or v.name=='sha256.txt'}
        paths=files(before)
        check(paths and paths==files(after),'Different replay evidence '+name)
        for path in paths:
            old,new=[(d/path).read_bytes() for d in (before,after)]
            if path.name=='sha256.txt'and old.strip()==p.SHA.encode():
                check(new.strip()==z.SHA.encode(),'Unknown recording '+name)
            elif name=='trial' and path.name in ('formation.png','goblins.png','defense.png','charge.png','battle.tsv'):
                check(new==(army.ROOT/'orders/ordinary'/path).read_bytes(),'Unverified army data')
            elif name=='reunion' and str(path)=='trial/battle.tsv':
                check(new.splitlines()==(army.ROOT/'orders/ordinary/battle.tsv').read_bytes().splitlines()[:-1],
                      'Incomplete battle return')
            else:
                check(old==new,'Unexpected campaign change '+str(after/path))
    check((root/'routes/test.sfc').read_bytes()==z.read(),'Incorrect route cartridge')
    return dict(routes=result,items=magnolia.battle_items(root,z.read(),candidate=z.SHA))


def verify(*,gallery=False):
    check(all(z.read(k)==v for k,v in z.images().items()),'Different combined images')
    info=dict(sha256=z.SHA,squall=squall(),army=army.verify(gallery=gallery),
              gates=gates.verify(z.ROOT/'gates',z.read('silent'),z.read(),routes=False),
              battle=z.battle.verify(z.ROOT/'battle',z.read('combat'),z.read(),write=gallery),
              wide=z.battle.verify_wide(root/'keyboard/camp',z.read()),town=town(),bedroom=bedroom(),
              sources=tracker(),routing=base.probes(build=z),safety=sycamore.safety(root/'safety',z.read(),audience='rosemary'),
              exits=base.prior.prev.exits_on(root,z.SHA,'rosemary'),sarah=base.prior.old.previous.sarah(root/'keyboard/camp',z.SHA))
    for name in ('journey','formation','guest','wallet','menus','batteries','names'):
        info['keyboard' if name=='names' else name]=getattr(base,name)(build=z)
    info.update(base.spells(build=z,gallery=gallery,title='Rosemary'),**routes())
    if gallery:
        gates.gallery(z.ROOT/'gates')
    return info


def squall(*,build=z):
    """Mesen can return a different buffered video frame with identical CPU samples."""
    references={
        'clove/trial':'d2172844cc1d7f73d056bee4b4124fe6b2eaeea78a82ce50f8576feb831e6052',
        'cinnamon/fixed':'e245e2ffe25c9815d84ebae3094ef1fc60bca7581ad0deb7f496dd894e3237e0',
        'parsley/rescue':p.SHA,
        'hemlock/trial':'e39e6b8f227fac2b8269512ce4c90663956b306c278a3c088e337165b6145a25',
        'thyme/aligned':'e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610',
        'dill/wide':'5ea789a9e92376b79213853fe7f12565f26415be6812f9b29d508ef3dc729ab3',
        'dogwood/joined':'04c3d7f7f3393ab9dea7775ed283824f362c675ba1e8bf2251036ab941a6d557'}
    if build is not z:
        # Independent captures can sample different buffered video on the
        # same frame. Require the full CPU-side record for every reference.
        from . import sage, fennel
        references={
            'fennel/fixed':fennel.SHA,
            'cinnamon/fixed':references['cinnamon/fixed'],
            'thyme/aligned':references['thyme/aligned'],
            'catalpa/funds':'6edc5603762ded8f6e05515d44b843149715203646dc9dc5bbb6d701604daa02',
            'rosemary/campaign':z.SHA,
            'hemlock/balanced':'cd009fe88f64276d37d97d235f51a859445b334560d8ee9756d6b065c29e6b45',
            'clove/snow':'5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b',
            'dill/wide':references['dill/wide'],
            'sage/aligned':sage.SHA,
            'sage/timed':'b4da37d72c02ae6f1d7b7c0faa0833f6ad37a56e2db6e258e98da96ad900a111'}
        if build.ROOT.parent.name=='guarded' and build.ROOT.parent.parent.name=='sorrel':
            # Archived video variants for frames 10588, 11088, 11104 and 14779.
            references.update({
                'chestnut/guard':'b360c603343652550dd79469c043e7b7294fbffcb8602d909d33835c8e054d6f',
                'dogwood/joined':'04c3d7f7f3393ab9dea7775ed283824f362c675ba1e8bf2251036ab941a6d557',
                'thyme/trial':'403d830cbf73b759334cdc7f696316fbf5ad5436ed015463e89898baccd23586'})
        if build.ROOT==r.WORK/'cumin':
            from . import coriander
            references.update({'dogwood/joined':'04c3d7f7f3393ab9dea7775ed283824f362c675ba1e8bf2251036ab941a6d557',
                               'coriander/myules':coriander.SHA})
    refs=[r.WORK/k/'routes/magic' for k in references]
    for d,digest in zip(refs,references.values()):
        check((d/'sha256.txt').read_text().strip()==digest,'Unknown prior capture')
    before=p.FINAL/'routes/magic'
    pair=build.FINAL/'routes/magic',build.ROOT/'squall-replay'
    def names(d,suffixes):
        return {file.name for file in d.iterdir()if file.suffix in suffixes}
    logs=names(before,('.tsv','.bin','.srm'))
    pictures=names(before,('.png',))
    if build is not z:
        for d,digest in zip(refs,references.values()):
            check(names(d,('.tsv','.bin','.srm'))==logs and
                  all((d/v).read_bytes()==(before/v).read_bytes() for v in logs) and
                  r.sha((d/'test.sfc').read_bytes())==digest,'Different Squall control '+str(d))
    check(len(logs)==43 and len(pictures)==65 and {'command.png','11199-label.png'}<=pictures,'Incomplete Squall control')
    for folder in pair:
        check((folder/'sha256.txt').read_text().strip()==build.SHA and names(folder,('.png',))==pictures and
              names(folder,('.tsv','.bin','.srm'))==logs,'Incomplete Squall trial')
        for key in logs:
            check((folder/key).read_bytes()==(before/key).read_bytes(),'Changed combat sample '+key)
        for name in pictures:
            capture=(folder/name).read_bytes()
            targets=[before] if name in ('command.png','11199-label.png')else refs
            if build.ROOT==r.WORK/'cumin' and targets is refs:
                targets=refs[:-2]+{'10369-label.png':[refs[-2]],'13327-label.png':[refs[-1]]}.get(name,[])
            if build is not z and name=='command.png':
                targets=[before,sage.FINAL/'routes/magic']
            check(any((d/name).read_bytes()==capture for d in targets),'Unknown Squall frame '+name)
    diff=sum((pair[0]/name).read_bytes()!=(pair[1]/name).read_bytes()for name in pictures)
    return dict(logs=len(logs),pictures=len(pictures),repeat_differences=diff)
