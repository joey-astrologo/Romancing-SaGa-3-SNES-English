"""Compare the original choice menus with their English equivalents."""
import json
from itertools import chain
from PIL import Image,ImageChops
from . import gardenia_run as run,carob_check
from .fennel_preview import STYLE,pic
from .remaster import check

g=run.g
r=g.r
ROOT=run.ROOT
# Native wait, English wait, first frame with the native waiting address.
WAIT={
    'primary':('FC595E','539290',136678),
    'military':('FC5B3A','539969',136908),
    'money':('FC5B3A','539969',136949),
    'castle':('FC5B3A','539969',136954),
    'domestic':('FC62D8','53B0AC',136895),
    'full1':('FC6309','53B0E8',136888),
    'full2':('FC632B','539343',136889),
    'both':('FC62ED','FC62ED',136877),
    'diplomacy':('FC6523','539302',136887),
    'taxes':('FC5A96','5398C9',136888),
    'help':('FC6A78','FC6A78',136907),
}
BRANCH={
    'money':('FC5D2F','FC5DBE','FC602A','FC6143','FC6A9D','539290'),
    'castle':('FC5DBE','FC602A','FC6143','FC5CAF','FC6A9D','539290'),
    'domestic':('FC6342','FC637C','FC6B1B','539290'),
    'diplomacy':('FC6594','FC6675','FC6758','539290'),
    'taxes':('FC6B96','FC6B96','FC6B96','539290'),
}
MENU={
    'primary':(0x910,),'military':(0x916,),'money':(0x917,0x918,0x919,0x91a,0x916),
    'castle':(0x918,0x919,0x91a,0x91b,0x916),'domestic':(0x937,),
    'full1':(0x939,),'full2':(0x93a,),'diplomacy':(0x943,),'taxes':(0x914,),
}
EARLY_BYTES={'none-early':[(6,5),(6,4),(5,3),(4,2),(3,1),(2,1),(1,241),(1,241)],
             'castle-early':[(70,69),(70,69),(69,245),(69,245)]}


def pixels(path):
    with Image.open(path)as im:
        check(im.size==(256,224),'Wrong dimensions')
        return im.convert('RGB')


def lettering(im,menu,choice):
    labels=list(chain.from_iterable(g.GROUPS[key]for key in MENU[menu]))
    left=16 if menu=='primary'else 152
    top=23 if menu in ('primary','military','money','castle')else 39
    check(0<=choice<len(labels),'Bad cursor index')
    for i,(n,label)in enumerate(labels):
        y=top+16*i
        colors=list(im.crop((left,y,left+80,y+16)).getdata())
        ink={(j%80,j//80):rgb for j,rgb in enumerate(colors)if rgb[0]==255 and abs(rgb[1]-rgb[2])<=3}
        mask={(x-1,v)for x,v in g.batch.latin.compose('・ '+label,g.batch.FONT)[0]}
        check(mask==set(ink)and len(set(ink.values()))==1,'Missing or extra ink '+str(n))
        check((next(iter(ink.values()))[1]<255)==(i==choice),'Wrong selection '+str(n))
    return (left,top,left+80,top+16*len(labels)),[n for n,_ in labels]


def pictures(paths,case,key,frames):
    seen=[]
    for f in frames:
        a,b=[pixels(p/f't{f}.png')for p in paths]
        diff=ImageChops.difference(a,b)
        menu,selected=None,0
        if f==136836:
            menu,selected='primary',case.row%6
        if f==137245 or f==137510 and BRANCH[key][case.choice]=='539290':
            menu='primary'
        if f in (136995,137075)and key in MENU:
            menu,selected=key,max(case.choice,0)
        if menu:
            bounds,rows=lettering(b,menu,selected)
            seen.extend(rows)
            diff.paste((0,0,0),bounds)
        check(not diff.getbbox(),f'Unexpected pixels at {paths[1]}/{f} {diff.getbbox()}')
    return seen


def trace(path,digest,tape,shots):
    check((path/'sha256.txt').read_text().strip()==digest and path.with_suffix('.keys').read_bytes()==tape,
          'Wrong cartridge or buttons')
    meta=json.loads((path/'core.json').read_text())
    check(meta['core']=='Snes9x' and meta['frames']==len(tape)-run.SEAT and
          meta['captures']=={str(i-run.SEAT):f't{i}'for i in [*shots,len(tape)]},'Wrong core capture')
    rows=[v.split()for v in (path/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-run.SEAT and all(len(x)==15 and int(x[0])==i and int(x[14])==tape[i]
          for i,x in enumerate(rows,run.SEAT)),'Truncated frame or inputs')
    for i in (run.SEAT,136325,*shots,*run.TRANSIENT,len(tape)-1):
        ram=(path/f'w{i}.bin').read_bytes()
        row=rows[i-run.SEAT]
        check(len(ram)==131072 and r.sha(ram)==row[13]and r.sha(ram[0xf000:0xf500])==row[12],
              'Changed memory sample')
        if i==136325:
            check(ram[0xf484:0xf486]==g.h('0c00')and ram[0xf000]==0,'Wrong throne setup')
    return rows


def transient(root,name,case,paths,a,b):
    # High nibble of F4C2 counts added Military actions, low nibble the
    # choices being scanned after accepting a selection.
    expected={}
    event_ticks=[]
    depth_ticks=[]
    if case.mode=='money':
        for n,tick in enumerate(run.TRANSIENT):
            expected[tick]=(22+16*(n//2),6+16*(n//2))
        for tick in run.TRANSIENT[::2]:
            event_ticks.extend((tick+1,tick+2))
            depth_ticks.extend((tick,tick+2))
        depth_ticks.extend((136934,136935))
    if name in run.EARLY:
        expected.update(zip(run.EARLY[name],EARLY_BYTES[name]))
        first=136933 if name=='none-early'else 136975
        event_ticks.extend((first,first+1))
    for j,when in ((1,event_ticks),(8,depth_ticks),(12,list(expected))):
        check([i for i,(x,y)in enumerate(zip(a,b),run.SEAT)if x[j]!=y[j]]==when,
              f'Unexplained field {j} in {name}')
    for tick,values in expected.items():
        folders=paths if tick in run.TRANSIENT else [root/'early-ram'/d/name for d in ('control','trial')]
        for p,q in zip(paths,folders):
            if p!=q:
                check((p/'field.tsv').read_bytes()==(q/'field.tsv').read_bytes()and
                      (p/'sha256.txt').read_bytes()==(q/'sha256.txt').read_bytes(),'Wrong early samples')
        left,right=[(p/f'w{tick}.bin').read_bytes()for p in folders]
        check([r.sha(left),r.sha(right)]==[q[tick-run.SEAT][13]for q in (a,b)]and
              (left[0xf4c2],right[0xf4c2])==values and
              left[0xf000:0xf4c2]+left[0xf4c3:0xf500]==right[0xf000:0xf4c2]+right[0xf4c3:0xf500],
              'Unexpected transient mutation')
    return len(expected)


def pair(root,name,case):
    tape,shots=run.plan(case)
    paths=[root/p/name for p in ('control','trial')]
    a,b=[trace(path,sha,tape,shots)for path,sha in zip(paths,(g.PARENT,g.SHA))]
    key='military'if name=='none-early'else name.split('-')[0]
    check(all(x[2:5]+x[7:8]+x[9:12]==y[2:5]+y[7:8]+y[9:12]for x,y in zip(a,b)),
          'Changed position, scene, activity, clock, purse or random cursor')
    observed=transient(root,name,case,paths,a,b)
    times=[]
    for i,rows in enumerate((a,b)):
        def ticks(pc):
            return [int(q[0])for q in rows if q[5]==pc]
        primary=ticks(WAIT['primary'][i])
        start={'full1':136672,'full2':136670,'both':136664}.get(case.mode,136678)
        check(primary[:136852-start]==list(range(start,136852))and 136852 not in primary,'Missed primary input')
        if key in WAIT:
            built=ticks(WAIT[key][i])
            opening=WAIT[key][2]-(2 if i and key in ('castle','military')else 0)
            last=opening+3 if case.early else 137021 if case.choice<0 else 137081
            check(built==list(range(opening,last+1)),'Changed wait '+name)
            times.append([opening,last])
        if case.choice<0:
            check(rows[-1][7]=='0'and rows[-1][1]=='910'and rows[-1][4]=='128','Did not leave throne')
            if case.row<5:
                check(primary[-1]==137301 and 137245 in primary,'Missed second exit')
                if case.early:
                    expected={'none':136968-2*i,'castle':137010-2*i,'money':137005}[case.mode]
                    check(min(f for f in primary if f>136851)==expected,'Wrong first returning wait')
        else:
            pc=BRANCH[key][case.choice]
            check(rows[-1][5]==('FC595E'if not i and pc=='539290'else pc),'Wrong decision')
    seen=pictures(paths,case,key,[*shots,len(tape)])
    return dict(name=name,frames=len(a),pictures=2*(len(shots)+1),records=seen,
                transient=observed,wait=times,end=b[-1][1],end_pc=b[-1][5])


def verify(root=ROOT):
    parent=g.parent()
    trial=(root/'test.sfc').read_bytes()
    check(trial==g.build(parent)and r.sha(trial)==g.SHA,'Wrong Gardenia evidence')
    carob_check.selectors(g.event(parent),root/'control',g.PARENT,root/'trial',g.SHA,g.NATIVE,114)
    cases=[pair(root,k,v)for k,v in run.cases()]
    check(len(cases)==39 and sorted({i for case in cases for i in case['records']})==g.RECORDS,'Missing choice')
    return dict(parent=g.PARENT,sha256=g.SHA,cases=cases,records=g.RECORDS,scripts=[f'{n:X}'for n in g.NATIVE],
                **{k:sum(case[k]for case in cases)for k in ('frames','pictures','transient')})


def gallery(data,root=ROOT):
    check(data['sha256']==g.SHA and len(data['cases'])==39,'Incomplete verification')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gardenia · Government choices</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / GARDENIA / PRIVATE EMULATOR TRIAL</small>
<h1>Running Loanne</h1>
<nav><a href="#military">Military</a><a href="#domestic">Domestic</a>
<a href="#other">Diplomacy and taxes</a><a href="#limits">What remains</a>
<a href="results.json">Measurements</a></nav>
<p>After choosing “No. I’ve work to do.” the player can read the six main options and the available submenus in English. The commands use Steam’s spelling, capitals and abbreviations.</p>
<aside>39 paired Snes9x visits · {data['frames']:,} frames per build · {data['pictures']} screenshots
<br>31 Steam records across 12 scripts. Each pair used the same buttons and reached the same outcome.</aside>
<p>These visits start from Julian’s throne checkpoint. Temporary story flags open the government menu. Some visits also set funds, military conditions or domestic ratings to show the other choices. The captures do not establish a normal Mikhail playthrough.</p>
<h2>Choose a task</h2>''']
    def show(route,tick,label):
        body.append('<section>')
        for side,version in (('control','Azalea'),('trial','Gardenia')):
            body.append(pic(root,root/side/route/f't{tick}.png',version+' · '+label))
        body.append('</section>')
    show('military',136836,'Main menu')
    body.append('<h2 id="military">Military</h2><p>The game shows up to four orders, then Help and Quit. We selected every row of both six-option lists.</p>')
    show('military',136995,'No funded orders')
    show('money-0',137075,'Mercenaries available')
    show('castle-3',137075,'Castle defense available')
    body.append('<h2 id="domestic">Domestic</h2><p>The list changes as individual ratings reach their limit. The original game handles the case where both are full separately.</p>')
    show('domestic',136995,'Two policies')
    show('full1',136995,'Industry only')
    show('full2',136995,'Social Policy only')
    body.append('<h2 id="other">Diplomacy and taxes</h2>')
    show('diplomacy-2',137075,'Full Power')
    show('taxes-0',137075,'Light Tax')
    show('taxes-2',137075,'Heavy Tax')
    body.append('''<h2 id="limits">What remains</h2>
<p>The status panel, help and deeper policy descriptions still need English. Here is the next screen after selecting Castle Def.</p>''')
    show('castle-3',137510,'Following text')
    body.append('''<p>The main menu, Domestic, Diplomacy and Taxes start waiting for input on the same frames. Military starts waiting two frames earlier when Mercenaries is absent. In the earliest cancel tests that also brings the main menu back two frames sooner. Normal cancellations and returns to the field keep their timing.</p>
<p>All changes are private. The combined trial has a <a href="../iris/index.html">separate check from power-on</a>.</p></main></html>''')
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(body))
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
