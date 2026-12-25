"""Thomas visits Julian at the Loanne pub from a cold boot."""
from concurrent.futures import ThreadPoolExecutor
from . import cumin_walk as walk
from .remaster import check

travel=walk.travel
t=travel.t
r,c=t.r,t.c
ROOT=walk.ROOT/'thomas'/'paired'
TALK=115531
STEPPED=115530
PAUSES=tuple(TALK+i*150 for i in range(2,8))
END=PAUSES[-1]+240
SHOTS=(1490,37000,73140,109295,113323,114801,115108,115405,115525,*(n-15 for n in PAUSES))
SNAPS=(37000,109500,114800,STEPPED,PAUSES[-1]-10)


def tape():
    keys=bytearray(walk.thomas()[:walk.TOWN])
    for button,duration in [(6,64),(4,244),(6,83),(4,99),(255,115),(4,65),(6,45),(255,15)]:
        keys.extend(bytes([button])*duration)
    check(len(keys)==STEPPED,'Wrong table approach')
    keys.extend(bytes([255])*(END-STEPPED))
    for tick in [TALK,*PAUSES]:
        keys[tick-1:tick+2]=bytes([8])*3
    return bytes(keys)


def record(root=ROOT):
    keys=tape()
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(walk.capture,root/side,image,keys,SHOTS,checkpoints=SNAPS)
              for side,image in [('control',c.read()),('trial',walk.image())]]
        for job in jobs:
            job.result()


TAPE='0686e2be92529ed9dc24707feb92a26da3d82bcc80e7716fac4a2b01e1839057'
FIELDS={'control':'3661d1b516305ed0bb09ef7db461a0ab0e7468be550c183339ba87177283e65d',
        'trial':'55cd41853ae1c30e3f26b24cf2697e1731593ba5399fa1c4a1f2e071536c64f6'}


def verify(root=ROOT):
    import json
    from itertools import groupby
    from . import cumin_thomas_check as earlier
    cart=walk.image()
    check(t.build(t.parent())==cart and r.sha(tape())==TAPE,'Different cartridge or input')
    freq=c.ROOT/'home/thomas'
    check((freq/'sha256.txt').read_text().strip()==c.SHA,'Different prior route')
    prefix=(freq/'field.tsv').read_bytes().splitlines(keepends=True)[:walk.TOWN]
    info=earlier.t.event(c.read())
    readings=[]
    for side,digest in [('control',c.SHA),('trial',travel.SHA)]:
        d=root/side
        meta=json.loads((d/'core.json').read_text())
        check((d/'sha256.txt').read_text().strip()==digest and meta['core']=='Snes9x' and meta['frames']==END and
              meta['captures']=={str(i):f't{i}'for i in (*SHOTS,END)}and (root/(side+'.keys')).read_bytes()==tape(),
              'Wrong image or input')
        raw=(d/'field.tsv').read_bytes()
        check(r.sha(raw)==FIELDS[side]and raw.startswith(b''.join(prefix)),'Changed approach')
        rows=[x.split()for x in raw.decode().splitlines()]
        check(len(rows)==END and all(len(x)==15 and int(x[0])==i for i,x in enumerate(rows)) and
              bytes(int(x[14])for x in rows)==tape(),'Incomplete replay')
        check(rows[STEPPED][2:5]==['05A','240','208']and [rows[TALK+i][1]for i in (1,2,3)]==['488','489','491']and
              all(x[7]==str(int(TALK<n<116790))for n,x in enumerate(rows[STEPPED:],STEPPED)),'Missed Julian or late exit')
        pcs=info['waits']if side=='trial'else [0xfb313c,0xfb3151,0xfb315c,0xfb317b,0xfb3181]
        check(all(int(rows[n][5],16)==p and rows[n-50][5]==rows[n][5]!=rows[n+1][5]
                  for p,n in zip([0x53a70f,*pcs],PAUSES)),'Wrong pause')
        for tick in (*SNAPS,END-1):
            ram=(d/f'w{tick}.bin').read_bytes()
            check(len(ram)==0x20000 and r.sha(ram)==rows[tick][13] and r.sha(ram[0xf000:0xf500])==rows[tick][12]and
                  ram[0xf000]==3 and ram[0xf300:0xf308]==t.h('f1655e5150505050')and ram[0xf4be]==1,'Wrong party or name')
            if tick>=STEPPED:
                done=tick==END-1
                check(ram[0xf482:0xf485]==t.h('211c10'if done else'111c10')and ram[0xf4aa]==(0x74 if done else 0x70),
                      'Departure flags')
        readings.append(rows[STEPPED:])
    old,new=readings
    check(all(x[:5]+x[7:8]+x[9:13]+x[14:]==y[:5]+y[7:8]+y[9:13]+y[14:]for x,y in zip(old,new)),
          'Changed map, buttons, time, random cursor or party')
    check([k for k,g in groupby(int(x[5],16)for x in new)if k in info['marks']]==info['marks'],'Changed keyboard path')
    a,b=root/'control',root/'trial'
    for i in SHOTS:
        if i<=PAUSES[0]:
            check((a/f't{i}.png').read_bytes()==(b/f't{i}.png').read_bytes(),'Changed opening or approach')
    for i,n in enumerate(PAUSES):
        im=earlier.v.pixels(b/f't{n-15}.png')
        earlier.window(im,32,39,('Luna...',)if i==5 else earlier.t.q.PAGES[50639][0])
        if i:
            earlier.window(im,64,135,earlier.t.PAGES[50361][min(i-1,3)])
    delta=earlier.v.differences(a/f't{END}.png',b/f't{END}.png')
    check(delta==46,'New background change')
    return dict(name='Luna',sha256=travel.SHA,parent=c.SHA,frames=END,tape=TAPE,fields=FIELDS,
                pauses=list(PAUSES),entry=TALK+2,release=116790,windows=11,background=delta)


def gallery(data,root=ROOT):
    import re
    from .fennel_preview import STYLE,pic
    check(data['sha256']==travel.SHA and data['frames']==END and data['windows']==11,'Wrong Thomas walk')
    def shot(side,n,title):
        return pic(root,root/side/f't{n}.png',title)
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thomas · From power-on to Julian</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / LOANNE / CONTROLLER REPLAY</small>
<h1>Thomas finds Julian</h1>
<aside>Two fresh starts, one controller recording, 116,821 frames each. The player chooses Thomas and types Luna at the keyboard. Neither run loads a checkpoint or changes party data. Cumin is on the left, the travel trial on the right.</aside>
<nav><a href="#route">The walk</a><a href="#talk">The conversation</a><a href="#end">Departure</a><a href="results.json">Measurements</a></nav>
<h2 id="route">The walk to the pub</h2>
<p>After the visit to Castle Leonid and the palace audience, Thomas leaves his grandfather’s house in Loanne. This time the player walks north past the inn and enters the pub. All the approach pictures match between the two runs.</p>''']
    for left,right in [((1490,'Typing Luna'),(37000,'First forest')),((73140,'At Castle Leonid'),(113323,'Grandfather’s request')),
                       ((114801,'Outside the house'),(115108,'The street')),((115405,'At the pub entrance'),(115525,'Facing Julian'))]:
        page.append('<section>'+shot('trial',*left)+shot('trial',*right)+'</section>')
    page.append('''<h2 id="talk">A farewell in Loanne</h2>
<p>Julian’s announcement already appears in English in Cumin. Thomas answers in the lower window. Julian’s last line uses the name entered at the beginning of the game. The test checks every visible English window against the Bold font.</p>''')
    for i,(n,title)in enumerate(zip(PAUSES,('The Princess Guard','Leaving for Pidona','The invitation','An uncertain future','Meeting again','Julian replies'))):
        page.append('<section>'+shot('control',n-15,'Cumin · '+title)+shot('trial',n-15,'English trial · '+title)+'</section>')
    page.append('<h2 id="end">Back in control</h2><section>'+shot('control',END,'Cumin · after the farewell')+
                shot('trial',END,'English trial · after the farewell')+'</section>')
    page.append('''<p>Both runs return control on frame 116,790. The six advance presses, position, random cursor, party and quest flags agree. The final pictures differ by 46 animated pixels at the fire and shelf above the party.</p>
<p>The trip confirms event 489 from Thomas’s own opening. The eight-name comparisons still use a separate assisted test. The standard playable build remains unchanged.</p>
<nav><a href="../../../cumin-thomas/paired/index.html">Name comparisons</a><a href="../../../cumin-travel/final/index.html">Travel replies</a>
<a href="../../../cumin/progress.html">Overall progress</a></nav></main></html>''')
    text='\n'.join(page)
    for url in re.findall(r'(?:href|src)="([^"]+)"',text):
        check((f'id="{url[1:]}"' in text if url.startswith('#') else (root/url).is_file()),'Broken link '+url)
    return text


if __name__=='__main__':
    import json
    data=verify()
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(gallery(data))
