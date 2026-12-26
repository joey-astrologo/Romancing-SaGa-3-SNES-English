"""Physical windows, family dispositions and complete historical army sequence."""
from . import pidona_house_run as u, pidona_workshop_check as wc, quince_check, latin
from .fennel_preview import STYLE,pic
from .remaster import check

r,o,ROOT=u.r,u.o,u.ROOT
ENDS={'relative':('52C',29406),'done':('52C',29406),'welcome':('52B',29406),
      'guest':('527',29576),'fullbright':('52A',29576),'history':('529',35606),'decline':('528',30186)}
SIMPLE={'relative':65509,'done':65509,'welcome':65502,'guest':65321,'fullbright':65487}
PART1=(30042,30200,30360,30520,30840)
PART2=(34390,34584,34784,34984,35184,35384)
INTRO=(29385,29550,29725,29881)


def screens(key):
    if key in SIMPLE:
        return {n:(SIMPLE[key],i,32,39)for i,n in enumerate((29385,29550)if key in ('guest','fullbright')else (29385,))}
    return {29385:(65341,0,16,135),29550:(65348,0,16,23),29725:(65348,1,16,23),
            29881:(65341,0,16,135),
            **({30168:(65368,0,16,23)}if key=='decline'else {
                **{n:(65379,i,16,23)for i,n in enumerate(PART1)},
                **{n:(65433,i,16,15)for i,n in enumerate(PART2)},
                35584:(65368,0,16,15)})}


def ink(folder,key,info):
    from PIL import Image
    def draw(n,i,x,y):
        return {(x+a,y+j*16+b)for j,line in enumerate(info['pages'][n][i])
                for a,b in latin.compose(line,o.f.batch.FONT)[0]}
    frames=screens(key)
    for tick,target in frames.items():
        white=draw(*target)
        colors={(255,255,255):white}
        if key not in SIMPLE and tick in (29550,29725):
            white.update(draw(*frames[29385]))
        if tick==29881:
            white.update(draw(*frames[29725]))
            decline=key=='decline'
            white.update(draw(65356 if decline else 65358,0,16,167 if decline else 183))
            colors[(255,80,82)if decline else (255,56,57)]=draw(65358 if decline else 65356,0,16,183 if decline else 167)
        path=folder/f't{tick}.png'
        with Image.open(path)as image:
            check(image.size==(256,224)and image.format=='PNG','Wrong picture')
            pixels=list(image.convert('RGB').getdata())
        for color,want in colors.items():
            actual={(i%256,i//256)for i,v in enumerate(pixels)if v==color}
            check(actual==want,f'Wrong ink {path} {sorted(want^actual)[:4]}')


def war(before,after):
    a,b=[(folder/'war.tsv').read_bytes()for folder in (before,after)]
    check(r.sha(a)=='9a47287fd839b7933258c9282447c1ebd15c30e90c3ea841eb923cc90aa7c42a','Wrong reenactment control')
    left,right=[[row.split()for row in d.decode().splitlines()]for d in (a,b)]
    check(len(left)==len(right)==3108,'Missing army video')
    for tick,(x,y)in enumerate(zip(left,right),30883):
        check(x[:3]==[str(tick),'256','224']and len(x)==len(y)==5 and x[:4]==y[:4],'Changed army picture '+str(tick))
        if 30954<=tick<=30956:
            w,z=[(folder/f'w{tick}.bin').read_bytes()[65536:]for folder in (before,after)]
            check(r.sha(w)==x[4]and r.sha(z)==y[4],'Detached army memory')
        if tick==30955:
            check(w[0xf6b]==0x28 and z==w[:0xf6b]+b'\x08'+w[0xf6c:],'Changed black transition')
        else:
            check(x==y,'Changed upper memory '+str(tick))
    return len(left)


def verify(root=ROOT,*,reference=ROOT,image=None,control=None):
    base=o.parent()
    info=o.event(base)
    control=base if control is None else control
    if image is None:
        image=o.build(base)
        check(r.sha(image)==u.SHA,'Wrong family image')
    check(all(image[a:a+len(raw)]==raw for a,raw in info['edits']),'Missing family edits')
    ticks=panels=0
    cursors=set()
    for key in u.ALL:
        old,new=root/key/'base',root/key/'trial'
        def read(folder,cart,english):
            lo,data,shots=u.inputs(key,english)
            rows=wc.kc.read(folder,r.sha(cart),data,shots,lo)
            event,stop=ENDS[key]
            check(rows[-1][1:5]==[event,'2E8','232','328']and rows[-1][9]=='560'and rows[-1][11]=='2100'
                  and all(x[7]==str(int(29239<=int(x[0])<stop))for x in rows if int(x[0])>=29232),'Wrong return '+key)
            ram=(folder/f'w{len(data)-1}.bin').read_bytes()
            check(ram[0xf48d]==(1 if key in ('guest','fullbright')else 10 if key=='done'else 0),'Changed guest flag')
            return rows
        before,after=read(old,control,False),read(new,image,True)
        wc.gameplay(before,after)
        if key=='relative':
            check(before[:29239]==after[:29239],'Changed Pidona walk')
        if key=='history':
            video=war(old,new)
            check(all((row[2]=='252')==(30883<=int(row[0])<=33990)for row in after),'Wrong army map')
        if root!=reference:
            original=reference/key/'trial'
            check((reference/key/'base/field.tsv').read_bytes()==(old/'field.tsv').read_bytes(),'Changed control trace')
            check((original/'field.tsv').read_bytes()==(new/'field.tsv').read_bytes(),'Changed household trace')
            for capture in original.glob('t*.png'):
                check(capture.read_bytes()==(new/capture.name).read_bytes(),'Changed household image')
        cursors.update(int(row[5],16)for row in after)
        ink(new,key,info)
        ticks+=len(before)
        panels+=len(screens(key))
    check(cursors.issuperset(info['marks'])and all(pc in cursors for _,pc in info['pauses']),'Missed text')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,video=video,marks=len(info['marks']))


def rebased(root=o.ROOT/'redbud'):
    from . import redbud
    base=redbud.read()
    image=o.rebase(base)
    check(r.sha(image)=='5ae28cc38bebd210b2d604b6502822d455fc278eb71b212ff0ae23461c41768c'
          and (root/'test.sfc').read_bytes()==image,'Wrong household rebase')
    return verify(root,control=base,image=image)


def gallery(root=ROOT,control='Rosehip'):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pidona · House Claudius</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / PIDONA • Snes9x</small><h1>House Claudius</h1>
<p>Katarina visits Thomas’s family. Compare {control} and the English household trial. Each picture links to a recorded frame.</p>
<nav><a href="#family">Family</a><a href="#choice">The choice</a><a href="#army">Flashback</a><a href="#after">Return to Pidona</a></nav>
<h2 id="family">At the table</h2>
<p>Katarina takes the ferry to Pidona and speaks to the seated relative. This walk uses controller input from power-on.</p>''']
    def pair(key,tick,title,other=None):
        if other is None:
            other=tick
        out.append('<section>'+pic(root,root/key/'base'/f't{other}.png',f'{control} · frame {other}')+
                   pic(root,root/key/'trial'/f't{tick}.png',f'{title} · frame {tick}')+'</section>')
    pair('relative',29232,'Reach the table')
    pair('relative',29385,'Steam 65509')
    out.append('<h2>Assisted story states</h2><p>All following comparisons change story flags once at the table. Katarina remains the player character. Steam leaves Thomas’s name out of 65321 and gives both guest announcements the same words.</p>')
    for key in ('guest','fullbright','welcome','done'):
        for tick,(n,*_)in screens(key).items():
            pair(key,tick,'Steam '+str(n))
    out.append('<h2 id="choice">Would you like to hear the story?</h2>')
    for tick in INTRO:
        pair('history',tick,'Steam '+str(screens('history')[tick][0])if tick!=29881 else'Accept · 65356')
    pair('decline',29881,'Decline · 65358')
    pair('decline',30168,'Steam 65368')
    out.append('<h2>The succession</h2><p>Steam 65379 spans five English pages. The final page combines two Japanese pauses. Both versions start the historical battle on the same frame.</p>')
    for i,tick in enumerate(PART1,1):
        pair('history',tick,'Steam 65379 · '+str(i))
    out.append('<h2 id="army">The historical battle</h2><p>All 3,108 pictures agree on this schedule, including the retreat and its Japanese battle captions. Other reading speeds can change the time and positions in this automatic battle. There is no combat input in either recording.</p>')
    for tick in u.WAR:
        pair('history',tick,'Automatic scene')
    out.append('<h2 id="after">Return to Pidona</h2><p>Steam 65433 has six pages. Both options end with 65368 and release control at the table.</p>')
    for i,(tick,jp)in enumerate(zip(PART2,(34390,34584,34784,34784,34984,35184)),1):
        pair('history',tick,'Steam 65433 · '+str(i),jp)
    pair('history',35584,'Steam 65368')
    pair('history',36000,'Back at the table')
    return '\n'.join(out+['</main></html>'])
