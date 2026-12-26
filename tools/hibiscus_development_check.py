"""Verify every item preview and the trial's actual purchases and fallback outcomes."""
import json
from PIL import ImageChops
from . import hibiscus_military_check as mil,hibiscus_development as h
from .remaster import check

r,run,ROOT=h.r,h.run,h.ROOT/'aligned'
policy=mil.policy


def expected(case):
    choices=run.SERIES[case.kind]
    if case.index==len(choices)or (case.kind=='weapon'and case.index==17 and not case.materials):
        return (5 if case.kind=='weapon'else 4),True
    if not case.materials:
        if (case.kind,case.index)==('weapon',2):
            return 0x0c,False
        if (case.kind,case.index)==('armor',1):
            return 0xa1,False
        check(case.index==0,'Unverified material prerequisite')
    return choices[case.index],False


def pixels(paths,shots,tape,case,item,live,labels):
    def mask(image,box,*,color=False):
        width=box[2]-box[0]
        return {(i%width,i//width):c for i,c in enumerate(image.crop(box).getdata())
                if (c[0]==255 and abs(c[1]-c[2])<=3 if color else c==(255,255,255))}
    for tick in [*shots,len(tape)]:
        a,b=[policy.pixel(d/f't{tick}.png')for d in paths]
        delta=ImageChops.difference(a,b)
        if tick in (137310,137380):
            colors=[]
            for i,label in enumerate(h.COMMANDS):
                choice=(152,55+16*i,248,71+16*i)
                old,new=[mask(im,choice,color=True)for im in (a,b)]
                palette=set(new.values())
                check(new.keys()==mil.ink('・ '+label[1:],-1)and
                      palette==set(old.values())and len(palette)==1,'Wrong development choice or flash phase')
                colors.append(next(iter(palette)))
            # The highlight can pass through white. Match the original on both frames.
            check(colors[1-int(tick==137380 and case.choice==1)]==(255,255,255),'Wrong selected row')
            if live:
                cells=3 if item==5 else 4
                # Stock 14-pixel Japanese advances follow an initial 2px
                # bearing. The Latin prefix starts the lookup at x64 instead.
                original=mask(a,(16,159,18+14*cells,175))
                check(original,'Missing native item')
                title=mil.ink('Develop')|{(46+x,y)for x,y in original}
            else:
                title=mil.ink('Develop '+labels[item][0])
            wanted={(x,y+16)for x,y in title}|mil.ink('・ '+h.old.PRICE[1:],0,32)
            mil.expect(b,mil.PANEL,wanted)
            for box in (mil.PANEL,mil.CHOICE):
                delta.paste((0,0,0),box)
        check(delta.getbbox()is None,f'Other pixels changed {paths[1]} {tick} {delta.getbbox()}')


def pair(root,name,case,info):
    item,live=expected(case)
    weapon=case.kind=='weapon'
    code=0x931 if weapon else 0x933
    sel=code+1
    paths=[root/side/name for side in ('control','trial')]
    tape,shots=run.plan(case)
    (a,old),(b,new)=[policy.panel.trace(d,s,tape,shots)for d,s in zip(paths,(h.PARENT,h.SHA))]
    previous='FC602A'if weapon else 'FC6143'
    active=f"{info['positions'][code]:06X}"
    tick=policy.wait(a,previous)
    check(policy.wait(b,active)==tick,'Selection moved')
    old_name=[]
    new_name=[]
    depth=0
    writes=[]
    for x,y in zip(a,b):
        check(x[:5]+x[7:8]+x[9:13]+x[14:]==y[:5]+y[7:8]+y[9:13]+y[14:],
              'Different event, position, clock, RNG, saved state or input')
        pc=int(y[5],16)
        if x[8]!=y[8]:
            check(int(y[0])<tick and int(y[1],16)==sel and x[8]=='0' and
                  y[8]==('2'if y[5].startswith('7ED5')else'1'),'Wrong drawing depth')
            depth+=1
        if 137090<=int(y[0])<tick:
            if x[5].startswith('7ED5'):
                old_name.append(x[5])
            if y[5].startswith('7ED5'):
                new_name.append(y[5])
            if pc in info['assignments'].values():
                writes.append(pc)
        if x[5:7]==y[5:7]:
            continue
        if int(y[1],16)==0x942:
            check(pc-int(active,16)==int(x[5],16)-int(previous,16),'Changed after industry')
        elif y[5].startswith('7ED5'):
            check(live and int(y[1],16)==sel and y[8]=='2','Unexpected live item')
        else:
            check(int(y[1],16)in (sel,code),'Changed another event')
            lo,hi=info['events'][sel if y[8]=='1'else code]
            check(lo<=pc<=hi and int(y[6],16)==hi&65535,'Outside expected event span')
    check(depth==12 and writes==([]if live else[info['assignments'][item]]),'Different selected item or duration')
    if live:
        check(old_name==new_name and len(old_name)==(4 if weapon else 5),'Wrong fallback buffer')
    else:
        check(not new_name and len(old_name)==1+info['labels'][item][1],'Wrong stock product length')
    for t,ram in new.items():
        check(old[t][0xf000:0xfb00]==ram[0xf000:0xfb00],'Changed saved data')
        if live and t in (137310,137380):
            check(old[t][0xd56d:0xd575]==ram[0xd56d:0xd575],'Changed fallback text')
    before,after=new[137380],new[len(tape)-1]
    paid=case.choice==0
    slots=bytearray(b'\xff\xff\0')
    if paid:
        slots[int(not weapon)]=item
        slots[2]=0xf0 if weapon else 0xf
    check(before[0xf4da:0xf4e2]==run.flags(case)==after[0xf4da:0xf4e2]and
          before[0xf4cc:0xf4cf]==b'\xff\xff\0'and after[0xf4cc:0xf4cf]==slots,'Wrong new product or flags')
    check(before[0xf4e2:0xf4e4]==after[0xf4e2:0xf4e4]==h.h('6400'),'Changed adjacent ratings')
    check(before[0xf4e7]==0x50 and after[0xf4e7]==0x50+2*paid,'Wrong industry change')
    check(policy.funds(before)==50000 and policy.funds(after)==(0 if paid else 50000),'Wrong balance')
    pixels(paths,shots,tape,case,item,live,info['labels'])
    return dict(name=name,item=item,live=live,charged=50000 if paid else 0,wait=tick,
                text=None if live else 'Develop '+info['labels'][item][0],frames=len(a),screens=len(shots)+1)


def routes(root,cart,info):
    reference=h.redbud.prev.FINAL/'safety/routing/selector'
    check((reference/'sha256.txt').read_text().strip()==h.redbud.prev.SHA and
          (root/'selector/sha256.txt').read_text().strip()==h.SHA,'Changed selector captures')
    want=(reference/'lookups.tsv').read_text().splitlines()
    fields=h.redbud.fields()
    for layer in [*fields[-2:],info]:
        for n,(lo,hi)in layer['events'].items():
            want[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(len(want)==3072 and want==(root/'selector/lookups.tsv').read_text().splitlines(),'Wrong selector response')
    marks=h.redbud.verify_markers(cart,[*fields,info])
    return policy.routing.probes(root/'bank',h.SHA,marks)


def cases():
    return [*run.cases(),*run.more()]


def verify(root=ROOT):
    base=h.redbud.read()
    info=h.event(base)
    cart=(root/'test.sfc').read_bytes()
    check(h.build(base)==cart and r.sha(cart)==h.SHA,'Different development image')
    probes=routes(root,cart,info)
    visits=[pair(root,name,case,info)for name,case in cases()]
    check({v['item']for v in visits if v['charged']and not v['live']}==set(info['labels']),'Missing product')
    return dict(parent=h.PARENT,trial=h.SHA,events=info['events'],records=h.RECORDS,
                marks=len(info['marks']),visits=visits,probes=probes,
                **{key:sum(v[key]for v in visits)for key in ('frames','screens')})


def capture(root,cart):
    run.batch(root,{'trial':cart},cases())


def joined(root,cart,digest,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong combined image')
    for pc,raw in h.event(h.redbud.read())['edits']:
        check(cart[pc:pc+len(raw)]==raw,'Changed development edit')
    data=verify(reference)
    for name,case in cases():
        tape,shots=run.plan(case)
        dest=root/'trial'/name
        policy.panel.trace(dest,digest,tape,shots)
        for file in ['core.json','field.tsv',*[f't{i}.png'for i in [*shots,len(tape)]]]:
            check((dest/file).read_bytes()==(reference/'trial'/name/file).read_bytes(),'Changed '+name+' '+file)
    return dict(data,parent=h.SHA,trial=digest)


def gallery(data,root=ROOT):
    from .fennel_preview import STYLE,pic
    check(data['trial']==h.SHA and len(data['visits'])==53,'Different development gallery')
    items=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Weapon and armor development</title><style>{STYLE}</style><main>
<small>ROMANCING SAGA 3 / LOANNE / ASSISTED SNES9X VISITS</small>
<h1>Weapon and armor development</h1>
<p>The same six Steam records cover both proposal windows and their four buttons. Each of the 41 items uses its matching Steam name. The game keeps the price and all original opening times.</p>
<aside>These checks supply research flags and funds in a throne checkpoint. They include several artificial states to check early returns. Choose a picture to see its original resolution.</aside>
<nav><a href="#steel">Examples</a><a href="#all">All products</a><a href="#edge">No product assigned</a></nav>
<h2 id="steel">Proposals and buttons</h2>''']
    def pair(name,title,tick=137380):
        items.append(f'<p>{title}</p><section>'+''.join(pic(root,root/s/name/f't{tick}.png',label)
                     for s,label in [('control','Before'),('trial','English')])+'</section>')
    pair('weapon-3B','Partisan · first weapon')
    pair('armor-no','Headband · decline selected')
    pair('weapon-11','Dragon Scale Blade · 148 pixels')
    pair('armor-56','Dragon Scale Shield · 150 pixels')
    pair('weapon-skip','Missing a material · Falchion is eligible')
    pair('armor-skip','Missing materials · Protective Suit is eligible')
    pair('armor-A3','Reinforced Suit · after payment',138010)
    items.append('<h2 id="all">All products</h2>')
    for kind,ids in run.SERIES.items():
        items.append(f'<details><summary>{len(ids)} {kind} proposals</summary>')
        for i in ids:
            v=next(v for v in data['visits']if v['item']==i)
            pair(v['name'],f"{i:02X} · {v['text']} · input at {v['wait']:,}")
        items.append('</details>')
    items.append('''<h2 id="edge">No product assigned</h2>
<aside>In the artificial all-known state, the original selector can return without setting an item ID. The Japanese screen then shows Faerie Stone or Depetrifier. The trial keeps that native lookup, including its Japanese characters, and translates the surrounding text. Confirming spends 50,000 and stores the same ID in both runs. These visits do not establish normal reachability.</aside>''')
    pair('weapon-unassigned','Weapon fallback · ID 05')
    pair('armor-unassigned','Armor fallback · ID 04')
    pair('missing-material','Missing final prerequisite · B returns without buying',138010)
    items.append('<p><a href="results.json">All 53 outcomes and input times</a></p></main></html>')
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(items))
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
