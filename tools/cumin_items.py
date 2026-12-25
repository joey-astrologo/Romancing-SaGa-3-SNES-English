"""Check the relocated target reader on the eight battle item routes."""
from concurrent.futures import ThreadPoolExecutor
from . import cumin as c,magnolia
from .remaster import check

cy=magnolia.s.h.h.larch.yew.items.cypress
ROOT=c.ROOT/'item-replay'


def capture():
    cart=c.read()
    ROOT.mkdir()
    (ROOT/'test.sfc').write_bytes(cart)
    with ThreadPoolExecutor(4)as pool:
        jobs={case:pool.submit(cy.join.skills.creation_cedar.capture,ROOT/case,cart,i,driver=script)
              for case,i,script,_ in cy.battles()}
        for case,job in jobs.items():
            job.result()
            print(case,'ok',flush=True)


def clocks(case,old,new,raw):
    check(len(old)==len(new),'Changed item draw count')
    entries=[]
    dust=False
    for first,second in zip(old,new):
        if first==second:
            continue
        frame,pc,tick=first.split()
        now,site,clock=second.split()
        check((now,site)==(frame,pc),'Moved item draw')
        if pc=='FEAADA':
            check(int(clock)==int(tick)-8,'Changed entry timing')
            entries.append(f'{frame} ED6070 {clock}')
        else:
            check(case=='dust' and not dust and first=='10084 FEB585 3603734278' and
                  second=='10084 FEB585 3603734276','Unexpected item timing difference')
            dust=True
    check(entries==raw and entries and dust==(case=='dust'),'Missing item target call')
    return len(entries)


def verify():
    from . import marjoram_checks as prior
    report=magnolia.battle_items(ROOT,c.read(),candidate=c.SHA)
    count={}
    for case in report:
        old,new=c.v.FINAL/case,ROOT/case
        check((old/'image.sha256').read_text().strip()==c.v.SHA and
              (old/'draw.tsv').read_bytes()==(new/'draw.tsv').read_bytes(),'Unrelated item draw')
        count[case]=clocks(case,*[(p/'clocks.tsv').read_text().splitlines() for p in (old,new)],
                           (new/'target-entry.log').read_text().splitlines())
    check(count==dict(balm=1,panacea=1,depetrifier=3,quality=1,supreme=1,stone=2,dust=4,crystal=4),
          'Different target call counts')
    return dict(items=report,entries=count,menus=prior.menus(build=c),names=prior.names(build=c),
                wallet=prior.wallet(build=c),guest=prior.guest(build=c))


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--record']:
        capture()
    print(verify()['entries'])
