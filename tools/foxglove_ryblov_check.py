"""Ryblov controller comparisons from power-on, plus one business flag probe."""
from . import foxglove_ryblov_run as u,foxglove_muse_check as q,foxglove_pool as pool
from .fennel_preview import STYLE,pic
from .remaster import check

t,r,ROOT=u.t,u.r,u.ROOT


def probes(root=ROOT,*,record=False):
    return pool.probes(root,t,t.parent,t.parent.fields,u.SHA,record=record)


LOCATIONS={'701':(16,23),'702':(16,135),'706':(32,39),'707':(16,23),'6FF':(16,143),'700':(16,135),
           '703':(48,39),'704':(16,47),'705':(16,47)}


def panels(key):
    p=t.PAGES
    _,_,shots=u.inputs(key,True)
    if key in u.MOVES:
        x,y=LOCATIONS[key]
        pages=p[t.LINES[int(key,16)][0]]
        return {i:[(x,y,rows,False)]for i,rows in zip(shots,pages)}
    if key in u.OPTIONS:
        current={'part':46534,'banter':46536}.get(key,46532)
        out={shots[0]:[(96,151,p[46529][0],False)]+[(80,39+16*j,p[n][0],current==n)
              for j,n in enumerate((46532,46534,46536))]}
        if key=='news':
            for i,words in zip(shots[1:],p[46553]):
                out[i]=[(96,151,words,False)]
        return out
    return {}

# Expected first dispatch, release and each English text wait.
TIMES={'701':(28954,29176,28992),'702':(28859,29081,28892),'706':(29112,29334,29130),
       '707':(29368,29590,29396),'6FF':(30163,30603,30196,30406),
       '700':(30709,31149,30725,30972),'703':(30611,31051,30637,30836),
       '704':(30633,31291,30674,30886,31109),'705':(30778,31218,30822,31009)}
FLAMES={'703':('8996b591d92557cf','3533757c340bebf7',21),
        '704':('3fa29552e04498cd','3bb4dbd322d1a2db',37),
        '705':('04cefe9bc9652bc3','a195cc2fc01f731a',37),
        'news':('6ddcb97e08ec9686','fe9df10f1d009767',128)}


def ink(path,tick,rows):
    from PIL import Image
    white=(255,255,255)
    reds=((255,89,90),(255,64,65),(255,40,41))
    want=set()
    for x,y,words,red in rows:
        for i,row in enumerate(words):
            bits=q.c.latin.compose(row,t.f.batch.FONT)[0]
            want.update((x+dx,y+16*i+dy,red)for dx,dy in bits)
    with Image.open(path/f't{tick}.png')as im:
        check(im.size==(256,224),'Different text mode')
        got={(i%256,i//256,value!=white)for i,value in enumerate(im.convert('RGB').getdata())
             if value in reds or value==white}
    check(want==got,f'Different lettering or selection at {tick} in {path.name}')


def checks(root,key,cart,en,info):
    folder=root/('trial'if en else'base')/key
    lo,tape,shots=u.inputs(key,en)
    rows=q.c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
    def ram(tick):
        w=(folder/f'w{tick}.bin').read_bytes()
        check(rows[tick-lo][13]==r.sha(w),'Wrong RAM snapshot')
        return w
    if key=='walk':
        check([rows[i][2]for i in u.STOPS]==['0DC','0DA','0DA','0DB','0E0']and
              rows[-1][3:5]==['168','96']and rows[-1][11]=='2000','Missed port or Ryblov')
        for i in u.STOPS:
            ram(i)
        return rows
    state=bytearray((folder.parent/'walk'/f'w{lo}.bin').read_bytes())
    if key=='firm':
        check(state[0xf4d6]==0,'Trade already unlocked')
        state[0xf4d6]=2
    check(ram(lo)==state,'Wrong checkpoint or assistance '+key)
    if key in u.MOVES:
        start,end,*times=TIMES[key]
        check(rows[start-lo][1]==key and rows[end-lo][7]=='0'and rows[start-lo-1][7]=='0'and
              all(x[7]=='1'for x in rows[start-lo:end-lo]),'Different conversation timing '+key)
        if en:
            line=t.LINES[int(key,16)][0]
            pcs=info['waits'][line][:-1]+[info['events'][int(key,16)][1]]
            check(len(pcs)==len(times),'Different page count')
            for tick,pc in zip(times,pcs):
                check(int(rows[tick-lo-1][5],16)!=pc and
                      all(int(x[5],16)==pc for x in rows[tick-lo:tick-lo+25]),'Different wait '+key)
    elif key=='firm':
        check(rows[30611-lo][1:3]==['ACF','0E0']and rows[30612-lo][1]=='AE2'and
              rows[-1][5:8]==['FCAD63','AD65','1'],'Trade branch not reached')
    else:
        target,end={'part':('B30',30575),'news':('6FC',30793)}.get(key,('B34',30579))
        check(rows[30135-lo][1]=='6FB'and rows[end-lo-1][7]=='1'and rows[end-lo][7]=='0'and
              rows[-1][1]==target,'Changed pub option or return')
        check(rows[30175-lo][5]!=rows[30176-lo][5]and
              len({x[5]for x in rows[30176-lo:30351-lo]})==1,'Changed menu clock')
        if key=='news':
            check(rows[30384-lo][1]=='6FC'and rows[30584-lo][1]=='6FC','Missing rumor')
    end=ram(len(tape)-1)
    if key=='700':
        check(state[0xf476]==0,'Already mapped')
        state[0xf476]=8
    check(state[0xf000:0xf30a]==end[0xf000:0xf30a]and state[0xf310:0xf500]==end[0xf310:0xf500],
          'Changed party, wallet or quest state '+key)
    return rows


def compare_frames(root,key):
    from PIL import Image
    _,tape,shots=u.inputs(key,True)
    a,b=(root/side/key for side in ('base','trial'))
    text=panels(key)
    for tick in (*shots,len(tape)):
        if tick in text:
            ink(b,tick,text[tick])
            continue
        paths=[folder/f't{tick}.png'for folder in (a,b)]
        before,after=[p.read_bytes()for p in paths]
        if before==after:
            continue
        check(key in FLAMES and tick==len(tape),'Unexpected non-text picture '+key)
        first,last,number=FLAMES[key]
        check(r.sha(before).startswith(first)and r.sha(after).startswith(last),'Different lighting '+key)
        with Image.open(paths[0])as im,Image.open(paths[1])as im2:
            count=sum(v!=w for v,w in zip(im.convert('RGB').getdata(),im2.convert('RGB').getdata()))
            check(count==number,f'Different lighting count {key} {count}')
    return len(text)


def verify(root=ROOT,*,control=None,image=None):
    parent=t.parent.read()
    info=t.event(parent)
    if control is None:
        control=parent
    if image is None:
        image=t.build(parent)
        check(r.sha(image)==u.SHA,'Unexpected Ryblov layer')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==parent[a:a+len(d)]for a,d in info['edits']),
          'Changed Ryblov overlay')
    seen=set()
    ticks=pictures=0
    for key in u.ALL:
        old=checks(root,key,control,False,info)
        new=checks(root,key,image,True,info)
        q.c.wc.gameplay(old,new)
        if key=='walk':
            check(old==new,'Power-on trace changed')
        else:
            first=TIMES[key][0]if key in TIMES else 30611 if key=='firm'else 30135
            lo=u.inputs(key,True)[0]
            check(old[:first-lo]==new[:first-lo],'Different approach '+key)
        hit={int(x[5],16)for x in new}&set(info['marks'])
        want=[int(key,16)]if key in u.MOVES else[0x6fb,0x6fc]if key=='news'else[0x6fb]if key in u.OPTIONS else[]
        check(hit=={pc for n in want for line in t.LINES[n]for pc in info['paths'][line]},'Unexpected route '+key)
        seen.update(hit)
        ticks+=len(new)
        pictures+=compare_frames(root,key)
    check(seen==set(info['marks']),'Missing Ryblov lettering')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=pictures,marks=len(seen),scripts=len(t.LINES),records=len(t.PAGES))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ryblov · From port to tavern</title><style>{STYLE}h3{{margin-bottom:0}}</style><main>
<small>PIDONA → RYBLOV / Snes9x</small><h1>From port to tavern</h1>
<p>Katarina buys the Ryblov ticket and enters town. The two recordings agree from power-on through the pub stairs. The conversations below branch from checkpoints in that same walk. Only the final business check changes a flag.</p>
<section>''']
    for tick,title in ((27780,'The quay'),(28837,'Streets'),(29984,'Pub counter'),(30459,'Upstairs')):
        out.append(pic(root,root/'trial/walk'/f't{tick}.png',f'{title} · {tick:,}'))
    out.append('</section>')
    def pair(key,old,new):
        out.append('<section>')
        for side,label,tick in (('base','Before',old),('trial','After',new)):
            out.append(pic(root,root/side/key/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')
    out.append('<h2>Four street conversations</h2>')
    topics={'701':'Ludwig’s campaign','702':'The leading trader','706':'Looking for Tatyana',
            '707':'The Rzhyev heir','6FF':'The tower','700':'The desert route','703':'Religious treasure',
            '704':'A fallen kingdom','705':'The Child of Destiny','news':'A runaway daughter',
            'part':'Part with ally','banter':'Banter','back':'B selects the last response'}
    for key in (*u.MOVES,*u.OPTIONS):
        if key=='6FF':
            out.append('<h2>Overhearing the patrons</h2>')
        if key=='news':
            out.append('<h2>At the counter</h2><p>The translated greeting and menu appear on the original tick. The third response and the B shortcut reach the same exchange.</p>')
        n=key if key in u.MOVES else'6FB → 6FC'if key=='news'else'6FB'
        out.append(f'<h3>{n} · {topics[key]}</h3>')
        if key=='707':
            out.append('<p>The native wide window keeps all three lines on screen. The small version scrolled away the first line.</p>')
        before=u.inputs(key,False)[2]
        after=u.inputs(key,True)[2]
        if len(before)<len(after):
            out.append('<p>Steam splits this speech across an extra manual pause. The same original frame appears twice for comparison.</p>')
        for i,tick in enumerate(after):
            pair(key,before[min(i,len(before)-1)],tick)
    out.append('<h2>After dismissal</h2><p>The fireplace and candles advance differently when a reading pause is added. Both sides return control together, with the same position, time, funds, party and story flags.</p>')
    pair('news',30939,30939)
    out.append('<h2>Business branch · assisted</h2><p>Setting the business flag before talking to the same upstairs patron takes the original Japanese company prompt. This checks access to the existing branch and stops at the prompt.</p>')
    pair('firm',30873,30873)
    return ''.join(out)+'</main></html>'
