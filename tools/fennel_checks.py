"""Recheck the complete Fennel candidate and compare it with Dill."""
from itertools import groupby
from unittest.mock import patch
import zlib
from . import dill_checks as old, fennel as f, fennel_route as room, fennel_input
from .remaster import check

r,d,t,root=f.r,f.d,f.t,f.FINAL
prev,seq=old.prev,old.seq


def monika(folder):
    if folder.name=='WWWWWWWW':
        from . import fennel_wide
        return fennel_wide.verify(folder)
    offset=600
    first=590+offset
    before=d.FINAL/folder.relative_to(root)
    check((folder/'sha256.txt').read_text().strip()==f.SHA and
          (before/'sha256.txt').read_text().strip()==d.SHA,'Wrong Monika recordings')
    old.dill_weather.monika(before)
    left,right=[zlib.decompress((p/'states.z').read_bytes()) for p in (before,folder)]
    check(len(left)==len(right)==(37000-first)*1283,'Incomplete Monika states')
    buttons=fennel_input.presses(f.read(),'monika',offset)
    for at in range(0,len(left),1283):
        tick=at//1283+first
        key=buttons.get(tick,left[at+1282])
        check(left[at:at+1282]==right[at:at+1282] and right[at+1282]==(255 if key is None else key),
              f'Monika gameplay changed at {tick}')
    files={'trace.tsv','states.z'}
    if folder.name=='monika':
        files.add('dialogue.tsv')
    for file in files-{'states.z'}:
        x,y=[(p/file).read_bytes().splitlines()for p in (before,folder)]
        check(len(x)==len(y)==37000-first,'Short campaign log')
        if file=='trace.tsv':
            def path(records):
                return [k for k,g in groupby(row.split()[1:5] for row in records)]
            check(path(x)==path(y),'Changed Monika path')
        for tick,(a,b)in enumerate(zip(x,y),first):
            if a==b:
                continue
            aa,bb=a.split(),b.split()
            columns={k for k,(u,v)in enumerate(zip(aa,bb)) if u!=v}
            check(len(aa)==len(bb) and aa[0]==bb[0]==str(tick).encode() and 4103<=tick-offset<=10990
                  and (columns<={2,3,4} if file=='dialogue.tsv' else columns<={3,4,5,6,10,11})
                  and (tick-offset<6434 or columns=={10}),'Unexpected Monika field')
    return files


def reunion(folder):
    check(folder==root,'Unexpected reunion path')
    d.battle.reunion(d.FINAL)
    before,after=[p/'routes/reunion/trial'for p in (d.FINAL,root)]
    check((after/'sha256.txt').read_text().strip()==f.SHA and
          (after/'field.tsv').read_bytes()==(before/'field.tsv').read_bytes(),'Changed reunion')


def probes():
    from . import throne_promise as probe
    before=probe.x.markers
    base=seq.redwood.h.myules.first.SOURCE.read_bytes()
    info=f.scenes(base)
    def markers(image):
        low=before(image)
        b=t.b
        banks=[(b.s.castle.VISIT,b.s.castle.MASK,384),(b.sinon.START,0x5d3210,288),
               (d.layout.START,d.layout.MASK,d.layout.SIZE),
               (f.palace.START,0x67a600,(f.palace.END-f.palace.START)//8)]
        high=[start+i*8+j for start,mask,size in banks for i,v in enumerate(image[mask:mask+size])
              for j in range(8) if v&(1<<j)]
        check(len(low)==3252 and len(high)==1571,'Incomplete bitmap')
        return sorted(low+high)
    with patch.object(probe.x,'markers',markers),patch.object(probe,'compile_event',return_value=info):
        return [probe.verify_probes(folder,base,f.read()) for folder in (root,root/'palace')]


def tracker():
    from . import story_map
    return story_map.write(root,root/'extra',f.SHA,'Fennel',throne=True,audience='fennel',palace=root/'palace')


def bedroom():
    room.verify()
    return room.verify_trial(root/'bedroom',f.read(),f.palace.event(d.read()),f.palace.PAGES)


def combat():
    full,rows,story=f.read(),f.read('no_mastery'),f.read('story')
    panels=f.rows.verify(root/'rows',story,rows)
    mastery=f.mastery.verify(root/'mastery',rows,full)
    cross=f.mastery.campaign(root,root/'mastery',rows,full,proof=mastery)
    return dict(rows=panels,mastery=mastery,comparison=cross)


def journey():
    old.prev.prev.route.recording(root/'route',f.SHA,t.SHOTS)
    check(r.sha((root/'route/field.tsv').read_bytes())==f.mastery.TRACE,'Changed Thomas trace')
    return dict(old.journey(),sha256=f.SHA)


def formation():
    from . import sequoia_formations
    return sequoia_formations.verify(root/'formation',f.read(),compact=True,thyme=True)


def routes():
    from . import magnolia
    return magnolia.campaign_results(root,f.read(),candidate=f.SHA)


def names():
    from . import beech
    return beech.camp(root/'keyboard',f.read(),candidate=f.SHA)


def menus():
    return seq.panels(root,f.read(),candidate=f.SHA)


def safety():
    from . import sycamore
    return sycamore.safety(root/'safety',f.read(),audience='fennel')


def spells():
    from . import fennel_spells
    evidence=fennel_spells.verify()
    return dict(spells=evidence['summary'],margins=old.dill_spells.hemlock_preview.margins(evidence))


def batteries():
    from . import saffron_imports
    return saffron_imports.verify(root,f.SHA)


def guest():
    return old.previous.sage_guest.verify(root/'guest',f.read(),d.s.bedroom.event(d.s.battle.parent()))


def wallet():
    from . import fennel_wallet
    return fennel_wallet.verify()


def town():
    from . import fennel_town
    return fennel_town.town()


def verify():
    from . import fennel_town
    check(all(f.read(k)==v for k,v in f.images().items()),'Mixed Fennel builds')
    report=dict(sha256=f.SHA,journey=journey(),town=town(),palette=fennel_town.palette(),routing=probes(),
                sources=tracker(),guest=guest(),bedroom=bedroom(),wallet=wallet(),formation=formation(),
                sarah=old.previous.sarah(root/'keyboard/camp',f.SHA),menus=menus(),keyboard=names(),
                exits=prev.exits_on(root,f.SHA,'fennel'),safety=safety(),batteries=batteries())
    for fn in (combat,spells,routes):
        report.update(fn())
    return report
