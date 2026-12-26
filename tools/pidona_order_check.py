"""Recheck both Quince and joined Order recordings, including all visible text."""
from . import pidona_order_run as u, pidona_workshop_check as wc, quince_check as qc, latin
from .fennel_preview import STYLE,pic
from .remaster import check

o,r,kc,ROOT=u.o,u.r,wc.kc,u.ROOT
CLERICS={
    'cain':{32988:(64377,0,16,23),33166:(64383,0,16,23),33380:(64383,1,16,23)},
    'order':{27631:(64717,0,96,39),28820:(64751,0,16,143),28987:(64751,1,16,143),29155:(64751,2,16,143)},
    'west':{29055:(64742,0,24,119),29130:(64742,1,24,119)},
    'east':{29125:(64726,0,48,39),29560:(64735,0,16,23)},
    'nora':{28696:(64415,0,24,31)},
    'spear':{28696:(64420,0,24,31)},
    'sign':{27490:(64810,0,84,31)},
}
REPLY={29370:(64772,0,16,23),29585:(64772,1,16,23)}
PIRATES={
    28860:(64477,0,16,55),29060:(64477,1,16,55),29250:(64477,2,16,55),
    29360:(64491,0,48,127),29535:(64538,0,16,87),29660:(64550,0,16,71),
    29870:(64559,0,16,39),29988:(64559,1,16,39),30085:(64571,0,16,87),
    30267:(64585,0,48,103),30467:(64611,0,16,39),30585:(64611,1,16,39),
}
RED=((255,206,205),(255,182,180),(255,157,156),(255,133,131))


def screens(key):
    if key in u.ORDER:
        return {**PIRATES,30867:(64703 if key=='herman'else 64696,0,64,55)}
    if key in u.REPLY:
        return REPLY
    if key in u.NORA[2:]:
        return {28696:(64427,0,24,31),28896:(64427,0,24,31)}
    return CLERICS[key]


def ink(folder,key,info):
    from PIL import Image
    hero=u.ORDER.get(key,u.REPLY.get(key,6))
    def page(n,j,x,y):
        rows=(info['voices'][n,hero]if n in o.ROLES else info['pages'][n])[j]
        return {(x+a,y+16*i+b)for i,line in enumerate(rows)for a,b in latin.compose(line,o.f.batch.FONT)[0]}
    for tick,target in screens(key).items():
        white=page(*target)
        red=set()
        if key in u.REPLY:
            white.update(page(*CLERICS['order'][29155]))
        if key in u.NORA[2:]and tick==28896:
            selected=u.NORA.index(key)-2
            for j,n in enumerate(o.MENU):
                (red if j==selected else white).update(page(n,0,16,135+16*j))
        path=folder/f't{tick}.png'
        with Image.open(path)as image:
            check(image.size==(256,224)and image.format=='PNG','Incorrect capture')
            pixels=list(image.convert('RGB').getdata())
        colors={(255,255,255):white}
        if red:
            colors[RED[selected]]=red
        for color,want in colors.items():
            actual={(i%256,i//256)for i,v in enumerate(pixels)if v==color}
            check(actual==want,f'Wrong mask {path} {sorted(want^actual)[:4]}')


def read(folder,key,english,digest):
    lo,tape,shots,_=u.inputs(key,english)
    rows=kc.read(folder,digest,tape,shots,lo)
    tail=rows[-1]
    endings={
        'order':('518','2F8','264','176','0'),'cain':('A77','307','104','128','1'),
        'west':('517','1E4','96','120','0'),'east':('516','1E5','144','136','0'),
        'sign':('519','001','104','80','0'),
        **{name:(event,'307','112','152',busy)for name,event,busy in zip(
            u.NORA,('50D','50E','B3C','AA9','AAB','50F'),'000110')}}
    what='order'if key in u.REPLY else key
    expected=('B49','2F8','256','328','0')if key in u.ORDER else endings[what]
    if key in u.REPLY and not english:
        expected=('BEF'if key=='reply7'else'BEE',*expected[1:])
    check((*tail[1:5],tail[7])==expected and tail[11]=='2100','Unexpected outcome '+key)
    ram=(folder/f'w{len(tape)-1}.bin').read_bytes()
    check(ram[0xf4be]==u.ORDER.get(key,u.REPLY.get(key,6)),'Changed protagonist')
    if key in u.NORA or key=='cain':
        added=key in ('cain','recruit')
        check((ram[0xf100],ram[0xf319])==((0x19,3)if added else (0,2)),'Wrong party')
    if key in u.ORDER:
        check(ram[0xf4d1]==0x20 and rows[30867-lo][1]==('513'if key=='herman'else'512'),
              'Wrong pirate or ceremony flag')
    if key=='order':
        check(rows[27886][1]=='51D'and rows[28029][7]=='0'and rows[29176][7]=='0',
              'Wrong quiet entrance or desk exit')
    return rows


def routes(root,digest,info,*,control=ROOT,reference=None):
    frames=screens_checked=images=0
    visited=set()
    for key in u.ALL:
        folder=root/key/'trial'
        base=read(control/key/'base',key,False,o.PARENT)
        trial=read(folder,key,True,digest)
        wc.gameplay(base,trial)
        if key in u.CHECKS:
            start=32831 if key=='cain'else 27531
            check(base[:start]==trial[:start],'Changed cold entrance')
        if reference is not None:
            directory=reference/key/'trial'
            check(read(directory,key,True,u.SHA)==trial,'Changed integrated trace '+key)
            for png in directory.glob('t*.png'):
                check(png.read_bytes()==(folder/png.name).read_bytes(),'Changed integrated frame '+str(png))
                images+=1
        cursors={int(row[5],16)for row in trial}
        visited.update(cursors)
        for (line,hero),path in info['paths'].items():
            active=(u.ORDER if line==64491 else u.REPLY)
            yes=key in active and path==info['paths'][line,active[key]]
            check(cursors.intersection(path)==(set(path)if yes else set()),'Wrong voice '+key)
        ink(folder,key,info)
        screens_checked+=len(screens(key))
        frames+=len(trial)
    check(visited.issuperset(info['marks'])and all(pc in visited for _,pc in info['pauses']),
          'Unvisited dialogue or pause')
    return dict(routes=len(u.ALL),frames=frames,ink=screens_checked,marks=len(info['marks']),
                image_pairs=images)


def legacy_bank(folder,marks):
    # The first Quince EF path had a known cycle difference. Preserve its answer
    # sweep for reference, and require the corrected timing on the joined image.
    data=(folder/'routes.bin').read_bytes()
    check((folder/'sha256.txt').read_text()==u.SHA and
          r.sha(data)=='0b2fe9cff6f1eb200baad182def2b666826dc0ababef93ee01412c86738e7ea0'and
          r.sha((folder/'edges.tsv').read_bytes())=='d9f04b8545af3cd8118a57c1081df3c405de73ef198a80b874c5f7b026a2bf7a',
          'Legacy controls changed')
    check({0x4d0000+i for i,v in enumerate(data[-65536:])if v==49}==set(marks),'Legacy marker mismatch')


def verify(root=ROOT):
    base=o.parent()
    check(r.sha(base)==o.PARENT and r.sha(o.build(base))==u.SHA,'Changed study')
    info=o.event(base)
    legacy_bank(root/'bank',info['marks'])
    return routes(root,u.SHA,info,control=root)


def joined(root,image,reference=ROOT):
    info=o.event(o.parent())
    check(all(image[a:a+len(raw)]==raw for a,raw in info['edits']),'Order edits missing')
    return routes(root,r.sha(image),info,control=reference,reference=reference)


def gallery(root=ROOT,reference=ROOT,title='Order study'):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pidona · {title}</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / PIDONA • Snes9x</small><h1>The Divine Order and the workshop</h1>
<p>On the left, Quince’s first reader trial. On the right, {title}. Each picture links to the original frame.
Two cold starts take Katarina and Tatyana from Myules to Pidona. The later sections use labeled changes to story flags or roles to see other dialogue.</p>
<nav><a href="#town">Walks</a><a href="#nora">Nora</a><a href="#jackal">Jackal</a><a href="#voices">Voices</a></nav>''']
    def pair(key,frame,caption,other=None):
        prev=frame if other is None else other
        out.append('<section>'+pic(root,reference/key/'base'/f't{prev}.png',f'Quince · frame {prev}')+
                   pic(root,root/key/'trial'/f't{frame}.png',f'{caption} · frame {frame}')+'</section>')
    out.append('<h2 id="town">Controller walks</h2><p>Cain speaks after Nora joins. The Order walk takes the northwestern door. East and west rooms share its corridor checkpoint with no memory changes.</p>')
    for k in ('cain','order','east','west'):
        for frame,(n,*_)in screens(k).items():
            pair(k,frame,'Steam '+str(n),29130 if k=='west'else frame)
    out.append('<h2 id="nora">Assisted workshop options</h2><p>Changing the workshop state keeps Nora in the basement. The last four examples use the directional buttons to select each menu row. Steam’s “Please to meet ya.” is retained for review.</p>')
    for key in u.NORA:
        if key in u.NORA[:3]:
            pair(key,28696,'Steam '+str(screens(key)[28696][0]))
        if key in u.NORA[2:]:
            pair(key,28896,'Steam '+str(o.MENU[u.NORA.index(key)-2]))
            pair(key,29040,'After selection')
    out.append('<h2 id="jackal">Assisted ceremony</h2><p>Story and pirate flags expose the ceremony on the same walk. Katarina remains the speaker. The earlier pilot already translated 64550. The final two lines depend on Black or Herman. The flag probe does not recruit a pirate or demonstrate that character’s sprite.</p>')
    for tick,(n,*_)in screens('black6').items():
        ref={29535:29490,29988:29870,30085:30267,30267:30467,30467:30680,30585:30680}
        pair('black6',tick,'Steam '+str(n),ref.get(tick,tick))
    pair('herman',30867,'Steam 64703')
    pair('black6',33200,'Battle entry')
    pair('sign',27490,'Steam 64810 · closed door')
    out.append('<h2 id="voices">Assisted speaker checks</h2><p>Each role uses the same walking sprite. The first frame catches the automatic shout. The second and third frames show the two parts of the extra reply in the priest’s room.</p>')
    for role,who in enumerate(kc.PEOPLE):
        out.append('<details><summary>'+who+'</summary>')
        pair('black'+str(role),29360,'Steam 64491')
        for frame in REPLY:
            pair('reply'+str(role),frame,'Steam 64772',29370)
        out.append('</details>')
    return '\n'.join(out+['</main></html>'])


if __name__=='__main__':
    print(verify())
    (ROOT/'index.html').write_text(gallery())
