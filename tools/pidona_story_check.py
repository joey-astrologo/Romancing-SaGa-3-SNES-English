"""Check paired dialogue, menu ink, quest effects and the complete bank-4D selector."""
from . import pidona_story_run as u, pidona_workshop_check as wc, quince_check as qc, lotan_check, latin
from .fennel_preview import STYLE,pic
from .remaster import check

g,r,ROOT=u.g,u.r,u.ROOT
PREFIX='79ea6e00bebbc654e9932d6a05ced3c6a3c0647c0cad02dada898e0a96ba7349'
SMALL=dict(zip((*u.CHILDREN,'rest'),[
    (140372,66993,16,15),(140360,67002,16,31),(140248,67011,24,127),
    (140372,67017,16,31),(140360,67023,16,31),(140248,67029,24,127),(140100,67042,96,31)]))
SM_END=(140406,140406,140267,140406,140406,140267,140146)
SPEECH=(140475,140675,140860,141075)


def screens(key):
    if key=='walk':
        return {}
    if key in SMALL:
        t,n,x,y=SMALL[key]
        return {t:[(n,0,x,y)]}
    bottom=(67058,0,16,135)
    menu=[(n,0,96,135+16*i)for i,n in enumerate(g.MENU)]
    views={140075:[(67051,0,16,15)],140275:[(67051,0,16,15),bottom],
           **{t:[(67117,i,16,15),bottom]for i,t in enumerate(SPEECH)},
           141242:[(67143,0,16,15),bottom],141660:menu}
    if key=='remain':
        return views
    views[141730]=menu
    if key=='wait':
        return views
    views[141940]=[(67165,0,96,135)]
    if key in ('role1','five','six','enter'):
        views[142200]=[(67165,1,96,135)]
    charl=(67223,0,96,31)
    views[142467]=[charl,*views.get(142200,views[141940])]
    views[142700]=[charl,(67228,0,96,135)]
    if key in ('five','six'):
        n=67464 if key=='six'else 67502
        views[142930]=[(n,0,16,15)]
        views[143175]=[(n,1,16,15)]
    else:
        views[142930]=[(67532,0,96,31)]
        if key=='enter':
            views[143150]=views[142930]
    return views


def ink(folder,key,info):
    from PIL import Image
    role=u.HEROES.index(key)if key in u.HEROES else 1
    for t,items in screens(key).items():
        white=(255,255,255)
        colors={white:set()}
        for n,i,x,y in items:
            color=white
            if n in g.MENU:
                if t==141660 and n==67153:
                    color=(255,48,49)
                elif t==141730 and key=='wait' and n==67157:
                    color=(255,56,57)
                elif t==141730 and key!='wait'and n==67155:
                    color=(255,80,82)
            blocks=info['voices'][n,role]if n in g.VOICES else info['pages'][n]
            colors.setdefault(color,set()).update((x+a,y+16*j+b)for j,line in enumerate(blocks[i])
                                                   for a,b in latin.compose(line,g.f.batch.FONT)[0])
        path=folder/f't{t}.png'
        with Image.open(path)as im:
            check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
            pixels=list(im.convert('RGB').getdata())
        for color,want in colors.items():
            got={(i%256,i//256)for i,c in enumerate(pixels)if c==color}
            check(got==want,f'Ink {path} {sorted(want^got)[:5]}')


def result(key,folder,data,rows,*,end_pc='FB8063'):
    last=rows[-1]
    ram=(folder/f'w{len(data)-1}.bin').read_bytes()
    def step(tick):
        return rows[tick-int(rows[0][0])]
    check(last[2]=='301'and last[9]=='177'and last[11]=='2620','Changed town')
    if key=='walk':
        check(step(138437)[2]=='003'and step(139633)[1]=='54D'and step(139656)[5]=='4365D1'
              and last[1:7]==['552','301','168','256','436644','6AB2'],'Wrong natural visit')
        return
    for addr,(old,new)in u.flags(key).items():
        check((folder/f'w{u.inputs(key,True)[2][0]}.bin').read_bytes()[addr]==new,'Incorrect assisted flag')
    stage=10
    if key in SMALL:
        i=list(SMALL).index(key)
        stage=8 if i==6 else 9 if i<3 else 13
        check(last[1]==f'{0x557+i:03X}'and step(SM_END[i]-1)[7]=='1'and step(SM_END[i])[7]==last[7]=='0',
              'Different return '+key)
    else:
        check(step(141309)[7]=='1'and step(141310)[7]=='0'and step(141502)[7]=='1','Wrong serum timing')
        if key=='wait':
            check(last[1]=='55F'and step(141742)[7]==last[7]=='0','Missed Wait')
        elif key=='remain':
            check(last[1]=='560'and last[5]=='FB7A0B','Missed stay')
        elif key in ('five','six'):
            check(step(142761)[1]==('562'if key=='six'else'563') and last[1]=='B2F'and last[5]=='FB7DA1',
                  'Missed member choice')
        else:
            stage=15
            check(step(142761)[1]=='564'and last[3:5]==['120','112'],'Different transition')
            if key=='enter':
                check(step(144216)[1]=='570'and last[5]==end_pc and ram[0xf489]==15,'Different dream arrival')
            else:
                check(last[1]=='564','Unexpected fade')
    size={'enter':2,'five':5,'six':6}.get(key,1)
    check(ram[0xf319]==size and ram[0xf4c5]==0x40+stage,'Different stage or party')


def verify(root=ROOT,*,control=None,image=None,reference=None,end_pc='FB8063'):
    parent=g.verbena.read()
    info=g.event(parent)
    if image is None:
        image=g.build(parent)
        check(r.sha(image)==u.SHA,'Changed trial')
    if control is None:
        control=parent
    check(all(image[a:a+len(raw)]==raw and control[a:a+len(raw)]==parent[a:a+len(raw)]
              for a,raw in info['edits']),'Missing story or occupied control')
    ticks=panels=0
    seen=set()
    for key in u.ALL:
        pair=[]
        for flag,cart in ((False,control),(True,image)):
            side='trial'if flag else'base'
            folder=root/key/side
            lo,data,shots=u.inputs(key,flag)
            rows=wc.kc.read(folder,r.sha(cart),data,shots,lo)
            result(key,folder,data,rows,end_pc=end_pc)
            if key=='walk'and root==ROOT:
                check(r.sha((folder/'field.tsv').read_bytes())==PREFIX,'Changed controller proof')
            if reference:
                prior=reference/key/side
                check((folder/'field.tsv').read_bytes()==(prior/'field.tsv').read_bytes(),'Changed story trace')
                for shot in folder.glob('t*.png'):
                    check(shot.read_bytes()==(prior/shot.name).read_bytes(),'Changed picture '+str(shot))
            pair.append(rows)
        before,after=pair
        wc.gameplay(before,after)
        if key=='walk':
            check(before==after,'Different Thomas opening')
        ink(root/key/'trial',key,info)
        ticks+=len(after)
        panels+=len(screens(key))
        cursors={int(row[5],16)for row in after}
        seen.update(cursors)
        if key in u.HEROES:
            role=u.HEROES.index(key)
            for line in g.VOICES:
                want=set(info['paths'][line,role])
                others={a for i in range(8)for a in info['paths'][line,i]}
                check(cursors&others==want,'Wrong voice')
    check(seen.issuperset(info['marks'])and all(pc in seen for n,pc in info['pauses']),'Skipped text')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(info['marks']))


def probes(root=ROOT):
    parent=g.verbena.read()
    info=g.event(parent)
    cart=g.build(parent)
    marks=g.verbena.prev.verify_markers(cart,[*g.verbena.fields(),info])
    check(r.sha(cart)==u.SHA and(root/'selector/sha256.txt').read_text()==u.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(g.verbena.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Changed selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),cursors=qc.probes(root/'bank',u.SHA,marks,kitchen=True),marks=len(marks))


def joined():
    from . import marigold_trial as m
    control=(m.FINAL/'without.sfc').read_bytes()
    check(r.sha(control)==m.WITHOUT,'Changed Marigold control')
    return verify(m.FINAL/'story',control=control,image=m.read(),reference=ROOT)


def gallery(root=ROOT,*,dream=False):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Old Town · The Dream Eater</title><style>{STYLE}</style><main>
<small>PIDONA / OLD TOWN / PRIVATE STUDY</small>
<h1>Charl and the Dream Eater</h1>
<p>Thomas walks from the inn through the trees and descends the stairs in Old Town. He reaches Muse’s front door with ordinary controller input from power-on. The first visit opens the existing scene in both versions.</p>''']
    def photos(key,parts):
        out.append('<section>')
        for side,t,title in parts:
            out.append(pic(root,root/key/side/f't{t}.png',f'{title} · {t:,}'))
        out.append('</section>')
    def pair(key,t,caption):
        out.append(f'<p>{caption}</p>')
        photos(key,[('base',t,'Original script'),('trial',t,'Steam wording')])
    photos('walk',[('trial',137415,'The inn'),('trial',137870,'South of the steps'),
                   ('trial',138605,'Old Town'),('trial',139185,'Crossing the bridge'),
                   ('trial',139572,'The front door'),('trial',139924,'First visit')])
    out.append('''<aside>Every comparison below uses an assisted replay. Both cartridges resume from their own front-door checkpoint. Later story flags place the children by the bed. The extra voice and party-size checks also set those inputs in memory. All movement, talking, answers and page turns use the controller.</aside>
<h2>The children</h2><p>Before and after Muse recovers, each child has something different to say.</p>''')
    for key in ('mitch','energy','wake','smile','pain','better','rest'):
        t,n,*_=SMALL[key]
        pair(key,t,f'{n} · '+('Charl at rest'if key=='rest'else 'Recovery'if key in u.CHILDREN[3:]else 'Illness'))
    out.append('<h2>What happened to Muse?</h2>')
    for t,n in [(140075,67051),(140275,67058),*((n,67117)for n in SPEECH),(141242,67143)]:
        pair('role1',t,str(n))
    out.append('<h2>All three answers</h2>')
    pair('remain',141660,'67153 · Stay with Muse')
    pair('wait',141730,'67157 · Cancel and leave the question open')
    pair('role1',141730,'67155 · Join Charl')
    for t,s in ((141940,'67165 · Thomas volunteers'),(142467,'67223 · Charl’s warning'),
                (142700,'67228 · The risk'),(142930,'67532 · Going in')):
        pair('role1',t,s)
        if t==141940:
            out.append('<p>Steam gives Thomas one more pause in this reply.</p>')
            photos('role1',[('trial',142200,'Thomas continues')])
    out.append('<h2>After a slower final reply</h2>')
    photos('enter',[('trial',143150,'Waiting for a press'),('trial',143370,'At the bedside'),
                    ('trial',143780,'Transition'),('trial',145500,'Next scene in Japanese')])
    out.append('<h2>Who gets the serum?</h2><p>Both full-party routes retain the character-selection menu. Party sizes and slot numbers are fixtures.</p>')
    for key,n in [('five',67502),('six',67464)]:
        pair(key,142930,f'{n} · Party of {key}')
        photos(key,[('trial',143175,'Charl continues'),('trial',143500,'Original member list')])
    out.append('<h2>Other voices</h2><p>The speaker flag changes for this check. Thomas remains the lead character on the map.</p>')
    for i,name in enumerate(wc.kc.PEOPLE):
        if i==1:
            continue
        out.append(f'<details><summary>{name}</summary>')
        for t,n in ((140275,67058),(141940,67165),(142700,67228)):
            pair(f'role{i}',t,str(n))
        out.append('</details>')
    return ''.join(out)+'</main></html>'
