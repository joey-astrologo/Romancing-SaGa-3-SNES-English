"""Compare key possession, storage, rescue and the natural escape."""
from itertools import groupby
import json
from . import carob_check, iris_check, lilac_run as t, grant_check, latin, poppy_check as p
from .fennel_preview import STYLE,pic
from .remaster import check

q=t.q
ROOT,SHA,PARENT=t.ROOT,t.SHA,q.PARENT
CABINET='68e23e7ca7e4876fe9f0ee8e59326943114d2509768a4ff7571e291d5d4158d9'
KEY,FULL,CELL,WAIT=(v[2]for v in q.PAGES.values())
PANELS=[(16,135,KEY[0]),(16,135,KEY[0]+KEY[1]),(48,39,FULL[0]),(48,39,FULL[0]),
        (96,39,CELL[0]),(96,39,CELL[1]),(96,39,WAIT[0])]


def ink(file,index):
    x,y,lines=PANELS[index]
    actual={(j%256,j//256)for j,b in enumerate(grant_check.foreground(file))if b}
    expected={(x+u,y+16*j+v)for j,line in enumerate(lines)for u,v in latin.compose(line,q.engine.batch.FONT)[0]}
    check(actual==expected,'Wrong dungeon lettering '+str(file))
    return len(actual)


def inventory(ram,path,off,delay):
    hidden=path in ('hide','cabinet')
    cabinet=path=='cabinet'
    for n,a in ram.items():
        if n<t.LO+off:
            continue
        flag=0 if path=='leave'or n<10721+off else 9 if hidden and n>=12063+off else 8
        check(a[0xf4bd]==flag,'Wrong key flag at '+str(n))
        if not hidden and n>=11824+delay:
            p.gear(a,'taken',240)
        elif cabinet or n>=10900+delay:
            p.gear(a,'hidden',32 if cabinet else 0)
        else:
            p.gear(a,'worn',0)
    a=ram[10530+off]
    check([a[k:k+3]for k in (0xda52,0xda92,0xdad2,0xdb12)]==
          [bytes.fromhex(v)for v in ('0410ff','040fff','040fff','040ee5')],'Wrong set of doors or key')


def timing(rows,offset,trial):
    # A wait begins on the first tick at its PC. The trigger for 410
    # occurs twice, so only count ticks spent at the actual text.
    waits=[('FB0C59','53B159',10616,5),('FB0C74','53B194',10723,0),
           ('FB0C86','53B1DA',11300,7),('FB0C86','53B1DA',11623,7),
           ('FB0CB7','53B25E',11975,0),('FB0CCC','53B2AB',12063,0),('FB0CE5','53B315',12300,7)]
    for a,b,start,change in waits:
        n=start+offset+(change if trial else 0)
        pc=b if trial else a
        check(rows[n-1][5]!=pc and rows[n][5]==pc and rows[n][7]=='1','Different dungeon wait')


def cold(path):
    tape,shots,samples,off,delay=t.schedule(path)
    pair=[]
    hidden=path in ('hide','cabinet')
    changed=[]if path=='leave'else list(t.PAGES if hidden else t.PAGES[:2])
    dirs=[ROOT/tag/path for tag in ('control','trial')]
    for d,digest in zip(dirs,(PARENT,SHA)):
        rows,ram=p.read(d,digest,tape,shots,[*samples,t.LO+off],0,True,bool(off))
        check(q.r.sha((d/f's{t.LO+off}.bin').read_bytes())==(CABINET if off else t.STATE),'Wrong staircase')
        inventory(ram,path,off,delay)
        if hidden:
            timing(rows,off,digest==SHA)
        pair.append(rows)
    old,new=pair
    p.equal(old,new)
    visits=[k for (k,active),g in groupby(new[t.LO+off:],lambda v:(v[1],v[7]))if active=='1']
    first=['40E','40F','40F','410','410','411']if hidden else (
           ['40E']if path=='carry'else ['402','402','410','402','410','402'])
    check(visits==first+['401','40D','412','413'if hidden else 'B59'],'Unexpected dungeon visits')
    check(new[11122+delay][1]=='412'and new[11123+delay][1]==('413'if hidden else '412'),
          'Wrong arrest branch')
    if hidden:
        check(new[11377+delay][7]=='0'and new[11600+delay][2]=='04E'and
              new[-1][1:5]==['413','04C','88','560']and new[-1][7]=='0','Failed to escape')
    else:
        check(new[11824+delay][1]=='B59'and new[-1][2]=='04F','Expected rescue')
    for n in (*shots,len(tape)):
        a,b=[d/f't{n}.png'for d in dirs]
        if n-off in changed:
            ink(b,changed.index(n-off))
        else:
            check(a.read_bytes()==b.read_bytes(),'Different surrounding image '+str(b))
    return dict(path=path,frames=len(new),events=visits,offset=off,delay=delay,shots=shots,
                translated=len(changed),end=new[-1][2])


def pace(tap,delta):
    tape,shots,samples=t.pace(tap,delta)
    pair=[]
    for tag,digest in [('control',PARENT),('trial',SHA)]:
        d=ROOT/'pace'/tag/f'{tap}{delta:+d}'
        rows,ram=p.read(d,digest,tape,shots,samples,t.LO)
        check([ram[n][0xf4bd]for n in (*samples,len(tape)-1)]==[8,9,9],'Different key state')
        check(rows[-1][1:5]==['411','257','424','256']and rows[-1][7]=='0','Did not finish key walk')
        pair.append(rows)
    p.equal(*pair)
    for j,n in enumerate(shots):
        ink(d/f't{n}.png',j)
    return dict(button=tap,change=delta,frames=len(pair[1]))


def town(cart):
    old=t.i.ordinary()
    new=t.adjusted(cart)
    check(new==old[:12288]+bytes([8])*4+bytes([255])*5+old[12297:],'Changed Pidona buttons')
    base=t.i.FINAL/'trial/ordinary'
    pair=[]
    for d,digest,tape in [(base,PARENT,old),(ROOT/'ordinary',SHA,old),(ROOT/'pidona',SHA,new)]:
        rows,_=p.read(d,digest,tape,t.t.LONG_SHOTS,t.t.LONG_SAMPLES,0)
        check(all(rows[n][5]=='55537E'for n in range(12277,12290)),'Too early to advance the speech')
        pair.append(rows)
    before,original,adjusted=pair
    p.equal(before[:19651],original[:19651])
    check(original[20020][1]=='8BE'and original[-1][1]=='B3B','Unexpected original replay')
    for tick,(a,b)in enumerate(zip(before,adjusted)):
        check(a[:5]+a[7:8]+a[9:13]==b[:5]+b[7:8]+b[9:13]and
              (12290<=tick<=13719 or a[5:7]+a[8:9]==b[5:7]+b[8:9])and
              (tick<14069 or a[13]==b[13]),'Changed Pidona walk '+str(tick))
    check(adjusted[19651][1]=='8BE'and adjusted[-1][1:5]==['882','006','208','168'],'Missed Pidona')
    for n in (*t.t.LONG_SHOTS,len(new)):
        if n!=12293:
            check((base/f't{n}.png').read_bytes()==(ROOT/f'pidona/t{n}.png').read_bytes(),'Changed town screen')
    for tag,digest,tape in [('control',PARENT,old),('trial',SHA,new)]:
        d=ROOT/'pause'/tag
        p.read(d,digest,tape[:12320],[12288],[],11824)
        iris_check.lettering(d/'t12288.png',6)
    check((ROOT/'pause/control/t12288.png').read_bytes()==(ROOT/'pause/trial/t12288.png').read_bytes(),
          'Different B59 pause')
    return dict(originalContact=20020,adjustedContact=19651,frames=len(new),memoryFrom=14069)


def meeting():
    pair=[]
    dirs=[ROOT/'meeting'/tag for tag in ('control','trial')]
    for d,digest in zip(dirs,(PARENT,SHA)):
        rows,ram=p.read(d,digest,t.palace(),[18600,18730],[18620,18623,18730],t.LO)
        check(rows[18623-t.LO][1]=='414'and rows[-1][1:6]==['414','04C','240','392','FB0EA7'],
              'Different meeting')
        pair.append(rows)
    p.equal(*pair)
    check(q.r.sha((dirs[1]/'s18620.bin').read_bytes())=='18cafb6846635e988179f75f08842dac6cda5a2b1f821bceae134c3a1bca9af5',
          'Different meeting checkpoint')
    for n in (18600,18730,18870):
        a,b=[d/f't{n}.png'for d in dirs]
        check(a.read_bytes()==b.read_bytes(),'Changed meeting image')
    rows,_=p.read(ROOT/'rescue',SHA,t.schedule('carry')[0][:16770],[16440,16645,16738],[],t.LO)
    original=(ROOT/'trial/carry/field.tsv').read_text().splitlines()
    check(rows==[v.split()for v in original[t.LO:16770]],'Different guard rescue')
    return len(pair[1])


def verify():
    base=q.parent()
    cart=q.build(base)
    check(q.r.sha(cart)==SHA and cart==(ROOT/'test.sfc').read_bytes(),'Wrong Lilac')
    carob_check.selectors(q.event(base),ROOT/'control',PARENT,ROOT/'trial',SHA,q.NATIVE,87)
    walks=[cold(path)for path in t.PATHS]
    changes=[pace(n,delta)for n in t.TAPS for delta in (-40,65)]
    return dict(parent=PARENT,sha256=SHA,records=q.RECORDS,walks=walks,changes=changes,town=town(cart),meeting=meeting(),
                cold=sum(v['frames']for v in walks),extra=sum(v['frames']for v in changes),
                screens=sum(v['translated']for v in walks)+len(changes)*len(PANELS))


def gallery(data):
    check(data['sha256']==SHA and len(data['walks'])==4 and len(data['changes'])==14,'Incomplete key tests')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · The dungeon key</title>
<style>{STYLE}nav{{margin:1em 0}}details{{padding:.8em 0}}summary{{cursor:pointer}}</style>
<main><small>ROMANCING SAGA 3 / LILAC / PRIVATE EMULATOR TRIAL</small>
<h1>Katarina can hide the dungeon key</h1>
<nav><a href="#take">Taking the key</a><a href="#doors">Three cells</a><a href="#escape">After arrest</a>
<a href="#timing">Pidona replay</a><a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Head downstairs at the southwest corner of the palace. The key is on the table at the foot of the stairs. Taking it alone won’t get Katarina out. She has to hide it in the empty cell before returning to her room.</p>
<aside>Four walks from power-on · {data['cold']:,} frames per build · {data['screens']} translated screens checked pixel by pixel</aside>
<h2 id="take">The key on the table</h2><p>Iris is on the left and Lilac on the right. Both keep the original pause halfway through the thought.</p>''']
    def pair(tick,title):
        out.append('<section>')
        for tag,label in [('control','Before'),('trial','After')]:
            out.append(pic(ROOT,ROOT/tag/f'hide/t{tick}.png',label+' · '+title))
        out.append('</section>')
    def row(first,second):
        out.append('<section>')
        for path,title in (first,second):
            out.append(pic(ROOT,ROOT/path,title))
        out.append('</section>')
    pair(10690,'Finding the key')
    pair(10799,'Taking it')
    out.append('''<h2 id="doors">Two occupied cells and an empty one</h2>
<p>With the key, the first two doors share the same Steam reply. Without it, all three doors give the usual locked-door message.</p>''')
    pair(11380,'First occupied cell')
    out.append('<details><summary>Second cell and locked doors</summary>')
    pair(11692,'Second occupied cell')
    row(('trial/leave/t11380.png','First cell without the key'),('trial/leave/t12019.png','Last cell without the key'))
    out.append('</details>')
    pair(12019,'The empty cell')
    pair(12111,'Hiding the key')
    pair(12350,'Checking the hiding place again')
    out.append('''<h2 id="escape">After the arrest</h2>
<p>Both routes start from power-on with controller input alone. The close look at the guard’s greeting replays the same inputs from a checkpoint. Returning with the key in hand still leads to the rescue. Leaving it inside the cell opens a different path. The game keeps the equipment stored until Katarina can recover it.</p>''')
    row(('rescue/t16440.png','Key in hand · rescue'),('trial/hide/t17081.png','Key hidden · a chance to escape'))
    row(('trial/hide/t17324.png','Inside the cell'),('trial/hide/t17524.png','Outside the door'))
    row(('meeting/trial/t18600.png','Upstairs in the palace'),('meeting/trial/t18730.png','Next untranslated conversation'))
    out.append(f'''<p>Fourteen more comparisons change one button press at a time, either 40 frames earlier or 65 later. They cover {data['extra']:,} frames per build. The equipment, flags and return to movement agree on all four walks and the extra visits.</p>
<h2 id="timing">The older route to Pidona</h2>
<p>The door also runs during a normal rescue. With the original recording, Tatyana catches up 369 frames later and the remaining inputs miss the ferry. Moving one A press from frame 12,293 to 12,288 at the same completed speech restores the earlier trip. This change is in the test recording only.</p>''')
    row(('pause/control/t12288.png','Iris · waiting for input'),('pause/trial/t12288.png','Lilac · same frame and text'))
    row(('ordinary/t34700.png','Original inputs · Myules'),('pidona/t34700.png','Adjusted recording · Pidona inn'))
    out.append('''<p>From frame 14,069 to the end of the adjusted walk, every sampled memory hash agrees with Iris. The game still takes the same route through Myules and reaches the same inn with the same party.</p>
<p><a href="../../../docs/lilac.md">Test notes</a> · <a href="../../iris-rescue/final/index.html">The repaired victory speech</a></p></main></html>''')
    return ''.join(out)


def report():
    data=verify()
    (ROOT/'index.html').write_text(gallery(data))
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    report()
