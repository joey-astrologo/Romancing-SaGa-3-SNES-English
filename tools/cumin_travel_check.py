"""Compare the travel replies at the sisters' table and in the other pub scripts."""
from itertools import groupby
import json
import re
from PIL import ImageChops
from . import cumin_travel_calls as calls,cumin_travel_cpu as cpu,event_rebuild,latin
from .fennel_preview import STYLE,pic
from .remaster import check

run,t=calls.run,calls.t
v,w,r=t.previous.v,run.w,t.r
ROOT,SHA=run.ROOT,run.SHA
TRACE={'choices':'3e84b8cbf58d0bf350f1985b66bd67c30efc714a3956dffc8dda685625310415',
       'voices':'78535fc953586d0bf0cfd41b5270385d9230ccef4bdf996665f1e16b97e91468'}


def structure():
    # 33 destinations replace the current program. Explicit calls push a frame.
    records=event_rebuild.extract(r.rom_bytes(),extended=True)
    def incoming(n):
        return [(int(x['id'],16),op)for x in records for op,args,_ in x.get('ops',[])if op in (-1,-2)and args==[n]]
    def roots(n,depth,seen):
        check(n not in seen,'Recursive pub caller')
        parents=incoming(n)
        if not parents:
            return {(n,depth)}
        return set().union(*(roots(k,depth+(op==-2),seen|{n})for k,op in parents))
    for k,caller,first in ((0x490,0x471,0x46e),(0x492,0x468,0x465)):
        check(incoming(k)==[(caller,-2),(0x47d,-1),(0x48b,-1),(0x48e,-1),(0x493,-1)]and
              roots(k,0,set())=={(i,1)for i in (first,0x477,0x482,0x488)},'Changed travel call depth')


def approach(root,info):
    old=t.previous.ROOT
    paths=[('palace','palace'),('trial/walk','trial/walk')]
    for gap in w.GAPS:
        for name in t.previous.previous.run.NAMES:
            path=f'thomas/{gap}/{name}'
            paths.append((path,path))
        for name in w.NAMES:
            for hero in w.ACTORS:
                paths.append((f'trial/{hero}/ordinary/{gap}/{name}',f'ordinary/{hero}/{gap}/{name}'))
    for a,b in paths:
        check((old/a/'sha256.txt').read_text().strip()==t.previous.SHA and (root/b/'sha256.txt').read_text().strip()==SHA,
              'Incorrect replay cartridge')
        for p in (old/a).iterdir():
            if p.suffix in ('.bin','.tsv','.png','.z','.json'):
                check(p.read_bytes()==(root/b/p.name).read_bytes(),'Changed earlier route '+b+'/'+p.name)
    for folder,sha in ((old,t.previous.SHA),(root,SHA)):
        for sub in ('selector','markers53'):
            check((folder/sub/'sha256.txt').read_text().strip()==sha,'Wrong selector cartridge')
    rows=(old/'selector/lookups.tsv').read_text().splitlines()
    for k,(lo,hi)in info['events'].items():
        a,b=t.NATIVE[k]
        check(rows[k]==f'{k:03X}\tFB\t{a&65535:04X}\t{b&65535:04X}\t1','Wrong original script')
        rows[k]=f'{k:03X}\t53\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(len(rows)==3072 and rows==(root/'selector/lookups.tsv').read_text().splitlines(),'Unexpected event change')
    mask=bytearray((old/'markers53/routes.bin').read_bytes())
    for pc in info['marks']:
        i=pc-0x530000+1
        check(mask[i]==48,'Existing mark overwritten')
        mask[i]=49
    check(len(info['marks'])==75 and len(mask)==229379 and mask==(root/'markers53/routes.bin').read_bytes(),
          'Changed marker lookup')


def trace(folder,sha,shots,steps,down):
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==sha and meta['core']=='Snes9x'and
          meta['frames']==max(shots)-v.TURN and meta['captures']=={str(k-v.TURN):x for k,x in shots.items()}and
          {p.stem for p in folder.glob('*.png')}==set(shots.values()),'Wrong image or recording')
    rows=[x.split()for x in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==max(shots)-v.TURN and all(len(x)==15 and x[0]==str(i)for i,x in enumerate(rows,v.TURN)),
          'Missing field frames')
    taps={i:'8'for n in [79465,*steps]for i in range(n-1,n+2)}
    for tick in (down if isinstance(down,(tuple,list))else [down]if down else []):
        taps.update({i:str(calls.pub.a.CORE.DOWN)for i in range(tick-1,tick+2)})
    check(all(x[14]==taps.get(i,'None')for i,x in enumerate(rows,v.TURN)),'Different buttons')
    check([k for k,g in groupby(x[7]for x in rows)]==['0','1','0'],'No return to control')
    return rows


def lettering(im,lines):
    got={(x,y)for x in range(144)for y in range(48)if im.getpixel((64+x,135+y))==(255,255,255)}
    want={(x,y+16*i)for i,line in enumerate(lines)for x,y in latin.compose(line,t.a.batch.FONT)[0]}
    check(got==want,'Different travel lettering '+str(lines))


def pictures(a,b,shots,page,lines):
    changes=[]
    for title in shots.values():
        left,right=[v.pixels(d/(title+'.png'))for d in (a,b)]
        if title==f'page{page}'and lines:
            lettering(right,lines)
        delta=ImageChops.difference(left,right)
        if title=='end' or title.startswith('page')and int(title[4:])<page:
            check(not delta.getbbox(),'Different approach or final view')
        if lines:
            delta.paste((0,0,0),(64,135,208,183))
        else:
            # An unlisted voice retains all of the Japanese lettering.
            delta.paste((0,0,0),(200,170,208,175))
        if delta.getbbox():
            different=[(i%256,i//256)for i,x in enumerate(delta.getdata())if x!=(0,0,0)]
            flame=all(y<23 and (56<=x<64 or 170<=x<182)for x,y in different)
            check(flame and len(different)==45,'Change outside the reply')
            changes.append([title,'background'])
    return changes


def pair(a,b,shots,steps,down,page,voice,key,info,ticks):
    old=trace(a,t.previous.SHA,shots,steps,down)
    new=trace(b,SHA,shots,steps,down)
    check(all(x[0:1]+x[2:5]+x[7:8]+x[10:12]+x[13:]==y[0:1]+y[2:5]+y[7:8]+y[10:12]+y[13:]
              for x,y in zip(old,new)),'Changed movement, party, random cursor, active frame or buttons')
    saved=[]
    for n in ticks:
        before,after=[(p/f'w{n}.bin').read_bytes()for p in (a,b)]
        check(len(after)==1280 and before==after and r.sha(after)==new[n-v.TURN-1][11],'Changed state snapshot')
        if n>=79474:
            check(after[0x4be]==voice,'Different speaker')
        saved.append(after)
    lines=t.LINES[key].get(voice)
    pause=steps[page]-v.TURN
    control=t.NATIVE[key][1]-2+0xc00000
    translated=info['pauses'][key,voice]
    for data,pc in ((old,control),(new,translated)):
        check(int(data[pause][5],16)==pc and data[pause-45][5]==data[pause][5]!=data[pause+1][5],
              'Changed travel pause '+str(b))
    def resume(rows):
        return next(i for i in range(pause,len(rows))if rows[i][8]=='0')
    scroll=resume(new)-resume(old)
    check(scroll==(2 if lines and len(lines)==3 else 0),'Changed scroll duration')
    check([k for k,_ in groupby(int(x[5],16)for x in new)if k in info['marks']]==info['paths'].get((key,voice),[]),
          'Different speaker path')
    if lines:
        pc,raw=next((p,raw)for p,(k,role,raw)in info['calls'].items()if (k,role)==(key,voice))
        for data,addr in ((old,t.NATIVE[key][0]+0xc00000+(6 if key==0x490 else 2)),(new,pc)):
            live=[i for i,x in enumerate(data)if i<pause and x[1]==f'{key:03X}'and x[5]=='7ED56D']
            check(len(live)==1,'Unexpected travel substitution')
            i=live[0]
            check(int(data[i-1][5],16)+2==addr and data[i][8]=='2'and data[i][9].startswith(raw.hex())and
                  int(data[i+1+len(raw)][5],16)==addr,'Wrong live name or place')
    def later(data):
        return [(data[i-1][5],x[6],x[8],x[9][:2*(int(x[6],16)-0xd56d)])for i,x in enumerate(data)
                if i>pause and x[5]=='7ED56D']
    check(later(old)==later(new),'Different subsequent substitution')
    changes=pictures(a,b,shots,page,lines)
    return dict(role=t.show.NAMES[voice],event=f'{key:03X}',frames=len(new),pictures=2*len(shots),
                end=next(int(x[0])for x in new if int(x[0])>79466 and x[7]=='0'),extra=changes,
                translated=bool(lines),scroll=scroll),saved


def table(root,info,hero,voice,key,gap,name):
    a,b=[root/'voices'/side/run.rel(hero,voice,key,gap,name)for side in ('control','trial')]
    shots=w.shots(hero,gap,True)
    steps=w.times(hero,gap,True)
    result,saved=pair(a,b,shots,steps,None,2,voice,key,info,(79463,79474,steps[-1]-10,max(shots)))
    check(saved[1][0]==w.ACTORS[hero] and saved[1][0x300:0x308]==w.encoded(hero,name)and
          saved[-1][0x300:0x308]==w.encoded(hero,name)and saved[-1][0x482]==0x2a and saved[-1][0x4aa]==0x74,
          'Lost player or departure')
    return dict(result,hero=hero,gap=gap,name=name)


def choice(root,info,caller,voice,key,gap,option):
    a,b=[calls.folder(root/'choices'/side,caller,voice,key,gap,option)for side in ('control','trial')]
    shots=calls.shots(caller,voice,gap,option)
    steps=calls.schedule(caller,voice,gap,option)
    down=steps[calls.menu(caller,voice)-1]-50 if option else None
    page=2 if caller in (0x465,0x46e)else 8 if caller==0x477 and voice==0 else 1
    result,saved=pair(a,b,shots,steps,down,page,voice,key,info,(79463,79474,*steps,max(shots)))
    menu=calls.menu(caller,voice)
    if menu:
        # The last reply line can scroll above the two options. Both rows
        # and the selected ink must match the original at this exact frame.
        region=(64,135 if voice==4 else 151,208,183)
        left,right=[v.pixels(d/f'page{menu-1}.png').crop(region)for d in (a,b)]
        check(left.tobytes()==right.tobytes(),'Different choice or highlight '+str(b))
    flags=bytearray(calls.flags(voice,key))
    check(saved[1][0x482:0x485]==flags and saved[1][0]==calls.SLOTS[voice],'Different starting flags')
    if caller==0x465:
        flags[1]&=240
    elif caller==0x477:
        if voice==4:
            flags[0]=0x1a if option else 0x10
        else:
            flags[0]=0xc1 if option else 0xca
    elif caller==0x482 and not option:
        flags[1]|=0xa0
    check(saved[-1][0x482:0x485]==flags,'Changed destination flags')
    return dict(result,caller=f'{caller:03X}',gap=gap,option=option,flags=flags.hex(),page=page)


def verify(root=ROOT):
    base=t.parent()
    trial=t.build(base)
    check(r.sha(trial)==SHA and trial==(root/'voices/test.sfc').read_bytes(),'Changed trial')
    info=t.event(base)
    structure()
    approach(root,info)
    stats=cpu.verify(root/'cpu',base,trial)
    for sub,pin in TRACE.items():
        check(r.sha(b''.join(f.read_bytes()for f in sorted((root/sub).rglob('field.tsv'))))==pin,'Different trace '+sub)
    visits=[table(root,info,*case)for case in run.cases(True)]
    routes=[choice(root,info,*case)for case in calls.cases()]
    check(not any(x['extra']for x in visits)and
          [(x['caller'],x['event'],x['gap'],x['option'],x['extra'])for x in routes if x['extra']]==
          [('482','490',150,i,[['page1','background']])for i in (0,1)],'New animation change')
    return dict(sha256=SHA,parent=t.previous.SHA,cpu=stats,voices=visits,choices=routes,
                pictures=sum(x['pictures']for x in visits+routes),english=sum(x['translated']for x in visits+routes))


def record(root=ROOT):
    run.record(root)
    calls.record(root/'choices')


def gallery(data,root=ROOT):
    check(data['sha256']==SHA and data['parent']==t.previous.SHA and data['english']==106 and
          len(data['voices'])==80 and len(data['choices'])==34,'Incomplete travel report')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Travel plans</title><style>{STYLE}
.reply a{{display:block;aspect-ratio:256/98;overflow:hidden;margin-top:.4em}}
.reply img{{margin:0;transform:translateY(-49%)}}section{{margin-bottom:1.4em}}
</style><main><small>ROMANCING SAGA 3 / LOANNE / PRIVATE EMULATOR STUDY</small>
<h1>Travel plans at the pub</h1>
<p>When a traveler already has company, their answer changes. Steam gives each of the two destinations four versions. The English keeps the original words and the cartridge still supplies the names Pidona and Khalid.</p>
<aside>These are Snes9x comparisons from the same controller walk to the table. The tests set the speaker, travel flags or conversation in memory. Full visits from the protagonists’ openings remain open. Select a picture to see the full frame.</aside>
<nav><a href="#tom">With Tom</a><a href="#khalid">With Khalid</a><a href="#voices">Other voices</a><a href="#menu">Choices</a><a href="#checks">Evidence</a></nav>''']
    def pair(path,number,title,crop=False):
        style=' class="reply"'if crop else ''
        page.append(f'<section{style}>'+''.join(pic(root,path(side)/f'page{number}.png',label+' · '+title)
                    for side,label in [('control','Before'),('trial','English trial')])+'</section>')
    for key,title in [(0x490,'To Pidona with Tom'),(0x492,'North with Khalid')]:
        route=run.ROUTES[key]
        page.append(f'<h2 id="{route}">{title}</h2><p>Steam line {50600 if key==0x490 else 50658} · Sarah and Ellen answer Julian. The third pair shows Julian’s own reply to a question that still appears in Japanese.</p>')
        for actor in ('Sarah','Ellen'):
            pair(lambda side:root/'voices'/side/route/actor/'150/stock',2,actor)
        pair(lambda side:calls.folder(root/'choices'/side,0x482,0,key,150,0),1,'Julian')
    page.append('''<h2 id="voices">Other speaker settings</h2>
<p>The remaster also gives Khalid a Pidona reply and Thomas a line about heading north. The tests set the voice flag during Sarah’s branch. Only the lower box belongs to the selected speaker, so these previews show that part of the frame. We still need to establish whether these versions can occur in ordinary SFC play.</p>''')
    for route,actor in [('tom','Khalid'),('khalid','Thomas')]:
        pair(lambda side:root/'voices'/side/route/actor/'150/stock',2,actor,True)
    page.append('''<h2 id="menu">What happens to the next choice?</h2>
<p>The last line scrolls above two options in Julian’s conversation. Both options are still Japanese here. The selected row and its color match the original on both input schedules.</p>''')
    for option in (0,1):
        pair(lambda side:calls.folder(root/'choices'/side,0x482,0,0x490,150,option),2,
             'First option'if not option else'Second option')
    page.append('''<h2>Edited names</h2><p>The player’s name stays in the upper window while the lower reply uses the fixed travel destination or companion.</p><section>''')
    for actor,name,route in [('Sarah','WWWWWWWW','tom'),('Ellen','Li','khalid')]:
        page.append(pic(root,root/'voices/trial'/route/actor/'150'/name/'page2.png',actor+' · '+name))
    effects=sum(len(x['extra'])for x in data['choices']+data['voices'])
    page.append(f'''</section><h2 id="checks">What the tests cover</h2>
<p>We compared 114 pairs at the pub. In 106 pairs the lower window matches the expected Bold letters for that speaker. Eight settings with no matching Steam voice keep the original Japanese. These are diagnostic cases.</p>
<p>All 34 additional conversations reached the same outcome as their controls. They include 24 menu comparisons. All 114 pairs agree on party data, random cursor, return to control and final picture. The comparison recorded {effects} animation differences outside the lower window. Both are the same moment before the menu in Julian’s Pidona branch. The 45 changed pixels are by the fire and shelf at the top of the screen. Three-line replies use two extra frames to scroll after the press in 24 comparisons. The test notes describe the timing checks.</p>
<nav><a href="results.json">Replay data</a><a href="../../../docs/cumin-travel.md">Test notes</a>
<a href="../../cumin-sisters/paired/index.html">Ordinary replies</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Trial SHA-256 <code>{SHA}</code></p></main></html>''')
    text='\n'.join(page)
    for url in re.findall(r'(?:href|src)="([^"]+)"',text):
        check((f'id="{url[1:]}"' in text if url.startswith('#') else (root/url).is_file()),'Missing link '+url)
    return text


if __name__=='__main__':
    data=verify()
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(gallery(data))
    print(data['cpu'])
