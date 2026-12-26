"""Controller and name checks for the merchant in Pidona."""
from . import foxglove_firm_run as u, foxglove_craft_check as c
from .fennel_preview import STYLE,pic
from .remaster import check

a,r,ROOT=u.t,u.r,u.ROOT


def probes(root=ROOT,*,record=False):
    from . import foxglove_pool
    return foxglove_pool.probes(root,a,a.flax,a.flax.layers,u.SHA,record=record)


ACCEPT=('accept','depart','slow')
CANCEL=('first','second',*u.ASSISTED)


def panels(key):
    for n,index,point in u.schedule(key,True):
        if n in (2,6,8,12,22):
            continue
        if key in CANCEL and n==(24 if key=='second'else 14):
            line,part=66083,0
        elif n==1:
            line,part=65873,0
        elif n==3:
            line,part=65884,int(not index)
        elif n in(4,5):
            line,part=65893,0 if n==4 else 1 if index else 2
        elif n==7:
            line,part=65912,0
        elif 9<=n<=11:
            line,part=65917,n-9
        elif n in(13,23):
            line=65933 if n==13 else 66021
            decline=key in CANCEL and (key=='second')==(n==23)
            x=32 if key=="guest"else 56
            yield point-15,[(line,0,x,63,not decline),(line+2,0,x,79,decline)]
            continue
        elif 14<=n<=21:
            line=65954
            part=n-14+sum(start<=n for start in u.EXTRA if start>=14)-int(index)
        else:
            line,part=66039,n-24
        if line in (65884,65912):
            x,y=16,47
        elif line==66083:
            x,y=56,31
        else:
            x,y=16,15
        yield point-15,[(line,part,x,y,False)]
    if key in ACCEPT:
        yield point+370,[(66077,0,56,31,False)]


def ink(folder,key,after,info):
    from PIL import Image
    name={'guest':'Thomas','stock':'Thomas','I':'I','WWWWWWWW':'WWWWWWWW'}.get(key,'Luna')
    hits=set()
    lo=int(after[0][0])
    count=0
    for tick,items in panels(key):
        want=set()
        for n,part,x,y,red in items:
            for i,row in enumerate(info['rows'][n][part]):
                pixels=c.latin.compose(row.replace('@',name),a.f.batch.FONT)[0]
                want.update((x+dx,y+16*i+dy,red)for dx,dy in pixels)
            hits.update(info['pieces'][n,part,n==65873 and key=='guest'])
            if n==65873:
                hits.update(info['pieces'][n,1,False])
        white=(255,255,255)
        with Image.open(folder/f't{tick}.png')as im:
            check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
            got={(i%256,i//256,rgb!=white)for i,rgb in enumerate(im.convert('RGB').getdata())
                 if rgb[0]==255 and abs(rgb[1]-rgb[2])<=3}
        check(got==want,f'Wrong ink {key} {tick}, {n} {part}, missing {len(want-got)} and extra {len(got-want)}')
        if n not in (66083,66077) and(n,part)!=(66039,3):
            check(all(int(x[5],16)==info['waits'][n,part]for x in after[tick-lo:tick-lo+15]),
                  'Wrong pause '+str(tick))
        count+=1
    return hits,count


def approach(root,key,side,tape,rows):
    if key=='accept':
        seed=u.SEED
        lo=u.START
        check((seed/'sha256.txt').read_text().strip()==a.flax.SHA,'Wrong old town checkpoint')
        check(rows[173951-lo][1:3]==['52A','2E8']and rows[174801-lo][2:5]==['2EE','184','96'],
              'Missed the guest room')
    else:
        seed=root/'accept'/side
        lo=u.MEET
    data=bytearray((seed/f'w{lo}.bin').read_bytes())
    for address,(old,new)in u.setup(key).items():
        check(data[address:address+len(old)]==old and len(old)==len(new),'Invalid role fixture')
        data[address:address+len(old)]=new
    check(seed.with_suffix('.keys').read_bytes()[:lo]==tape[:lo]and rows[0][13]==r.sha(data),'Wrong starting state')


def outcome(folder,key,lo,rows):
    final=rows[-1]
    w=(folder/f'w{final[0]}.bin').read_bytes()
    end=list(u.schedule(key,True))[-1][2]+6
    releases=[int(row[0])for i,row in enumerate(rows)if int(row[0])>=u.MEET and rows[i-1][7]!=row[7]]
    targets=[174818,end]
    if key in ACCEPT:
        targets.extend((end+211,end+370))
        check(w[0xf48d]==1 and w[0xf4d6:0xf4da]==a.h('02001000')and final[1]=='544','Missed contract')
    else:
        check(w[0xf48d]==0 and w[0xf4d6:0xf4da]==a.h('0000f000')and final[1]==('B49'if key=='guest'else'545'),
              'Missed refusal')
    check(releases==targets and rows[174818-lo][1]=='542','Wrong timing '+key)
    check(w[0xf319]==(2 if key=='guest'else 1)and final[9]=='730'and final[11]=='2624','Changed party or money')
    if key=='depart':
        check(final[2:5]==['2E8','320','152'],'Missed return to hall')
    else:
        check(final[2]=='2EE','Missed guest room')


def final_image(folder,key,tick):
    from PIL import Image,ImageChops
    left,right=[Image.open(folder/side/f't{tick}.png').convert('RGB')for side in ('base','trial')]
    diff=ImageChops.difference(left,right)
    expected=32 if key=='guest'else 36 if key in ('accept','slow','second')else 0
    check(sum(px!=(0,0,0)for px in diff.getdata())==expected and
          diff.getbbox()==((162,76,174,87)if expected else None),'Changed end screen '+key)
    return int(bool(expected))


def verify(root=ROOT,*,control=None,image=None):
    b=a.flax.read()
    info=a.event(b)
    if control is None:
        control=b
    if image is None:
        image=a.build(b)
        check(r.sha(image)==u.SHA,'Wrong Fullbright candidate')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==b[p:p+len(d)]for p,d in info['edits']),
          'Changed merchant layer')
    total=shots=flames=0
    seen=set()
    for key in u.ALL:
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            lo,tape,times=u.inputs(key,en)
            rows=c.wc.kc.read(folder,r.sha(cart),tape,times,lo)
            approach(root,key,side,tape,rows)
            outcome(folder,key,lo,rows)
            pair.append(rows)
        before,after=pair
        c.wc.gameplay(before,after)
        check(before[:174818-lo]==after[:174818-lo],'Different encounter')
        for x,y in zip(*pair):
            if x[1]!=y[1]or x[8]!=y[8]:
                tick=int(x[0])
                native_name=174940<=tick<=174990 and (x[1],x[8],y[1],y[8])==('542','1','542','0')
                reject=180343 if key=='second'else 177943
                refusal=key in CANCEL and reject<=tick<reject+2 and (
                    x[1],x[8],y[1],y[8])==('543'if key=='second'else'542','0','545','1')
                check(native_name or refusal,'Unexpected call '+str(tick))
        drawn,count=ink(folder,key,after,info)
        actual={int(row[5],16)for row in after}&set(info['marks'])
        check(actual==drawn,'Wrong role or missed page '+key)
        seen.update(actual)
        total+=len(after)
        shots+=count
        flames+=final_image(root/key,key,len(tape))
    check(seen==set(info['marks']),'Missing English blocks')
    return dict(pairs=len(u.ALL),ticks=total,panels=shots,marks=len(seen),fireplaces=flames)


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Fullbright’s proposal</title><style>{STYLE}</style><main>
<small>PIDONA / AFTER GON’S RESCUE / Snes9x</small><h1>Fullbright’s proposal</h1>
<p>Thomas, named Luna at character creation, returns from the Archfiend Palace. These walks resume Flax’s controller-only return at tick 169,770. His relative opens the conversation upstairs. The alternate names at the end use assisted checkpoints.</p>
<p>The full proposal has seven more stops in English. Where one stop in Japanese spans two in English, the left frame repeats for comparison. The two tracks make their choices on the same story beats. Select any frame to see the original capture.</p>''']
    def panel(key,left,right):
        out.append('<section>')
        for side,tick,label in (('base',left,'Before'),('trial',right,'After')):
            out.append(pic(root,root/key/side/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')
    for tick in (173783,173951,174801):
        panel('accept',tick,tick)
    for key,title in (('accept','Hear the offer and accept'),('first','Decline before the explanation'),
                      ('second','Hear the explanation and decline')):
        out.append(f'<h2>{title}</h2>')
        for tick,items in panels(key):
            line=items[0][0]
            if key!='accept'and line not in(65933 if key=='first'else 66021,66083):
                continue
            if line==66077:
                out.append('<h3>Speaking to Fullbright again</h3>')
            out.append('<p>Steam '+' and '.join(str(item[0])for item in items)+'</p>')
            turn=next((i for i,extra,press in u.schedule(key,True)if press-15==tick),None)
            old=next((press-15 for i,extra,press in u.schedule(key,False)if i==turn),tick)
            panel(key,old,tick)
    out.append('''<h2>After accepting</h2><p>The first pair captures the different flame animation behind Fullbright. The two screens match exactly once Thomas returns to the hall.</p>''')
    panel('depart',181799,181799)
    panel('depart',182100,182100)
    out.append('''<h2>Assisted · Who does the merchant address?</h2>
<p>The original name command follows a renamed Thomas. When Katarina leads with Thomas in the party, the merchant still addresses Thomas. These four tests change the name or party just before meeting Fullbright.</p>''')
    for key,title in zip(u.ASSISTED,('Thomas','I','Eight W letters','Katarina leads')):
        out.append(f'<h3>{title}</h3>')
        panel(key,175041,175041)
    return ''.join(out)+'</main></html>'
