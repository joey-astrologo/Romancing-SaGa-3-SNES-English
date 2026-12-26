"""Check Zweig at street level and in the pub, including the two map unlocks."""
from . import zweig_streets_run as u,anemone_check as old,latin
from .fennel_preview import header,pic
from .remaster import check

t,r,ROOT=u.t,u.r,u.ROOT
SHA='b63b512fa1d084f38d05eb4a91187ce75cd214dcca06382f94ee0f240e47bbe7'
NPC={'animals':(0x5a1,29144,29338,16,31),'inventor':(0x5a2,29301,29495,16,15),
     'village':(0x5a3,28546,29120,16,15),'pride':(0x5a4,29109,29303,80,135)}
GRANTS={'animals':(29169,0x82),'inventor':(29335,0x82),'village':(28579,0xc0)}
RELEASE={'news':29777,'banter':29781,'back':29781,'part':29798}


def choice(path,index):
    from PIL import Image
    want=set()
    for n,x,y in [(82362,16,39),(82365,24,135),(82367,24,151),(82369,24,167)]:
        for j,line in enumerate(t.PAGES[n][0]):
            want.update((x+a,y+16*j+b,n==index)for a,b in latin.compose(line,t.f.batch.FONT)[0])
    with Image.open(path)as im:
        got={(i%256,i//256,c!=(255,255,255))for i,c in enumerate(im.convert('RGB').getdata())
             if c[0]==255 and abs(c[1]-c[2])<=3}
        check(im.size==(256,224)and want==got,'Incorrect choice '+str(path))


def arrival(folder,key,rows,tape):
    approach=folder.parent/'walk'
    check(rows[0][13]==r.sha((approach/f'w{u.HUB}.bin').read_bytes())and
          tape[:u.HUB]==approach.with_suffix('.keys').read_bytes()[:u.HUB],'Wrong dock')
    n,start,stop=NPC[key][:3]if key in NPC else (0x5c8,29378,RELEASE[key])
    check(rows[start-u.HUB][1]==f'{n:X}'and [int(t[0])for t in rows if t[7]=='1']==list(range(start,stop)),
          'Unexpected conversation '+key)
    tick,bits=GRANTS.get(key,(0,128))
    if key in GRANTS:
        for i in (tick-1,tick):
            ram=(folder/f'w{i}.bin').read_bytes()
            check(r.sha(ram)==rows[i-u.HUB][13]and ram[0xf474]==(128 if i<tick else bits),
                  'Wrong discovery '+str(i))
    last=(folder/f'w{len(tape)-1}.bin').read_bytes()
    check(last[0xf474]==bits and last[0xf319]==2 and last[0xf080:0xf082]==t.h('2512')and
          rows[-1][11]=='1600','Changed party, fare or map')
    if key in RELEASE:
        check(rows[29417-u.HUB][5]!=rows[29416-u.HUB][5]and
              len({q[5]for q in rows[29417-u.HUB:29579-u.HUB]})==1,'Menu time changed')


def verify(root=ROOT,*,control=None,image=None):
    base=t.parent.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==SHA,'Wrong overlay')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==base[a:a+len(d)]for a,d in info['edits']),
          'Changed Zweig overlay')
    seen=set()
    frames=panels=0
    for key in u.ALL:
        lo=0 if key=='walk'else u.HUB
        pair=[]
        for en,cart in [(False,control),(True,image)]:
            tape,shots=u.inputs(key,en)
            folder=root/('trial'if en else'base')/key
            rows=old.kc.read(folder,r.sha(cart),tape,shots,lo)
            pair.append(rows)
            if lo:
                arrival(folder,key,rows,tape)
        frames+=len(rows)
        left,right=root/'base'/key,root/'trial'/key
        def same(tick):
            return (left/f't{tick}.png').read_bytes()==(right/f't{tick}.png').read_bytes()
        check(same(len(tape)),'Changed return picture')
        if not lo:
            check(pair[0]==pair[1]and all(same(x)for x in shots),'Changed outbound route')
            continue
        check(len(pair[0])==len(pair[1]),'Duration changed')
        pcs=old.compare(pair)
        depth=[(x,y)for x,y in zip(*pair)if x[8]!=y[8]]
        check(len(depth)==(8 if key=='pride'else 6 if key in NPC else 0)
              and all(x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed574 for x,y in depth),
              'Different place substitution')
        ids=[NPC[key][0]]if key in NPC else [0x5c8]+([0x5c9]if key=='news'else[])
        want={m for n in ids for m in info['paths'][n]}
        check(pcs.intersection(info['marks'])==want,'Incomplete speaker')
        seen.update(want)
        if key in NPC:
            n,_,_,x,y=NPC[key]
            line=t.LINES[n][0]
            for i,tick in enumerate(shots):
                check(int(rows[tick-lo][5],16)==info['waits'][line][i],'Wrong page')
                old.ink(right,tick,[(x,y,t.PAGES[line][i])])
            panels+=len(shots)
        else:
            choice(right/'t29474.png',82365)
            choice(right/'t29560.png',{'part':82367,'banter':82369}.get(key,82365))
            panels+=2
            if key=='news':
                old.ink(right,29741,[(16,39,t.PAGES[82384][0])])
                panels+=1
            else:
                check(same(29741),'Changed pub branch')
    check(seen==set(info['marks']),'Short coverage')
    return dict(pairs=len(u.ALL),frames=frames,panels=panels,marks=len(seen))


def gallery(root=ROOT):
    out=[header('The streets of Zweig','PRIVATE PLAYTEST').replace('FENNEL','ZWEIG'),
         '<aside>Take the ferry from Pidona and walk north along the wharf. These controller routes use '
         'the original town residents without changing any flags. Every comparison opens at native size.</aside>']
    def pair(key,tick,other=None):
        before=other or tick
        out.append('<section>'+pic(root,root/f'base/{key}/t{before}.png',f'Before · {before:,}')+
                   pic(root,root/f'trial/{key}/t{tick}.png',f'English · {tick:,}')+'</section>')
    out.append('<h2>From the dock to the pub</h2>')
    pair('walk',28440)
    for key,label in [('animals','Westos Forest · animals'),('inventor','Westos Forest · inventor'),
                      ('village','Kyrdlund · three pages'),('pride','Local pride')]:
        out.append(f'<h2>{label}</h2>')
        if key in GRANTS:
            out.append(f'<p>The map discovery takes effect on frame {GRANTS[key][0]:,} in both versions.</p>')
        if key=='village':
            out.append('<p>Steam splits this clue into three manual pages. The left side shows the single original panel.</p>')
        for t0 in u.inputs(key,True)[1]:
            pair(key,t0,u.inputs(key,False)[1][-1])
    out.append('<h2>The Zestful Zweig</h2><p>The choices open at 29,417. B selects Banter. The party stays together.</p>')
    for key,caption in [('news','Local news'),('banter','Banter'),('back','B shortcut'),('part','Part with ally')]:
        out.append(f'<h3>{caption}</h3>')
        pair(key,29560)
        pair(key,29741)
    return ''.join(out)+'</main></html>'
