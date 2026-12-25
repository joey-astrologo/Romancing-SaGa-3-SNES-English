"""Check full controller runs and compare the pub dialogue against Cumin."""
from itertools import groupby
import json
import re
import zlib
from . import cumin_walk_sisters as route, cumin_sisters_check as earlier, cumin_walk_thomas as thomas
from .fennel_preview import STYLE,pic
from .remaster import check

walk=route.walk
r,c=thomas.r,thomas.c
ROOT=walk.ROOT


def camp(folder,hero,lines):
    source=c.FINAL/'routes'/hero
    trace=(source/'trace.tsv').read_bytes().splitlines()
    states=zlib.decompress((source/'states.z').read_bytes())
    start=37000-len(trace)
    check(start>0 and len(states)==1283*len(trace) and
          (source/'end.png').read_bytes()==(folder/'t37000.png').read_bytes(),'Different opening')
    for i,raw in enumerate(trace):
        old=raw.split()
        new=lines[start+i].split()
        check(new[:9]==old[:8]+old[11:12] and r.sha(states[i*1283:i*1283+1280]).encode()==new[12],
              'Changed opening at '+str(start+i))
    return len(trace)


def read(folder,hero,trial,info):
    n=route.TABLE[hero]
    steps=route.pauses(hero,trial)
    tape=route.tape(hero,trial)
    end=len(tape)
    release=steps[-1]+(76 if hero=='sarah' else 5)
    meta=json.loads((folder/'core.json').read_text())
    shots=(*route.shots(hero,trial),end)
    check((folder/'sha256.txt').read_text().strip()==(walk.travel.SHA if trial else c.SHA)
          and meta['core']=='Snes9x' and meta['frames']==end and meta['captures']=={str(i):f't{i}'for i in shots}
          and {f.stem for f in folder.glob('*.png')}=={f't{i}'for i in shots},'Wrong replay')
    raw=(folder/'field.tsv').read_bytes()
    digest=r.sha(raw)
    check(folder.with_suffix('.keys').read_bytes()==tape and digest==FIELDS[hero][trial],'Different input or field log')
    lines=raw.splitlines()
    check(len(lines)==end,'Wrong duration')
    for tick,line in enumerate(lines):
        cols=line.split()
        check(len(cols)==15 and int(cols[0])==tick and int(cols[14])==tape[tick],'Lost input at '+str(tick))
    count=camp(folder,hero,lines)
    rows={i:lines[i].decode().split()for i in range(n,end)}
    events=[k for k,_ in groupby(x[1]for x in rows.values())]
    check(events==EVENTS[hero] and all(x[2:5]==['05A','240','208']and x[7]==str(int(n+1<i<release))
                                      for i,x in rows.items()),'Wrong pub interaction')
    pcs=earlier.pause_addresses(hero.title(),'ordinary',trial,info)
    check(len(pcs)==len(steps) and all(int(rows[i][5],16)==pc and rows[i-45][5]==rows[i][5] and
          ((hero=='ellen' and i==steps[-1])or rows[i+1][5]!=rows[i][5])for i,pc in zip(steps,pcs)),
          'Lost dialogue advance')
    return lines,rows,dict(frames=end,tape=r.sha(tape),fields=digest,pauses=steps,release=release,camp=count)


EVENTS={'sarah':['B5D','48A','491','48B'],'ellen':['B5C','488','48D','491','48E']}


def snapshots(folder,hero,lines,steps):
    n=route.TABLE[hero]
    for tick in (37000,n,steps[-1]-10,len(lines)-1):
        ram=(folder/f'w{tick}.bin').read_bytes()
        row=lines[tick].split()
        check(len(ram)==0x20000 and [r.sha(ram[0xf000:0xf500]).encode(),r.sha(ram).encode()]==row[12:14]
              and ram[0xf000]==earlier.run.ACTORS[hero.title()] and ram[0xf4be]==(4 if hero=='sarah'else 5)
              and ram[0xf300:0xf308]==earlier.run.encoded(hero.title(),'Luna'),'Party or name changed')
        if tick>=n:
            done=tick==len(lines)-1 or (hero=='ellen' and tick>n)
            before=bytes.fromhex('11c110' if hero=='sarah' else '1c1110')
            flags=bytes([before[0]+16])+before[1:] if done else before
            check(ram[0xf482:0xf485]==flags and ram[0xf4aa]==(0x74 if done else 0x70),'Departure flags')


FIELDS={
    'sarah':('da7a7c16f36d175fb4f6a396f778e12e171a9a79c9c31ac5f623c47ea48f0fda',
             'eae6f132ff7bfb3f17a11efbf63da45f074ceda3c6554f4eee4cab4283ed2461'),
    'ellen':('b2f33f73fa2563881dc2b219d1e64f676cb83b6be9670da5dcfb25e267e55889',
             'd37072dc40305fc9a0506ed13184ec6b64862f9f0c9736ff1ec6f8c2002fd1ac'),
}
COMMANDS={'sarah':'b83cdc5b566434594f671532b2010ba84e6596f319b4764161978b921fa8eb4e',
          'ellen':'07d3f57f896e56244cc476f10aabe5f14bc81edff960face6f37f3d74d6c2acd'}


def pair(root,hero,info):
    folder=root/hero/'paired'
    a,b=folder/'control',folder/'trial'
    n=route.TABLE[hero]
    old,left,prev=read(a,hero,False,info)
    new,right,after=read(b,hero,True,info)
    snapshots(a,hero,old,prev['pauses'])
    snapshots(b,hero,new,after['pauses'])
    entry=n+(2 if hero=='sarah'else 5)
    check(len(old)==len(new) and old[:entry]==new[:entry] and prev['release']==after['release'],
          'Opening or duration changed')
    def gameplay(x):
        return x[:5]+x[7:8]+x[9:13]
    check(all(gameplay(left[i])==gameplay(right[i])for i in left),'Gameplay changed')
    changed=[i for i in left if left[i][14]!=right[i][14]]
    check(changed==(list(range(n+750,n+753))if hero=='sarah'else []),'Extra button')
    for t in route.shots(hero,True):
        if t<=after['pauses'][0]:
            check((a/f't{t}.png').read_bytes()==(b/f't{t}.png').read_bytes(),'Different approach capture')
    check(r.sha((b/f't{route.EARLY[hero][0]}.png').read_bytes())==COMMANDS[hero],'Different command panel')
    windows=earlier.ink(b,a,hero.title(),'Luna','ordinary',pages=[f't{i-15}.png'for i in after['pauses']])
    delta=earlier.v.differences(a/f't{len(old)}.png',b/f't{len(new)}.png')
    check(delta==(4 if hero=='sarah'else 0),'Changed background')
    return dict(control=prev,trial=after,entry=entry,events=EVENTS[hero][1:],windows=windows,background=delta)


def verify(root=ROOT):
    one=thomas.verify(root/'thomas/paired')
    check(one==json.loads((root/'thomas/paired/results.json').read_text()),'Different Thomas results')
    info=earlier.s.event(earlier.s.parent())
    return dict(parent=c.SHA,sha256=walk.travel.SHA,name='Luna',thomas=one,
                **{hero:pair(root,hero,info)for hero in route.TABLE})


def gallery(data,root=ROOT):
    check(data['sha256']==walk.travel.SHA and [data[h]['windows']for h in ('thomas','sarah','ellen')]==[11,7,9],
          'Missing controller runs')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Three visits from power-on</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / LOANNE / CONTROLLER REPLAYS</small>
<h1>Three visits to Julian</h1>
<aside>Thomas, Sarah and Ellen each start a new game and type Luna. Each reaches Julian at the pub without loading a checkpoint or changing the party or quest flags. The game picks a different conversation for each protagonist.</aside>
<nav><a href="thomas/paired/index.html">Thomas</a><a href="#sarah">Sarah</a><a href="#ellen">Ellen</a>
<a href="#commands">Battle panels</a><a href="results.json">Replay data</a></nav>
<h2>Thomas leaves for Pidona</h2><section>''']
    for side,title in [('control','Cumin'),('trial','English trial')]:
        page.append(pic(root,root/'thomas/paired'/side/'t116566.png',title+' · Julian says goodbye'))
    page.append('''</section><p>The <a href="thomas/paired/index.html">complete Thomas comparison</a> follows the walk from his grandfather’s house. Both recordings return control on frame 116,790.</p>
<h2>From the forest to Loanne</h2>''')

    def shot(h,side,n,caption):
        return pic(root,root/h/'paired'/side/f't{n}.png',caption)
    def compare(pair):
        page.append('<section>'+''.join(pair)+'</section>')

    for i,caption in [(1,'After camp'),(3,'Castle Leonid'),(5,'Returning through the snow'),(7,'Outside the pub'),(9,'Facing Julian')]:
        compare(shot(h,'trial',route.shots(h,True)[i],h.title()+' · '+caption)for h in route.TABLE)
    for h in route.TABLE:
        row=data[h]
        name=h.title()
        end=row['trial']['frames']
        note=('The English line “I get it.” has its own pause. For that pair, the left picture repeats the corresponding Japanese page captured 150 frames later. The English player presses confirm once more.' if h=='sarah'else
              'Ellen answers Julian, then comments on his farewell. Both recordings use exactly the same controller inputs.')
        page.append(f'<h2 id="{h}">{name} and Julian</h2><p>{note}</p>')
        for i,n in enumerate(row['trial']['pauses'],1):
            ref=next(k for k in row['control']['pauses'] if k>=n)
            prior='shared page · 150 frames later' if n!=ref else 'same moment'
            compare([shot(h,'control',ref-15,'Cumin · '+prior),shot(h,'trial',n-15,f'English trial · {i}')])
        compare([shot(h,'control',end,'Cumin · back in play'),shot(h,'trial',end,'English trial · back in play')])
        page.append(f"""<p>Both runs return control on frame {row['trial']['release']:,}. All {row['windows']} English windows match the Bold font. The party, random state and departure flags agree.</p>""")
    page.append('''<p>The final images match for Ellen. For Sarah, four pixels differ in the animated background. For Thomas, 46 differ. All are confined to the fire and shelf at the top of the pub.</p>
<h2 id="commands">Battle panels still to check</h2>
<p>Sarah’s command panel shows Japanese for the bow and Id Break. The <a href="../../docs/thyme-actions.md">action title</a> uses a different part of the game. Ellen’s Hand Axe and Tomahawk are already English in this encounter.</p>''')
    compare([shot('sarah','trial',105841,'Sarah · weapon and skill still in Japanese'),
             shot('ellen','trial',122239,'Ellen · English commands')])
    page.append('''<nav><a href="../cumin/progress.html">Overall progress</a><a href="../cumin-sisters/paired/index.html">More names</a>
<a href="../cumin-travel/final/index.html">Alternate replies</a></nav></main></html>''')
    text='\n'.join(page)
    for url in re.findall(r'(?:href|src)="([^"]+)"',text):
        check((f'id="{url[1:]}"'in text if url.startswith('#')else (root/url).is_file()),'Broken link '+url)
    return text


if __name__=='__main__':
    data=verify()
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(gallery(data))
