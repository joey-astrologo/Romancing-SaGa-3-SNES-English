"""Paired outcomes for Dream chest success, full inventory and capped stacks."""
from . import foxglove_rewards as t,foxglove_chest_check as c,foxglove_pool as pool
from .fennel_preview import STYLE,pic
from .remaster import check

r,g,u,ROOT=t.r,t.g,t.u,t.ROOT
FULL=(213,213,219,218,215,213,215,216)
CAP=(207,207,207,215,207,214,207,206)
AWARD=(209,213,213,210,207,207,214,219)
SEED='b017919a5ad46c84a0f1ce23f3566167efd1d91047fd4476e0841c054c3f3ea3'


def probes(root=ROOT,*,record=False):
    return pool.probes(root,t,g,g.fields,t.SHA,record=record)


def outcome(key,full):
    return 'full'if full else'cap'if key.startswith('cap')else'award'


def text(role,stage,mode):
    if stage==2:
        if mode=='award':
            return t.glove.RECEIPTS[role]
        if mode=='cap':
            return t.glove.CAP[role]
        name=t.glove.NAME
    elif mode=='award':
        return t.bag.chest.words(role,stage)
    else:
        name=t.bag.chest.NAMES[stage]
    return ('A '+name+'!',*t.bag.REFUSAL[role])


def waits(role,stage,mode):
    if stage==2:
        if mode=='award':
            return c.OLD[role]-2,AWARD[role]
        if mode=='cap':
            return c.OLD[role]+5,CAP[role]
        return c.OLD[role]+12,FULL[role]-4
    if mode=='award':
        return c.NEW[stage][role],c.NEW[stage][role]
    return c.OLD[role]+12+stage,FULL[role]


def trace(folder,cart,key,role,stage,mode,translated,*,joined):
    tape,shots=u.inputs(key)
    rows=c.q.c.wc.kc.read(folder,r.sha(cart),tape,shots,u.START)
    def at(tick):
        return rows[tick-u.START]
    def mem(tick):
        w=(folder/f'w{tick}.bin').read_bytes()
        check(at(tick)[13]==r.sha(w),'Unmatched RAM '+key)
        return w
    for tick in (u.START,u.WARP,u.BRANCH):
        now=mem(tick)
        initial=bytearray((u.SEED/f'w{tick}.bin').read_bytes())if tick==u.START else None
        for addr,(raw,v)in u.setup(key,tick).items():
            check(now[addr:addr+len(v)]==v,'Changed chest condition')
            if initial is not None:
                check(initial[addr:addr+len(raw)]==raw,'Different Thomas setup')
                initial[addr:addr+len(raw)]=v
        if initial is not None:
            check(initial==now,'Unexpected initial assistance')
    check(at(140162)[1]=='56B'and at(140161)[7]==at(140416)[7]=='0'and
          all(at(i)[7]=='1'and at(i)[2]=='00D'for i in range(140162,140416))and
          rows[-1][2:5]==['00D','160','160']and rows[-1][11]=='2620','Different chest handoff '+key)
    entry=140165 if stage==0 else 140167
    target='56C'if stage!=2 else'56B'if translated and joined else'801'
    visits={x[1]for x in rows}
    expected=('B55'in visits)==((not translated or(stage==2 and not joined))and
                                (mode=='full'or(stage!=2 and mode=='cap')))
    check(at(entry)[1]==target and expected,'Different chest branch '+key)
    wait=140000+waits(role,stage,mode)[int(translated and(joined or stage<2))]
    pc=at(wait)[5]
    check(at(wait-1)[5]!=pc and all(at(i)[5]==pc for i in range(wait,140410)),'Different wait '+key)
    if stage==2 and mode=='award':
        flag=140000+c.OLD[role]-2
        pos=int(at(flag-1)[5],16)
        check(pos==(0x75c9b7 if translated and joined else 0xfcca7a)and
              cart[pos if pos<0x800000 else pos-0xc00000]==0x47,'Shifted treasure flag')
    want=bytearray(mem(u.BRANCH))
    end=mem(len(tape)-1)
    if mode=='award':
        want[0xf33a:0xf33c]=bytes([u.IDS[stage],2 if key.startswith('stack')else 1])
        if stage<2:
            want[0xf4b1]+=16
        else:
            want[0xf4f1]|=128
    check(want[0xf000:0xf30c]==end[0xf000:0xf30c]and want[0xf30e:0xf500]==end[0xf30e:0xf500]and
          end[0xef01]==u.IDS[stage],'Incorrect award, variable or flag '+key)
    return rows


def verify(root=ROOT,*,control=None,image=None,joined=True):
    layer=t if joined else t.bag
    parent=g.read()
    info=layer.event(parent)
    if control is None:
        control=parent
    if image is None:
        image=layer.build(parent)
        check(r.sha(image)==(t.SHA if joined else u.SHA),'Wrong chest study')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==parent[p:p+len(d)]for p,d in info['edits']),
          'Incompatible chest overlay')
    for cart in (control,image):
        t.bag.source(cart)
        t.glove.source(cart)
    check(r.sha((u.SEED/f's{u.START}.bin').read_bytes())==SEED,'Wrong Thomas checkpoint')
    keys=t.KEYS if joined else u.KEYS
    ticks=panels=fullbags=caps=0
    seen=set()
    for key,(role,stage,full)in keys.items():
        mode=outcome(key,full)
        tape,shots=u.inputs(key)
        fullbags+=int(full)
        caps+=int(mode=='cap')
        old,new=[trace(root/key/side,cart,key,role,stage,mode,side=='trial',joined=joined)
                 for side,cart in (('base',control),('trial',image))]
        c.q.c.wc.gameplay(old,new)
        check(old[:140162-u.START]==new[:140162-u.START],'Different approach '+key)
        hits={int(x[5],16)for x in new}&set(info['marks'])
        if stage==2:
            desired=[]
            if joined:
                paths=info['glove']['paths']
                desired=paths[mode,role]+(paths['prefix']if full else[])
            else:
                check(old==new,'Changed 801')
        else:
            paths=(info['bag']if joined else info)['paths']
            desired=paths[role,stage]if mode=='award'else paths['item',stage]+paths['reason',role]
        check(hits==set(desired),'Unexpected label or voice '+key)
        seen.update(hits)
        ticks+=len(new)
        for tick in (*shots,len(tape)):
            folder=root/key/'trial'
            if tick in (140265,140360)and(stage!=2 or joined):
                x,y=(96,135)if stage!=2 and mode!='award'else(16,39)
                lost,extra=c.q.pixels(folder,tick,[(x,y,text(role,stage,mode),False)],True)
                check(not lost and not extra,f'Wrong receipt {key} {tick} missing {len(lost)}, extra {len(extra)}')
                panels+=1
            else:
                name=f't{tick}.png'
                check((folder/name).read_bytes()==(folder.parent/'base'/name).read_bytes(),'Different return '+key)
    check(seen==set(info['marks']),'Missing receipt text')
    return dict(pairs=len(keys),ticks=ticks,panels=panels,marks=len(seen),full=fullbags,capped=caps,
                accepted=len(keys)-fullbags-caps)


def gallery(root=ROOT,*,joined=True):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Muse · Chest rewards</title><style>{STYLE}details{{margin:1.5em 0}}
summary{{cursor:pointer}}h3{{margin-bottom:0}}</style><main>
<small>PIDONA / DREAM ROOM 00D / Snes9x</small><h1>When the bag is full</h1>
<p>Assisted chest visits. Thomas walks through a redirected doorway. The game still checks the actual bag, awards the item or refuses it, and decides when the chest can close. Flags select the speakers while Thomas remains on screen.</p>
<p>The same A press at 140,410 restores control at 140,416 in every pair. The full bag and 99-item cases leave both the count and treasure state unchanged. Successful awards add one item.</p>''']
    if joined:
        out.append('<p>The Silver Glove also has distinct wording for a stack of 99. The original Steam commas and phrasing are retained for editorial review. These translations apply to this dream chest only.</p>')
    def pair(key,tick,title):
        out.append(f'<h3>{title}</h3><section>')
        for side,label in (('base','Before'),('trial','After')):
            out.append(pic(root,root/key/side/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')
    pair('full',140150,'Approaching the chest')
    pair('full',140360,'Tapir’s Teardrop · full bag')
    pair('full2-1',140360,'Dream Gem · Mikhail’s reply')
    if joined:
        pair('fullbf1',140360,'Silver Glove · full bag')
        pair('capbf1',140360,'Silver Glove · stack of 99')
        pair('awardbf1',140360,'Silver Glove · first copy')
    pair('full',140490,'Moving away after the refusal')
    out.append('<h2>All eight voices</h2><p>Expand each name for all paired outcomes. A full bag means all 32 slots are occupied and the new item is absent.</p>')
    keys=t.KEYS if joined else u.KEYS
    labels=('Tapir’s Teardrop','Dream Gem','Silver Glove')
    for i,name in enumerate(('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')):
        out.append('<details><summary>'+name+'</summary>')
        for key,(role,stage,full)in keys.items():
            if role!=i:
                continue
            kind=outcome(key,full)
            label={'full':'full bag','cap':'stack of 99','award':'accepted'}[kind]
            if key.startswith('stack'):
                label='second copy accepted'
            earlier,later=waits(role,stage,kind)
            if not joined and stage==2:
                later=earlier
            pair(key,140360,f'{labels[stage]} · {label}')
            out.append(f'<p>End cursor at {140000+earlier:,} before and {140000+later:,} after.</p>')
        out.append('</details>')
    return ''.join(out)+'</main></html>'
