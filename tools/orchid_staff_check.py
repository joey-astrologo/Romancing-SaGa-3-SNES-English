"""Pair the palace routes against Anemone, then compare joined captures strictly."""
import json
from PIL import Image,ImageChops
from . import orchid_staff_run as u,hibiscus_military_check as ink,primula_probe as probe,lotan_check
from .remaster import check

s=u.s
r,F=s.r,s.FINAL
GREETINGS={
    'salute':(52270,36,71,135615,135664),'hello':(52274,16,47,135615,135664),
    'salute-auto':(52270,100,55,135918,135964),'hello-auto':(52274,56,31,135918,135964),
    'rest':(52431,80,135,136395,136441),'morning':(52454,80,135,136395,136441),
    'motto':(52365,96,135,137830,137885),'ally':(52372,96,135,137830,137885)}
CHOICES={'first':0,'second':1,'third':2,'cancel':0}
NAMES=('lady',*u.NAMES)


def trace(folder,sha,plan):
    key,start,tape,shots=plan
    check((folder/'sha256.txt').read_text().strip()==sha and tape==folder.with_suffix('.keys').read_bytes(),
          'Different staff image or controller')
    core=json.loads((folder/'core.json').read_text())
    check(core['core']=='Snes9x'and core['frames']==len(tape)-start and
          core['captures']=={str(i-start):f't{i}'for i in (*shots,len(tape))},'Different frames')
    rows=[line.split()for line in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-start and all(len(row)==15 and int(row[0])==n and int(row[14])==tape[n]
                                            for n,row in enumerate(rows,start)),'Wrong field samples')
    ram={}
    for tick in [start,*shots,len(tape)-1]:
        data=(folder/f'w{tick}.bin').read_bytes()
        check(len(data)==0x20000 and rows[tick-start][12:14]==[r.sha(data[0xf000:0xf500]),r.sha(data)],
              'Incorrect memory evidence')
        check(data[0xf000]==0 and data[0xf300:0xf308]==u.c.b.prior.assist.encoded(0,key if key in u.NAMES else 'stock'),
              'Unexpected protagonist')
        ram[tick]=data
    initial=ram[start]
    if key in u.SETTINGS:
        flag,value=u.SETTINGS[key]
        check(initial[flag]==value,'Wrong assisted audience')
    else:
        check(initial[0xf484:0xf486]==bytes(2),'Assisted story flags outside fixture')
    if start==137382:
        check(initial[0xda12:0xda14]==(b'\x04I'if key in ('motto','ally')else b'\x04F')
              and initial[0xda52:0xda54]==b'\x04G','Unexpected staff substitution')
    return rows,ram


def shot(folder,t):
    image=Image.open(folder/f't{t}.png').convert('RGB')
    check(image.size==(256,224),'Unexpected field geometry')
    return image


def artwork(root,key):
    widths={}
    def render(t,x,y,line,page=0):
        image=shot(root,t)
        widths[line,page]=[]
        who=key if key in ('I','Luna','WWWWWWWW')else'Julian'
        for i,text in enumerate(s.PAGES[line][page]):
            mask=ink.ink(text.replace('@',who))
            width=max(j for j,_ in mask)+1
            ink.expect(image,(x,y+16*i,x+width+2,y+16*i+16),mask)
            widths[line,page].append(width)
    if key in GREETINGS:
        line,x,y,t,_=GREETINGS[key]
        render(t,x,y,line)
    elif key in NAMES:
        for page,t in enumerate((137830,137999,138162)):
            render(t,16,135,52289,page)
    else:
        render(137560,16,63,52313)
        render(137684,16,63,52313,1)
        render(138220 if key=='cancel'else 138060,16,79,52332)
        for tick in ([137940,138060]if key=='cancel'else [137940]):
            image=shot(root,tick)
            for i,line in enumerate((52324,52326,52328)):
                box=image.crop((16,87+16*i,160,103+16*i))
                actual={(k%144,k//144):v for k,v in enumerate(box.getdata())if v[0]==255 and abs(v[1]-v[2])<=3}
                want=ink.ink(s.PAGES[line][0][0])
                check(actual.keys()==want and len(set(actual.values()))==1 and
                      (next(iter(actual.values()))!=(255,255,255))==(i==CHOICES[key]),'Incorrect answer row')
                widths[line,0]=[max(j for j,_ in want)+1]
    return {f'{line}.{page+1}':w for (line,page),w in widths.items()}


def joined(root,cart,digest,*,reference=F):
    check(r.sha(cart)==digest,'Different joined staff image')
    for at,raw in s.event(s.a.read())['edits']:
        check(cart[at:at+len(raw)]==raw,'Changed staff bytes '+hex(at))
    counts=dict(visits=0,screens=0,frames=0)
    for plan in u.plans(True):
        key,start,tape,shots=plan
        a,b=(d/'trial'/key for d in (reference,root))
        trace(a,s.SHA,plan)
        trace(b,digest,plan)
        for name in ['core.json','field.tsv',*[f't{t}.png'for t in [*shots,len(tape)]]]:
            check((a/name).read_bytes()==(b/name).read_bytes(),'Different joined output '+key+' '+name)
        counts['visits']+=1
        counts['screens']+=len(shots)+1
        counts['frames']+=len(tape)-start
    return counts


def routing(root,cart,info):
    prior=s.a.petunia
    initial=prior.a.s.event(prior.a.s.parent())
    extra=prior.s.event(prior.a.read())['marks']+s.a.layer(prior.read())['marks']+info['marks']
    bitmap=dict(s.p.edits(s.p.j.read(),initial['marks']+extra))[s.p.TABLE]
    check(cart[s.p.TABLE:s.p.TABLE+s.p.SIZE]==bitmap,'Incorrect Primula marker map')
    cpu=probe.verify(root,cart,initial,extra=extra)
    ref=s.a.FINAL/'safety/routing/selector'
    got=root/'selector'
    check((ref/'sha256.txt').read_text().strip()==s.PARENT and
          (got/'sha256.txt').read_text().strip()==s.SHA,'Different selector cartridges')
    expected=(ref/'lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t4F\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    actual=(got/'lookups.tsv').read_text().splitlines()
    check(actual==expected,'Changed selector')
    lotan_check.selector(actual)
    return dict(**cpu,selectors=len(actual),markers=len(initial['marks'])+len(extra))


def pair(root,original,english,spans,flame):
    key,start,tape,shots=original
    before,after=root/'control'/key,root/'trial'/key
    x,xram=trace(before,s.PARENT,original)
    y,yram=trace(after,s.SHA,english)
    check(len(x)==len(y),'Different visit length')
    extra=[]
    nest=[]
    for a,b in zip(x,y):
        tick=int(a[0])
        check(a[:5]+a[7:8]+a[9:13]==b[:5]+b[7:8]+b[9:13],f'Gameplay changed on {key} {tick}')
        if a[14]!=b[14]:
            check([a[14],b[14]]==['255','8'],'Unexpected new input')
            extra.append(tick)
        returning=(key=='hello-auto'and tick==135806 and a[5:7]==['FB1CDA','1CDA']and b[5:7]==['FB1CAB','1CB5'])
        if a[8]!=b[8]:
            check((returning or (a[1]in ('446','447')and 0x7ed56d<=int(a[5],16)<=0x7ed575))and a[8]=='1'and b[8]=='0',
                  'Different interpreter depth')
            nest.append(tick)
        if a[5:7]!=b[5:7]and not returning:
            first,end=spans[int(a[1],16)]
            check(first<=int(b[5],16)<=end and int(b[6],16)==end&65535,'Unexpected relocated reader')
    depth={'lady':7,'typed':9,'I':4,'Luna':7,'WWWWWWWW':11}
    expected=list(range(137733,137733+depth.get(key,0)))
    if key in CHOICES:
        expected=list(range(137465,137472))
    if key=='hello-auto':
        expected=[135806]
    check(nest==expected,'Unexpected reading interval')
    check(extra==([137876,137877,137878,138026,138027,138028]if key in NAMES else[]),'Missing manual pages')
    check(all(xram[t][0xf000:0xfb00]==yram[t][0xf000:0xfb00]for t in xram),'Different party data')
    exit_tick=GREETINGS[key][-1]if key in GREETINGS else 138182 if key in NAMES else 138270 if key=='cancel'else 138110
    check([int(b[0])for a,b in zip(y,y[1:])if a[7]=='1'and b[7]=='0']==[exit_tick],'Different conversation exit')
    if key in CHOICES:
        for tick in [137940,138060]:
            check(xram[tick][0xd3bf:0xd3c2]==yram[tick][0xd3bf:0xd3c2]==bytes([CHOICES[key],0,3]),
                  'Wrong choice cursor')
        if key=='cancel':
            for rows in (x,y):
                check(rows[137940-start][5:9]==rows[138060-start][5:9],'B left the choice')
    for t in shots:
        if key in GREETINGS:
            _,left,top,_,_=GREETINGS[key]
            box=(left,top,left+144,top+(16 if key.startswith('salute')else 48))
        elif key in NAMES:
            box=(16,135,240,199)
        elif t==137560:
            box=(16,63,240,127)
        elif t==137940 or (t==138060 and key=='cancel'):
            box=(16,87,160,135)
        else:
            box=(16,79,160,127)
        diff=ImageChops.difference(shot(before,t),shot(after,t))
        check(diff.getbbox(),'Unchanged dialogue')
        diff.paste((0,0,0),box)
        check(not diff.getbbox(),'Change outside text on '+key)
    last=len(tape)
    old,new=shot(before,last),shot(after,last)
    if key in NAMES:
        check(ImageChops.difference(old,new).getbbox()==(117,84,123,91),'Different fireplace phase')
        old.paste(flame,(117,84))
    check(old.tobytes()==new.tobytes(),'Different field return')
    return dict(frames=len(y),exit=exit_tick,depth=len(nest),extra_input=extra,
                widths=artwork(after,key),control=len(shots)+1,trial=len(english[3])+1)


def verify(root=F):
    cart=(root/'test.sfc').read_bytes()
    base=s.a.read()
    info=s.event(base)
    check(r.sha(cart)==s.SHA and cart==s.p.q.yew.join(base,base,info['edits']),'Different staff build')
    cpu=routing(root,cart,info)
    lady=next(plan for plan in u.plans(False)if plan[0]=='lady')
    key,start,tape,shots=lady
    phase=root/'phase/-2'
    ref=trace(phase,s.PARENT,(key,start,tape[:-2],shots))[0]
    check(ref==trace(root/'control'/key,s.PARENT,lady)[0][:-2],'Changed fireplace control')
    flame=shot(phase,len(tape)-2).crop((117,84,123,91))
    cases={x[0]:pair(root,x,y,info['events'],flame)for x,y in zip(u.plans(False),u.plans(True))}
    check(shot(root/'trial/lady',137830).tobytes()==shot(root/'trial/typed',137830).tobytes(),
          'Stock and typed Julian differ')
    return dict(sha=s.SHA,cpu=cpu,visits=cases,frames=sum(d['frames']for d in cases.values()),
                screens=[sum(d[side]for d in cases.values())for side in ('control','trial')],
                markers=len(info['marks']),messages=len(s.RECORDS))


def gallery(root=F):
    from .fennel_preview import header,pic
    result=verify(root)
    out=[header('The palace staff','LOANNE · SCRIPT TRIAL').replace('FENNEL','ANEMONE'),
         '''<p>Julian visits two attendants and the kitchen. This private trial preserves the wording of twelve Steam messages. Each pair shows the old Japanese screen on the left and the English trial on the right. Select any picture to open the original frame.</p>
<aside>These Snes9x visits start from palace checkpoints. The first six follow controller input alone. Later sections use temporary names, audience flags or a different speaker script. Every picture comes from the game.</aside>
<nav><a href="#names">Name widths</a><a href="#fixtures">Assisted greetings</a><a href="#timing">Return to play</a></nav>''']
    def pictures(key,tick,caption,later=None):
        def frame(side,t,label):
            return pic(root,root/side/key/f't{t}.png',f'{label} · frame {t:,}')
        out.extend([f'<p>{caption}</p><section>',frame('control',tick,'Anemone'),
                    frame('trial',later or tick,'English'),'</section>'])
    out.append('<h2>An attendant addresses Julian</h2>')
    pictures('lady',137830,'Steam 52289 keeps the current leader’s name. The Japanese window holds this entire speech. English uses two additional player pauses.')
    pictures('lady',137830,'The second page waits for the player.',137999)
    pictures('lady',137830,'The third page ends with a question.',138162)
    out.append('<h2>Three answers, one reaction</h2>')
    pictures('first',137560,'Steam 52313 omits the Japanese opening address by name.')
    pictures('first',137560,'The question after the first pause.',137684)
    for key,n in list(CHOICES.items())[:3]:
        pictures(key,137940,f'Steam {52324+n*2} · selection {n+1} of 3.')
    pictures('third',138060,'Steam 52332 · the same reply follows all three choices.')
    pictures('cancel',138060,'B leaves the first answer highlighted on both versions.')
    pictures('cancel',138220,'A confirms after B.')
    out.append('<h2>The kitchen</h2>')
    pictures('rest',136395,'Steam 52431 · a cook on break.')
    out.append('''<h2 id="names">Name widths</h2><p>These four tests substitute the game’s normal keyboard bytes at the checkpoint. Stock and typed Julian match pixel for pixel. The final line spans 69 to 136 pixels, including the period.</p>''')
    for key in u.NAMES:
        pictures(key,137830,'Typed Julian'if key=='typed'else key)
    out.append('''<h2 id="fixtures">Assisted greetings</h2>
<p>The guards and the kitchen read alternate audience flags. The final pair of speeches also redirects one attendant to event 449. Finding that speaker in a normal playthrough remains open.</p>''')
    for key,label in [('salute','Guard salute'),('hello','Guard greeting'),('salute-auto','Automatic salute'),
                      ('hello-auto','Automatic greeting'),('morning','Kitchen greeting'),
                      ('motto','Loyalty'),('ally','Loanne')]:
        n,_,_,t,_=GREETINGS[key]
        pictures(key,t,f'{label} · Steam {n}')
    out.append('''<h2 id="timing">Return to play</h2>
<p>After the extra pauses the first attendant still returns control on frame 138,182. At frame 138,334 only the fireplace differs. Its 6 × 7 pixel animation matches the Japanese recording two frames earlier. All other exits match completely at equal times.</p>''')
    pictures('lady',138334,'Same controller timestamp after the conversation.')
    out.extend(['<section>',pic(root,root/'phase/-2/t138332.png','Japanese animation reference · 138,332'),
                pic(root,root/'trial/lady/t138334.png','English return · 138,334'),'</section>',
                '<p>All 17 paired visits agree on field position, activity, funds, clock, party and random state over 13,095 samples per version. <a href="results.json">Frame and width measurements</a></p></main>'])
    (root/'index.html').write_text('\n'.join(out))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return root/'index.html'
