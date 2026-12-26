"""Check the party menu, the artisan, and the original workshop allocation handoff."""
from . import foxglove_craft_run as u, pidona_workshop_check as wc, latin
from .fennel_preview import STYLE,pic
from .remaster import check

r,t,ROOT=u.r,u.t,u.ROOT/'paired'


def probes(root=ROOT,*,record=False):
    from . import directory_trial as d,lotan_check,cosmos_check as cc
    b=t.parent()
    info=t.event(b)
    cart=t.build(b)
    if record:
        root.mkdir(exist_ok=True,parents=True)
        cc.run.probe(root/'bank',cart,fixture='cosmos.lua')
        d.sweep(root,cart,[],direct=True)
    report=cc.probes(root/'bank',r.sha(cart),info['marks'])
    for a,raw in t.p.edits(t.n.read(),info['marks']):
        check(cart[a:a+len(raw)]==raw,'Changed Cosmos bitmap or hook')
    check(r.sha(cart)==u.SHA and(root/'selector/sha256.txt').read_text()==u.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(t.n.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Changed selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)


def pages(key):
    """Positions of all visible English pages at each stop, including carried lines."""
    role=6 if key in u.SWITCH else int(key[-1])
    def page(line,part=0,x=16,y=23,red=False):
        return (line,None if line in t.FIXED else role),part,x,y,red
    if key=='craft'or key in u.HIRE:
        top,reply=page(65054,1),page(65069,y=135)
        shots={28522:[page(65054)],28682:[top]}
        if key in u.HIRE:
            shots.update({28842:[top,reply],29002:[top,reply,page(65157,y=71)],
                          29162:[page(65157,1),reply],29322:[page(65157,2),reply]})
        return shots
    if key in u.MENU:
        greeting=page(65237)if role else page(65228,y=39)
        shots={28825:[greeting]}
        if key!='six6':
            x=16 if role else 24
            shots[28985]=[greeting,page(65205,x=x,y=135,red=key!='no6'),page(65207,x=x,y=151,red=key=='no6')]
        return shots
    if role in t.FORMAL:
        return {28815 if role==2 else 28825:[((65259,None),0,16,23,False)],28985:[page(65259)]}
    return {28825:[page(65183)]}


def ink(folder,key,info):
    from PIL import Image
    name='Katarina'if key in u.SWITCH else t.cress.NAMES[u.voices.v.SLOT[int(key[-1])]]
    if key.startswith('wide'):
        name='WWWWWWWW'
    if key=='tiny7':
        name='I'
    expected=set()
    for tick,items in pages(key).items():
        want=set()
        for ident,index,x,y,red in items:
            rows,marks=info['pieces'][ident][index]
            expected.update(marks)
            for i,row in enumerate(rows):
                pixels=latin.compose(row.replace('@',name),t.f.batch.FONT)[0]
                want.update((x+a,y+16*i+b,red)for a,b in pixels)
        with Image.open(folder/f't{tick}.png')as im:
            check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
            got={(i%256,i//256,pixel!=(255,255,255))for i,pixel in enumerate(im.convert('RGB').getdata())
                 if pixel==(255,255,255)or pixel in ((255,24,24),(255,48,49))}
        check(want==got,f'Wrong ink {key} {tick} {len(want-got)} missing and {len(got-want)} extra')
    return expected


def start(root,key,side,lo,tape,rows):
    if not lo:
        return
    seed=root/('craft'if key=='guest'else u.parent(key))/side
    check(seed.with_suffix('.keys').read_bytes()[:lo]==tape[:lo],'Wrong checkpoint schedule')
    w=bytearray((seed/f'w{lo}.bin').read_bytes())
    for addr,(old,new)in u.setup(key).items():
        check(w[addr:addr+len(old)]==old and len(old)==len(new),'Unexpected fixture')
        w[addr:addr+len(new)]=new
    check(r.sha(w)==rows[0][13],'Wrong start RAM '+key)


def outcome(key,lo,rows,w):
    menu=key in u.MENU
    join=menu and key not in ('no6','six6')
    hire=key in u.HIRE
    artisan=key=='craft'or hire
    enter=28382 if artisan else 28685
    end=29764 if hire else 28706 if artisan else 28849 if key=='six6'else 29169 if menu else (
        29009 if key in ('guest','busy2','busy7')else 28849)
    first='521'if artisan else'523'if menu else'522'
    check(rows[enter-lo][1:5]==[first,*(['300','256','288']if artisan else['2ED','96','168'])],
          'Missed resident '+key)
    check(rows[enter-lo-1][7]=='0'and rows[end-lo][7]=='0'and
          all(row[7]=='1'for row in rows[enter-lo:end-lo]),'Changed control '+key)
    if hire:
        check(rows[29344-lo][1]=='A71'and rows[29507-lo][1]=='A73'and rows[-1][2:5]==['307','128','144'],
              'Wrong workshop transfer')
    check(w[0xf4ca]==(0x22 if hire else 1)and w[0xf319]==(6 if key=='six6'else 3 if join else 2)
          and w[0xf483]&15==(10 if join else 0 if artisan or menu else 2)
          and rows[-1][9]=='560'and rows[-1][11]=='2100','Wrong party, flags or funds '+key)
    if join:
        check(w[0xf100:0xf102]==b'\3\3' and rows[29012-lo][1]=='B39','Thomas did not join')
    return enter


def verify(root=ROOT,*,control=None,image=None,reference=None):
    b=t.parent()
    info=t.event(b)
    if control is None:
        control=b
    if image is None:
        image=t.build(b)
        check(r.sha(image)==u.SHA,'Wrong craft candidate')
    # Lavatera predates the bank 75 reader. Its unclaimed maps are the
    # original mirrored ROM. Keep the actual Lavatera image for every replay.
    from . import lavatera
    source=b
    if r.sha(control)==lavatera.SHA:
        source=t.n.read()
        stock=r.rom_bytes()
        for a in (t.p.LOW,t.p.HIGH):
            check(control[a:a+4096]==stock[a-0x400000:a-0x400000+4096],'Changed native map')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==source[p:p+len(d)]
              for p,d in info['edits']),'Changed craft layer')
    ticks=panels=0
    seen=set()
    for key in u.ALL:
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            lo,tape,shots=u.inputs(key,en)
            rows=wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            start(root,key,side,lo,tape,rows)
            enter=outcome(key,lo,rows,(folder/f'w{len(tape)-1}.bin').read_bytes())
            if reference:
                other=reference/key/side
                check((folder/'field.tsv').read_bytes()==(other/'field.tsv').read_bytes(),'Changed trace')
                for shot in folder.glob('t*.png'):
                    check(shot.read_bytes()==(other/shot.name).read_bytes(),'Changed picture')
            pair.append(rows)
        before,after=pair
        check(before[:enter-lo]==after[:enter-lo],'Changed approach '+key)
        wc.gameplay(before,after)
        for x,y in zip(before,after):
            if x[1]!=y[1]or x[8]!=y[8]:
                check((x[1],x[8],y[1],y[8])in {
                    ('522','1','522','0'),('524','2','524','0'),('524','2','524','1'),
                    ('525','0','525','1'),('525','2','525','1'),('526','1','526','0')}
                    or key in u.HIRE and x[1]in ('B87','B88','BAE','BAF')and x[8]in('0','1')
                    and y[1]=='521'and y[8]=='0','Changed caller '+x[0])
        path=root/key/'trial'
        for tick in ([29482,29642]if key in u.HIRE else[])+[len(tape)]:
            check((path/f't{tick}.png').read_bytes()==(root/key/'base'/f't{tick}.png').read_bytes(),
                  'Changed handoff '+key)
        hits={int(x[5],16)for x in after}&set(info['marks'])
        check(hits==ink(path,key,info),'Wrong glyph dispatch '+key)
        seen.update(hits)
        panels+=len(pages(key))
        ticks+=len(after)
    check(seen==set(info['marks']),'Missing lines')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · An artisan and Thomas</title><style>{STYLE}</style><main>
<small>PIDONA / CONTROLLER ROUTES / Snes9x</small><h1>An artisan and Thomas</h1>
<p>Katarina and Tatyana travel from Myules by ferry. The first two conversations use controller input alone. The remaining visits test alternative roles and flags on the same maps. All pictures are emulator captures. Select one to view the original frame.</p>''']
    def panel(key,tick):
        out.append('<section>')
        for side,label in (('base','Before'),('trial','After')):
            frame=28825 if side=='base'and tick==28815 else tick
            out.append(pic(root,root/key/side/f't{frame}.png',f'{label} · {frame:,}'))
        out.append('</section>')
    def role(i):
        return t.cress.NAMES[u.voices.v.SLOT[i]]
    for key,title,detail in (
        ('craft','A former workshop artisan','521 · Steam 65054 · Map 300 · Power-on to tick 28,800'),
        ('guest','Thomas has business in town','522 → 526 · Steam 65259 · Map 2ED · Both versions resume their own street checkpoint at tick 26,300.')):
        out.append(f'<h2>{title}</h2><p>{detail}</p>')
        for tick in pages(key):
            panel(key,tick)
    out.append('''<h2>Assisted · The workshop request</h2>
<p>521 · Steam 65069 and 65157. Changing the quest flag and speaker before the conversation unlocks eight versions of the appeal. The artisan accepts. The next Japanese workshop assignment still belongs to the original A71 and A73 scripts.</p>''')
    for i,key in enumerate(u.HIRE):
        out.append(f'<h3>{role(i)}</h3>')
        panel(key,28842)
    out.append('<h3>The answer and handoff</h3>')
    for tick in (29002,29162,29322,29482,29642,29830):
        panel('hire7',tick)
    out.append('''<h2>Assisted · Thomas asks the group to look around</h2>
<p>522 and 526 · Steam 65183 and 65259. The first greeting above covers Katarina. Mikhail’s English replay advances the first page ten ticks earlier to preserve the timing of the flag change.</p>''')
    for key in u.BUSY:
        out.append(f'<h3>{role(int(key[-1]))}</h3>')
        for tick in pages(key):
            panel(key,tick)
    out.append('''<h2>Assisted · Recruiting Thomas</h2>
<p>523–525 · Steam 65205, 65207, 65228 and 65237. The red item is the selection. A full party suppresses the menu. The three edited-name visits exercise the actual name reader.</p>''')
    for key in u.MENU:
        label={'no6':'Decline','six6':'Party full','wide0':'Eight W letters','wide2':'Eight W letters','tiny7':'I'}
        out.append(f'<h3>{role(int(key[-1]))} · {label.get(key,"Recruit")}</h3>')
        panel(key,28825 if key=='six6'else 28985)
        if key in ('yes6','no6','six6'):
            panel(key,len(u.inputs(key,True)[1]))
    return ''.join(out)+'</main></html>'
