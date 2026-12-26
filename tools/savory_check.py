"""Compare both answers, five dramatic holds and the later return to Khalid."""
from itertools import groupby
import json
from . import savory_run as run,lovage_check as previous
from .fennel_preview import STYLE,pic
from .remaster import check

s,k=run.s,previous.k
ROOT,SHA,START=run.ROOT,run.SHA,run.START
PARENT=run.t.SHA
FACES={'thomas':(80,135),'ellen':(48,39),'sarah':(80,95),'choice':(64,135),
       'sister':(40,31),'wide':(16,23)}
FIELDS={'refuse':(previous.FIELDS[1],'cb049d5439f38460b064eecaccd1b571f6a5071e34a26b37e9fb12584dadbf30'),
        'allow':('a3fc5a957b49c41a9ca33b7c16da6719cdb573beb8ceb0e1ebc094523b8436e4',
                 '4a8ba5ca641f9758661e4d561e8399831507ed4e7609d0ec2ef7555b4d7d9fb0')}


def plan(mode,name):
    actor='Ellen'if name in ('stock','typed')else name
    def say(n,i=0):
        return tuple(x.replace('@',actor)for x in s.LINES[n][i])
    intro=say(49077)
    reply=say(49088)
    invite=say(49093)
    menu=(*say(49126),*say(49128))
    result={170:[('thomas',intro)],370:[('thomas',intro),('ellen',reply)],
            570:[('thomas',invite),('ellen',reply)],770:[('thomas',(*invite[1:],*say(49093,1))),('ellen',reply)],
            1350:[('sarah',say(49114))],1480:[('choice',menu,0)],1560:[('choice',menu,int(mode=='allow'))]}
    if mode=='allow':
        result.update({1770:[('thomas',say(49142))],1970:[('sister',say(49151))],
                       2170:[('sister',say(49151)),('choice',say(49159))],2370:[('thomas',say(49167))]})
        return result
    words=say(49220)
    objection=say(49206)
    retort=(*objection,*say(49206,1))
    result.update({1770:[('choice',say(49197))],2170:[('sarah',objection)],2370:[('sarah',retort)],
                   2570:[('sarah',(*retort[1:],*say(49206,2)))],2970:[('choice',words)],
                   3170:[('choice',(words[-1],*say(49220,1)))]})
    for time,extra in zip((2829,2849,2871,2892,2912),[('become...',),('become... quite',),
                           (words[1],),(words[1],'grown'),(words[1],'grown up')]):
        result[time]=[('choice',(words[0],*extra))]
    feedback=say(49261,1)
    apology=say(49273)
    more=(*apology[1:],*say(49273,1))
    reassurance=(feedback[-1],*say(49285))
    parting=(*more[2:],*say(49290))
    closing=[(170,[('thomas',say(49261))]),(370,[('thomas',feedback)]),
             (570,[('thomas',feedback),('wide',apology)]),(770,[('thomas',feedback),('wide',more)]),
             (970,[('thomas',reassurance),('wide',more)]),(1170,[('thomas',reassurance),('wide',parting)]),
             (1370,[('thomas',reassurance),('wide',(*parting[1:],*say(49290,1)))])]
    if mode=='away':
        return dict(closing)
    result.update((n+3400,lines)for n,lines in closing)
    return result


def ink(image,face,lines,selected=None):
    x,y=FACES[face]
    w,h=(224,64)if face=='wide'else (144,48)
    reds={(255,24,24),(255,105,106),(255,80,82),(255,16,16),(255,8,8),*previous.prior.INK}
    got={(i%w,i//w):p in reds for i,p in enumerate(image.crop((x,y,x+w,y+h)).getdata())if p in reds or p==(255,255,255)}
    want={(x0,y0+16*i):i==selected for i,line in enumerate(lines)for x0,y0 in k.previous.latin.compose(line,s.s.a.batch.FONT)[0]}
    check(got==want,'Ink mismatch '+str(lines)+' '+str((len(got),len(want)))+' '+str(list(got.items()^want.items())[:3]))


def background(diff,late):
    if not diff.getbbox():
        return 0
    changes=[(i%256,i//256)for i,p in enumerate(diff.getdata())if p!=(0,0,0)]
    if late:
        check(len(changes)<=62 and all(60<=y<95 and (56<=x<64 or 170<=x<182)for x,y in changes),'Khalid background')
    else:
        check(len(changes)in (4,33,34,45,46)and all(y<23 and (104<=x<112 or 218<=x<230)for x,y in changes),
              'Changed pub background')
    return len(changes)


def screens(a,b,mode,name,points):
    expected=plan(mode,name)
    count=0
    deltas=[]
    for tick in points:
        diff,im=previous.prior.compare(a,b,tick)
        for entry in expected.get(tick-START,[]):
            ink(im,*entry)
            x,y=FACES[entry[0]]
            w,h=(224,64)if entry[0]=='wide'else(144,48)
            diff.paste((0,0,0),(x,y,x+w,y+h))
            count+=1
        deltas.append(background(diff,tick>previous.START))
    return count,deltas


def pauses(new,info,mode):
    waits=info['waits']
    times={}
    if mode!='away':
        times.update(zip((200,400,600,800,1200,1600),waits[0x46b][:6]))
    if mode=='allow':
        times.update(zip((1800,2000,2200,2400),waits[0x46b][6:]))
    else:
        offset=0 if mode=='away'else 3400
        times.update(zip(range(offset+200,offset+1600,200),waits[0x46d]))
        if mode=='refuse':
            times.update(zip((1800,2200,2400,2600,3000,3200),waits[0x46c]))
    for t,pc in times.items():
        check(new[t-30][5]==new[t][5]==new[t+1][5]==f'{pc:06X}'!=new[t+2][5]and new[t][8]=='0',
              'Different answer at '+str(t))


def holds(old,new,info):
    result=[]
    for rows,pcs in [(old,[0xfb2603,0xfb2606,0xfb2609,0xfb260c,0xfb260f]),
                     (new,[pc+2 for pc in info['delays']])]:
        spans=[]
        for pc in pcs:
            hits=[i for i,row in enumerate(rows)if row[5]==f'{pc:06X}']
            check(len(hits)==18 and hits==list(range(hits[0],hits[0]+18)),'Missing timed phrase')
            spans.append(hits[0])
        result.append(spans)
    check(all(abs(a-b)<=4 for a,b in zip(*result)),'Changed phrase timing')
    return result


def check_fields(old,new,mode,cold):
    check(len(old)==len(new),'Recording length')
    end={'allow':2438,'refuse':4878,'away':1478}[mode]
    follow=mode=='refuse'and cold
    for i,(x,y)in enumerate(zip(old,new)):
        # The Japanese script calls name and place helpers. English draws
        # these locally. The subsequent party-changing calls stay identical.
        check(x[:5]+x[7:8]+x[9:13]+x[14:]==y[:5]+y[7:8]+y[9:13]+y[14:]and
              (x[8]==y[8]or x[1]in ('46B','46C','46D')and x[8]=='1'and y[8]=='0'),
              'Changed gameplay at '+x[0])
        check(int(y[7])==int(2<=i<end or follow and 5413<=i<7217),'Different return to play')
    expected={'allow':'48E 465 46B B39 B3A B3B B39 B3A B3C','refuse':'48E 465 46B 46C 46D','away':'48E 465 46B 46D'}[mode]
    if follow:
        expected+=' 46E 474 470 B39 B3A B3B'
    check([v for v,g in groupby(row[1]for row in new)]==expected.split(),'Changed script order')
    return START+end


def visit(info,mode,name='Luna',cold=False):
    choice=mode=='allow'
    if cold:
        tape=run.schedule(choice)
        points=[*run.points(choice),len(tape)]
        lo=0
        paths=[ROOT/d/mode for d in ('control','trial')]
        hashes=FIELDS[mode]
        snapshots=run.snapshots(choice)
    else:
        tape,points=run.local(mode)
        lo=START
        paths=[ROOT/'names'/d/mode/name for d in ('control','trial')]
        hashes=(None,None)
        snapshots=[START,*points[:-1]]
    a,b=paths
    logs=[previous.rows(d,digest,tape,points,lo,pin)for d,digest,pin in zip(paths,(PARENT,SHA),hashes)]
    (old,prefix),(new,opening)=logs
    offset=START-max(lo,run.t.PUB)
    check(prefix==opening and old[:offset]==new[:offset],'Different approach')
    old,new=old[offset:],new[offset:]
    end=check_fields(old,new,mode,cold)
    pauses(new,info,mode)
    pace=holds(old,new,info)if mode=='refuse'else []
    for tick in (*snapshots,len(tape)-1):
        data=previous.prior.snapshot(a,b,new,START,tick)
        check(data[0xf300:0xf308]==run.name_bytes(name)and data[0xf000]==1,'Wrong Ellen name')
    flags=data[0xf482:0xf485].hex()
    party=[data[0xf000+i*128]for i in range(3)]
    follow=mode=='refuse'and cold
    check((flags,party)==(('2caa10',[1,3,2])if choice else ('2c00a0',[1,4,0])if follow else ('2c0010',[1,0,0])),
          'Changed companions')
    count,deltas=screens(a,b,mode,name,points)
    return dict(mode=mode,name=name,frames=len(new)if not cold else len(tape),pictures=2*len(points),
                windows=count,deltas=deltas,flags=flags,party=party,returned=end,holds=pace)


def verify():
    base=s.parent()
    check(s.r.sha(s.build(base))==SHA==s.r.sha((ROOT/'test.sfc').read_bytes()),'Changed cartridge')
    info=s.event(base)
    k.selectors(info,run.t.ROOT,PARENT,ROOT,SHA,s.NATIVE,293)
    cold=[visit(info,mode,cold=True)for mode in FIELDS]
    extra=[visit(info,mode,name)for name,mode in run.cases()]
    for mode in ('allow','refuse'):
        for tick in ((170,1770)if mode=='allow'else (170,)):
            a,b=[ROOT/'names/trial'/mode/name for name in ('stock','typed')]
            check(not previous.prior.compare(a,b,START+tick)[0].getbbox(),'Typed Ellen differs from default')
    return dict(parent=PARENT,sha256=SHA,records=s.RECORDS,cold=cold,assisted=extra,
                frames=sum(x['frames']for x in cold),extra=sum(x['frames']for x in extra),
                windows=sum(x['windows']for x in cold+extra),pictures=sum(x['pictures']for x in cold+extra))


def gallery(data):
    check(data['sha256']==SHA and len(data['assisted'])==18,'Unverified evidence')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Ellen’s decision</title>
<style>{STYLE}button{{border:1px solid #95ded6;border-radius:.35em;color:#95ded6;background:#0e222a;padding:.65em .9em;font:inherit;cursor:pointer}}
button[aria-pressed=true]{{color:#0e222a;background:#ffdaa1;border-color:#ffdaa1}}
nav{{margin:1em 0}}.steps section[hidden]{{display:none}}</style>
<main><small>ROMANCING SAGA 3 / SAVORY / PRIVATE EMULATOR TRIAL</small>
<h1>Ellen’s decision</h1>
<nav><a href="#ask">Sarah asks</a><a href="#yes">All right.</a><a href="#no">You can’t!</a>
<a href="#words">Five holds</a><a href="#names">Edited names</a>
<a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Sarah wants to go to Pidona. Ellen can let her go and travel with her, or refuse and wind up traveling with Khalid. Both routes start at power-on. Ellen’s player-entered name is Luna.</p>
<aside>{data['frames']:,} frames per build from power-on · 18 more pairs from checkpoints<br>
{data['pictures']} captures · {data['windows']} English windows checked<br>
20 new Steam records with text across three scripts. Two additional source entries supply spaces in a single sentence.</aside>
<h2 id="ask">Sarah asks to come along</h2>
<p>Lovage is on the left and Savory on the right. On narrow screens, the Japanese capture appears first. Select any image to see the original frame.</p>''']
    def pair(mode,tick,label):
        body.append('<section>')
        for d,tag in [('control','Lovage'),('trial','Savory')]:
            body.append(pic(ROOT,ROOT/d/mode/f't{START+tick}.png',tag+' · '+label))
        body.append('</section>')
    for tick,label in [(170,'Thomas addresses Luna'),(370,'Ellen replies'),(570,'Thomas mentions Sarah'),
                       (770,'The question'),(1350,'Sarah asks her sister')]:
        pair('refuse',tick,label)
    body.append('''<h2 id="yes">All right.</h2><p>Moving down once selects the second answer. Thomas and Sarah join in slots two and three. The player regains control at frame 229,254 on both builds.</p>''')
    for tick,label in [(1560,'Second choice selected'),(1770,'Thomas’s invitation'),(1970,'Sarah reacts'),
                       (2170,'Ellen accepts'),(2370,'Ship directions'),(2800,'Back in the pub')]:
        pair('allow',tick,label)
    body.append('''<h2 id="no">You can’t!</h2><p>The first answer leads to the argument. Sarah leaves. When Thomas follows her, Ellen is alone again at frame 231,694 on both builds.</p>''')
    for tick,label in [(1560,'First choice selected'),(1770,'Ellen objects'),(2170,'Sarah protests'),
                       (2370,'Sarah’s reply'),(2570,'The end of her reply')]:
        pair('refuse',tick,label)
    body.append('''<h2 id="words">Five holds in one sentence</h2>
<p>Each pause lasts 18 frames in both versions. The English holds start one frame earlier, at the same time, then two, three and three frames later. The last word appears before the same button press. Step through the actual captures below.</p>
<div class="steps"><nav id="controls" aria-label="Choose a frame"></nav>''')
    for tick,label in zip((2829,2849,2871,2892,2912,2970),('become…','quite','the','grown','up','Full line')):
        pair('refuse',tick,label)
    body.append('''</div><script>
const steps=Array.from(document.querySelectorAll('.steps section'))
const controls=document.getElementById('controls')
function show(i){
  steps.forEach((el,j)=>{el.hidden=i!==j;controls.children[j].setAttribute('aria-pressed',String(i===j))})
}
steps.forEach((section,index)=>{
  const button=document.createElement('button')
  button.textContent=section.querySelector('figcaption').textContent.split(' · ')[1]
  button.onclick=()=>show(index)
  controls.appendChild(button)
})
show(5)
</script><h2>After Sarah walks away</h2>
<p>The original wider window holds Ellen’s apology in three lines. Both answers use the same buttons as Lovage. The animated decorations in the background can differ between captures.</p>''')
    for tick,label in [(3170,'Ellen’s parting shot'),(3570,'Thomas intervenes'),(3770,'His advice'),
                       (3970,'Ellen apologizes'),(4170,'Her explanation'),(4370,'Thomas reassures her'),
                       (4570,'Ellen’s thanks'),(4770,'Saying goodbye')]:
        pair('refuse',tick,label)
    body.append('''<p>Ellen can now return to Khalid. The <a href="../../lovage/paired/index.html#return">previous gallery</a> covers his invitation. Both builds return control at frame 234,033 with Khalid in slot two.</p><section>''')
    for tick,label in [(232296,'Back at Khalid’s table'),(234527,'Khalid joins Ellen')]:
        body.append(pic(ROOT,ROOT/'trial/refuse'/f't{tick}.png',label))
    body.append('''</section><h2 id="names">Name and punctuation checks</h2>
<p>These recordings use a checkpoint. The default name and the same spelling typed by the player are identical on screen. Both the comma and the question mark follow the last letter, including with eight W’s.</p>''')
    for name,label in [('stock','Default Ellen'),('typed','Typed Ellen'),('Luna','Luna'),('I','I'),('W','W'),('Li','Li'),('EllenA','EllenA'),('WWWWWWWW','Eight W’s')]:
        body.append('<section>')
        for offset,tail in [(170,'comma'),(1770,'question mark')]:
            body.append(pic(ROOT,ROOT/'names/trial/allow'/name/f't{START+offset}.png',label+' · '+tail))
        body.append('</section>')
    body.append('''<h2>Sarah has already left</h2><p>Two additional checkpoint runs set Sarah’s departure flag before Ellen talks to Thomas. The game goes straight to the closing conversation and skips the choice.</p><section>''')
    for offset,label in [(170,'Thomas starts with his advice'),(570,'Ellen apologizes')]:
        body.append(pic(ROOT,ROOT/'names/trial/away/stock'/f't{START+offset}.png',label))
    body.append('</section></main></html>')
    return ''.join(body)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
