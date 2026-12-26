"""Ordinary Pidona conversations after the crossing from Myules."""
from . import foxglove_town_run as u, foxglove_follow_check as prev, latin
from .fennel_preview import STYLE,pic
from .remaster import check
r,t,ROOT=u.r,u.town,u.ROOT
XY={0x53a:(16,135),0x53b:(16,23),0x53c:(16,23),0x53d:(32,135),0x53e:(16,39),0x540:(16,23),0x541:(16,23)}
MAPS={0x53a:'2E9',0x53b:'300',0x53c:'2E9',0x53d:'300',0x53e:'300',0x540:'005',0x541:'2EB'}


def layer(b):
    parts=[t.v.event(b),t.event(t.v.build(b))]
    info=dict(edits=[e for p in parts for e in p['edits']],marks=[m for p in parts for m in p['marks']],
              events={n:bounds for p in parts for n,bounds in p['events'].items()})
    t.g.p.validate_layer(b,info)
    return info


def probes(root=ROOT,*,record=False):
    b=t.v.nigella.read()
    info=layer(b)
    cart=t.build(t.v.build(b))
    if record:
        prev.record_probes(root,cart=cart)
    return prev.probes(root,cart=cart,info=info,digest=u.SHA)

BOUNDS={0x53a:(27572,28009),0x53b:(28888,29279),0x53c:(27292,27471),
        0x53d:(29562,29926),0x53e:(28119,28309),0x540:(27645,27869),0x541:(26702,26916)}


def ink(path,tick,event,lines):
    from PIL import Image
    x,y=XY[event]
    want={(x+a,y+16*i+b)for i,row in enumerate(lines)for a,b in latin.compose(row,t.f.batch.FONT)[0]}
    with Image.open(path/f't{tick}.png')as im:
        check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
        got={(i%256,i//256)for i,pixel in enumerate(im.convert('RGB').getdata())if pixel==(255,255,255)}
    check(got==want,'Ink '+str(tick))


def verify(root=ROOT,*,control=None,image=None,reference=None):
    b=t.v.build(t.v.nigella.read())
    info=t.event(b)
    if control is None:
        control=b
    if image is None:
        image=t.build(b)
        check(r.sha(image)==u.SHA,'Wrong town candidate')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==b[p:p+len(d)]
              for p,d in info['edits']),'Changed town layer')
    ticks=panels=0
    seen=set()
    for key in u.ALL:
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            lo,tape,shots=u.inputs(key,en)
            rows=prev.parent.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            if lo:
                seed=root/'west'/side
                check((seed.with_suffix('.keys').read_bytes()[:lo]==tape[:lo])and
                      r.sha((seed/f'w{lo}.bin').read_bytes())==rows[0][13],'Wrong checkpoint')
            if reference:
                other=reference/key/side
                check((folder/'field.tsv').read_bytes()==(other/'field.tsv').read_bytes(),'Changed trace')
                for shot in folder.glob('t*.png'):
                    check(shot.read_bytes()==(other/shot.name).read_bytes(),'Changed picture')
            for n in u.SCREENS[key]:
                a,z=BOUNDS[n]
                check(rows[a-lo-1][7]=='0'and rows[z-lo][7]=='0' and
                      all(x[1:3]==[f'{n:03X}',MAPS[n]]and x[7:9]==['1','0']
                          for x in rows[a-lo:z-lo]),'Changed event or release')
            check(rows[-1][9]=='560'and rows[-1][11]=='2100'and
                  (folder/f'w{len(tape)-1}.bin').read_bytes()[0xf319]==2,'Changed end party')
            pair.append(rows)
        before,after=pair
        a=min(BOUNDS[n][0]for n in u.SCREENS[key])
        check(before[:a-lo]==after[:a-lo],'Changed approach')
        prev.parent.wc.gameplay(before,after)
        check(all(x[1]==y[1]and x[8]==y[8]for x,y in zip(before,after)),'Changed caller or depth')
        path=root/key/'trial'
        final=f't{len(tape)}.png'
        check((path/final).read_bytes()==(root/key/'base'/final).read_bytes(),'Changed closing frame')
        for n,shots in u.SCREENS[key].items():
            pages=t.PAGES[t.LINES[n]]
            check(len(pages)==len(shots)==len(info['waits'][n]),'Missing page')
            a,z=BOUNDS[n]
            cursors={int(x[5],16)for x in after[a-lo:z-lo]}
            hits=cursors&set(info['marks'])
            check(hits==set(info['paths'][n]),'Wrong glyph dispatch')
            seen.update(hits)
            for i,(tick,lines,pc)in enumerate(zip(shots,pages,info['waits'][n])):
                ink(path,tick,n,lines)
                check(all(int(x[5],16)==pc for x in after[tick-lo:tick-lo+22])and after[tick-lo+20][14]=='8',
                      'Wrong wait '+str(tick))
                if i<len(shots)-1:
                    check(int(after[tick-lo+22][5],16)==pc+1,'Missed advance')
                else:
                    check(tick+26==z,'Missed closing tap')
                panels+=1
        ticks+=len(after)
    check(seen==set(info['marks']),'Missing lines')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Seven residents</title><style>{STYLE}</style><main>
<small>PIDONA / CONTROLLER ROUTES / Snes9x</small><h1>Seven residents of Pidona</h1>
<p>Katarina reaches Pidona by ferry with Tatyana. Both cartridges run from power-on to the street. Five short walks resume the same street checkpoint. All seven conversations use the original residents and controller input. No characters, flags, dialogue triggers or coordinates were changed.</p>''']
    def panel(key,a,b):
        out.append('<section>')
        for side,tick,label in (('base',a,'Before'),('trial',b,'After')):
            out.append(pic(root,root/key/side/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')
    panel('west',26300,26300)
    for key in u.ALL:
        for n,times in u.SCREENS[key].items():
            names={0x541:'Maximus',0x540:'Shipping routes',0x53c:'The Naj Kingdom',0x53a:'The eclipse',
                   0x53e:'The Royal Ring',0x53b:'Great Arch',0x53d:'The marquis of Loanne'}
            out.append(f'<h2>{names[n]}</h2><p>{n:03X} · Steam {t.LINES[n]} · Map {MAPS[n]}</p>')
            if n==0x53d:
                out.append('<p>The English has a Steam pause before “for being”. Compare both pages to the original single screen. Both players dismiss the window with the same final press.</p>')
            if n==0x53b:
                out.append('<p>The wider window keeps the complete second sentence in view. The two original stops remain.</p>')
            for tick in times:
                panel(key,times[-1]if n==0x53d else tick,tick)
    out.append('<p>After both conversations upstairs, control returns at the original tick. The last picture is identical.</p>')
    panel('arch',30034,30034)
    return ''.join(out)+'</main></html>'
