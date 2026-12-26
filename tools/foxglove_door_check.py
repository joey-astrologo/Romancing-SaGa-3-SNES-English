"""Check all hero responses to the Pidona door and the open-door case."""
from . import foxglove_door_run as u,foxglove_muse_check as q,foxglove_pool as pool
from .fennel_preview import STYLE,pic
from .remaster import check

t,r,ROOT=u.t,u.r,u.ROOT


def probes(root=ROOT,*,record=False):
    def previous():
        d=t.m.d
        prev=d.parent.parent.parent
        return [*prev.f.layers(),prev.o.event(prev.f.read()),*d.parent.parent.layers(),*d.parent.layers(),*d.layers()]
    return pool.probes(root,t,t.m.d,previous,u.SHA,record=record)


def verify(root=ROOT,*,control=None,image=None):
    base=t.m.d.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Wrong Pidona door trial')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==base[p:p+len(d)]for p,d in info['edits']),
          'Changed door layer')
    check(r.sha((u.SEED/f's{u.START}.bin').read_bytes())=='3fdb96268a8bb7e8d50cb19805d2e3be680500eab86b603f070b402d3d13e072',
          'Wrong Thomas checkpoint')
    ticks=pictures=0
    seen=set()
    for key,(role,stage)in u.KEYS.items():
        lo,tape,shots=u.inputs(key)
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            rows=q.c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            source=u.SEED if lo==u.START else root/'thomas'/side
            state=bytearray((source/f'w{lo}.bin').read_bytes())
            if lo==u.START:
                check(state[0xf4c5]==0x44,'Different starting quest flag')
                state[0xf4c5]=0x40+stage
            else:
                check(state[0xf4be]==1,'Wrong speaker')
                state[0xf4be]=role
            check(rows[0][13]==r.sha(state),'Wrong fixture')
            if stage==4:
                check(rows[-1][1:3]==['552','301']and all(x[1]!='54C'for x in rows),'Blocked the open door')
            else:
                check(rows[139625-lo][1]=='54C'and rows[140096-lo][7]=='0'and
                      all(x[7]=='1'and x[2]=='003'for x in rows[139625-lo:140096-lo]),'Changed refusal')
                tick=139639 if en else 139638-int(role>=4)
                pc=info['pause']if en else 0xfb7026
                check(int(rows[tick-lo-1][5],16)!=pc and all(int(x[5],16)==pc for x in rows[tick-lo:139860-lo]),
                      'Different question timing')
            pair.append(rows)
        old,new=pair
        q.c.wc.gameplay(old,new)
        check(old[:139625-lo]==new[:139625-lo]and(stage!=4 or old==new),'Changed approach or open state')
        hits={int(x[5],16)for x in new}&set(info['marks'])
        text={}
        if stage!=4:
            answer=min(role,4)
            check(hits==set(info['paths'][None]+info['paths'][answer]),'Wrong variant')
            text={139810:(t.QUESTION,),140055:(t.QUESTION,t.ANSWERS[answer])}
        for tick in (*shots,len(tape)):
            if tick in text:
                lost,extra=q.pixels(folder,tick,[(48,47,text[tick],False)],False)
                check(not lost and not extra,'Unexpected text '+key)
            else:
                name=f't{tick}.png'
                check((folder/name).read_bytes()==(folder.parent/'base'/name).read_bytes(),'Changed handoff '+key)
        seen.update(hits)
        ticks+=len(new)
        pictures+=len(text)
    check(seen==set(info['marks']),'Missing door lettering')
    return dict(pairs=len(u.KEYS),ticks=ticks,panels=pictures,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · The locked door</title><style>{STYLE}</style><main>
<small>PIDONA / 54C / Snes9x</small><h1>The locked door</h1>
<p>Thomas approaches Muse’s house. A quest flag loads the earlier locked state of the street. Changing the speaker flag then exercises the original voice branches with Thomas still on screen. All eight replies return control at tick 140,096.</p>''']
    def pair(key,tick,title):
        out.append(f'<h2>{title}</h2><section>')
        for side,label in (('base','Before'),('trial','After')):
            out.append(pic(root,root/key/side/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')
    pair('thomas',139810,'Steam 66177 · First attempt')
    for i,name in enumerate(('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')):
        pair('thomas'if i==1 else f'voice{i}',140055,'Steam 36787 · '+name)
    pair('stage4',139846,'Original quest state · Thomas enters the house')
    return ''.join(out)+'</main></html>'
