"""Verify the dream arrival, invitation, and Old Town dialogue on the field."""
from . import pidona_dream_run as u, pidona_story_check as prev, marigold as m
from .fennel_preview import pic,STYLE
from .remaster import check

r,g,ROOT=u.r,u.g,u.ROOT
STREET={
    'town':(68131,96,31),'refuge':(68142,16,111),'rent':(68153,64,103),
    'palace':(68162,16,135),'treasure':(68172,16,143),'neighbor':(68181,16,15)}
CHARL={'join':(2,16,140956),'decline':(1,0,140940),'full':(6,1,140706)}


def screens(key):
    if key=='walk':
        return {}
    if key=='dream':
        return {144790:[(67948,0,64,119)],145500:[(67954,0,64,135)],145805:[(67954,1,64,135)]}
    if key in CHARL:
        panels={t:[(67609,i,96,31)]for i,t in enumerate((140146,140370,140570))}
        if key!='full':
            panels[140909]=[*panels[140570],(67622,0,96,135),(67624,0,96,151)]
        return panels
    k=u.ORDER.get(key,key)
    n,x,y=STREET[k]
    if key in u.ORDER:
        n,x= (68197,16)if k=='rent'else(68211,16)
        if k=='town':
            y=15
    return {t:[(n,i,x,y)]for i,t in enumerate(u.inputs(key,True)[2][1:])}


def ink(folder,key,info):
    from PIL import Image
    for t,items in screens(key).items():
        white=(255,255,255)
        colors={white:set()}
        for n,i,x,y in items:
            c=white
            if n==67622 and key=='join':
                c=(255,8,8)
            if n==67624 and key=='decline':
                c=(255,16,16)
            colors.setdefault(c,set()).update((x+a,y+16*j+b)for j,row in enumerate(info['pages'][n][i])
                                               for a,b in prev.latin.compose(row,g.f.batch.FONT)[0])
        path=folder/f't{t}.png'
        with Image.open(path)as im:
            check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
            pixels=list(im.convert('RGB').getdata())
        for color,want in colors.items():
            got={(i%256,i//256)for i,c in enumerate(pixels)if c==color}
            check(got==want,f'Ink {path} {sorted(want^got)[:5]}')


def conditions(key,folder,rows,shots,english):
    last=rows[-1]
    def step(t):
        return rows[t-int(rows[0][0])]
    def ram(t):
        return (folder/f'w{t}.bin').read_bytes()
    w=ram(int(last[0]))
    check(last[9]=='177'and last[11]=='2620','Wrong funds or RNG')
    if key=='walk':
        check(step(138437)[2]=='003'and step(139633)[1]=='54D'and last[1]=='552','Changed approach')
        return
    if key=='dream':
        check(step(144216)[1]=='570'and step(145846)[1:6]==['B49','301','120','112','FCC8CC']
              and w[0xf319]==2 and w[0xf080:0xf082]==bytes([16,16])and w[0xf4c5]==79,'Changed dream')
        timer='4DD9F0'if english else'FB804F'
        first=144707+int(english)
        check([int(x[0])for x in rows if x[5]==timer]==list(range(first,first+132)),'Changed autoplay')
        return
    first=ram(shots[0])
    for addr,(_,new)in u.flags(key).items():
        check(first[addr]==new,'Changed setup')
    if key in CHARL:
        size,second,back=CHARL[key]
        check(step(139946)[1]=='567'and step(back-1)[7]=='1'and step(back)[7]==last[7]=='0'and
              w[0xf319]==size and w[0xf080:0xf082]==bytes([second,second])and w[0xf4c5]==0x4d,
              'Changed party or return '+key)
        return
    k=u.ORDER.get(key,key)
    n=0x574+list(STREET).index(k)
    target=0x57a if key=='rent-order'else 0x57b if key in u.ORDER else n
    _,_,tap,_,stop=u.STREET[k]
    check(last[1]==f'{target:03X}'and last[2]==('303'if k=='neighbor'else'003') and
          w[0xf4d1]==(0x30 if key in u.ORDER else 0)and w[0xf319]==1 and
          all(x[7]==str(int(tap+2<=int(x[0])<stop+6))for x in rows),'Wrong caller or wait '+key)


def verify(root=ROOT,*,control=None,image=None,reference=None):
    parent=m.read()
    info=g.event(parent)
    if control is None:
        control=parent
    if image is None:
        image=g.build(parent)
        check(r.sha(image)==u.SHA,'Wrong cartridge')
    check(all(image[a:a+len(raw)]==raw and control[a:a+len(raw)]==parent[a:a+len(raw)]
              for a,raw in info['edits']),'Wrong Dream layer')
    seen=set()
    ticks=panels=0
    for key in u.ALL:
        pair=[]
        for english,cart in ((False,control),(True,image)):
            side='trial'if english else'base'
            folder=root/key/side
            lo,data,shots=u.inputs(key,english)
            rows=prev.wc.kc.read(folder,r.sha(cart),data,shots,lo)
            conditions(key,folder,rows,shots,english)
            if key=='walk'and root==ROOT:
                check(r.sha((folder/'field.tsv').read_bytes())==prev.PREFIX,'Changed walk')
            if reference:
                prior=reference/key/side
                check((folder/'field.tsv').read_bytes()==(prior/'field.tsv').read_bytes(),'Different trace')
                for shot in folder.glob('t*.png'):
                    check(shot.read_bytes()==(prior/shot.name).read_bytes(),'Different image')
            pair.append(rows)
        before,after=pair
        prev.wc.gameplay(before,after)
        if key=='walk':
            check(before==after,'Changed cold approach')
        if key=='dream':
            limit=144216-u.s.DOOR
            check(before[:limit]==after[:limit],'Earlier bedroom changed')
            if root==ROOT:
                original=(m.FINAL/'story/enter/trial/field.tsv').read_bytes()
                check(len(original.splitlines())==145500-u.s.DOOR and
                      (root/key/'base/field.tsv').read_bytes().startswith(original),'Changed previous arrival')
        seen.update(int(x[5],16)for x in after)
        ink(root/key/'trial',key,info)
        ticks+=len(after)
        panels+=len(screens(key))
    check(seen.issuperset(info['marks'])and all(pc in seen for _,pc in info['pauses']),'Missing dialogue')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(info['marks']))


def probes(root=ROOT):
    parent=m.read()
    info=g.event(parent)
    cart=g.build(parent)
    marks=m.v.prev.verify_markers(cart,[*m.fields(),info])
    check(r.sha(cart)==u.SHA and(root/'selector/sha256.txt').read_text()==u.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(m.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Changed selector')
    prev.lotan_check.selector(lines)
    return dict(selectors=len(lines),cursors=prev.qc.probes(root/'bank',u.SHA,marks,kitchen=True),marks=len(marks))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Old Town and the dream</title><style>{STYLE}</style><main>
<small>PIDONA / OLD TOWN / PRIVATE STUDY</small>
<h1>Into the dream</h1>
<p>Each pair compares the original Japanese event and its English replacement on the same map. Select an image for the original 256 × 224 capture.</p>
<h2>Into Muse’s dream · assisted</h2>
<p>Thomas and Charl reach the dream after the slower answer from the bedroom checks. The original automatic timer stays in place. The next two lines wait for A.</p>''']
    def photos(key,parts):
        out.append('<section>')
        for side,t,title in parts:
            out.append(pic(root,root/key/side/f't{t}.png',f'{title} · {t:,}'))
        out.append('</section>')
    def pair(key,t,label):
        out.append(f'<p>{label}</p>')
        photos(key,[('base',t,'Original script'),('trial',t,'Steam wording')])
    for t,n in [(144790,'67948 · Timed question'),(145500,'67954 · Charl’s first answer'),(145805,'67954 · The search')]:
        pair('dream',t,n)
    out.append('''<h2>Old Town · controller only</h2>
<p>Each walk follows the same power-on recording to a street corner. Thomas hears five people outdoors and a sixth resident inside the house next to Muse’s. The additional English pages use the pauses from the remaster.</p>''')
    photos('walk',[('trial',138605,'Western gate'),('trial',139185,'Old Town bridge')])
    for (key,(n,_,_)),title in zip(STREET.items(),('The old city','Refuge from Ludwig','Housing prices',
                                                'The Archfiend Palace','Fortune seekers','Muse’s neighbor')):
        last=u.inputs(key,True)[2][-1]
        out.append(f'<h3>{n} · {title}</h3>')
        before=u.inputs(key,False)[2]
        for t in screens(key):
            if t in before:
                pair(key,t,'')
            else:
                photos(key,[('base',last,'Original script'),('trial',t,'First page')])
    out.append('''<h2>News of the Divine Order · assisted</h2>
<p>The same five street walks repeat with the story flag CE set to 3. Four residents deliver a shared line in different positions. The fifth gives a more detailed account.</p>''')
    for key in u.ORDER:
        for t,v in screens(key).items():
            pair(key,t,f'{v[0][0]} · {u.ORDER[key].title()}')
    out.append('''<h2>Charl offers his help · assisted</h2>
<p>A later quest state enables the invitation. Both choices use the original party test. A six-member fixture skips the menu on both cartridges.</p>''')
    pair('join',140570,'67609 · Last page and original single window')
    photos('join',[('trial',140146,'Page one'),('trial',140370,'Page two')])
    pair('join',140909,'67622 · Recruit Charl')
    pair('decline',140909,'67624 · Decline')
    pair('full',141340,'Full party · Return without opening the menu')
    return ''.join(out)+'</main></html>'
