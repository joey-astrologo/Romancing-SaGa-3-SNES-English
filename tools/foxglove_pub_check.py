"""Tavern options, the barred departure and the Pidona ferry desk."""
from . import foxglove_pub_run as u, foxglove_pool as pool, foxglove_craft_check as c
from .fennel_preview import STYLE,pic
from .remaster import check

a,r,ROOT=u.t,u.r,u.ROOT


def probes(root=ROOT,*,record=False):
    def previous():
        # Flax introduced bank 75. Older scripts cannot set any of its bits.
        prev=a.alyssum.parent
        return [*prev.f.layers(),prev.o.event(prev.f.read()),*a.alyssum.layers()]
    return pool.probes(root,a,a.alyssum,previous,u.SHA,record=record)


END={'banter':28302,'back':28286,'news':27923,'part':28279,'stay':27975,'hint':25466,'tickets':25807}
READY={'banter':(27842,27992,28175),'back':(27800,27941,28123)}


def panels(key):
    if key=='tickets':
        return {}
    if key=='hint':
        return {25410:[(63753,0,64,143,False)]}
    out={}
    def menu(tick,line):
        out[tick]=[(63770,0,16,15,False)]+[(n,0,32,135+16*i,n==line)for i,n in enumerate((63773,63775,63777))]
    menu(27772,63775)if key in ('part','stay')else menu(27745,63773)
    if key=='banter':
        menu(27793,63777)
    if key in READY:
        for i,tick in enumerate(u.inputs(key)[2][-3:]):
            out[tick]=[(63788,i,16,15,False)]
    return out


def ink(folder,tick,items):
    from PIL import Image
    want=set()
    for n,page,x,y,red in items:
        for i,row in enumerate(a.LAYOUT[n][page]):
            pixels=c.latin.compose(row,a.f.batch.FONT)[0]
            want.update((x+dx,y+16*i+dy,red)for dx,dy in pixels)
    white=(255,255,255)
    with Image.open(folder/f't{tick}.png')as im:
        check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
        got={(i%256,i//256,px!=white)for i,px in enumerate(im.convert('RGB').getdata())
             if px in(white,(255,24,24),(255,174,172),(255,198,197))}
    check(want==got,f'Wrong pub ink {tick} missing {len(want-got)}, extra {len(got-want)}')


def stops(key,rows,info,lo,en):
    start=25277 if key in ('hint','tickets')else 27579
    caller='500'if key=='hint'else'4F6'if key=='tickets'else'501'
    check(rows[start-lo][1]==caller and rows[start-lo-1][7]=='0'and rows[END[key]-lo][7]=='0'and
          all(x[7]=='1'for x in rows[start-lo:END[key]-lo]),'Changed start or return '+key)
    if key=='tickets':
        return
    frames=[25302]if key=='hint'else[27620,*READY.get(key,())]
    if key=='hint':
        cursors=[info['events'][0x500][1]if en else 0xfb556f]
    else:
        cursors=[info['waits'][63777][0]if en else 0xfb55a3]
        if key in READY:
            cursors+=info['waits'][63788]if en else[0xfb55d0,0xfb55e1,0xfb55f7]
    for tick,pc in zip(frames,cursors):
        check(int(rows[tick-lo-1][5],16)!=pc and all(int(x[5],16)==pc for x in rows[tick-lo:tick-lo+18]),
              'Different prompt timing '+key)


def verify(root=ROOT,*,control=None,image=None):
    b=a.alyssum.read()
    info=a.event(b)
    if control is None:
        control=b
    if image is None:
        image=a.build(b)
        check(r.sha(image)==u.SHA,'Wrong pub trial')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==b[p:p+len(d)]for p,d in info['edits']),
          'Changed pub layer')
    ticks=images=0
    seen=set()
    for key in u.ALL:
        lo,tape,shots=u.inputs(key)
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            rows=c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            if lo:
                seed=root/'banter'/side
                data=bytearray((seed/f'w{lo}.bin').read_bytes())
                check(data[0xf4d1]==0 and seed.with_suffix('.keys').read_bytes()[:lo]==tape[:lo],
                      'Wrong checkpoint')
                if key=='hint':
                    data[0xf4d1]=0x30
                check(rows[0][13]==r.sha(data),'Wrong initial state')
            w=(folder/f'w{len(tape)-1}.bin').read_bytes()
            check(w[0xf4d1]==(0x40 if key=='hint'else 0)and w[0xf319]==2 and w[0xf080:0xf082]==a.h('2512')
                  and rows[-1][9]=='560'and rows[-1][11]=='2100','Changed party, flags or funds')
            stops(key,rows,info,lo,en)
            pair.append(rows)
        before,after=pair
        c.wc.gameplay(before,after)
        if key=='tickets':
            check(before==after,'Changed ordinary ferry')
        elif key!='hint':
            check(before[:27579-lo]==after[:27579-lo],'Changed pub approach')
        for x,y in zip(before,after):
            if x[1]!=y[1]or x[8]!=y[8]:
                check(key=='hint'and 25290<=int(x[0])<=25294 and x[1]==y[1]=='500'and x[8]=='1'and y[8]=='0',
                      'Changed caller or depth')
        frames=panels(key)
        marks=set()
        for tick in [*shots,len(tape)]:
            if tick in frames:
                ink(folder,tick,frames[tick])
                for n,*_ in frames[tick]:
                    marks.update(info['paths'][n])
            else:
                filename=f't{tick}.png'
                check((folder/filename).read_bytes()==(folder.parent/'base'/filename).read_bytes(),
                      'Changed handoff '+key)
        hits={int(x[5],16)for x in after}&set(info['marks'])
        check(hits==marks,'Wrong dialogue path')
        seen.update(hits)
        images+=len(frames)
        ticks+=len(after)
    check(seen==set(info['marks']),'Missing pub lines')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=images,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · The My Pidona and the port</title><style>{STYLE}</style><main>
<small>PIDONA / TAVERN AND PORT / Snes9x</small><h1>At the My Pidona</h1>
<p>Katarina travels from Myules with Tatyana, here under the alias Souffle. Both recordings start at power-on. The other visits resume those walks before speaking to the bartender or the clerk.</p>
<p>Steam 63770 says “Welcome to the My Pidona.” This trial keeps the wording pending editorial review. Steam 63773, 63775 and 63777 supply the three choices.</p>''']
    for key,title,ticks in (
            ('banter','501 · Banter and local specialties · 63788',[27745,27793,27960,28142,28280]),
            ('news','What’s new? · Shared reply 8B9 is unchanged',[27900]),
            ('part','Part with ally · Tatyana stays',[27772,27900]),
            ('back','Press B · Original Banter shortcut',[27905]),
            ('tickets','Ordinary ferry service',[25430]),
            ('hint','Assisted · 500 · The Maximus clue · 63753',[25410])):
        out.append(f'<h2>{title}</h2>')
        if key=='hint':
            out.append('<p>Only this route sets CE to 3 before walking to the port. Both games update CE to 4 at tick 25,302.</p>')
        for tick in ticks:
            out.append('<section>')
            for side,label in (('base','Before'),('trial','After')):
                out.append(pic(root,root/key/side/f't{tick}.png',f'{label} · {tick:,}'))
            out.append('</section>')
    return ''.join(out)+'</main></html>'
