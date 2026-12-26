"""Confirm only the visible portions transfer to the relocated scripts."""
import json
from . import hibiscus_gates as g, hibiscus_gates_probe as cpu, hibiscus_products_check as products
from . import hibiscus_threats_check as crises, marigold_council, lotan_check, quince_check
from .remaster import check

r,p,ROOT=g.r,products.p,g.ROOT


def crisis_cases():
    run=g.threats.run
    for name,c in run.cases():
        yield 'trial/'+name,*run.plan(c,True)
    for name,c,tick,n in run.taps():
        yield 'boundary/trial/'+name,*run.tap_plan(c,tick,n)


def crisis(root,info,digest):
    total=0
    screens=0
    shifts={}
    for name,tape,shots in crisis_cases():
        old,new=crises.ROOT/name,root/name
        a,b=[p.panel.trace(folder,s,tape,shots)for folder,s in ((old,g.threats.SHA),(new,digest))]
        for t,ram in b[1].items():
            check(a[1][t][0xf000:0xfb00]==ram[0xf000:0xfb00],'Changed crisis result')
        for x,y in zip(a[0],b[0]):
            check(x[:5]+x[7:13]+x[14:]==y[:5]+y[7:13]+y[14:],'Different crisis state '+name+' '+x[0])
            if x[5:7]!=y[5:7]:
                n=int(x[1],16)
                check(n in info['rows'],'Wrong dormant cursor '+name)
                lo,hi=info['redirected'][n]
                at,end,_,_,_,depth,deep=info['rows'][n]
                offset=int(x[5],16)-lo
                check(int(y[8])in (depth,deep) and 0<=offset<=g.OFFSETS[n]and
                      x[6]==f'{hi&65535:04X}' and y[6]==f'{end:04X}'and
                      int(y[5],16)==0xfc0000+at-1-g.OFFSETS[n]+offset,'Unexpected transfer')
                shifts[n]=shifts.get(n,0)+1
        for tick in [*shots,len(tape)]:
            key=f't{tick}.png'
            check((old/key).read_bytes()==(new/key).read_bytes(),'Changed crisis pixels '+name+' '+key)
        total+=len(a[0])
        screens+=len(shots)+1
    return dict(frames=total,screens=screens,native=shifts)


def routes(root,cart,info):
    origin=g.s.FINAL/'safety/routing/selector'
    want=(origin/'lookups.tsv').read_text().splitlines()
    check((origin/'sha256.txt').read_text().strip()==g.PARENT and
          (root/'selector/sha256.txt').read_text().strip()==g.SHA,'Changed selector cartridges')
    for n,(lo,hi)in info['events'].items():
        want[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    got=(root/'selector/lookups.tsv').read_text().splitlines()
    check(want==got,'Wrong selector response')
    lotan_check.selector(got)
    marks=g.products.d.redbud.verify_markers(cart,[*g.s.fields(),info])
    return dict(bank=quince_check.probes(root/'bank',g.SHA,marks,kitchen=True),
                gates=cpu.verify(root/'guard',cart,info),selectors=len(got))


def purchases(root,cart,digest):
    check(r.sha(cart)==digest,'Wrong purchase image')
    n=frames=screens=0
    for name,case in products.dev.cases():
        tape,shots=products.dev.run.plan(case)
        old,new=[k/'trial'/name for k in (g.s.FINAL/'development',root)]
        p.panel.trace(new,digest,tape,shots)
        p.panel.trace(old,g.PARENT,tape,shots)
        for f in ('core.json','field.tsv',*[f't{v}.png'for v in [*shots,len(tape)]]):
            check((old/f).read_bytes()==(new/f).read_bytes(),'Changed inactive '+name+' '+f)
        frames+=len(tape)-g.products.run.t.SEAT
        screens+=len(shots)+1
        n+=1
    return dict(visits=n,frames=frames,screens=screens)


def verify(root=ROOT):
    a=g.s.read()
    image=g.read(root)
    info=g.event(a)
    check(g.q.yew.join(a,a,info['edits'])==image,'Changed government patch')
    native=sorted((*g.CALLERS,*(0x3c0000+row[0]-1 for row in info['rows'].values())))
    check(list(g.native_calls(image))==native,'Wrong native 4F5C callers')
    data=products.visits(root/'products',g.PARENT,g.SHA)
    return dict(parent=g.PARENT,trial=g.SHA,records=g.RECORDS,events=info['events'],
                redirected=info['redirected'],markers=len(info['marks']),fallback=info['fallback'],
                routing=routes(root,image,info),outpost=marigold_council.verify(root/'fight',image),
                purchases=purchases(root/'development',image,g.SHA),products=data,
                crisis=crisis(root/'crisis',info,g.SHA))


def joined(root,cart,digest,*,reference=ROOT,development=True,bedroom=False):
    check(r.sha(cart)==digest,'Different combined image')
    info=g.event(g.s.read())
    for at,raw in info['edits']:
        if bedroom and at<=info['fallback']<at+len(raw):
            from . import hibiscus_shadow
            pos=info['fallback']-at
            check(info['fallback']==hibiscus_shadow.HOOK and raw[pos:]==g.h('5c8c1cc0'),'Changed chain end')
            extension=hibiscus_shadow.event(hibiscus_shadow.j.read())
            extra=dict(extension['edits'])
            check(cart[hibiscus_shadow.CODE:extension['fallback']+4]==extra[hibiscus_shadow.CODE],
                  'Wrong bedroom guard')
            raw=raw[:pos]+extra[hibiscus_shadow.HOOK]
        check(cart[at:at+len(raw)]==raw,'Changed government byte '+hex(at))
    jobs=[('crisis/'+name,tape,shots)for name,tape,shots in crisis_cases()]
    jobs.extend(('products/trial/'+name,*g.products.run.plan(c))for name,c in g.products.run.cases())
    jobs.extend(('products/boundary/trial/'+name,tape,shots)for name,_,tape,shots in g.products.run.boundaries())
    for name,tape,shots in jobs:
        p.panel.trace(root/name,digest,tape,shots)
        p.panel.trace(reference/name,g.SHA,tape,shots)
        for f in ('field.tsv','core.json',*[f't{tick}.png'for tick in [*shots,len(tape)]]):
            check((root/name/f).read_bytes()==(reference/name/f).read_bytes(),'Different joined '+name+' '+f)
    data=dict(parent=g.SHA,trial=digest,visits=len(jobs),records=g.RECORDS)
    if development:
        data['purchases']=purchases(root/'development',cart,digest)
    return data


def gallery(data,root=ROOT):
    from .fennel_preview import header,pic
    check(data['trial']==g.SHA,'Different gallery')
    products.gallery(root/'products',data['products'])
    lines=[header('After the vote','ASSISTED THRONE CHECKS').replace('FENNEL','LOANNE'),
      '''<p>At the throne, checking for possible crises used to change the outpost battle
      even if the player saw no warning. The new version keeps the original checks until
      an actual message opens.</p>
      <nav><a href="products/index.html">All 41 orders and two exceptional products</a>
      <a href="results.json">Timings and comparisons</a></nav>
      <h2>Outpost battle</h2><p>The same controller tape on all three cartridges.
      The guarded trial follows the original battle to the throne through 15,700 matching
      frames. The earlier attempt reached the return message 533 frames early.</p>''']
    for tick in (138479,140713,152000):
        lines.append(f'<h3>Frame {tick:,}</h3><section>'+''.join(
            pic(root,path/f't{tick}.png',title)for path,title in
            ((g.s.m.ROOT/'play/old','Original'),(g.s.m.ROOT/'play/new','Held'),
             (root/'fight','Guarded')) )+'</section>')
    lines.append('''<h2>Five reports and the tax warning</h2>
      <p>The reference is the Japanese event on Verbena. Both tapes visit the same
      scene. Paid offers use an assisted lottery outcome. The manual bandit warning has
      a separate advance in the English tape.</p>''')
    for name,tick,label in [('bune',136630,'Mt. Taftan'),('mercenaries-8',138012,'Mercenaries'),
                            ('edwin-8',136890,'Edwin'),('bandits-8',136630,'Bandits'),
                            ('abyss-8',137232,'The Abyss'),('social',137150,'Tax refusal')]:
        def shot(where,title):
            return pic(root,where/name/f't{tick}.png',title)
        lines.append(f'<h3>{label}</h3><section>'+shot(crises.ROOT/'control','Reference')+
                     shot(root/'crisis/trial','Guarded')+'</section>')
    lines.append('</main></html>')
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(lines))
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
