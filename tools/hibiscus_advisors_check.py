"""Check the three invitations, decisions, balances, departure, and maximum ratings."""
from html import escape
import json
from PIL import ImageChops
from . import hibiscus_advisors as h,hibiscus_advisors_run as run,hibiscus_help_run as old
from . import azalea_routes,kalmia_probes,hibiscus_check as panel
from .fennel_preview import STYLE,pic
from .remaster import check

r,SEAT,ROOT=h.r,run.SEAT,h.ROOT/'paired'
pixel=panel.previous.pixels
EVENTS={'full':0x938,'leave':0x954,'drills':0x956,'lure':0x957,'outpost':0x958}
READY={'drills':('FC6BA5','55F6BE'),'lure':('FC6C22','55F7DE'),'outpost':('FC6CBA','55F95B')}
PAGES={'full':('FC62ED','55F070'),'leave':('FC6B33','55F0A0'),
       'drills':('FC6B96','55F60F'),'lure':('FC6C13','55F7A0'),'outpost':('FC6C87','55F8AA')}
LIGHTS=((56,75,65,87),(192,75,201,87))
TITLES={'full':'Both policies at maximum','leave':'Leaving the throne','drills':'Military drills',
        'lure':'The Ryblov Army','outpost':'The outpost'}


def amount(data):
    return int.from_bytes(data[0xf31c:0xf320],'little')


def ink(image,box,words,selected=-1):
    x,y,_,_=box
    colors=image.crop(box)
    visible={(x+i,y+j):c for j in range(colors.height)for i in range(colors.width)
             if (c:=colors.getpixel((i,j)))[0]==255 and abs(c[1]-c[2])<=3}
    expected=set()
    for row,word in enumerate(words):
        dots={(x+i,y+16*row+j)for i,j in h.batch.latin.compose(word,h.batch.FONT)[0]}
        colors={visible.get(p)for p in dots}
        check(None not in colors and len(colors)==1 and (next(iter(colors))[1]!=255)==(row==selected),
              'Missing, clipped or incorrectly highlighted '+word)
        expected.update(dots)
    check(expected==visible.keys(),'Residual foreground in text area')


def scene(im,case,tick,key):
    records=h.LINES[EVENTS[case]]
    if case=='full':
        box=(152,55,232,71)
    elif case=='leave':
        box=(64,135,208,151)
    elif tick in (137620,137780):
        box=(48,31,192,63)
        ink(im,box,[h.LABELS[i]for i in records[1:]],int(key==5 and tick==137780))
        return box
    else:
        box=(16,95,240,159)
    ink(im,box,h.PAGES[records[0]][0 if tick==136680 else -1])
    return box


def compare(root,case,key,tick,left,right,visible):
    expected=left.copy()
    if visible:
        area=scene(right,case,tick,key)
        expected.paste(right.crop(area),area)
    if case=='drills' and (tick in (137280,137620) or (tick==137780 and key==5)or
                           (tick in (138180,138480)and key==0)):
        path=root/'phase'/f'{key}_-1'
        original=root/'control'/f'drills-{key}'
        check((path/'sha256.txt').read_text()==h.PARENT and
              (path/'field.tsv').read_bytes().startswith((original/'field.tsv').read_bytes()),
              'Wrong flicker reference')
        prev=pixel(path/f't{tick-1}.png')
        for area in LIGHTS:
            expected.paste(prev.crop(area),area)
    check(ImageChops.difference(expected,right).getbbox()is None,'Different surrounding pixels '+str((case,key,tick)))


def frames(rows,pc):
    times=[int(v[0])for v in rows if v[5]==pc]
    check(times and times==list(range(times[0],times[-1]+1)),'Changed wait '+pc)
    return times[0],times[-1]


def unchanged(info,a,b,*,script_only=False):
    check(len(a)==len(b),'Different lengths')
    allowed=[(lo+0xc00000,hi+0xc00000,*info['events'][k])for k,(lo,hi)in h.NATIVE.items()]
    for x,y in zip(a,b):
        check(x[:5]+x[7:13]==y[:5]+y[7:13],'Different event, location, stack, RNG, clock, money or party')
        if x[5:7]!=y[5:7]:
            check(any(lo<=int(x[5],16)<=hi and int(x[6],16)==hi&65535 and
                      start<=int(y[5],16)<=stop and int(y[6],16)==stop&65535
                      for lo,hi,start,stop in allowed),'Movement outside translated script')
        if not script_only:
            check(x[14]==y[14],'Different controller input')


def pair(root,info,case,key):
    name=f'{case}-{key}'
    paths=[root/side/name for side in ('control','trial')]
    plans=[run.plan(case,key,v)for v in (False,True)]
    (oldrows,_),(rows,ram)=[panel.trace(path,digest,*plan)
                             for path,digest,plan in zip(paths,(h.PARENT,h.SHA),plans)]
    unchanged(info,oldrows,rows,script_only=case=='drills')
    check([int(x[0])for x,y in zip(oldrows,rows)if x[14]!=y[14]]==
          ([136730,136731,136732]if case=='drills'else []),'Unexpected tape difference')
    waits=[frames(values,pc)for values,pc in zip((oldrows,rows),PAGES[case])]
    tape,shots=plans[1]
    final=ram[len(tape)-1]
    offer=case in READY
    result=dict(name=name,waits=waits,amount=amount(final),end=rows[-1][2],flag=final[0xf4c3],
                frames=len(rows),screens=len(shots)+1)
    if offer:
        check(amount(ram[136625])==50000 and ram[136625][0xf4c3]==run.SETTINGS[case][0xf4c3],
              'Wrong stage or treasury')
        result['choices']=[frames(values,pc)for values,pc in zip((oldrows,rows),READY[case])]
        check([i[0]for i in result['choices']]==[run.matching(case,v)for v in (False,True)],'Changed choice timing')
        check(40000+(key!=8)*10000==amount(final),'Incorrect deduction')
        check(final[0xf4c3]=={'drills':int(key==8),'lure':2,'outpost':4 if key==8 else 7}[case],
              'Wrong outcome flag')
        check(rows[-1][2]==('262'if key==8 and case!='outpost'else '04F') and
              rows[-1][7]==str(int(key==8 and case=='outpost')),'Wrong following scene')
        if key==8 and case=='outpost':
            check(rows[-1][5]=='FCA937','Missed reinforcement branch')
    else:
        check(rows[-1][7]=='0' and rows[-1][4]==('136' if case=='leave' else '128'),'Unexpected exit')
        if case=='full':
            check(ram[136830][0xf4e6:0xf4e8]==b'\xff\xff'and waits[0]==waits[1],'Wrong rating or timing')
        else:
            check(ram[136565][0xf4e3]==0x80,'Departure flag')
    for tick in (*shots,len(tape)):
        left,right=[pixel(p/f't{tick}.png')for p in paths]
        visible=(offer and tick<138180)or (case=='full'and tick==137065)or (case=='leave'and tick<=136660)
        compare(root,case,key,tick,left,right,visible)
    return result


def limits(root,info):
    for name in run.minimums():
        tape=run.input_tape(136815,[])
        pairs=[panel.trace(root/side/name,digest,tape,[136715])for side,digest in
               (('control',h.PARENT),('trial',h.SHA))]
        (left,_),(right,ram)=pairs
        unchanged(info,left,right)
        funds=run.SETTINGS[name][0xf31c]
        case=next(c for c in READY if name.startswith(c))
        check(amount(ram[136715])==funds and right[-1][5]==('53AC15'if funds<10000 else PAGES[case][1]),
              'Unexpected affordability')
        for tick in (136715,136815):
            a,b=[pixel(root/side/name/f't{tick}.png')for side in ('control','trial')]
            compare(root,case,8,136680,a,b,funds>=10000)
    return len(run.minimums())


def taps(root):
    outcomes=[]
    for side,digest in (('control',h.PARENT),('trial',h.SHA)):
        trial=side=='trial'
        for case,tick,length in [*run.boundary(),('drills',0,0)]:
            tape,shots=run.probe_tape(case,tick,length,trial)
            rows,_=panel.trace(root/side/f'{case}-{tick}-{length}',digest,tape,shots)
            ready=run.matching(case,trial)+2
            accepted=tick+length>ready
            check((rows[-1][7]=='0')==accepted,'Early or missed cancel')
            if not length:
                check(rows[-1][5]==('55F682'if trial else 'FC6B98'),'Missing final invitation wait')
            outcomes.append(dict(side=side,case=case,key=tick,length=length,accepted=accepted))
        for case in READY:
            for delta in (-1,0):
                tick=run.matching(case,trial)+2
                tape,_=run.probe_tape(case,tick+delta,1,trial)
                shots=[run.matching(case,False)+2,tick+6,137640]
                rows,_=panel.trace(root/side/f'{case}_ready{delta}',digest,tape,shots)
                check((rows[-1][7]=='0')==(delta==0),'Different window-relative input behavior')
                outcomes.append(dict(side=side,case=case,key=tick+delta,length=1,accepted=(delta==0)))
    return outcomes


def repeat(root,info):
    plans=[(name,*old.plan(route,key,True))for name,route,key in old.matrix()]
    plans.extend((name,tape,shots)for name,_,tape,shots in old.bypasses())
    for name,tape,shots in plans:
        a,b=old.JOINED/name,root/'help'/name
        (before,_),(after,_)=[panel.trace(d,sha,tape,shots)for d,sha in ((a,h.PARENT),(b,h.SHA))]
        unchanged(info,before,after)
        for tick in [*shots,len(tape)]:
            oldimage,newimage=[pixel(d/f't{tick}.png')for d in (a,b)]
            if name=='escape-both'and tick==137075:
                compare(root,'full',8,tick,oldimage,newimage,True)
            elif name.startswith(('money-','castle-'))and tick>=137900:
                compare(root,'drills'if name.startswith('money-')else 'outpost',8,
                        136680 if tick==137900 else 136980,oldimage,newimage,True)
            else:
                check(oldimage.tobytes()==newimage.tobytes(),'Changed Help frame')
    return dict(routes=len(plans),frames=sum(len(t)-SEAT for _,t,_ in plans),screens=sum(len(s)+1 for _,_,s in plans))


def verify(root=ROOT):
    base=h.primrose.read()
    info=h.event(base)
    check((root/'test.sfc').read_bytes()==h.build(base)and r.sha((root/'test.sfc').read_bytes())==h.SHA,'Wrong cart')
    orig=azalea_routes.evidence(h.primrose.FINAL/'safety/routing',h.PARENT)
    new=azalea_routes.evidence(root/'route',h.SHA)
    check(new==kalmia_probes.expected(orig,info),'Routing changed')
    result=[pair(root,info,*case)for case in run.CASES]
    return dict(parent=h.PARENT,trial=h.SHA,records=h.RECORDS,events=info['events'],marks=len(info['marks']),
                main=result,minimums=limits(root,info),presses=taps(root),help=repeat(root,info),
                **{name:sum(v[name]for v in result)for name in ('frames','screens')})


def joined(root,image,sha,*,reference=ROOT):
    check(r.sha(image)==sha,'Different joined cartridge')
    info=h.event(h.primrose.read())
    for at,data in info['edits']:
        check(image[at:at+len(data)]==data,'Changed advisor layer')
    data=verify(reference)
    for case,key in run.CASES:
        name=f'{case}-{key}'
        tape,shots=run.plan(case,key,True)
        panel.trace(root/name,sha,tape,shots)
        for file in ['field.tsv','core.json',*[f't{tick}.png'for tick in [*shots,len(tape)]]]:
            check((root/name/file).read_bytes()==(reference/'trial'/name/file).read_bytes(),
                  'Different joined trace or screenshot '+name+' '+file)
    return dict(sha256=sha,assisted=len(data['main']),frames=data['frames'],screens=data['screens'],
                records=data['records'])


def gallery(data,root=ROOT):
    check(data['trial']==h.SHA and len(data['main'])==13,'Wrong advisor evidence')
    parts=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Council invitations</title><style>{STYLE}</style><main>
<small>ROMANCING SAGA 3 / LOANNE / ASSISTED SNES9X VISITS</small>
<h1>The ruler’s decisions</h1>
<p>The treasury holds 50,000 aurums. Each invitation costs 10,000. The recordings compare the Japanese screen on Primrose with the full Steam wording in the same windows. Choose any picture for the original screenshot.</p>
<aside>The controller starts from Julian’s throne checkpoint. Temporary flags choose each invitation. These checks cover the decision and immediate result, with no claim about later story or battles on Mikhail’s route.</aside>
<nav><a href="#drills">Drills</a><a href="#lure">Ryblov</a><a href="#outpost">Outpost</a><a href="#full">Other prompts</a><a href="#timing">Input timing</a></nav>''']
    def show(name,frame):
        parts.append('<section>'+''.join(pic(root,root/side/name/f't{frame}.png',title+' · '+f'{frame:,}')
                     for side,title in (('control','Primrose'),('trial','English trial')))+'</section>')
    for case in ('drills','lure','outpost','full','leave'):
        event=EVENTS[case]
        records=h.LINES[event]
        parts.append(f'<h2 id="{case}">{TITLES[case]}</h2><small>Event {event:03X} · Steam '+', '.join(map(str,records))+'</small>')
        if case=='drills':
            parts.append('<p>Steam splits this invitation into two pages. The Japanese version stays on its single page during the extra advance.</p>')
        if case=='full':
            parts.append('<p>When both ratings are at maximum, Domestic has no policy to offer. The response uses exactly five cells.</p>')
        for n,page in enumerate(h.PAGES[records[0]]):
            tick={'full':137065,'leave':136660}.get(case,(136680,136980)[n])
            show(case+'-8',tick)
            parts.append('<p>'+escape(' '.join(page))+'</p>')
        if case in READY:
            show(case+'-5',137780)
            parts.append('<p>Choosing the first answer spends 10,000. The highlighted second answer and B both keep the full balance. '+
                         ('Both ways of declining give up the outpost.' if case=='outpost'else '')+'</p>')
    parts.append('''<h2 id="timing">When B becomes available</h2>
<p>These pairs show the first frame when B works in Japanese. The English version is still drawing the second answer. The complete English menu becomes selectable four frames later for drills and Ryblov and three frames later for the outpost.</p>''')
    for case in ('drills','outpost'):
        show(case+'_ready0',run.matching(case,False)+2)
    parts.append('''<p>A single-frame B on the first selectable frame works in both languages. A single-frame B one frame earlier is ignored. A ten-frame hold beginning at the Japanese acceptance frame cancels both versions.</p>
<p>The SFC asks for one more press after the advisor’s final line, just before the choices open. Both versions keep this behavior. Two animated lights in some drills pictures match the previous frame of the Japanese control.</p>
<p><a href="results.json">Scene, treasury, timing and cancellation measurements</a></p></main></html>''')
    (root/'index.html').write_text('\n'.join(parts))
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
