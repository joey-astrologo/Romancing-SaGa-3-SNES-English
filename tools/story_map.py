"""Index unique Steam dialogue records independently of the events reached by a controller."""
from contextlib import closing
from pathlib import Path
from collections import defaultdict
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from . import regression as r, core_boot as core, laurel, camp_elm, camp_juniper, tavern_84c
from . import army_orders, army_radom, yew_loanne, pilot_fidelity, larch_palace, script_progress
from .remaster import check

ROOT=r.WORK/'story-map'
EXTRA={'julian':'julian','mikhail':'mikhail','katarina':'field-katarina'}


def worker(hero):
    from unittest.mock import patch
    lib=yew_loanne.library()
    route=EXTRA[hero]
    frames=dict(julian=core.opening_shots('julian'),katarina=core.NATURAL['field-katarina'],
                mikhail=camp_elm.shots('mikhail',False,True))[hero]
    from . import dill_storm
    from . import fennel_input
    storm=dill_storm.inserted(Path('test.sfc').read_bytes())
    bedroom=fennel_input.presses(Path('test.sfc').read_bytes()) if hero=='katarina' else {}
    if storm and hero=='mikhail':
        frames={f+330:k for f,k in frames.items()}
    default=core.button
    def control(f,key):
        if f>=1001:
            row=core.opening_state(lib.retro_get_memory_data(2))
            trace.write(f"{f-1} {row['event']} {row['pc']} {row['hero']} {row['end']}\n")
        if storm and hero=='katarina' and 2610<=f<=2673:
            return dill_storm.button(f-1)
        if f-1 in bedroom:
            return bedroom[f-1]
        return camp_elm.field.press(f,key) if hero=='mikhail' else default(f,'wait' if hero=='katarina' else key)
    with open('opening.tsv','w') as trace,patch.object(core,'button',control), \
         patch.dict(core.NATURAL,{route:frames}),patch.object(core,'natural_shots',return_value=frames):
        core.run(r.CORES/'snes9x_libretro.dylib',Path.cwd()/'test.sfc',r.fills()['FF'],route)


def record(root,image):
    for hero in EXTRA:
        d=root/hero
        d.mkdir(parents=True)
        with tempfile.TemporaryDirectory(dir=d) as tmp:
            path=Path(tmp)/'test.sfc'
            path.write_bytes(image)
            with (d/'log').open('w') as log:
                subprocess.run([sys.executable,'-B','-m','tools.story_map','--worker',hero],cwd=tmp,
                               env=dict(os.environ,HOME=tmp,RS3_CORES=str(r.CORES),
                                        PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])),
                               stdout=log,stderr=subprocess.STDOUT,timeout=160,check=True)
            check(path.read_bytes()==image,'Wrong test cartridge')
            for f in path.parent.iterdir():
                if f.suffix in ('.tsv','.png','.json'):
                    f.rename(d/f.name)
        (d/'sha256.txt').write_text(r.sha(image)+'\n')


if __name__=='__main__' and sys.argv[1:2]==['--worker']:
    worker(sys.argv[2])
    sys.exit()


def ledger(base,throne=False,audience=False):
    """Map compounds to every participating event, counting source IDs once."""
    cumin_route=audience=='cumin'
    sorrel_route=cumin_route or audience=='sorrel'
    chervil_route=sorrel_route or audience=='chervil'
    coriander_route=chervil_route or audience=='coriander'
    tarragon_route=coriander_route or audience=='tarragon'
    rosemary_route=tarragon_route or audience=='rosemary'
    parsley_route=rosemary_route or audience=='parsley'
    oregano_route=parsley_route or audience=='oregano'
    marjoram_route=oregano_route or audience=='marjoram'
    fennel_route=marjoram_route or audience=='fennel'
    dill_route=fennel_route or audience=='dill'
    sage_route=dill_route or audience=='sage'
    thyme_route=sage_route or audience=='thyme'
    basil_route=thyme_route or audience=='basil'
    saffron_route=basil_route or audience=='saffron'
    anise_route=saffron_route or audience=='anise'
    clove_route=anise_route or audience=='clove'
    nutmeg_route=clove_route or audience=='nutmeg'
    cinnamon_route=nutmeg_route or audience=='cinnamon'
    sequoia_route=cinnamon_route or audience=='sequoia'
    redwood_route=sequoia_route or audience=='redwood'
    myules_route=redwood_route or audience=='myules'
    if myules_route:
        audience='gate'
    check(len(base)==130 and len(set(base.values()))==52,'Wrong post-pilot baseline')
    rows={}
    def add(line,*events):
        ids=tuple(sorted(events))
        check(ids and rows.get(line,ids)==ids,'Conflicting scene for '+str(line))
        rows[line]=ids
    for n,lines in pilot_fidelity.IDS.items():
        for line in lines:
            if line!=59701:
                add(line,n)
    for line,n in base.items():
        add(line,n)
    check(len(rows)==152,'Wrong Juniper count')
    for line in camp_juniper.SPEECH:
        add(line,0x858)
    for line,(pc,_) in camp_elm.SPANS.items():
        add(line,next(n for n,(lo,hi,_) in camp_elm.EVENTS.items() if lo<=pc<hi))
    check(len(rows)==180,'Wrong Elm count')
    for line,(start,_) in tavern_84c.SPEECH.items():
        if line!=60257:
            add(line,next(n for n,(lo,hi) in tavern_84c.ORIG.items() if lo<=0x3c0000+start<hi))
    # Alternate non-player surnames live in their own Steam archive records.
    for line in (60552,60568,60591):
        add(line,0x84c)
    for line,(pc,_) in army_orders.SITES.items():
        add(line,next(n for n,(lo,hi,_) in army_orders.TARGETS.items() if lo<=pc<hi))
    for line in army_radom.SPANS:
        add(line,0x85b)
    add(62031,0x85c)
    for line,text in yew_loanne.ROWS.items():
        if text:
            add(line,0x860)
    add(60795,0x84f,0x850)
    add(60829,0x850,0x851)
    add(60840,0x850,0x851)
    if throne:
        for line in larch_palace.PAGES:
            add(line,0x861)
    check(len(rows)==241+3*throne,'Wrong source record count')
    if audience:
        from . import throne_follow
        check(throne and rows.get(71620)==(0xb59,), 'Missing Thomas on the throne route')
        for line in (*throne_follow.t.LINES,*throne_follow.LINES):
            add(line,0xb59)
        check(len(rows)==254,'Duplicated or missing B59 records')
        if audience in ('julian','katarina','farewell','exile','promise','resolve','gate'):
            from . import throne_julian
            for line in throne_julian.LINES:
                add(line,0xb59)
            check(len(rows)==257,'Missing Julian records')
            if audience in ('katarina','farewell','exile','promise','resolve','gate'):
                from . import throne_katarina as k
                for line in k.s.LINES:
                    add(line,0xb59)
                for line,page in zip(k.LINES,k.PAGES):
                    if page:
                        add(line,0xb59)
                check(len(rows)==268 and 71729 not in rows,'Missing or duplicate palace record')
                if audience in ('farewell','exile','promise','resolve','gate'):
                    from . import throne_farewell as f
                    for line,event in zip(f.LINES,(0xb6a,0xb69)):
                        add(line,event)
                    check(len(rows)==270,'Missing farewell records')
                    if audience in ('exile','promise','resolve','gate'):
                        from . import throne_exile as x
                        for line,script in zip(x.h.LINES,(0xb66,0xb66,0xb66,0xb62)):
                            if line!=72826:  # Steam pause only, verified by throne_hair.source
                                add(line,script)
                        add(x.c.LINE,0xb63)
                        add(x.LINE,0xb6b)
                        check(len(rows)==275 and 72826 not in rows,'Missing Masquerade records')
                        if audience in ('promise','resolve','gate'):
                            from . import throne_promise as p
                            for line,script in zip(p.LINES,(0xb67,0xb64)):
                                add(line,script)
                            check(len(rows)==277,'Missing promise records')
                            if audience in ('resolve','gate'):
                                from . import throne_resolve as q
                                for line,script in zip(q.LINES,(0xb6c,0xb65,0xb65,0xb65,0xb6d)):
                                    if line!=72807:  # Empty English record between two timed lines.
                                        add(line,script)
                                check(len(rows)==281 and 72807 not in rows,'Missing resolution records')
                                if audience=='gate':
                                    add(50768,0x496)
                                    check(len(rows)==282,'Missing gate refusal')
        else:
            check(audience is True,'Unknown audience revision')
    if myules_route:
        from . import myules
        for part,events in zip(myules.PARTS,myules.EVENTS):
            check(len(part.LINES)==len(events),'Incomplete town chapter')
            for line,n in zip(part.LINES,events):
                add(line,n)
        check(len(rows)==298,'Missing Myules records')
        if redwood_route:
            from . import redwood
            for line,n in redwood.ledger().items():
                add(line,n)
            check(len(rows)==331,'Missing recruitment or ferry records')
            if sequoia_route:
                from . import sequoia
                for line,n in sequoia.ledger().items():
                    add(line,n)
                check(len(rows)==347 and 63644 not in rows,'Missing Pidona or inn records')
                if cinnamon_route:
                    add(65715,0x534)
                    add(65747,0x538)
                    check(len(rows)==349,'Missing Pidona street records')
                    if nutmeg_route:
                        from . import nutmeg
                        for line,n in nutmeg.ledger().items():
                            add(line,n)
                        check(len(rows)==359,'Missing Pidona quest records')
                        if clove_route:
                            from . import pidona_door
                            for line in pidona_door.LINES:
                                add(line,0x531)
                            check(len(rows)==361,'Missing Pidona door dialogue')
    if anise_route:
        from . import anise_road
        for ev,(line,*_) in anise_road.PAGES.items():
            add(line,ev)
        check(len(rows)==363,'Missing Anise text')
    if saffron_route:
        from . import snow_leonid, saffron_pidona
        add(45561,0x4d8)
        for line,pages in snow_leonid.WORDS.items():
            if any(pages):
                add(line,0x4d9)
            else:
                check(line in (45655,45708),'Unknown empty welcome line')
        for line in (46106,46119):
            add(line,0x4e2)
        for line in saffron_pidona.PAGES:
            add(line,0x4c9)
        check(len(rows)==374,'Missing Castle Leonid or Pidona text')
    if basil_route:
        from . import basil_sinon
        add(46063,0x4df)
        add(46071,0x4e0)
        for line in basil_sinon.PAGES:
            add(line,0xb5e)
        check(len(rows)==382,'Missing Basil dialogue')
    if thyme_route:
        from . import thyme_kitchen
        for line in thyme_kitchen.PAGES:
            add(line,0x84b)
        add(45770,0x4da)
        add(45855,0x4db)
        check(len(rows)==389,'Missing kitchen or guest records')
    if sage_route:
        from . import sage_bedroom
        for line in sage_bedroom.PAGES:
            add(line,0x4dd)
        check(len(rows)==394,'Incomplete bedroom ledger')
    if dill_route:
        from . import dill_storm,dill_mikhail
        for line in (58412,58414,58449,*dill_storm.PAGES):
            add(line,0x840)
        for line in dill_mikhail.PAGES:
            add(line,0x844 if line<59033 else 0x845)
        check(len(rows)==412,'Incomplete storm ledger')
    if fennel_route:
        from . import fennel_palace
        for line in fennel_palace.PAGES:
            add(line,0x842)
        check(len(rows)==428,'Incomplete Loanne ledger')
    if marjoram_route:
        from . import marjoram
        for line in marjoram.PAGES:
            add(line,0x400)
        check(len(rows)==432,'Incomplete door ledger')
    if oregano_route:
        from . import marjoram_intrusion
        check(rows[62742]==(0x40d,) and marjoram_intrusion.PAGES[62684]==((),),'Wrong prior arrest records')
        for line,parts in marjoram_intrusion.PAGES.items():
            if any(parts):
                add(line,0x40d)
        check(len(rows)==443,'Incomplete confrontation ledger')
    if parsley_route:
        from . import oregano_escape
        for line in oregano_escape.PAGES:
            add(line,0x413 if line==62972 else 0x412)
        check(len(rows)==453,'Incomplete rescue ledger')
    if rosemary_route:
        for line in (50728,50735,50737):
            add(line,0x494)
        add(52210,0x43d)
        check(len(rows)==457,'Incomplete gate ledger')
    if tarragon_route:
        for line,event in ((16101,0xb30),(16152,0xb33),(16172,0xb34)):
            add(line,event)
        check(len(rows)==460,'Incomplete pub ledger')
    if coriander_route:
        # B2E contains five live substitutions without prose. Track those
        # with the menu tests, separately from translated dialogue records.
        for line,event in ((16008,0xb2d),(16146,0xb32),(16132,0x4d0),(16139,0x4d0)):
            add(line,event)
        for line in (18480,18500,18520,18536,18538):
            add(line,0x8f9)
        check(len(rows)==469,'Incomplete inn and party ledger')
    if chervil_route:
        add(18644,0x902,0xbc5,0xbc6)
        check(len(rows)==470,'Incomplete cage replies')
    if sorrel_route:
        from . import chervil_scene
        for line in chervil_scene.PAGES:
            add(line,0x481)
        check(len(rows)==478,'Incomplete Loanne conversation')
    if cumin_route:
        from . import chervil_julian,pidona_home
        for line in chervil_julian.PAGES:
            add(line,0x491 if line==50639 else 0x48c)
        for line in pidona_home.PAGES:
            add(line,0x533 if line==65700 else 0x532)
        check(len(rows)==484,'Incomplete pub or doorman ledger')
    return rows


def spans(folder,digest,*,direct=False):
    d=folder/('selector' if direct else 'safety/routing/selector')
    check((d/'sha256.txt').read_text().strip()==digest,'Wrong directory trace')
    result=[]
    for row in (d/'lookups.tsv').read_text().splitlines():
        n,bank,start,end,valid=[int(s,16) for s in row.split()]
        check(n==len(result) and valid==1,'Missing event')
        result.append((bank*65536+start,bank*65536+end))
    check(len(result)==3072,'Incomplete directory')
    return result


def visits(folder,extra,digest,slots,throne=False,*,field=None,katarina=None,strict=False,town=(),thomas=None,guest=None,ellen_walk=None):
    # Membership uses the current script address. The event register can
    # retain the most recent callee after the interpreter has returned.
    from bisect import bisect_right
    records=defaultdict(dict)
    routes=defaultdict(list)
    for hero in EXTRA:
        routes[hero].append((extra/hero/'opening.tsv',2))
    if katarina is not None:
        routes['katarina'].append((katarina,5))
    for path in town:
        check((path.parent.name=='cold' and path.parent.parent.name in ('pub','second'))
              or path==folder.parent/'ferry/edit/pidona/field.tsv'
              or path in {folder.parent/k/'field.tsv' for k in ('party/cold','inn/cold','port/0','street/edit','clue/edit/cold','rooms/edit/cold')},
              'Assisted Myules trace')
        routes['katarina'].append((path,5))
    for hero in ('julian','ellen','sarah','monika'):
        routes[hero].append((folder/hero/'dialogue.tsv',2))
    routes['thomas'].append((folder/'thomas/trial/trace.tsv',5))
    if thomas is not None:
        routes['thomas'].append((thomas,5))
    if guest is not None:
        from . import sage,sage_guest,dill,fennel,marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin
        trace=guest.relative_to(folder.parent).as_posix()
        expected=('guest/walk/field.tsv',sage_guest.WALK) if digest in (sage.SHA,dill.SHA,fennel.SHA,marjoram.SHA,oregano.SHA,parsley.SHA,rosemary.SHA,tarragon.SHA,coriander.SHA,chervil.SHA,sorrel.SHA,cumin.SHA) else (
            'castle/trial/field.tsv','51b2390716ad8e7548f1bdb9c5785f36702c2ce924303548dd9a98667e90ef70')
        check((trace,r.sha(guest.read_bytes()))==expected,
              'Expected the controller visit to the Castle Leonid guest room')
        routes['thomas'].append((guest,5))
    routes['khalid'].extend([(folder/'trial/trace.tsv',5),
        (field or folder/('throne/trial/field.tsv' if throne else 'reunion/trial/field.tsv'),5)])
    if ellen_walk is not None:
        from . import sorrel
        check(digest==sorrel.SHA and ellen_walk==sorrel.ROOT/'loanne/trial/walk/field.tsv'
              and r.sha(ellen_walk.read_bytes())==sorrel.WALK,'Unknown or assisted Ellen approach')
        routes['khalid'].append((ellen_walk,5))
    from . import cumin
    split=[]
    if digest==cumin.SHA:
        check(strict and folder==cumin.FINAL/'routes','Different Cumin story recording')
        for hero,path,pin in [('khalid','julian/trial/walk',cumin.WALK),('katarina','home/trial/ordinary',cumin.DOOR)]:
            source=cumin.ROOT/path/'field.tsv'
            check(r.sha(source.read_bytes())==pin,'Unknown or assisted Cumin visit')
            routes[hero].append((source,5))
        # Event 532 keeps its native entry and jumps to the new speaker.
        split.append((0x53425b,0x534340,0x532))
    check(set(routes)==set(r.ROUTES),'Wrong opening set')
    intervals=sorted(split+[(lo,hi,n)for n,(lo,hi) in enumerate(slots)if lo<hi])
    starts=[lo for lo,_,_ in intervals]
    # Reject overlapping ranges rather than mislabel a shared script.
    check(all(a[1]<=b[0]for a,b in zip(intervals,intervals[1:])),'Shared event intervals')
    counts={}
    for hero,sources in routes.items():
        total=0
        for path,col in sources:
            check((path.parent/'sha256.txt').read_text().strip()==digest,'Mixed route images')
            prior=None
            for line in path.read_text().splitlines():
                fields=line.split()
                frame,pc=int(fields[0]),int(fields[col],16)
                check(prior is None or frame==prior+1,'Discontinuous '+hero+' trace')
                prior=frame
                # The full controller movie includes power-on RAM before
                # the field interpreter is initialized.
                if pc==0 or ((path in (katarina,thomas) or path in town or split and hero=='katarina') and frame<1000):
                    continue
                if strict:
                    # An exclusive limit can also be the first byte of a
                    # different event. The old script is still returning.
                    end_col=4 if path.name=='opening.tsv' else col+1
                    check(len(fields)>end_col,'Missing interpreter limit')
                    if pc&0xffff==int(fields[end_col],16):
                        continue
                j=bisect_right(starts,pc)-1
                if j<0 or pc>=intervals[j][1]:
                    continue
                n=intervals[j][2]
                records[n].setdefault(hero,frame)
                total+=1
        counts[hero]=sum(hero in info for info in records.values())
        check(counts[hero] and total,'Missing opening '+hero)
    return records,counts


def assemble(folder,extra,digest,base,*,throne=False,audience=False,palace=None):
    check(r.sha((folder/'test.sfc').read_bytes())==digest,'Wrong story cartridge')
    if palace is not None:
        check(audience in ('promise','resolve','gate','myules','redwood','sequoia','cinnamon','nutmeg','clove','anise','saffron','basil','thyme','sage','dill','fennel','marjoram','oregano','parsley','rosemary','tarragon','coriander','chervil','sorrel','cumin') and r.sha((palace/'test.sfc').read_bytes())==digest,
              'Unexpected palace extension')
    slots=spans(palace or folder,digest,direct=audience)
    routes=folder/'routes' if audience else folder
    field=(palace or folder)/'trial/field.tsv' if audience else None
    kat=palace/'Katarina-trial/field.tsv' if palace is not None else None
    town=()
    if audience=='myules':
        check(kat is not None,'Missing palace route')
        town=tuple(folder/'town'/route/'cold/field.tsv' for route in ('pub','second'))
    if audience in ('sequoia','cinnamon','nutmeg','clove','anise','saffron','basil','thyme','sage','dill','fennel','marjoram','oregano','parsley','rosemary','tarragon','coriander','chervil','sorrel','cumin'):
        check(kat is not None,'Missing palace route')
        town=tuple(folder/key/'field.tsv' for key in ('town/pub/cold','port/0','party/cold','inn/cold'))
        if audience in ('nutmeg','clove','anise','saffron','basil','thyme','sage','dill','fennel','marjoram','oregano','parsley','rosemary','tarragon','coriander','chervil','sorrel','cumin'):
            town+=tuple(folder/key/'field.tsv' for key in ('clue/edit/cold','rooms/edit/cold'))
        elif audience=='cinnamon':
            town+=(folder/'street/edit/field.tsv',)
        check(all(p.read_text().startswith('0 ') for p in town),'Missing town power-on')
    if audience=='redwood':
        check(kat is not None,'Missing palace route')
        town=(folder/'town/pub/cold/field.tsv',folder/'ferry/edit/pidona/field.tsv')
        check(town[1].read_text().startswith('0 '),'Missing ferry power-on')
    thomas=None
    if audience in ('sage','dill','fennel','marjoram','oregano','parsley','rosemary','tarragon','coriander','chervil','sorrel','cumin'):
        from . import sage,dill,fennel,marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin
        thomas=folder/'route/field.tsv'
        versions={m.__name__.split('.')[-1]:m for m in
                  (sage,dill,fennel,marjoram,oregano,parsley,rosemary,tarragon,coriander,chervil,sorrel,cumin)}
        if audience=='cumin':
            thomas=cumin.ROOT/'home/thomas/field.tsv'
        trace=versions[audience].TRACE if audience in ('cumin','sorrel','chervil','coriander','tarragon') else (
            sage.t.TUNED_TRACE if audience in ('sage','dill') else fennel.mastery.TRACE)
        check(digest==versions[audience].SHA and (thomas.parent/'sha256.txt').read_text()==digest
              and r.sha(thomas.read_bytes())==trace,'Wrong Thomas journey')
    elif audience=='thyme':
        from . import thyme
        thomas=folder/'route/field.tsv'
        check(digest==thyme.digest(folder) and (thomas.parent/'sha256.txt').read_text()==digest
              and r.sha(thomas.read_bytes())==(thyme.TUNED_TRACE if folder==thyme.ALIGNED else thyme.TRACE),'Wrong Thyme journey')
    elif audience=='basil':
        from . import basil
        thomas=folder/'route/field.tsv'
        check(digest==basil.SHA and (thomas.parent/'sha256.txt').read_text()==digest
              and r.sha(thomas.read_bytes())==basil.TRACE,'Wrong Basil journey')
    if audience=='saffron':
        from . import saffron_trial as trial
        layout=next((key for key,value in trial.DIGESTS.items() if value==digest),None)
        thomas=folder/'journey/field.tsv'
        check(layout and (thomas.parent/'sha256.txt').read_text()==digest and
              r.sha(thomas.read_bytes())==trial.TRACES[layout],'Wrong Saffron playthrough')
    if audience=='anise':
        from . import anise
        check(digest==anise.SHA==anise.route_check(folder)['sha256'],'Wrong Thomas recording')
        thomas=folder/'route/test/field.tsv'
    if audience=='clove':
        from . import clove,thomas_pidona
        check(digest==clove.RESTORED==thomas_pidona.verify('snow')['image'],'Wrong Thomas playthrough')
        thomas=thomas_pidona.ROOT/'snow/field.tsv'
    seen,counts=visits(routes,extra,digest,slots,throne,field=field,katarina=kat,thomas=thomas,
                       strict=palace is not None,town=town,
                       ellen_walk=folder.parent/'loanne/trial/walk/field.tsv' if audience=='sorrel' else None,
                       guest=folder/'guest/walk/field.tsv' if audience in ('sage','dill','fennel','marjoram','oregano','parsley','rosemary','tarragon','coriander','chervil','sorrel','cumin') else
                       folder/'castle/trial/field.tsv' if audience=='thyme' else None)
    lines=ledger(base,throne,audience)
    installed=defaultdict(list)
    leads=defaultdict(list)
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        texts={n:(label,en)for n,label,en in db.execute('SELECT line,label,en FROM messages')}
        for line,events in sorted(lines.items()):
            label,en=texts[line]
            check(any(c.isalpha() for c in en),'Empty Steam text')
            for n in events:
                check(slots[n][0]<slots[n][1],'Installed text in empty slot')
                installed[n].append([line,label,en])
        for line,n in db.execute("SELECT line,event_id FROM event_review WHERE status='unique_candidate' ORDER BY line"):
            if line not in lines:
                check(0<=n<len(slots),'Unrecognized script candidate')
                leads[n].append([line,*texts[line]])
    rows=[dict(event=f'{n:03X}',start=f'{a:06X}',limit=f'{b:06X}',seen=seen.get(n,{}),
               translated=installed.get(n,[]),leads=leads.get(n,[])) for n,(a,b) in enumerate(slots)]
    measured=dict(records=len(lines),scripts=len(installed),observed=len(seen),
                  both=len(set(seen)&set(installed)),leads=sum(map(len,leads.values())),
                  nonempty=sum(a<b for a,b in slots),routes=counts)
    result=dict(sha256=digest,stats=measured,events=rows)
    if palace is not None:
        result['exclude_limits']=True
    return result


def render(result,title):
    import html
    s=result['stats']
    method=('A visit requires a script address below the interpreter’s end pointer. A return at a shared boundary is excluded.'
            if result.get('exclude_limits') else 'These historical counts use the instruction address alone. A script ending at the start of another can overstate visits.')
    if title=='Cumin':
        method+=' The Loanne recording continues through Julian. The Pidona visit uses the ordinary answer. Event 532 keeps its original entry and continues in bank 53.'
    data=json.dumps(result['events'],ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    options=''.join(f'<option value="{k}">{k.capitalize()} · {v} scripts</option>' for k,v in s['routes'].items())
    return f'''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>RS3 · {html.escape(title)} story coverage</title>
<style>
body{{background:#0d1e26;color:#edf1ed;max-width:1150px;margin:auto;padding:1.5em;font:16px/1.5 system-ui}}
h1,h2,summary,strong{{color:#f4d79e}} h1{{font:clamp(2rem,6vw,4.8rem) Georgia;margin:0}}a,small,b{{color:#92dfce}}
header,nav{{display:flex;flex-wrap:wrap;gap:1em}}header div{{flex:1;min-width:160px;padding:1em;background:#193743;border-radius:10px}}
strong{{display:block;font-size:2em}}p{{max-width:85ch}}nav{{position:sticky;top:0;padding:1em 0;background:#0d1e26}}
input,select,button{{font:inherit;border:1px solid #68918f;color:white;background:#15323c;padding:.45em;border-radius:5px}}
button,summary{{cursor:pointer}}details{{padding:.75em 0;border-bottom:1px solid #415762}}summary{{font-weight:bold}}pre{{white-space:pre-wrap;font:inherit;margin:.5em 0;padding-left:1em}}code{{overflow-wrap:anywhere}}small{{display:block;margin:.3em 0}}
</style><small>ROMANCING SAGA 3 &nbsp; / &nbsp; {html.escape(title.upper())} &nbsp; / &nbsp; PRIVATE TEST</small>
<h1>Story coverage</h1><p>Which English passages have made it into the cartridge, and where have our controller recordings taken us?</p>
<header><div><strong>{s['records']}</strong>Steam text records used</div><div><strong>{s['scripts']}</strong>scripts with English</div>
<div><strong>{s['observed']}</strong>scripts reached in these runs</div><div><strong>{s['both']}</strong>scripts in both groups</div></header>
<p>Juniper uses 152 text records including the pilot. Elm uses 180. We count each Steam record once even if two scripts share it. A record can contain multiple pages, an alternate name or part of a sentence. Pause-only records are excluded.</p>
<p>Eight openings are sampled from power-on. {method} Some calls are too brief to sample. Seeing a script does not prove we saw every line, branch or ending. Frame numbers refer to individual recordings and are not a continuous playthrough.</p>
<p>There are {s['nonempty']:,} nonempty slots in the 3,072-entry directory. Many control game logic. The {s['leads']:,} remaining unique Japanese text matches are leads for review. Other text still needs manual matching. These counts cannot measure the percentage of the game translated.</p>
<details><summary>Where the counts come from</summary><p>Text below shows the Steam source. The SFC may use live names, different wrapping or earlier edits. Screenshots and the script audits document those differences. The event list uses the actual selector output for this ROM.</p>
<a href="records.json">All recorded entries</a> · <a href="../pilot-fidelity/index.html">Pilot differences</a> · <a href="../steam-fidelity/index.html">Earlier dialogue audit</a>
<small>SHA-256 <code>{result['sha256']}</code></small></details>
<nav><select id=filter aria-label="Coverage"><option value=translated>English installed</option><option value=observed>Reached in play</option>
<option value=unseen>English without a visit</option><option value=todo>Visited without tracked English</option><option value=leads>Source leads</option><option value=all>All event slots</option></select>
<select id=hero aria-label="Protagonist"><option value="">Any protagonist</option>{options}</select>
<input id=q type=search placeholder="Event, line, word or label" aria-label="Find a record">
<button id=reset>Reset</button></nav><b id=count></b><main></main>
<script type=application/json id=data>{data}</script>'''+'''
<script>
const all=JSON.parse(document.querySelector('#data').textContent), $=s=>document.querySelector(s);
const text=(p,k,v)=>{let e=document.createElement(k);e.textContent=v;p.append(e);return e};
function render(){
 const m=$('main'), h=$('#hero').value, filter=$('#filter').value, search=$('#q').value.toLowerCase().trim();
 m.replaceChildren();let n=0, lines=new Set();
 for(const r of all){
  const seen=Object.keys(r.seen), has=r.translated.length>0;
  if(h&&!seen.includes(h))continue;
  if(!({translated:has,observed:seen.length,unseen:has&&!seen.length,todo:!has&&seen.length,leads:r.leads.length,all:true})[filter])continue;
  if(search&&!(r.event+' '+r.translated.flat().join(' ')+' '+r.leads.flat().join(' ')).toLowerCase().includes(search))continue;
  n++;r.translated.forEach(t=>lines.add(t[0]));
  let e=text(m,'details','');text(e,'summary',r.event+'  ·  '+r.translated.length+' English  ·  '+r.leads.length+' leads  ·  '+(seen.join(', ')||'No recorded visit'));
  text(e,'small',r.start===r.limit?'Empty slot':r.start+' to '+r.limit+' (exclusive)');
  if(seen.length)text(e,'p',seen.map(k=>k+' at '+r.seen[k]).join('  ·  '));
  for (const [group,title] of [[r.translated,'Installed · Steam source'],[r.leads,'Unconfirmed Japanese matches']]){
   if(group.length)text(e,'b',title);
   for (const [line,label,copy] of group)text(e,'pre',line+'  '+label+'  '+copy)
  }
  if(search)e.open=true;
 }
 $('#count').textContent=n+' event slots  ·  '+lines.size+' unique installed text records';
}
for(const id of ['#q','#hero','#filter'])$(id).oninput=render;
$('#reset').onclick=()=>{$('#q').value=$('#hero').value='';$('#filter').value='translated';render()};render();
</script></html>'''


def write(folder,extra,digest,title,*,throne=False,audience=False,base=None,palace=None):
    if base is None:
        from . import rowan_build
        base=script_progress.translated(rowan_build.build())
    result=assemble(folder,extra,digest,base,throne=throne,audience=audience,palace=palace)
    target=ROOT/title.lower()
    target.mkdir(exist_ok=True)
    page=render(result,title).replace('href="../','href="../../')
    (target/'index.html').write_text(page)
    (target/'records.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    return result['stats']
