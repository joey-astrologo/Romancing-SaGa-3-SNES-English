"""Verify Pidona and two other towns with and without 8B7 story conditions."""
from . import foxglove_rumor_run as u, foxglove_pub_check as q
from .fennel_preview import STYLE,pic
from .remaster import check

t,r,ROOT=u.t,u.r,u.ROOT
a=t.a


def probes(root=ROOT,*,record=False):
    from . import directory_trial as d,lotan_check,cosmos_check as cc
    b=t.parent()
    info=t.event(b)
    cart=t.build(b)
    if record:
        root.mkdir(exist_ok=True,parents=True)
        cc.run.probe(root/'bank',cart,fixture='cosmos.lua')
        d.sweep(root,cart,[],direct=True)
    prev=a.alyssum.parent
    parts=[*prev.f.layers(),prev.o.event(prev.f.read()),*a.alyssum.layers(),a.event(a.alyssum.read()),info]
    marks=[m for part in parts for m in part['marks']if m>>16==0x75]
    report=cc.probes(root/'bank',r.sha(cart),marks)
    for address,raw in t.p.edits(t.p.n.read(),marks):
        check(cart[address:address+len(raw)]==raw,'Changed Cosmos bitmap or hook')
    check(r.sha(cart)==u.SHA and(root/'selector/sha256.txt').read_text()==u.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(q.ROOT/'selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Changed selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)


def deltas(folder,tick):
    from PIL import Image
    with Image.open(folder/'base'/f't{tick}.png')as first,Image.open(folder/'trial'/f't{tick}.png')as second:
        check(first.size==second.size==(256,224),'Wrong pub capture')
        pixels=b''.join(i.to_bytes(2,'little')+bytes(x+y)
                        for i,(x,y)in enumerate(zip(first.convert('RGB').getdata(),second.convert('RGB').getdata()))
                        if x!=y)
    return len(pixels)//8,r.sha(pixels)


# Pin both coordinates and before/after colors of every changed flame pixel.
FLAMES={
    ('pirate',28558):(21,'00ea4199d43c8a473f1ab82812df3373b1a88441d703bc10fe843b0296ca229f'),
    ('dragon',28558):(168,'8b5a1c57f2034ec02eb03abb3838df6e0fd4c404820b952972676825803d6e19'),
    ('dragon',29478):(175,'e428bc4e2dba364970b8c42c14fe28f161a3f460dae93392aa4032e7427285fa')}
REPEAT=('dragon','late')
BACK={'new':27923,'pirate':28164,'attack':27964,'coral':27964,'done':27964,'quiet':27964,
      'banter':28206,'seahawk':30094,'yarmouth':30094,'myules':23146,'dragon':28364,'late':28364}
READY={'new':27796,'pirate':27800,'attack':27799,'coral':27790,'done':27797,'quiet':27798,
       'banter':27842,'seahawk':29945,'yarmouth':29949,'myules':22923,'dragon':27809,'late':27808}


def quest(folder,key,old,new):
    """Compare all 1280 bytes every tick, allowing exactly two later flag writes."""
    early=key=='dragon'
    stop=27809 if early else 27808
    arrays=[(folder/side/'flags.bin').read_bytes()for side in ('base','trial')]
    check(all(len(b)==len(old)*0x500 for b in arrays),'Short story-state trace')
    for i,(before,after)in enumerate(zip(old,new)):
        tick=i+u.u.BAR
        for m,(record,data)in enumerate(zip((before,after),arrays)):
            state=data[i*0x500:(i+1)*0x500]
            check(r.sha(state)==record[12],'Wrong party trace')
            last=tick-367*m
            check(state[0x4b2]==(15 if last>=27806 else 0)and
                  state[0x4b5]==((0x10 if early else 0xc0)if last>=stop else (0 if early else 0xa0)),
                  'Changed 8BC flag clock')
            if not m:
                reference=state
            if m and 27806<=tick<stop+367:
                check(before[1]==after[1]=='8BC'and before[7]==after[7]=='1'and
                      state[:0x4b2]+state[0x4b3:0x4b5]+state[0x4b6:]==
                      reference[:0x4b2]+reference[0x4b3:0x4b5]+reference[0x4b6:],
                      'Unrelated gameplay drift')
                # Other comparisons consume the verified control digest here.
                after[12]=before[12]


def panels(key):
    if key=='seahawk':
        return {}
    pages=t.LAYOUT[t.LINES[u.EVENTS[key]]]
    shots=u.inputs(key,True)[2]
    if key in REPEAT:
        return dict(zip(shots[:3]+shots[-3:],pages*2))
    return dict(zip(shots[-len(pages):],pages))


def ink(path,key,tick,page):
    from PIL import Image
    x,y={'myules':(56,15),'yarmouth':(96,135)}.get(key,(16,15))
    want={(x+dx,y+16*i+dy)for i,row in enumerate(page)for dx,dy in q.c.latin.compose(row,t.f.batch.FONT)[0]}
    with Image.open(path/f't{tick}.png')as im:
        check(im.format=='PNG'and im.size==(256,224),'Wrong pub image')
        got={(i%256,i//256)for i,k in enumerate(im.convert('RGB').getdata())if k==(255,255,255)}
    check(want==got,'Wrong tavern reply '+key+' '+str(tick))


def waits(key,rows,lo,en):
    first=READY[key]+({ 'late':1,'coral':4}.get(key,0)if en else 0)
    end=BACK[key]
    steps=[(first,end)]
    if key in REPEAT:
        steps.append((first+1002,29366))
    for prompt,back in steps:
        x=prompt-lo
        check(rows[x-1][5]!=rows[x][5]and all(v[5]==rows[x][5]for v in rows[x:x+25]),'Changed wait '+key)
        check(rows[back-lo][7]=='0'and all(v[7]=='1'for v in rows[x:back-lo]),'Different return '+key)


def verify(root=ROOT,*,control=None,image=None):
    b=t.parent()
    info=t.event(b)
    if control is None:
        control=b
    if image is None:
        image=t.build(b)
        check(r.sha(image)==u.SHA,'Wrong shared reports trial')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==b[p:p+len(d)]for p,d in info['edits']),
          'Changed report layer')
    ticks=images=0
    seen=set()
    for key in u.ALL:
        pair=[]
        for en,cart in ((False,control),(True,image)):
            side='trial'if en else'base'
            folder=root/key/side
            lo,tape,shots=u.inputs(key,en)
            rows=q.c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            if lo:
                seed=root/'new'/side
                data=bytearray((seed/f'w{lo}.bin').read_bytes())
                check(seed.with_suffix('.keys').read_bytes()[:lo]==tape[:lo],'Wrong checkpoint')
                u.setup(key,data)
                check(rows[0][13]==r.sha(data),'Wrong story setup')
            waits(key,rows,lo,en)
            w=(folder/f'w{len(tape)-1}.bin').read_bytes()
            check(w[0xf319]==2 and w[0xf080:0xf082]==t.h('2512')and rows[-1][9]=='560'and
                  rows[-1][11]==('1800'if key in('seahawk','yarmouth')else'2100'),
                  'Changed party or funds')
            pair.append(rows)
        before,after=pair
        if key in REPEAT:
            quest(root/key,key,before,after)
        q.c.wc.gameplay(before,after)
        check(all(x[1]==y[1]for x,y in zip(before,after)),'Wrong event '+key)
        if key=='seahawk':
            check(before==after,'Yarmouth normal reply changed')
        else:
            event=u.EVENTS[key]
            check(after[READY[key]-lo][1]==f'{event:03X}','Wrong rumor '+key)
            left,right=info['events'][event]
            hits={int(v[5],16)for v in after}&set(info['marks'])
            check(hits=={m for m in info['marks']if left<=m<right},'Wrong marked dialogue path')
            seen.update(hits)
        frames=panels(key)
        for tick in [*shots,len(tape)]:
            if tick in frames:
                ink(folder,key,tick,frames[tick])
            elif (alias:=('dragon'if key=='late'else key,tick))in FLAMES:
                check(deltas(root/key,tick)==FLAMES[alias],'Different torch animation')
            else:
                filename=f't{tick}.png'
                check((folder/filename).read_bytes()==(folder.parent/'base'/filename).read_bytes(),
                      'Changed handoff '+key)
        images+=len(frames)
        ticks+=len(after)
    check(seen==set(info['marks']),'Unvisited pub glyphs')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=images,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tavern reports · Pidona, Myules and Yarmouth</title><style>{STYLE}</style><main>
<small>FIVE SHARED REPORTS / Snes9x</small><h1>What’s new?</h1>
<p>Katarina travels with Tatyana. Each pair shows the same tick on both cartridges. Where Steam adds pauses, the Japanese report stays on screen while the English pages advance.</p>''']
    def pair(key,tick):
        out.append('<section>')
        for side,name in (('base','Before'),('trial','After')):
            out.append(pic(root,root/key/side/f't{tick}.png',f'{name} · {tick:,}'))
        out.append('</section>')
    out.append('<h2>Pidona · 501 → 502 → 8B7 → 8B9</h2><p>Controller walk from power-on. Steam 70727 supplies the ordinary reply.</p>')
    pair('new',27745)
    pair('new',27900)
    out.append('<h2>Yarmouth · The Seahawk</h2><p>Controller branch from Pidona’s docks. The existing town-specific reply, Steam 79100, stays in place.</p>')
    pair('seahawk',30075)
    out.append('<h2>Assisted visits</h2><p>Each visit begins on the same route with selected story flags set at a checkpoint. The bartender’s original tests pick the reply.</p>')
    for key,title in (('pirate','Pidona · Black Sparrow'),('coral','Pidona · Red coral'),
                      ('attack','Pidona · News of Loanne'),('dragon','Pidona · Gwayne'),
                      ('myules','Myules · Ordinary news'),('yarmouth','Yarmouth · News of Loanne')):
        n=u.EVENTS[key]
        out.append(f'<h3>{title}</h3><p>{n:03X} · Steam {t.LINES[n]}</p>')
        for tick in list(panels(key))[:len(t.LAYOUT[t.LINES[n]])]:
            pair(key,tick)
    out.append('''<h3>Pidona · After the Gwayne report</h3>
<p>After the extra pages, the lamps and fireplace flicker at a different phase. The party stays in the same spot. Both games return control at 28,364 and complete a repeat visit at 29,366 with the same story flags.</p>''')
    pair('dragon',28558)
    pair('dragon',29478)
    return ''.join(out)+'</main></html>'
