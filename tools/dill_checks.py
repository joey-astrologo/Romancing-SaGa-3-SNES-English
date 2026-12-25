"""Verify the combined Dill cartridge against Sage and independent controls."""
from itertools import groupby
from unittest.mock import patch
from . import dill as d,dill_weather,dill_spells,sage_checks as previous
from .remaster import check

s,r,t,root=d.s,d.r,d.t,d.FINAL
prev=previous.prev
seq=prev.seq
COLD={'town/pub':'cold','inn':'cold','party':'cold','port':'0','clue':'edit/cold',
      'rooms':'edit/cold','palace':'Katarina-trial'}
TOTALS={'town/pub':(29,45,34288),'inn':(6,26,24135),'party':(5,24,27398),
        'port':(16,70,50800),'funds':(16,80,28160),'clue':(4,46,51329),
        'rooms':(9,34,43096),'palace':(10,88,45299)}


def journey():
    old,new=s.FINAL/'route',root/'route'
    prev.prev.route.recording(new,d.SHA,t.SHOTS)
    check(r.sha((new/'field.tsv').read_bytes())==t.TUNED_TRACE,'Thomas route changed')
    for key in ('field.tsv','core.json',*(f't{i}.png' for i in t.SHOTS),*(f'w{i}.bin'for i in t.b.road.RAM)):
        check((old/key).read_bytes()==(new/key).read_bytes(),'Different Thomas replay '+key)
    return dict(previous.journey(),sha256=d.SHA)


def tracker():
    from . import story_map
    return story_map.write(root,root/'extra',d.SHA,'Dill',throne=True,audience='dill',palace=root/'palace')


def probes():
    from . import throne_promise as probe
    before=probe.x.markers
    base=seq.redwood.h.myules.first.SOURCE.read_bytes()
    info=d.scenes(base)
    def markers(image):
        low=before(image)
        b=t.b
        banks=[(b.s.castle.VISIT,b.s.castle.MASK,384),(b.sinon.START,0x5d3210,288),
               (d.layout.START,d.layout.MASK,d.layout.SIZE)]
        high=[start+i*8+j for start,mask,size in banks for i,v in enumerate(image[mask:mask+size])
              for j in range(8) if v&(1<<j)]
        check(len(low)==3252 and len(high)==1243,'Incomplete bitmap')
        return sorted(low+high)
    with patch.object(probe.x,'markers',markers),patch.object(probe,'compile_event',return_value=info):
        return [probe.verify_probes(folder,base,d.read()) for folder in (root,root/'palace')]


def opening(a,b):
    rows=[x.splitlines(keepends=True)for x in (a,b)]
    check([r.sha(b''.join(v[:9401])) for v in rows]==[
        '12b37da303af7feb1229f438b23574c3699731bfa79f6f765c8d927de52ce9b0',
        'ca5d04a58d617c18002d4bddb5e22cd265425b2aa171f447d4a13ad76303e299'] and
          rows[0][9401:]==rows[1][9401:],'Changed cold replay')
    paths=[[step for step,_ in groupby(row.split()[3:5] for row in v[:9401])]for v in rows]
    check(paths[0]==paths[1],'Different walking path')
    for tick,(x,y)in enumerate(zip(*rows)):
        if x==y:
            continue
        u,v=x.split(),y.split()
        check(len(u)==len(v)==15 and u[:3]+u[7:8]+u[10:12]+u[13:14]==v[:3]+v[7:8]+v[10:12]+v[13:14],
              'Different event, party, map or RNG')
        if u[14]!=v[14]:
            check(2609<=tick<2673 and v[14]==str(d.storm.button(tick)).encode(),'Unknown storm input')


def town():
    def files(folder):
        return {p.relative_to(folder)for p in folder.rglob('*')
                if p.suffix in ('.tsv','.bin','.z','.png','.json') or p.name=='sha256.txt'}
    report={}
    for key,counts in TOTALS.items():
        a,b=[p/key for p in (s.FINAL,root)]
        before,after=files(a),files(b)
        check(before==after,'Different recordings '+key)
        fields=[p for p in after if p.name=='field.tsv']
        actual=(len(fields),sum(p.suffix=='.png'for p in after),
                sum(len((b/p).read_bytes().splitlines())for p in fields))
        check(actual==counts and all(p.parent/'sha256.txt' in after for p in fields),'Incomplete '+key)
        for p in after:
            left,right=(a/p).read_bytes(),(b/p).read_bytes()
            if p.name=='sha256.txt':
                check(left.decode().strip()==s.SHA and right.decode().strip()==d.SHA,'Wrong town image')
            elif key in COLD and p.as_posix()==COLD[key]+'/field.tsv':
                opening(left,right)
            elif key=='palace' and p.as_posix()in ('selector/lookups.tsv','markers53/routes.bin',
                      'trial/strike.png','trial/boss.z','trial/field.tsv','trial/boss.tsv'):
                continue # Checked independently by probes and the matched combat pair.
            else:
                check(left==right,'Unexpected change '+key+'/'+str(p))
        report[key]=dict(runs=actual[0],pictures=actual[1],frames=actual[2])
    return report


def battle():
    control,image=d.read('no_battle'),d.read()
    proof=d.battle.verify(root/'combat',control,image)
    d.battle.palace(root,root/'combat',control,image,proof=proof)
    return proof


def campaign():
    from . import magnolia,beech
    image=d.read()
    result=magnolia.campaign_results(root,image,candidate=d.SHA)
    result['menus']=seq.panels(root,image,candidate=d.SHA)
    result['keyboard']=beech.camp(root/'keyboard',image,candidate=d.SHA)
    return result


def formation():
    from . import sequoia_formations
    repeat=root/'repeat/formation/n6/trial'
    return sequoia_formations.verify(root/'formation',d.read(),compact=True,thyme=True,
                                      repeat_n6=repeat if repeat.exists() else None)


def wallet():
    def beam(pair,old,new):
        isolated=d.ROOT/'isolated/after'
        image=d.storm.build(s.read(),full=True,wide=True)
        check((isolated/'image.sha256').read_text().strip()==r.sha(image) and
              r.sha(image)=='c551799da46098d9dfa5a0cb74137f4bd9d69bd92eccc09880fc5b12bd05594a',
              'Unrecognized isolated storm')
        for file in ('beam.tsv','cost.tsv','trace.tsv'):
            check((isolated/file).read_bytes()==(pair[1]/file).read_bytes(),'Different isolated '+file)
        earlier=(s.FINAL/'after/beam.tsv').read_text().splitlines()
        check(len(earlier)==len(new)==6268,'Missing earlier Funds captures')
        shifts=[]
        for ref,a,b in zip(old,earlier,new):
            t,line,h,value=map(int,a.split())
            tick,scan,clock,v=map(int,b)
            check(ref[:2]+ref[3:]==[str(t),str(line),str(value)] and (t,value)==(tick,v)
                  and (225<=scan<=261 and 225<=line<=261 or (line,h)==(scan,clock)),'Different Funds frame or visible change')
            if line!=scan:
                shifts.append((scan-line)*1364+clock-h)
        check(len(shifts)==149 and max(map(abs,shifts))<=708,'Different vertical blank shifts')
    return prev.funds_on(root,d.read(),d.SHA,beam_check=beam)


def verify():
    from . import sycamore,saffron_imports
    copies=d.images()
    check(all(d.read(k)==v for k,v in copies.items()),'Dill controls changed')
    image=d.read()
    result=dict(sha256=d.SHA,journey=journey(),town=town(),routing=probes(),sources=tracker(),
                guest=previous.sage_guest.verify(root/'guest',image,s.bedroom.event(s.battle.parent())),
                storm=dill_weather.verify(root/'storm'),mikhail=d.guard.verify(root/'mikhail',image),
                battle=battle(),vendor=d.menu.verify(root/'vendor',d.read('no_menu'),image))
    result.update(wallet=wallet(),exits=prev.exits_on(root,d.SHA,'dill'),
                  sarah=previous.sarah(root/'keyboard/camp',d.SHA),
                  formation=formation())
    result.update(campaign())
    result.update(dill_spells.verify())
    result.update(safety=sycamore.safety(root/'safety',image,audience='dill'),
                  batteries=saffron_imports.verify(root,d.SHA))
    return result
