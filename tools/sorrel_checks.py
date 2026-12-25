"""Cross-check the joined Loanne, strategy and growth recordings."""
from . import sorrel as v, sorrel_memory as memory, marjoram_checks as base
from . import tarragon_checks as prior, story_map, dill_checks, sycamore, magnolia
from .remaster import check

c,r,root,visit=v.c,v.r,v.FINAL,v.visit


def tracker():
    return story_map.write(root,root/'extra',v.SHA,'Sorrel',throne=True,audience='sorrel',palace=root/'palace')


def ellen(gallery=False):
    path=v.ROOT/'ellen'
    continuation=v.ROOT/'loanne'
    trial,original=v.read(),v.read('quiet')
    result=visit.verify(path,original,trial,reference=v.ROOT/'prior',original=v.ROOT/'prior/palace',continuation=continuation)
    check(r.sha((continuation/'trial/walk/field.tsv').read_bytes())==v.WALK,'Different pub recording')
    for d in (root/'palace/trial',path/'palace'):
        check((d/'sha256.txt').read_text().strip()==v.SHA,'Wrong palace test')
    for rel in prior.files(path/'palace'):
        check((path/'palace'/rel).read_bytes()==(root/'palace/trial'/rel).read_bytes(),'Detached pub start '+str(rel))
    if gallery:
        visit.gallery(path,result,continuation=continuation)
    return result


def strategy():
    data=v.army.verify(v.ROOT/'army',v.read())
    reference=v.army.phase.verify()
    data['reference']=reference
    return data


def matrix():
    from . import coriander_growth_probes as probes
    import json
    source=v.read('no_growth')
    control=probes.standalone(v.LAYOUT)
    proof=probes.verify(v.ROOT/'matrix',source,v.LAYOUT)
    check(proof==control,'Inconsistent guard matrix')
    for label in ('control','first','trial'):
        def states(folder):
            return json.loads((folder/(label+'.json')).read_text())['states']
        check(states(v.ROOT/'matrix')==states(probes.ROOT/v.LAYOUT),'Changed dispatch samples '+label)
    return proof


def growth(gallery=False):
    d=v.ROOT/'battle'
    record=v.growth.verify(d,v.read('no_growth'),v.read(),v.LAYOUT,write=gallery)
    v.growth.route(d,root/'route',v.SHA,v.LAYOUT)
    base.prior.old.prev.prev.route.recording(root/'route',v.SHA,base.f.t.SHOTS)
    for p in (c.FINAL/'route').iterdir():
        if p.suffix in ('.bin','.png','.json'):
            check(p.read_bytes()==(root/'route'/p.name).read_bytes(),'Different Thomas sample '+p.name)
    return dict(growth=record,journey=dict(base.journey(build=prior.p),sha256=v.SHA))


def journeys():
    # Work RAM is checked against raw and individually reconstructed frames.
    rows=memory.verify()
    fields={memory.folders(key)+'/field.tsv'for key in rows}
    check(len(fields)==19 and sum(rows.values())==87959,'Missing post-award replays')
    evidence=v.ROOT/'army/default'
    town={}
    for name in (*dill_checks.TOTALS,'routes/trial','routes/reunion'):
        a,b=c.FINAL/name,root/name
        files=prior.files(a)
        check(files==prior.files(b)and files,'Missing evidence for '+name)
        runs=pictures=frames=0
        for rel in files:
            lft,rt=(a/rel).read_bytes(),(b/rel).read_bytes()
            path=(b/rel).relative_to(root).as_posix()
            if rel.name=='field.tsv':
                check(rel.parent/'sha256.txt'in files,'Missing replay ID')
                runs+=1
                frames+=len(rt.splitlines())
            pictures+=int(rel.suffix=='.png')
            if rel.name=='sha256.txt'and lft.strip()==c.SHA.encode():
                check(rt.strip()==v.SHA.encode(),'Wrong candidate '+path)
            elif path in fields:
                check(rt==(memory.ROOT/next(k for k in rows if memory.folders(k)+'/field.tsv'==path)/'field.tsv').read_bytes(),
                      'Missing field comparison '+path)
            elif path in ('routes/reunion/trial/entry.bin','palace/trial/entry.bin','palace/trial/address.bin'):
                memory.check_state(lft,rt)
            elif path in ('palace/selector/lookups.tsv','palace/markers53/routes.bin'):
                check(rt==(root/rel).read_bytes()==(v.ROOT/'ellen'/rel).read_bytes(),'Mismatched script routes')
            elif path in ('routes/trial/battle.tsv','routes/trial/victory.png'):
                check(rt==(evidence/rel).read_bytes(),'Different victory '+path)
            elif path in ('routes/reunion/trial/battle.tsv','palace/trial/battle.tsv'):
                check(rt.splitlines()==(evidence/'battle.tsv').read_bytes().splitlines()[:-1],'Different victory trace')
            else:
                check(lft==rt,'Different recording '+path)
        if name in dill_checks.TOTALS:
            check((runs,pictures,frames)==dill_checks.TOTALS[name],'Incomplete '+name)
            town[name]=dict(runs=runs,pictures=pictures,frames=frames)
    for name in ('control','slow','ellen','julian','monika','sarah','thomas'):
        prior.unchanged('routes/'+name,build=v)
    check((root/'routes/test.sfc').read_bytes()==v.read(),'Wrong route image')
    return dict(town=town,memory=rows,routes=prior.prior.routes()['routes'],
                items=magnolia.battle_items(root,v.read(),candidate=v.SHA))


def verify(*,gallery=False):
    check(all(v.read(k)==img for k,img in v.images().items()),'Changed Sorrel image')
    info=dict(sha256=v.SHA,matrix=matrix(),army=strategy(),ellen=ellen(gallery),**growth(gallery),**journeys())
    info.update(sources=tracker(),routing=base.probes(build=v),bedroom=prior.bedroom(build=v),
                squall=prior.prior.squall(build=v),safety=sycamore.safety(root/'safety',v.read(),audience='sorrel'),
                exits=base.prior.prev.exits_on(root,v.SHA,'sorrel'),
                sarah=base.prior.old.previous.sarah(root/'keyboard/camp',v.SHA))
    for key in ('formation','guest','wallet','menus','batteries','names'):
        info['keyboard' if key=='names'else key]=getattr(base,key)(build=v)
    from . import sorrel_spell
    info.update(sorrel_spell.verify(gallery=gallery))
    return info
