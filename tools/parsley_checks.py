"""Joined rescue, Rapid Volley and downstream regression checks."""
import json
from PIL import Image
from . import parsley as p,parsley_town as town,oregano_checks as old,oregano_escape_town as walk
from . import oregano_battle_routes,story_map,sycamore,fennel_route as movie
from .remaster import check

root,r,base=p.FINAL,p.r,old.base


def tracker():
    return story_map.write(root,root/'extra',p.SHA,'Parsley',throne=True,audience='parsley',palace=root/'palace')


def rescue():
    result=p.rescue.verify(p.ROOT/'prison',p.read('combat'),p.read())
    result['inn']=walk.verify(p.ROOT/'inn',p.parent.read(),p.read())
    return result


def safety():
    return sycamore.safety(root/'safety',p.read(),audience='parsley')


def monika(a,b):
    # The bedroom replay includes the same fight as the isolated Volley test.
    reference=[]
    for side in ('control','trial'):
        src=p.ROOT/'battle'/side/'monika/state.tsv'
        reference.append({int(row[0]):row[-1]for row in (ln.split()for ln in src.read_text().splitlines())})
    hits=[]
    for tick,row in a.items():
        if row==b[tick]:
            continue
        real=tick+movie.OFFSETS['monika']
        check(row[:-1]==b[tick][:-1]and row[-1]==reference[0][real] and b[tick][-1]==reference[1][real],
              'Different Monika battle memory')
        hits.append(real)
    check(hits==list(p.volley.LIFETIME['monika']),'New battle duration')


def katarina(a,b):
    for tick,x in a.items():
        y=b[tick]
        if tick<11122:
            check(x==y,'Changed bedroom or arrest')
        elif tick<11824:
            check(x[:2]==y[:2] and x[1]=='412' and x[7:19]==y[7:19],'Changed prison state or input')
        else:
            check(x[0:2]==y[0:2] and x[4]==y[4] and x[6:19]==y[6:19] and x[5]=='FB0E28'
                  and y[5]=='53D396' and x[19]=='0E28' and y[19]=='D396','Different city walk')
            if tick==18069:
                check(x[1:5]==['496','530E28','0E28','0']and y[2:4]==['53D396','D396'],'Different inactive gate')
            else:
                check(x[2:4]==y[2:4],'Different active interpreter')


def bedroom():
    proof=old.bedroom()
    for key in proof['cases']:
        a,b=[folder/'bedroom'/key for folder in (p.parent.FINAL,root)]
        check((b/'sha256.txt').read_text().strip()==p.SHA,'Wrong bedroom recording')
        def files(d):
            return {f.name for f in d.iterdir()if f.suffix in ('.png','.json','.tsv')}
        names=files(a)
        check(names==files(b),'Different bedroom captures')
        if key.startswith('normal/'):
            hero=b.name
            before,after=[movie.read(v.parent,hero,digest=digest)for v,digest in ((a,p.parent.SHA),(b,p.SHA))]
            check(before.keys()==after.keys(),'Different bedroom length')
            (monika if hero=='monika' else katarina)(before,after)
            names.remove('field.tsv')
        if key=='normal/katarina':
            def ink(path,color):
                with Image.open(path)as img:
                    check(img.size==(256,224),'Wrong rescue size')
                    return {i for i,c in enumerate(img.convert('RGB').getdata())if c==color}
            pixels=ink(b/'t11170.png',(139,141,139))
            check(len(pixels)==644 and pixels==ink(p.ROOT/'prison/trial/katarina/t11158.png',(255,255,255)),
                  'Changed fading rescue text')
            before,after=[json.loads((folder/'core.json').read_text())for folder in (a,b)]
            for tick,pc,end in (('11170','53D043','D396'),('18070','53D396','D396')):
                before['state'][tick].update(pc=pc,end=end)
            check(before==after,'Different bedroom state')
            names-={'core.json','t11170.png'}
        for name in names:
            check((a/name).read_bytes()==(b/name).read_bytes(),'Different bedroom '+name)
    return dict(proof,sha256=p.SHA)


def verify(*,gallery=False):
    check(all(p.read(k)==v for k,v in p.images().items()),'Wrong Parsley overlays')
    result=dict(sha256=p.SHA,rescue=rescue(),town=town.verify(),volley=p.volley.parsley(write=gallery),
                bedroom=bedroom(),sources=tracker(),routing=base.probes(build=p),safety=safety(),
                exits=base.prior.prev.exits_on(root,p.SHA,'parsley'),
                sarah=base.prior.old.previous.sarah(root/'keyboard/camp',p.SHA),
                battle_routes=oregano_battle_routes.all_routes())
    for name in ('journey','formation','guest','wallet','menus','batteries','names'):
        result['keyboard' if name=='names' else name]=getattr(base,name)(build=p)
    result.update(base.spells(build=p,gallery=gallery,title='Parsley'),**base.routes(build=p))
    if gallery:
        p.rescue.gallery(p.ROOT/'prison',label='Rapid Volley')
    return result
