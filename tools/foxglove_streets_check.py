"""Verify the three city branches, the northern Order report and the shared reply."""
from . import foxglove_streets_run as u, foxglove_pool as pool, foxglove_craft_check as c
from .fennel_preview import STYLE,pic
from .remaster import check

a,r,ROOT=u.t,u.r,u.ROOT


def probes(root=ROOT,*,record=False):
    def previous():
        # Flax introduced bank 75. Older scripts cannot set any of its bits.
        prev=a.alyssum.parent
        return [*prev.f.layers(),prev.o.event(prev.f.read()),*a.alyssum.layers()]
    return pool.probes(root,a,a.alyssum,previous,u.SHA,record=record)


XY={0x535:(48,47),0x536:(16,103),0x537:(48,31),0x539:(48,31)}
NPC={0x535:['000','280','155'],0x536:['000','280','104'],0x537:['000','304','184'],0x539:['001','216','160']}


def ink(path,tick,n,late,rows):
    from PIL import Image
    x,y=(64,103)if n==0x536 and late else XY[n]
    want={(x+dx,y+16*i+dy)for i,row in enumerate(rows)for dx,dy in c.latin.compose(row,a.f.batch.FONT)[0]}
    with Image.open(path/f't{tick}.png')as im:
        check(im.format=='PNG'and im.size==(256,224),'Wrong picture')
        got={(i%256,i//256)for i,k in enumerate(im.convert('RGB').getdata())if k==(255,255,255)}
    check(want==got,'Wrong citizen or text '+str(tick))


def verify(root=ROOT,*,control=None,image=None):
    b=a.alyssum.read()
    info=a.event(b)
    if control is None:
        control=b
    if image is None:
        image=a.build(b)
        check(r.sha(image)==u.SHA,'Wrong streets trial')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==b[p:p+len(d)]for p,d in info['edits']),
          'Changed street layer')
    ticks=panels=0
    seen=set()
    for n,late in u.ALL:
        key=u.label(n,late)
        event=0x53f if late else n
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            lo,tape,shots=u.inputs(n,late,en)
            rows=c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            if lo:
                seed=root/'539'/side
                data=bytearray((seed/f'w{lo}.bin').read_bytes())
                check(data[0xf4d1]==0 and seed.with_suffix('.keys').read_bytes()[:lo]==tape[:lo],
                      'Different approach')
                if late:
                    data[0xf4d1]=0x30
                check(rows[0][13]==r.sha(data),'Wrong street checkpoint')
            w=(folder/f'w{len(tape)-1}.bin').read_bytes()
            check(w[0xf4d1]==(0x30 if late else 0)and w[0xf319]==2 and rows[-1][9]=='560'and
                  rows[-1][11]=='2100','Different party, story or funds')
            enter=u.ENTRY[n]+2-lo
            exit=len(tape)-114-lo
            check(rows[enter][2:5]==NPC[n]and rows[enter-1][7]=='0'and rows[exit][7]=='0'and
                  all(x[1]==f'{event:03X}'and x[7:9]==['1','0']for x in rows[enter:exit]),
                  'Different resident, dialogue or return')
            pair.append(rows)
        before,after=pair
        c.wc.gameplay(before,after)
        check(before[:enter]==after[:enter],'Changed approach')
        hits={int(x[5],16)for x in after}&set(info['marks'])
        check(hits==set(info['paths'][event]),'Changed glyphs')
        seen.update(hits)
        spoken=[s for s in shots if s!=u.START]
        check(len(spoken)==len(info['waits'][event]),'Missing stop')
        for tick,page,pc in zip(spoken,a.LAYOUT[a.LINES[event]],info['waits'][event]):
            ink(folder,tick,n,late,page)
            check(all(int(x[5],16)==pc for x in after[tick-lo:tick-lo+18])and tape[tick+18]==8,
                  'Unexpected advance')
            panels+=1
        end=f't{len(tape)}.png'
        check((folder/end).read_bytes()==(folder.parent/'base'/end).read_bytes(),'Final screen')
        ticks+=len(after)
    check(seen==set(info['marks']),'Missing street pages')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=panels,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Directions and the Divine Order</title><style>{STYLE}</style><main>
<small>PIDONA / FOUR RESIDENTS / Snes9x</small><h1>Directions and the Divine Order</h1>
<p>Katarina and Tatyana arrive from Myules. The first conversation follows a power-on walk. Three others resume at the same point on the street, using controller inputs only. Where Steam adds a pause, the Japanese comparison repeats for the second page.</p>''']
    for n,late in u.ALL:
        if n==0x535 and late:
            out.append('''<h2>Assisted · The Order went to the port</h2>
<p>All three residents in the central district give this reply at stage CE = 3. Each replay changes that flag at the street checkpoint. It does not establish the story route to that stage.</p>''')
        event=0x53f if late else n
        name={0x535:'Town directions',0x536:'Ludwig',0x537:'The Archfiend Palace',0x539:'Recruitment'}
        tag='h3'if late else'h2'
        branch=' → 53F'if late else''
        out.append(f'<{tag}>{name[n]}</{tag}><p>{n:03X}{branch} · Steam {a.LINES[event]} · Map {NPC[n][0]}</p>')
        key=u.label(n,late)
        left=u.inputs(n,late,False)[2][-1]
        for tick in u.inputs(n,late,True)[2]:
            if tick==u.START:
                continue
            out.append('<section>')
            for side,frame,label in (('base',left,'Before'),('trial',tick,'After')):
                out.append(pic(root,root/key/side/f't{frame}.png',f'{label} · {frame:,}'))
            out.append('</section>')
    return ''.join(out)+'</main></html>'
