"""Evidence for the two workshop jobs and the two capacity redirects."""
from . import foxglove_orders_run as u
from .fennel_preview import STYLE,pic
from .remaster import check

a,c,r,ROOT=u.a,u.a.c,u.r,u.ROOT


def probes(root=ROOT,*,record=False):
    from . import foxglove_pool
    return foxglove_pool.probes(root,a,a.flax,a.flax.layers,u.SHA,record=record)


# Steam reply, final speaker, native ready tick, extra drawing ticks, C0-C3.
REPLIES={
    'weapon':(27432,'A73',29517,0,'2200'),
    'armor':(27405,'A71',29517,1,'2110'),
    'weapons-full':(27443,'A74',29546,2,'2410'),
    'armor-full':(27416,'A72',29546,0,'2240')}


def ink(path,key,info):
    from PIL import Image
    case=key.removesuffix('-slow')
    line=REPLIES[case][0]
    choice,response=u.inputs(key)[2][-2:]
    menu=[(27393,16,39,case.startswith('weapon')),(27395,16,55,case.startswith('armor'))]
    reply=[(line,16 if 'full'in case else 96,127,False)]
    for tick,entries in ((choice,menu),(response,reply)):
        want=set()
        for n,x,y,red in entries:
            for i,row in enumerate(info['rows'][n]):
                pixels=c.latin.compose(row,a.f.batch.FONT)[0]
                want.update((x+dx,y+16*i+dy,red)for dx,dy in pixels)
        with Image.open(path/f't{tick}.png')as im:
            check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
            white=(255,255,255)
            # The selected row pulses through pale red during a long wait.
            got={(i%256,i//256,pixel!=white)for i,pixel in enumerate(im.convert('RGB').getdata())
                 if pixel in (white,(255,24,24),(255,48,49),(255,246,246))}
        check(got==want,f'Wrong letter or selection {key} {tick}')


def ready(rows,tick,stop,op,image,tag):
    cursor=rows[tick-u.START][5]
    check(rows[tick-u.START-1][5]!=cursor and all(row[5]==cursor for row in rows[tick-u.START:stop-u.START]),
          'Wrong wait '+tag)
    pc=int(cursor,16)
    check(image[pc-0xc00000 if pc>=0xc00000 else pc]==op,'Wrong command '+tag)


def verify(root=ROOT,*,control=None,image=None):
    b=a.flax.read()
    info=a.event(b)
    if control is None:
        control=b
    if image is None:
        image=a.build(b)
        check(r.sha(image)==u.SHA,'Wrong orders trial')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==b[p:p+len(d)]
              for p,d in info['edits']),'Changed orders layer')
    visits=[]
    seen=set()
    for key in ('craft',*u.ALL):
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            lo,tape,shots=u.inputs(key)if key!='craft'else u.u.inputs(key,en)
            rows=c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            pair.append(rows)
            if key=='craft':
                continue
            case=key.removesuffix('-slow')
            extra=90 if case!=key else 0
            line,event,tick,draw,flags=REPLIES[case]
            seed=root/'craft'/side
            ram=bytearray((seed/f'w{lo}.bin').read_bytes())
            for addr,(old,new)in u.setup(key).items():
                check(ram[addr:addr+len(old)]==old and len(new)==len(old),'Wrong artisan state')
                ram[addr:addr+len(new)]=new
            check(seed.with_suffix('.keys').read_bytes()[:lo]==tape[:lo] and r.sha(ram)==rows[0][13],
                  'Wrong approach checkpoint')
            check(rows[29344-lo][1:5]==['A71','300','256','288']and rows[29508+extra-lo][1]==event,
                  'Wrong assignment branch')
            ready(rows,29489,29502+extra,0x31,cart,key)
            ready(rows,tick+extra+draw*en,29662+2*extra,0x2c,cart,key)
            end=29764+2*extra
            check(all(x[7]=='1'for x in rows[28382-lo:end-lo])and rows[end-lo][7]=='0','Wrong return')
            w=(folder/f'w{len(tape)-1}.bin').read_bytes()
            check(w[0xf4ca:0xf4cc].hex()==flags and w[0xf319]==2 and rows[-1][2:5]==['307','128','144']
                  and rows[-1][9]=='560'and rows[-1][11]=='2100','Wrong workshop state')
        before,after=pair
        visits.append(len(before))
        if key=='craft':
            check(before==after,'Changed ordinary visit')
        else:
            c.wc.gameplay(before,after)
            check(before[:29344-lo]==after[:29344-lo] and
                  all(x[1]==y[1]and x[8]==y[8]for x,y in zip(before,after)),'Changed caller or depth')
            hits={int(x[5],16)for x in after}&set(info['marks'])
            check(hits=={m for n in (27393,27395,line)for m in info['paths'][n]},'Wrong reply markers')
            seen.update(hits)
            ink(root/key/'trial',key,info)
        for tick in (shots if key=='craft'else shots[:-2])+[len(tape)]:
            frames=[(root/key/side/f't{tick}.png').read_bytes()for side in ('base','trial')]
            check(frames[0]==frames[1],'Changed previous speech or final screen')
    check(seen==set(info['marks']),'Missing marks')
    return dict(pairs=len(visits),ticks=sum(visits),panels=2*len(u.ALL),marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Assigning the artisan</title><style>{STYLE}</style><main>
<small>PIDONA / SHARED WORKSHOP CHOICES / Snes9x</small><h1>Assigning the artisan</h1>
<p>The ordinary controller walk ends with the artisan describing the workshop. These comparisons resume that same walk before the conversation, with the story flag set for recruitment. The two capacity checks also set the number of workers on that job to four.</p>
<p>Each pair uses the same buttons before and after translation. Choices open at 29,489. The long-reading checks add 90 ticks before selecting and 90 before dismissing. Both cartridges give back control at 29,764 or 29,944 respectively.</p>''']
    def panel(key,tick):
        out.append('<section>')
        for side,label in (('base','Before'),('trial','After')):
            out.append(pic(root,root/key/side/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')
    panel('weapon',29322)
    titles=['Craft a weapon','Craft armor','Weapons full · artisan makes armor','Armor full · artisan makes a weapon']
    for key,title in zip(u.MAIN,titles):
        line,event,tick,draw,flags=REPLIES[key]
        out.append(f'<h2>{title}</h2><p>A71 · Steam 27393 and 27395 · {event} reply {line}</p>')
        panel(key,29497)
        panel(key,29642)
    out.append('<h2>Returning control</h2><p>The game assigns the artisan to the same job. The two versions show the same street and party after the handoff.</p>')
    panel('weapon',29830)
    return ''.join(out)+'</main></html>'
