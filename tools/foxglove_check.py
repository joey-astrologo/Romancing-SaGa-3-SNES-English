"""Compare the room, both replies and the entrance scene through the return to control."""
from . import foxglove_run as u, foxglove_help as q, latin, pidona_workshop_check as wc
from .remaster import check
from .fennel_preview import STYLE,pic

r,g,ROOT=u.r,u.g,u.ROOT
ROOM=((66819,0,16,39),(66819,1,16,39),(66835,0,16,31),(66840,0,16,31),(66847,0,32,71),
      (66505,0,40,31),(66852,0,32,71),(66863,0,120,136),(66873,0,80,111),(66879,0,96,111),
      (66637,0,80,111),(66902,0,64,104),(66910,0,16,31),(66932,0,64,71),(66932,1,64,71),
      (66949,0,16,15))


def speaker(key):
    return 1 if key in ('walk','slow')else int(key[-1])


def panels(key):
    result={u.at(key,t):v for t,v in zip(u.PAGES,ROOM)}
    if key.startswith('full'):
        result.update({147420:(66544,0,16,15),147640:(66544,1,16,15),147860:(66852,0,16,55),148740:(66637,0,40,31)})
    return dict(sorted(result.items()))


def ink(folder,key,replies):
    from PIL import Image
    for t,(n,i,x,y)in panels(key).items():
        pages=replies[n][speaker(key)]if n in (66505,66544)else replies[n]if n==66637 else g.PAGES[n]
        want={(x+a,y+16*j+b)for j,row in enumerate(pages[i])for a,b in latin.compose(row,g.f.batch.FONT)[0]}
        with Image.open(folder/f't{t}.png')as im:
            check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
            got={(i%256,i//256)for i,c in enumerate(im.convert('RGB').getdata())if c==(255,255,255)}
        check(got==want,f'Changed lettering {key} {t} line {n} {len(want-got)} missing, {len(got-want)} extra')


def record_probes(root=ROOT):
    from . import directory_trial as d
    cart=g.combined(g.a.read())
    p=g.a.petunia.a
    root.mkdir(exist_ok=True,parents=True)
    p.primula_probe.record(root,cart,p.s.event(p.s.parent()))
    d.sweep(root,cart,[],direct=True)


def probes(root=ROOT):
    from . import lotan_check
    a,p=g.a,g.a.petunia
    b=a.read()
    info=g.layer(b)
    cart=g.combined(b)
    first=p.a.s.event(p.a.s.parent())
    extra=p.s.event(p.a.read())['marks']+a.layer(p.read())['marks']+info['marks']
    report=p.a.primula_probe.verify(root,cart,first,extra=extra)
    bitmap=dict(a.p.edits(a.p.j.read(),first['marks']+extra))[a.p.TABLE]
    check(cart[a.p.TABLE:a.p.TABLE+a.p.SIZE]==bitmap and len(set(first['marks']+extra))==888,'Wrong map')
    check(r.sha(cart)==u.SHA and(root/'selector/sha256.txt').read_text()==u.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(a.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t4F\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Changed selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),marks=len(info['marks']),**report)


def route(root,key,side,rows,info):
    folder=root/key/side
    lo=int(rows[0][0])
    def step(t):
        return rows[t-lo]
    def ram(t):
        data=(folder/f'w{t}.bin').read_bytes()
        check(r.sha(data)==step(t)[13],'Changed snapshot')
        return data
    if lo:
        initial=bytearray((root/'walk'/side/f'w{u.START}.bin').read_bytes())
        for a,(old,new)in u.edits(key).items():
            check(initial[a:a+len(old)]==old,'Wrong speaker setup')
            initial[a:a+len(old)]=new
        check(r.sha(initial)==rows[0][13],'Wrong resume')
    else:
        check(step(138437)[2]=='003'and step(139633)[1]=='54D'and step(u.START)[1]=='552','Wrong approach')
        check(ram(u.START)[0xf4c4:0xf4c6]==u.h('0044'),'Changed quest state')
    full=key.startswith('full')
    voice=speaker(key)
    start=ram(146320)
    check(start[0xf4be]==voice and start[0xf319]==(6 if full else 1),'Changed party before the offer')
    def event(t,n,d):
        row=step(t)
        check(row[1]==n and row[8]==str(d),f'Wrong call {key} {t} {n} {row[:9]}')
    event(146126,'554',0)
    event(147226,'54F',1)
    if full:
        event(147230,'550',1)
    event(u.at(key,148330),'551',1)
    if not full:
        for i,k in ((148545,'B39'),(148547,'B3A'),(148554,'B3B')):
            event(u.at(key,i),k,2)
    event(u.at(key,148544 if full else 148557),'551'if full else'B3B',0)
    # All control is scripted until Gon has walked into the palace.
    back=u.at(key,149950)
    check(all(x[7]==str(int(int(x[0])<back))for x in rows[146126-lo:]),'Control handoff changed')
    check(step(back)[2:5]==['011','256','381']and rows[-1][2:5]==['011','256','240']and
          rows[-1][8:10]==['0','177']and rows[-1][11]=='2620','Changed movement or outcome')
    hand=ram(u.at(key,150060))
    check(hand[0xf319]==(6 if full else 2)and hand[0xf000:0xf002]==u.h('0303')and
          hand[0xf080:0xf082]==u.h('0101'if full else'1010')and hand[0xf482:0xf485]==u.h('200c00')
          and hand[0xf4c4:0xf4c7]==u.h('014670'),'Quest progression changed')
    if side=='base':
        helpers={x[1]for x in rows[147226-lo:u.at(key,148330)-lo]if x[8]=='2'}
        check(helpers==({'B76','BE5','BE6','BE7'}if full else{'B76','BE5'}),'Changed helper paths')
        return set()
    parts=info['parts']
    branch=parts[0x550 if full else 0x54f]
    seen={int(x[5],16)for x in rows[146126-lo:]}&set(info['marks'])
    check(seen==set(parts[0x554]['marks']+parts[0x551]['marks']+branch['paths'][voice]),'Wrong voice')
    waits=[n for _,n in parts[0x554]['pauses']]
    waits.insert(9,parts[0x551]['pauses'][0])
    waits[5:5]=([branch['pauses'][g.f.SPEAKERS.index(voice)]]if full else[])+[branch['pauses'][-1]]
    check(len(waits)==len(panels(key)),'Missing pages')
    for t,pc in zip(panels(key),waits):
        # The page is fully painted twenty ticks before A. The next opcode
        # cannot execute until the pad has been sampled on the following tick.
        check(all(int(step(i)[5],16)==pc for i in range(t,t+22))and int(step(t+22)[5],16)!=pc
              and step(t+20)[14]=='8',f'Unexpected wait at {key} {t}')
    return seen


def verify(root=ROOT,*,control=None,image=None,reference=None):
    parent=g.a.read()
    info=g.layer(parent)
    if control is None:
        control=parent
    if image is None:
        image=g.combined(parent)
        check(r.sha(image)==u.SHA,'Changed dialogue')
    check(all(image[a:a+len(raw)]==raw and control[a:a+len(raw)]==parent[a:a+len(raw)]
              for a,raw in info['edits']),'Wrong event overlay')
    replies=q.pages(parent)
    ticks=pictures=0
    seen=set()
    for key in u.ALL:
        lo,tape,shots=u.inputs(key)
        pair=[]
        for side,cart in (('base',control),('trial',image)):
            folder=root/key/side
            rows=wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            seen.update(route(root,key,side,rows,info))
            if reference:
                other=reference/key/side
                check((folder/'field.tsv').read_bytes()==(other/'field.tsv').read_bytes(),'Changed trace')
                for shot in folder.glob('t*.png'):
                    check(shot.read_bytes()==(other/shot.name).read_bytes(),'Changed picture')
            pair.append(rows)
        before,after=pair
        check(before[:146126-lo]==after[:146126-lo],'Changed earlier scene')
        wc.gameplay(before,after)
        ink(root/key/'trial',key,replies)
        ticks+=len(after)
        pictures+=len(panels(key))
    check(seen==set(info['marks'])and len(seen)==528,'Missing a dialogue variant')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=pictures,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Where is Gon?</title><style>{STYLE}</style><main>
<small>PIDONA / OLD TOWN / Snes9x</small><h1>Where is Gon?</h1>
<p>Thomas starts from power-on. Both cartridges receive the same inputs to Muse’s house, through the interruption and into the palace. Open any image at its original 256 × 224 size.</p>''']
    def show(key,t,label):
        out.append(f'<p>{label}</p><section>')
        for side,title in (('base','Before'),('trial','After')):
            out.append(pic(root,root/key/side/f't{t}.png',f'{title} · {t:,}'))
        out.append('</section>')
    show('walk',139572,'The same doorway in Old Town')
    out.append('''<h2>554 · The missing children</h2>
<p>The first alarm spans two presses. The translation preserves the Steam wording, with a fresh page for the second part. Both versions of Mitch’s answer were already in English. The question above her reply now keeps “Where’s Gon?” on one line.</p>''')
    for t,(n,i,x,y)in panels('walk').items():
        if n==66902:
            out.append('''<h2>Inside the Archfiend Palace</h2>
<p>The camera follows Gon. The narration keeps the original waits, including the last pause over the stairs.</p>''')
        label={66505:'54F · Thomas volunteers',66637:'551 · Charl joins the search'}.get(n,'554')
        show('walk',t,f'{label} · Steam {n}'+(' · continued'if i else''))
    show('walk',150155,'Control returned on tick 149,950. Charl joined Thomas and the party kept 2,620 aurums.')
    out.append('''<h2>Both offers across eight voices</h2>
<p>These comparisons resume Thomas’s checkpoint. For the alternate speakers only the voice flag changes. For the full-party branch the fixture also fills five empty member slots and changes the party count to six. No party member is displaced. These are controlled branch checks, not seven more playthroughs.</p>''')
    for i,name in enumerate(('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')):
        out.append(f'<h3>{name}</h3>')
        show('walk'if i==1 else f'room{i}',147420,'54F · Steam 66505 · '+('Controller route'if i==1 else'Assisted voice'))
        for j,t in enumerate((147420,147640)):
            show(f'full{i}',t,f'550 · Steam 66544 · Assisted full party · {j+1} of 2')
    out.append('<h2>Charl stays with Muse · assisted</h2>')
    show('full1',147860,'66852 keeps the wide window from Thomas’s second offer.')
    show('full1',148740,'66637 uses the original alternate position.')
    show('full1',150375,'Control returned on tick 150,170 with all six members.')
    return ''.join(out)+'</main></html>'
