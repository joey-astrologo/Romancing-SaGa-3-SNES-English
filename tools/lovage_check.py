"""Measure Ellen's two visits and compare every field sample with Sumac."""
from itertools import groupby
import json
from . import lovage_run as run,sumac_check as prior
from .fennel_preview import STYLE,pic
from .remaster import check

l,k=run.l,prior.k
ROOT,SHA=run.ROOT,run.SHA
HELLO=run.HELLO
START=232227
END=234527
EVENTS='B5C 46E 474 475 488 48D 491 48E 465 46B 46C 46D 46E 474 470 B39 B3A B3B'.split()
FIELDS=('96a7570a307e6b6b46a98443869d472bd79eabc0e2c9f3b7f70a5976d99c5020','9faeee1b18f5c1f861196c1acb809a7b098f22201a52f78acc20cf84849c29c2')


def rows(d,digest,tape,ticks,lo,field=None):
    meta=json.loads((d/'core.json').read_text())
    check((d/'sha256.txt').read_text().strip()==digest and meta['core']=='Snes9x'and
          meta['frames']==len(tape)-lo and meta['captures']=={str(t-lo):f't{t}'for t in ticks}and
          set(d.glob('*.png'))=={d/f't{t}.png'for t in ticks}and d.with_suffix('.keys').read_bytes()==tape,
          'Wrong recording')
    raw=(d/'field.tsv').read_bytes()
    check(field is None or l.r.sha(raw)==field,'Changed field data')
    data=raw.splitlines()
    check(len(data)==len(tape)-lo,'Short recording')
    result=[x.decode().split()for x in data[max(lo,run.PUB)-lo:]]
    check(all(len(x)==15 and int(x[0])==n and int(x[14])==tape[n]for n,x in enumerate(result,max(lo,run.PUB))),
          'Changed inputs')
    return result,l.r.sha(b'\n'.join(data[:max(lo,run.PUB)-lo]))


def gameplay(old,new):
    check(len(old)==len(new),'Route length')
    for a,b in zip(old,new):
        check(a[:5]+a[7:13]==b[:5]+b[7:13],'Field change at '+a[0])


def greeting(a,b,n):
    diff,im=prior.compare(a,b,n)
    ink={(i%96,i//96)for i,p in enumerate(im.crop((104,55,200,71)).getdata())if p==(255,255,255)}
    expected={(x+40,y)for x,y in k.previous.latin.compose('Yo!',l.s.a.batch.FONT)[0]}
    check(ink==expected,'Wrong greeting')
    diff.paste((0,0,0),(104,55,200,71))
    check(not diff.getbbox(),'Changed first visit')


def pages():
    text=l.LINES
    retort=text[49499][1]
    return [(text[49492][0],()),(text[49492][1],()),(text[49492][1],text[49499][0]),(text[49492][1],retort),
            *[(text[i][0],retort)for i in (49509,49514,49517)],(l.s.LINES[49348][0],retort),
            ((),text[49526][0]),((),(text[49526][0][-1],*text[49526][1]))]


def pictures(a,b):
    greeting(a,b,HELLO+180)
    for n in run.shots(START,True)[:5]:
        if n!=HELLO+180:
            check(not prior.compare(a,b,n)[0].getbbox(),'Changed earlier conversation')
    count=1
    for n,(top,bottom)in zip(run.shots(START,True)[5:],pages()):
        im=k.v.pixels(b/f't{n}.png')
        for x,y,lines in [(80,31,top),(96,135,bottom)]:
            if lines:
                k.lettering(im,x,y,lines)
                count+=1
    changes=[]
    for n in (*run.shots(START,False)[5:],END):
        diff,_=prior.compare(a,b,n)
        if n!=END:
            diff.paste((0,0,0),(80,31,224,79))
            diff.paste((0,0,0),(96,135,240,183))
        delta=[(i%256,i//256)for i,v in enumerate(diff.getdata())if v!=(0,0,0)]
        check(len(delta)in ((62,)if n==END else (0,26))and all(56<=x<63 and 68<=y<95 or 170<=x<182 and 60<=y<80 for x,y in delta),
              'Changed background')
        changes.append(len(delta))
    return count,changes


def branch(flags):
    committed=flags=='1c1a10'
    if committed:
        tape=run.approach()[:HELLO]+run.sis.moves('a3 w147 '*6+'a3 w300')
        ticks=[HELLO+i*150-15 for i in range(1,7)]
    else:
        tape=run.approach()[:HELLO+400]
        ticks=[HELLO+185]
    ticks.append(len(tape))
    a,b=[ROOT/'branches'/side/flags for side in ('control','trial')]
    old,new=[rows(d,digest,tape,ticks,HELLO)[0]for d,digest in ((a,prior.SHA),(b,SHA))]
    gameplay(old,new)
    expected='B5C 46E 474 '+('46F 471 490 472'if committed else '475')
    check([n for n,g in groupby(x[1]for x in new)]==expected.split(),'Incorrect greeting branch')
    check(all(int(row[7])==int(2<=i<(978 if committed else 206))for i,row in enumerate(new)),'Different exit')
    for t,expected in ((HELLO,flags),(len(tape)-1,'1c1a00'if committed else flags)):
        data=prior.snapshot(a,b,new,HELLO,t)
        check(data[0xf482:0xf485]==l.h(expected),'Changed flag')
    for n in ticks:
        if not committed and n!=len(tape):
            greeting(a,b,n)
        else:
            check(not prior.compare(a,b,n)[0].getbbox(),'Prior route changed')
    return dict(flags=flags,events=event_sequence(new),frames=len(new),pictures=2*len(ticks))


def event_sequence(rows):
    return [event for event,g in groupby(x[1]for x in rows)]


def verify():
    base=l.parent()
    check(l.r.sha(l.build(base))==SHA==l.r.sha((ROOT/'test.sfc').read_bytes()),'Changed cartridge')
    info=l.event(base)
    k.selectors(info,prior.ROOT,prior.SHA,ROOT,SHA,l.NATIVE,149)
    a,b=[ROOT/side for side in ('control','trial')]
    check(len(run.approach())==START,'Wrong approach length')
    logs=[]
    for trial,d,digest in ((False,a,prior.SHA),(True,b,SHA)):
        tape=run.approach()+run.ending(trial)
        check(len(tape)==END,'Wrong end frame')
        logs.append(rows(d,digest,tape,run.shots(START,trial)+[END],0,FIELDS[trial]))
    (old,prefix),(new,opening)=logs
    check(prefix==opening and event_sequence(new)==EVENTS,'Different route')
    gameplay(old,new)
    check([int(x[0])for x,y in zip(old,new)if x[14]!=y[14]]==[START+t+i for t in run.EXTRA for i in range(3)],
          'Changed controls')
    check([(int(list(g)[0][0]),v)for v,g in groupby(new,lambda x:int(x[7]))]==
          [(224598,0),(224712,1),(224916,0),(225248,1),(226452,0),(226818,1),(231694,0),(232229,1),(234033,0)],
          'Changed interaction timing')
    waits=info['waits'][0x474].copy()
    waits.insert(7,0x53ed5e)
    for t,pc in zip(run.shots(START,True)[5:],waits):
        i=t-run.PUB
        check(new[i][5]==new[i+31][5]==new[i+32][5]==f'{pc:06X}'!=new[i+33][5],'Missed advance')
    step=new[START+630-run.PUB:START+638-run.PUB]
    check([int(x[4])for x in step]==[136,136,138,140,142,144,144,144]and all(x[3]=='272'for x in step),
          'Wrong movement')
    check([new[START+i-run.PUB][5]for i in (627,633)]==[f'{pc:06X}'for pc in info['motion']],'Motion timing')
    snapshots=[HELLO,HELLO+200,run.JULIAN,run.THOMAS,run.THOMAS+4800,START,*(START+i for i in range(200,2000,200)),
               *(START+i for i in range(630,638)),END-1]
    for tick in snapshots:
        data=prior.snapshot(a,b,new,run.PUB,tick)
        flags='1c1110'if tick<run.THOMAS else '2c1110'if tick==run.THOMAS else '2c0110'if tick<START else (
              '2c0010'if tick<=START+1200 else '2c00a0')
        check(data[0xf482:0xf485]==l.h(flags)and data[0xf000]==1 and data[0xf080]==(4 if flags=='2c00a0'else 0),
              'Wrong party')
    count,deltas=pictures(a,b)
    extra=[branch(flags)for flags in ('2c1110','1c0010','1c1a10')]
    return dict(parent=prior.SHA,sha256=SHA,records=list(l.LINES),events=EVENTS,fields=list(FIELDS),frames=END,
                windows=count+2,deltas=deltas,pictures=sum(len(run.shots(START,trial))+1 for trial in (False,True))+sum(x['pictures']for x in extra),branches=extra,
                return1=224916,return2=234033,step=[int(x[4])for x in step])


def gallery(data):
    check(data['sha256']==SHA and data['fields']==list(FIELDS),'Unverified screenshots')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Ellen returns to Khalid</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / LOVAGE / PRIVATE EMULATOR TRIAL</small>
<h1>Ellen returns to Khalid</h1>
<nav><a href="#first">First visit</a><a href="#return">The invitation</a><a href="#step">Ellen turns</a>
<a href="#exit">The party</a><a href="#flags">Other routes</a>
<a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Ellen gets a quick greeting at first. After meeting Julian and talking to Thomas and Sarah, she returns to the same table. This time Khalid invites her to go north.</p>
<aside>Two full recordings from power-on · {data['frames']:,} frames per build<br>
Seven more Steam entries bring the trial to 533 records across 185 scripts.<br>
{data['pictures']} screenshots including three extra pairs of assisted visits</aside>
<h2 id="first">A brief hello</h2>''']
    def pair(tick,label,more=None):
        body.append('<section>')
        for folder,tag in [('control','Sumac'),('trial','Lovage')]:
            body.append('<div>')
            if more and folder=='trial':
                body.append(pic(ROOT,ROOT/folder/f't{more}.png',tag+' · first page'))
            body.append(pic(ROOT,ROOT/folder/f't{tick}.png',tag+' · '+label))
            body.append('</div>')
        body.append('</section>')
    pair(HELLO+180,'Khalid’s greeting')
    body.append('''<details><summary>Between the visits · Julian and the conversation still in Japanese</summary>
<p>These are the two conversations that open the longer scene in this recording. The second is a target for the next translation pass.</p><section>''')
    for n,title in [(225526,'Julian’s new job'),(227966,'Sarah wants to go to Pidona')]:
        body.append(pic(ROOT,ROOT/'trial'/f't{n}.png',title))
    body.append('</section></details><h2 id="return">Back at the table</h2><p>The English opening fills six lines. One additional press lets the player read all of them in the original three-line window.</p>')
    pair(232396,'Khalid’s question',232296)
    pair(232596,'Ellen answers')
    pair(232796,'The empty chairs')
    body.append('''<h2 id="step">Ellen turns away</h2>
<p>Steam separates the joke from Khalid’s next remark with a pause. The English version uses one more press here. Ellen moves from 136 to 144 in four steps of two pixels, on frames 232,859 through 232,862 in both recordings.</p>''')
    pair(232996,'Khalid calls her back',232896)
    pair(233196,'The invitation')
    pair(233396,'Ship directions and the previous reply')
    pair(233596,'Ellen objects')
    pair(233796,'Her last word')
    body.append('''<h2 id="exit">Leaving together</h2><p>Khalid joins in the second slot. Control returns at frame 234,033 in both runs. The animated decorations differ by 62 pixels in this final pair. The party and quest flags agree throughout.</p>''')
    pair(END,'The party after the exchange')
    body.append('''<h2 id="flags">Three more visits from checkpoints</h2>
<p>Changing the flags at the first visit isolates both ways to reach the greeting. When Ellen is already with Thomas, Khalid asks her to join him and she explains her plans. All seven screenshots for that path match Sumac exactly.</p><section>''')
    for flags,n,label in [('2c1110',224895,'Thomas is still available'),('1c0010',224895,'Julian is still available'),
                          ('1c1a10',225145,'Already traveling with Thomas'),('1c1a10',225445,'Ellen’s reply')]:
        body.append(pic(ROOT,ROOT/'branches/trial'/flags/f't{n}.png',label))
    body.append('</section></main></html>')
    return ''.join(body)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
