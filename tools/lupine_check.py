"""Controller, window, party and exact ink checks for the Seahawk and Yarmouth."""
from . import lupine_run as u, anemone_check as old, latin
from .fennel_preview import header,pic
from .remaster import check

m,r=u.m,u.r
ROOT=m.ROOT/'timed'
SHA='b96df405ed1ba9de8cffbc6eb09685a485479e1bbf6a42cc80898312847442ac'
TEXT={'east':(78930,96,31),'trade':(78939,16,15),'boy':(78955,48,31),'west':(78964,16,23),
      'latewest':(78955,16,39),'table':(78977,16,23),'lime':(79043,48,39),'latetable':(79019,40,39)}
GATE={'east':29781,'trade':29856,'boy':29276,'west':29161,'latewest':29161,'table':30002,
      'lime':30154,'latetable':30002,'rumor':30540,'banter':30094,'cancel':30136,'part':30440}


def panels(key):
    if key in TEXT:
        n,x,y=TEXT[key]
        for i in range(len(m.PAGES[n])):
            yield (n,i),[(x,y,n,i)]
    else:
        yield (79079,0),[(96,135,79070,0),(88,39,79075,0),(88,55,79077,0),(88,71,79079,0)]
        if key=='banter':
            yield (79100,0),[(96,135,79100,0)]
        if key=='rumor':
            for i in range(3):
                yield (79088,i),[(16,135,79088,i)]


def ink(path,items):
    from PIL import Image
    expected={(x+a,y+16*j+b,n==79075)for x,y,n,i in items for j,row in enumerate(m.PAGES[n][i])
              for a,b in latin.compose(row,m.f.batch.FONT)[0]}
    with Image.open(path)as im:
        reported={(i%256,i//256,c!=(255,255,255))for i,c in enumerate(im.convert('RGB').getdata())
                  if c[0]==255 and abs(c[1]-c[2])<=3}
        check(im.size==(256,224) and expected==reported,'Incorrect lettering '+str(path))


def endpic(left,right,key):
    from PIL import Image
    if key!='rumor':
        check(left.read_bytes()==right.read_bytes(),'Exit changed '+key)
        return
    # Torches and cooking fire run two frames behind after the two extra taps.
    with Image.open(left)as a,Image.open(right)as b,Image.open(ROOT/'base/rumor-2/t30637.png')as earlier:
        delta=0
        for i,(x,y,z)in enumerate(zip(a.convert('RGB').getdata(),b.convert('RGB').getdata(),earlier.convert('RGB').getdata())):
            if x==y:
                continue
            col,row=i%256,i//256
            delta+=1
            check(y==z and (74<=col<86 and 4<=row<15 or 224<=col<231 and 108<=row<127),'Changed pub exit')
        check(delta==58,'Wrong fire change '+str(delta))


def verify(root=ROOT,*,control=None,image=None):
    parent=m.parent.read()
    info=m.event(parent)
    if control is None:
        control=parent
    if image is None:
        image=m.build(parent)
        check(r.sha(image)==SHA,'Changed Lupine')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==parent[a:a+len(d)]for a,d in info['edits']),
          'Changed town edits')
    count=frames=0
    seen=set()
    for key in u.KEYS:
        pair=[]
        for en,cart in [(False,control),(True,image)]:
            side=root/('trial'if en else'base')
            lo,tape,shots=u.inputs(key,en)
            folder=side/key
            rows=old.kc.read(folder,r.sha(cart),tape,shots,lo)
            pair.append(rows)
            if lo:
                state=bytearray((side/'walk'/f'w{lo}.bin').read_bytes())
                if key in u.ALTERNATE:
                    check(state[0xf4d6]==0,'Different initial story')
                    state[0xf4d6]=4
                check(r.sha(state)==rows[0][13]and tape[:lo]==(side/'walk.keys').read_bytes()[:lo],'Different approach')
                changes=[int(y[0])for x,y in zip(rows,rows[1:])if x[7]!=y[7]]
                check(len(changes)==2 and changes[-1]==GATE[key],'Different release '+key)
                end=(folder/f'w{len(tape)-1}.bin').read_bytes()
                check(end[0xf319]==2 and rows[-1][9]=='560','Changed party')
                if key not in TEXT:
                    pos=info['waits'][79079][0]if en else 0xfbafa4
                    check(next(int(x[0])for x in rows if int(x[5],16)==pos)==29818,'Changed menu tick')
        before,after=pair
        frames+=len(after)
        check(len(before)==len(after),'Short route')
        old.compare(pair)
        check(all(a[8]==b[8]for a,b in zip(*pair)),'Different call depth')
        left,right=(root/s/key for s in ('base','trial'))
        if not lo:
            check(before==after and all((left/f't{t}.png').read_bytes()==(right/f't{t}.png').read_bytes()
                  for t in shots),'Changed cold approach')
        else:
            seen.update({int(x[5],16)for x in after}&set(info['marks']))
            for t,((line,i),items)in zip(shots,panels(key)):
                check(int(after[t-lo][5],16)==info['waits'][line][i],'Wrong panel '+key)
                ink(right/f't{t}.png',items)
                count+=1
            if key in ('part','cancel'):
                for t in shots[1:]:
                    check((left/f't{t}.png').read_bytes()==(right/f't{t}.png').read_bytes(),'Party choice changed')
        endpic(left/f't{len(tape)}.png',right/f't{len(tape)}.png',key)
    check(seen==set(info['marks'])and count==17,'Short Yarmouth coverage')
    return dict(pairs=len(u.KEYS),frames=frames,panels=count,marks=len(seen))


def supplement():
    """Bind the shorter fire comparison and Tatyana's refusal to the same inputs."""
    tape_ends=[]
    for key,tag,en,delta in [('rumor','rumor-2',False,-2),('part','part0',False,0),('part','part0',True,0)]:
        p=ROOT/('trial'if en else'base')
        lo,data,_=u.inputs(key,en)
        shots=[]if delta else [30177,30270,30355,30436]
        tape=data[:len(data)+delta]
        old.kc.read(p/tag,SHA if en else m.parent.SHA,tape,shots,lo)
        check((p/key/'field.tsv').read_bytes().startswith((p/tag/'field.tsv').read_bytes()),'Detached trace')
        if not delta:
            tape_ends.append([(p/tag/f't{t}.png').read_bytes()for t in shots])
    check(tape_ends[0]==tape_ends[1],'Changed refusal')


def gallery(root=ROOT):
    out=[header('The Seahawk and the streets of Yarmouth','KATARINA / SNES9X').replace('FENNEL','ALYSSUM'),'''
<aside>Six residents and the bartender. Both cartridges travel from power-on to the street and pub.
The other walks resume there. Select a picture to open its original frame.</aside>
<nav><a href="#square">Town</a><a href="#inside">Inside the pub</a><a href="#later">Later replies</a>
<a href="#menu">Menu</a><a href="#party">Party</a></nav><h2 id="square">The streets of Yarmouth</h2>''']
    def pair(key,t,same=None):
        out.append('<section>'+pic(root,root/f'base/{key}/t{t if same is None else same}.png','Before')
                   +pic(root,root/f'trial/{key}/t{t}.png',f'After · {t:,}')+'</section>')
    for key,title in [('east','Robin is the talk of the town'),('trade','How Yarmouth trades'),
                      ('boy','A young fan'),('west','A rival’s agent?'),('table','An accusation'),
                      ('lime','A quiet welcome'),('latewest','The west street'),('latetable','At the table')]:
        if key=='table':
            out.append('<h2 id="inside">Inside the Seahawk</h2>')
        if key=='latewest':
            out.append('<h2 id="later">Later replies</h2><p>Assisted. The same walks use the story bit checked by 622 and 623. The west resident then shares the boy’s reply.</p>')
        out.append(f'<h3>{title} · Steam {TEXT[key][0]}</h3>')
        for t in u.inputs(key,True)[2]:
            pair(key,t)
    out.append('''<h2 id="menu">What the bartender knows</h2>
<p>The choice opens on tick 29,818. Steam gives the Robin rumor three pages.
All three English pages are paired with the same Japanese screen.</p>''')
    pair('rumor',29900)
    for t in u.inputs('rumor',True)[2][1:]:
        pair('rumor',t,30520)
    out.append('<h3>Banter</h3>')
    pair('banter',30075)
    out.append('''<h2 id="party">Part with ally</h2>
<p>Katarina selects Souffle, one of Tatyana’s aliases. Tatyana refuses and remains in the party.
The second route backs out. Both choices preserve the original outcome.</p>''')
    pair('part',30115)
    pair('cancel',30115)
    out.append('<p>Supplementary capture from the same controller trace on the isolated Yarmouth trial.</p><section>')
    for side in ('base','trial'):
        out.append(pic(root,ROOT/side/'part0/t30355.png','Tatyana · '+side))
    return ''.join(out)+'</section></main></html>'
