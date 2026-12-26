"""Read every alternate greeting and verify the ordinary Thomas bypass."""
from . import foxglove_follow_run as u, foxglove_check as parent, latin
from .fennel_preview import STYLE,pic
from .remaster import check

r,v,ROOT=u.r,u.v,u.ROOT


def record_probes(root=ROOT,*,cart=None):
    from . import directory_trial as d
    if cart is None:
        cart=v.build(v.nigella.read())
    p=v.g.a.petunia.a
    root.mkdir(exist_ok=True,parents=True)
    p.primula_probe.record(root,cart,p.s.event(p.s.parent()))
    d.sweep(root,cart,[],direct=True)


def probes(root=ROOT,*,cart=None,info=None,digest=u.SHA):
    from . import lotan_check
    a=v.g.a
    p=a.petunia
    b=v.nigella.read()
    if info is None:
        info=v.event(b)
    if cart is None:
        cart=v.build(b)
    first=p.a.s.event(p.a.s.parent())
    extra=p.s.event(p.a.read())['marks']+a.layer(p.read())['marks']+v.nigella.layer(a.read())['marks']+info['marks']
    report=p.a.primula_probe.verify(root,cart,first,extra=extra)
    bitmap=dict(a.p.edits(a.p.j.read(),first['marks']+extra))[a.p.TABLE]
    check(cart[a.p.TABLE:a.p.TABLE+a.p.SIZE]==bitmap and len(set(first['marks']+extra))==1062+len(info['marks']),'Wrong map')
    check(r.sha(cart)==digest and(root/'selector/sha256.txt').read_text()==digest,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(v.nigella.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t4F\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Changed selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),marks=len(info['marks']),**report)


def panels(key,info):
    role,kind=int(key[0]),key[1:]
    name=v.cress.NAMES[v.SLOT[role]]if kind=='stock'else kind
    first=(v.title(role).replace('@',name),*v.PROMPT)
    a,b=(16,87)if role==4 else(96,103)
    text=[(96,87,first),*((a,b,page)for page in info['pages'][role]),
          *((16,87,page)for page in v.v.PAGES[66775]),(16,63,v.v.PAGES[66787][0])]
    waits=[info['question'],*info['pauses'][role],*info['ending']]
    times=[*[(n-12,n)for n in u.EXTRA[role]],(140380,140400)]
    times=[(140160,140180),*times,(140600,140620),(140820,140840),(141040,141060)]
    check(len(text)==len(waits)==len(times),'Missing invitation')
    return list(zip(text,waits,times))


def ink(folder,rows,key,info):
    from PIL import Image
    for (x,y,page),pc,(t,press)in panels(key,info):
        want={(x+a,y+16*i+b)for i,row in enumerate(page)for a,b in latin.compose(row,v.f.batch.FONT)[0]}
        with Image.open(folder/f't{t}.png')as im:
            check(im.format=='PNG'and im.size==(256,224),'Wrong image format')
            got={(i%256,i//256)for i,c in enumerate(im.convert('RGB').getdata())if c==(255,255,255)}
        check(got==want,f'Ink {key} {t}')
        check(all(int(rows[j-u.START][5],16)==pc for j in range(t,press+2))and
              int(rows[press+2-u.START][5],16)!=pc and rows[press-u.START][14]=='8','Changed wait '+str(t))


def verify(root=ROOT,*,control=None,image=None,reference=None):
    b=v.nigella.read()
    info=v.event(b)
    if control is None:
        control=b
    if image is None:
        image=v.build(b)
        check(r.sha(image)==u.SHA,'Wrong invitation candidate')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==b[p:p+len(d)]
              for p,d in info['edits']),'Changed event layer')
    ticks=pictures=0
    seen=set()
    for key in u.ALL:
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            tape,shots=u.inputs(key,en)
            rows=parent.wc.kc.read(folder,r.sha(cart),tape,shots,u.START)
            initial=(u.EVIDENCE/f'w{u.START}.bin').read_bytes()
            check(r.sha(initial)==rows[0][13],'Wrong door checkpoint')
            if reference:
                other=reference/key/side
                check((folder/'field.tsv').read_bytes()==(other/'field.tsv').read_bytes(),'Changed trace')
                for shot in folder.glob('t*.png'):
                    check(shot.read_bytes()==(other/shot.name).read_bytes(),'Changed picture')
            pair.append(rows)
        before,after=pair
        ticks+=len(after)
        parent.wc.gameplay(before,after)
        if key=='thomas':
            check(before==after and not any(x[1]=='553'for x in after),'Changed Thomas route')
            continue
        check(before[:139963-u.START]==after[:139963-u.START],'Earlier divergence')
        role=int(key[0])
        for side,rows in zip(('base','trial'),pair):
            folder=root/key/side
            w=(folder/'w139940.bin').read_bytes()
            check(r.sha(w)==rows[u.SWITCH-u.START][13]and all(w[a:a+len(data)]==data
                  for a,(old,data)in u.setup(key).items()),'Unexpected caller')
            for t,n in ((139963,'553'),(141207,'B39'),(141209,'B3A'),(141216,'B3B'),(141220,'554')):
                check(rows[t-u.START][1]==n,'Wrong entrant or party call')
            hand=(folder/'w141220.bin').read_bytes()
            check(r.sha(hand)==rows[141220-u.START][13]and hand[0xf319]==2 and
                  hand[0xf080:0xf082]==v.h('0303'),'Thomas did not join')
            end=(folder/'w145314.bin').read_bytes()
            check(end[0xf319]==3 and end[0xf100:0xf102]==v.h('1010')and end[0xf4c4:0xf4c7]==v.h('014670')
                  and rows[-1][2:5]==['011','256','240']and rows[-1][9]=='177'and rows[-1][11]=='2620'
                  and rows[145109-u.START][7]=='1'and rows[145110-u.START][7]=='0','Wrong rescue handoff')
        hit={int(x[5],16)for x in after}&set(info['marks'])
        shared=set(info['marks'])-set().union(*info['paths'].values(),*info['names'].values())
        check(hit==shared|set(info['paths'][role])|set(info['names'][role if role in (2,7)else 0]),'Wrong voice')
        seen.update(hit)
        ink(root/key/'trial',after,key,info)
        pictures+=len(panels(key,info))
    check(len(seen)==len(info['marks'])==256,'Missing visitor text')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=pictures,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Visitors at Muse’s house</title><style>{STYLE}</style><main>
<small>PIDONA / OLD TOWN / Snes9x</small><h1>Visitors at Muse’s house</h1>
<p>Thomas’s original route skips this conversation. Here a checkpoint outside the house supplies the same walk to the door, then a fixture switches the lead, name and story flags. The field sprite still looks like Thomas. These are assisted dialogue checks.</p>''']
    def show(key,t,label,trialonly=False):
        out.append(f'<p>{label}</p><section>')
        for side,title in (('base','Before'),('trial','After')):
            if trialonly and side=='base':
                continue
            out.append(pic(root,root/key/side/f't{t}.png',f'{title} · {t:,}'))
        out.append('</section>')
    for role in v.ROLES:
        name=v.cress.NAMES[v.SLOT[role]]
        key=str(role)+'stock'
        out.append(f'<h2>{name}</h2>')
        show(key,140160,'66671 · The question')
        for i,t in enumerate(u.EXTRA[role]):
            show(key,t-12,f'66722 · Extra English page {i+1}',True)
        show(key,140380,'66722 · Last page before the same A press')
    out.append('<h2>Thomas and Muse reply</h2>')
    for t,label in ((140600,'66775 · Reassurance'),(140820,'66775 · A story for Muse'),
                    (141040,'66787 · Invitation'),(141700,'554 · The children interrupt'),
                    (145315,'Archfiend Palace · Thomas and Charl have both joined')):
        show('0stock',t,label)
    out.append('<h2>Edited names</h2><p>These use a one-letter and an eight-letter typed name in the three forms of address.</p>')
    for key in u.ALL[8:]:
        show(key,140160,v.cress.NAMES[v.SLOT[int(key[0])]]+' · '+key[1:])
    return ''.join(out)+'</main></html>'
