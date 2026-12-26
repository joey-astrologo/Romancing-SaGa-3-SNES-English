"""Verify the dream chest's branch, bag, flag and ink in its original room."""
from . import foxglove_chest_run as u,foxglove_muse_check as q,foxglove_pool as pool
from .fennel_preview import STYLE,pic
from .remaster import check

t,r,ROOT=u.t,u.r,u.ROOT


def probes(root=ROOT,*,record=False):
    def previous():
        d=t.m.d
        prev=d.parent.parent.parent
        return [*prev.f.layers(),prev.o.event(prev.f.read()),*d.parent.parent.layers(),*d.parent.layers(),*d.layers()]
    return pool.probes(root,t,t.m.d,previous,u.SHA,record=record)


# First tick at which the final text cursor is present. Native 56C ends
# after a call through B85. English keeps the inflection in 56C.
OLD=(188,188,188,189,186,186,186,187)
NEW=((198,198,198,201,198,200,201,200),(198,197,197,200,198,199,199,199))


def compare_fireplace(folder,tick):
    from PIL import Image,ImageChops
    images=[]
    for side in ('base','trial'):
        with Image.open(folder/side/f't{tick}.png')as im:
            images.append(im.convert('RGB'))
    rect=(314,84,326,91)
    check(ImageChops.difference(*images).getbbox()==rect and
          [r.sha(im.crop(rect).tobytes())for im in images]==[
              'ac7e94411e287bc3e6be34ba09fcf55e8233755a25b24388b751f307f2c90f41',
              '5bc187ddb747b2fcc1dc2626ec5901ddba306256b2f98aa5edacde093894bc85'],
          'Changed fireplace or room')


def verify(root=ROOT,*,control=None,image=None):
    base=t.m.d.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Wrong dream chest trial')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==base[p:p+len(d)]for p,d in info['edits']),
          'Changed chest layer')
    check(r.sha((u.SEED/f's{u.START}.bin').read_bytes())=='b017919a5ad46c84a0f1ce23f3566167efd1d91047fd4476e0841c054c3f3ea3',
          'Changed Thomas checkpoint')
    ticks=pictures=refused=0
    seen=set()
    flames=[]
    for key,(role,stage,full)in u.KEYS.items():
        tape,shots=u.inputs(key)
        pair=[]
        failed=full or key.startswith('cap')
        translated=stage!=2 and not failed
        refused+=int(failed)
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            rows=q.c.wc.kc.read(folder,r.sha(cart),tape,shots,u.START)
            def at(tick):
                return rows[tick-u.START]
            def mem(tick):
                w=(folder/f'w{tick}.bin').read_bytes()
                check(at(tick)[13]==r.sha(w),'Incorrect RAM '+key)
                return w
            for tick in (u.START,u.WARP,u.BRANCH):
                now=mem(tick)
                initial=bytearray((u.SEED/f'w{tick}.bin').read_bytes())if tick==u.START else None
                for addr,(raw,v)in u.setup(key,tick).items():
                    check(now[addr:addr+len(v)]==v,'Different chest condition')
                    if initial is not None:
                        check(initial[addr:addr+len(raw)]==raw,'Unexpected house state')
                        initial[addr:addr+len(raw)]=v
                if initial is not None:
                    check(initial==now,'Unexpected assistance')
            check(at(140162)[1]=='56B'and at(140161)[7]==at(140416)[7]=='0'and
                  all(at(i)[7]=='1'and at(i)[2]=='00D'for i in range(140162,140416))and
                  rows[-1][2:5]==['00D','160','160']and rows[-1][11]=='2620','Different room outcome')
            entry=140165 if stage==0 else 140167
            check(at(entry)[1]==('801'if stage==2 else'56C')and
                  ('B55'in {x[1]for x in rows})==failed,'Unexpected chest branch')
            if translated:
                wait=140000+(NEW[stage][role]if en else OLD[role]+stage)
                pc=info['events'][0x56c][1]if en else 0xfb7fe5
                check(int(at(wait-1)[5],16)!=pc and
                      all(int(at(i)[5],16)==pc for i in range(wait,140410)),'Changed receipt timing '+key)
            want=bytearray(mem(u.BRANCH))
            end=mem(len(tape)-1)
            if not failed:
                want[0xf33a:0xf33c]=bytes([u.IDS[stage],2 if key.startswith('stack')else 1])
                if stage<2:
                    want[0xf4b1]+=16
                else:
                    want[0xf4f1]|=128
            check(want[0xf000:0xf30c]==end[0xf000:0xf30c]and want[0xf30e:0xf500]==end[0xf30e:0xf500],
                  'Different award or saved flags '+key)
            pair.append(rows)
        old,new=pair
        q.c.wc.gameplay(old,new)
        check(old[:entry-u.START]==new[:entry-u.START]and(stage!=2 or old==new),'Changed approach or Silver Glove')
        hits={int(x[5],16)for x in new}&set(info['marks'])
        check(hits==(set(info['paths'][role,stage])if translated else set()),'Wrong speaker or award')
        for tick in (*shots,len(tape)):
            if translated and tick in (140212,140360):
                lost,extra=q.pixels(folder,tick,[(16,39,t.words(role,stage),False)],True)
                check(not lost and not extra,'Unexpected receipt ink '+key)
                pictures+=1
            else:
                name=f't{tick}.png'
                if (folder/name).read_bytes()!=(folder.parent/'base'/name).read_bytes():
                    check(key in ('thomas-0','mikhail-0','stack')and tick==len(tape),'Changed image '+key)
                    compare_fireplace(folder.parent,tick)
                    flames.append(key)
        seen.update(hits)
        ticks+=len(new)
    check(seen==set(info['marks']),'Missing chest lettering')
    return dict(pairs=len(u.KEYS),ticks=ticks,panels=pictures,marks=len(seen),refusals=refused,fireplace=flames)


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Dream chests</title><style>{STYLE}</style><main>
<small>PIDONA / 56B → 56C / Snes9x</small><h1>What’s in the chest?</h1>
<p>Assisted checks from Thomas’s house visit. A doorway points to the original dream room. Thomas walks to the chest and presses A. The item stage, voice and bag conditions vary in memory. The game awards the actual item. Thomas remains on screen for every voice.</p>
<p>Both recordings resume movement at tick 140,416. The first two rewards use Steam 67844. The third reward and full inventory notices still use the Japanese shared messages.</p>''']
    def pair(key,tick,title):
        out.append(f'<h2>{title}</h2><section>')
        for side,label in (('base','Before'),('trial','After')):
            out.append(pic(root,root/key/side/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')
    pair('thomas-0',140150,'The original chest in the dream room')
    for i,name in enumerate(('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')):
        for n,item in enumerate(t.NAMES):
            pair(f'{t.ROLES[i]}-{n}',140360,name+' · '+item)
    for key,title in (('glove','Third award · Silver Glove'),('full','Bag full · no award'),
                      ('capgem','99 Dream Gems · no award'),('stack','Second Teardrop added')):
        pair(key,140360,title)
    pair('thomas-0',140490,'After acceptance · walking right')
    out.append('<p>In three Teardrop checks the fireplace animation shows a different frame at the end. All 30 changed pixels are in the fire above the party. Movement and inventory agree.</p>')
    pair('thomas-0',140600,'Final frame · fireplace detail')
    return ''.join(out)+'</main></html>'
