"""Proof for the two speech bubbles, manual waits, party and throne encounter."""
import json
from . import lotus_run as t, grant_check, latin, carob_check, poppy_check as p
from .fennel_preview import STYLE,pic
from .remaster import check

q,r,ROOT,SHA,PARENT=t.q,t.r,t.ROOT,t.SHA,t.t.SHA
ORIGINAL=('FB0EA7','FB0EB5','FB0EC5','FB0ED0','FB0EDF','FB0EF3','FB0F11','FB0F2B')
ENGLISH=('539091','5390B6','5390CD','539101','53912A','539176','5391D5','53920C')


def ink(file,index,name):
    first,reply,yes,intro,khalid,greeting,baron,finish=q.PAGES.values()
    upper=(name+'!',reply[0][1])
    lower=first[0]+yes[0]
    panels=[(48,upper,151,first[0]),(48,upper,151,lower),(48,upper+intro[0],151,lower),
            (48,intro[0]+intro[1],151,lower),(64,khalid[0],151,lower),
            (64,khalid[0],135,greeting[0]),(64,khalid[0],135,baron[0]),(76,finish[0],135,())]
    x,top,y,bottom=panels[index]
    expected={(a+u,b+16*j+v)for a,b,lines in ((x,47 if index==7 else 31,top),(64,y,bottom))
              for j,line in enumerate(lines)for u,v in latin.compose(line,q.a.batch.FONT)[0]}
    actual={(i%256,i//256)for i,c in enumerate(grant_check.foreground(file))if c}
    check(actual==expected,'Wrong reunion lettering '+str(file)+' '+str(sorted(actual^expected)[:3]))


def timing(rows,taps,trial,case):
    waits=ENGLISH if trial else ORIGINAL
    entry=int(rows[0][0])
    starts=[]
    for n,pc in zip(taps,waits):
        ticks=[int(v[0])for v in rows[t.LO-entry:]if v[5]==pc]
        check(ticks and ticks==list(range(ticks[0],n+2)),'Changed manual pause '+pc)
        starts.append(ticks[0])
    join=taps[6]+45
    check(starts[-1]==join+3 and rows[join-entry][1:6]==['B3C','04C','240','392','FCC7C3']and
          rows[-1][1:5]==['B3C','04F','136','320']and rows[-1][7]=='0','Changed party timing')
    if trial:
        check(starts[0]==(18693 if case in t.CUSTOM else 18695)and
              [n-k for n,k in zip(starts[1:],taps)]==[10,8,19,22,22,35,48],'Different draw times')
    return starts


def gameplay(old,new):
    check(len(old)==len(new),'Missing frames')
    for a,b in zip(old,new):
        check(a[:5]+a[7:8]+a[9:13]+a[14:]==b[:5]+b[7:8]+b[9:13]+b[14:],'Changed play at '+a[0])
        if a[8]!=b[8]:
            check(int(a[0])>=18623 and {a[8],b[8]}=={'0','1'} and
                  (a if a[8]=='1'else b)[5].startswith('7ED5'),'Unexpected call depth')
        if a[1]in ('B39','B3A','B3B','B3C')and a[8]=='1':
            check(a[5:9]==b[5:9],'Party procedure changed')


def meeting(case):
    tape,shots,samples,taps=t.schedule(case)
    cold=case=='normal'
    pair=[]
    starts=[]
    dirs=[ROOT/tag/case for tag in ('control','trial')]
    name=case if case in t.CUSTOM else 'Katarina'
    for d,sha in zip(dirs,(PARENT,SHA)):
        rows,ram=p.read(d,sha,tape,shots,samples,0 if cold else t.LO,
                        name=q.name_entry.encode(name.ljust(8))if case in t.CUSTOM else t.DEFAULT)
        if cold:
            check((d/'s18620.bin').read_bytes()==t.STATE.read_bytes(),'Different meeting approach')
        for n,w in ram.items():
            check(w[0xf4bd]==9 and w[0xf319]==(1 if n<=taps[6]+3 else 3),'Wrong key or party')
            if n>taps[6]+3:
                check((w[0xf080],w[0xf100])==(4,5),'Wrong arrivals')
        pair.append(rows)
        starts.append(timing(rows,taps,sha==SHA,case))
    gameplay(*pair)
    for j,n in enumerate([*shots,len(tape)]):
        before,after=[d/f't{n}.png'for d in dirs]
        if 1<=j<=9:
            ink(after,max(j-2,0),name)
        else:
            check(before.read_bytes()==after.read_bytes(),'Different hallway')
    return dict(case=case,frames=len(pair[0]),before=starts[0],after=starts[1],buttons=taps,
                finalWait=taps[-1]-starts[1][-1],join=taps[6]+45)


def encounter():
    tape,shots,samples,states=t.battle()
    dirs=[ROOT/'battle'/tag for tag in ('control','trial')]
    pair=[p.read(d,sha,tape,shots,samples+states,20289)for d,sha in zip(dirs,(PARENT,SHA))]
    a,b=pair
    gameplay(a[0],b[0])
    for v,w in zip(a[0],b[0]):
        if int(v[0])>=20439:
            check(v[5:9]==w[5:9],'Changed throne room script')
    for n in shots+[len(tape)]:
        left,right=[d/f't{n}.png'for d in dirs]
        check(left.read_bytes()==right.read_bytes(),'Different throne room screen')
    for tick in [*states,22600,len(tape)-1]:
        old,new=a[1][tick],b[1][tick]
        diff={i for i,(u,v)in enumerate(zip(old,new))if u!=v}
        check(diff=={0xd502,0xd503,0xd504,0xd505}|({0x9fa}if tick!=22600 else set())|
              ({0x1f65,0x1f66}if tick in (22420,22600)else set()),'Different battle state')
    check(b[0][-1][1:6]==['B4A','04F','168','128','536B8C'],'Missed battle')
    return len(b[0])


def town(cart):
    tape=t.t.adjusted(cart)
    dirs=[t.t.ROOT/'pidona',ROOT/'town']
    prior=t.t.t
    old,new=[p.read(d,sha,tape,prior.LONG_SHOTS,prior.LONG_SAMPLES,0)for d,sha in zip(dirs,(PARENT,SHA))]
    p.equal(old[0],new[0])
    for a,b in zip(old[0],new[0]):
        check(a[5:7]==b[5:7]and(int(a[0])<11852 or a[13]==b[13]),'Changed Pidona memory')
    for n,w in old[1].items():
        check(all(0x1f70<=i<=0x1f7a for i,(u,v)in enumerate(zip(w,new[1][n]))if u!=v),'Changed rescue memory')
    for n in (*prior.LONG_SHOTS,len(tape)):
        a,b=[d/f't{n}.png'for d in dirs]
        check(a.read_bytes()==b.read_bytes(),'Changed Pidona replay')
    return len(tape)


def verify():
    base=q.parent()
    cart=q.build(base)
    check(cart==(ROOT/'test.sfc').read_bytes()and r.sha(cart)==SHA,'Wrong Lotus')
    carob_check.selectors(q.event(base),ROOT/'control',PARENT,ROOT/'trial',SHA,q.NATIVE,81)
    cases=[meeting(case)for case in t.CASES]
    return dict(parent=PARENT,sha256=SHA,records=q.RECORDS,meetings=cases,frames=sum(v['frames']for v in cases),
                screens=len(cases)*9,battle=encounter(),town=town(cart),victory=victory())


def victory():
    from . import iris_check
    tape,shots,samples,states=t.victory()
    pair=[]
    ledgers=[]
    dirs=[ROOT/'victory'/tag for tag in ('control','trial')]
    for tag,sha,d in zip(('control','trial'),(PARENT,SHA),dirs):
        rows,_=p.read(d,sha,tape,shots,samples+states,0)
        pair.append(rows)
        check(rows[30240][1:3]==['B45','04F']and rows[30770][5]=='55537E'and
              rows[-1][1:6]==['B59','04F','136','192','55545E'],'Wrong victory')
        iris_check.lettering(d/'t30770.png',6)
        for folder in ('combat','detail'):
            replay=ROOT/folder/tag
            again,_=p.read(replay,sha,tape[:30241],[],[],21790)
            check(rows[21790:30241]==again,'Detached battle replay')
            raw=(replay/'boss.tsv').read_bytes()
            if folder=='combat':
                ledger=raw
            else:
                check(ledger==raw,'Inconsistent combat samples')
        ledgers.append([line.split()for line in ledger.decode().splitlines()])
    gameplay(*pair)
    for n in [*shots,len(tape)]:
        if n<20000:
            ink(dirs[1]/f't{n}.png',{18860:0,19760:6,19910:7}[n],'Katarina')
        else:
            a,b=[d/f't{n}.png'for d in dirs]
            check(a.read_bytes()==b.read_bytes(),'Different victory screen')
    diffs=[]
    check(all(len(log)==8449 for log in ledgers),'Missing battle samples')
    for n,(a,b)in enumerate(zip(*ledgers),21791):
        check(len(a)==len(b)==6 and a[:3]==[str(n),'256','224']and a[:4]==b[:4]and a[5]==b[5],
              'Changed battle video or bank 7F')
        if a[4]!=b[4]:
            name=f'combat{n}'
            left,right=[(ROOT/'detail'/tag/(name+'.bin')).read_bytes()for tag in ('control','trial')]
            check(r.sha(left)==a[4]and r.sha(right)==b[4]and len(left)==len(right)==0x9500 and
                  left[0x9000:]==right[0x9000:] and 1<=sum(v!=w for v,w in zip(left,right))<=4,
                  'Unexpected bank 7E difference')
            diffs.append([name,a[4],b[4]])
    check(r.sha(json.dumps(diffs).encode())=='2c64d76659b993e15a56dd56bc2e846791001abef267d01f7a6300b3fc319e96',
          'Different battle memory samples')
    return dict(frames=len(tape),battle=len(ledgers[0]),differences=[int(n[6:])for n,_,_ in diffs])


def gallery(data):
    check(data['sha256']==SHA and data['victory']['battle']==8449 and data['screens']==63,'Wrong reunion evidence')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Katarina’s reunion</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / LOTUS / PRIVATE EMULATOR TRIAL</small>
<h1>Outside the throne room</h1>
<nav><a href="#meeting">Reunion</a><a href="#live">Custom names</a><a href="#throne">Throne fight</a>
<a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Hide the key in the empty dungeon cell, then return to the bedroom. After the arrest, escape through the cell door and take the stairs. Katarina finds Mikhail and Khalid just outside the throne room.</p>
<aside>Eight Steam records · Seven paired walks and replays · {data['screens']} English screens checked pixel by pixel</aside>
<h2 id="meeting">Two speakers at a time</h2>
<p>These captures come from the same controller inputs starting at power-on. The left side shows Lilac and the right shows Lotus. The name in the upper window comes from the party.</p>''']
    def row(left,right):
        body.append('<section>')
        for path,label in (left,right):
            body.append(pic(ROOT,ROOT/path,label))
        body.append('</section>')
    for j,(tick,title)in enumerate(zip(data['meetings'][0]['buttons'],
            ['Milord!!','Katarina answers','Who is he?','Tornado','Khalid introduces himself',
             'Katarina welcomes him','Baron Godwin','Ready to fight'])):
        if j==6:
            body.append('<p>Steam puts Baron before Godwin. Keeping every row under nine cells prevents the bottom line from scrolling the title out of view. The three lines span 126, 122 and 127 pixels.</p>')
        if j==7:
            body.append('<p>Khalid and Mikhail have joined by the time this line finishes. A separate replay waits ten extra seconds here. The party stays put until you press A.</p>')
        row(*[(f'{tag}/normal/t{tick-10}.png',label+' · '+title)for tag,label in [('control','Before'),('trial','After')]])
    body.append('''<h2 id="live">The same name, typed or untouched</h2>
<p>The first two pictures match exactly. The three edited examples use a checkpoint with only the eight name bytes replaced. The exclamation mark follows the last letter in each case.</p>''')
    row(('trial/normal/t18860.png','Default · Katarina'),('trial/Katarina/t18860.png','Typed · Katarina'))
    row(('trial/I/t18860.png','One letter · I'),('trial/WWWWWWWW/t18860.png','Eight wide letters'))
    row(('trial/Luna/t18860.png','Four letters · Luna'),('trial/hold/t20510.png','Last reply · still waiting for A'))
    body.append('''<h2 id="throne">Through the door and into battle</h2>
<p>A second pair of power-on walks follows the reunion through victory. These are successive moments in Lotus. Katarina starts with Punch because her equipment is still hidden. Khalid uses Artful Slash. Two of Mikhail’s commands, Estoc and Snake Shot, still show Japanese on this route.</p>''')
    for a,b in [((20750,'The confrontation'),(22216,'Khalid · Artful Slash')),
                ((22416,'Mikhail · untranslated commands'),(25600,'The throne fight')),
                ((30770,'Mikhail names the heroes'),(30977,'Khalid answers'))]:
        row(*[(f'victory/trial/t{n}.png',title)for n,title in (a,b)])
    body.append('''<p>Both runs win on frame 30,240. All 8,449 battle images match. At 24 video refreshes, one to four work RAM bytes differ. The cause is unresolved. The party, random cursor, result and return to the victory speech agree.</p>
<p><a href="../../../docs/lotus.md">Verification and replay</a> · <a href="../../lilac-key/final/index.html">Finding the dungeon key</a></p></main></html>''')
    return ''.join(body)


def report():
    data=verify()
    (ROOT/'index.html').write_text(gallery(data))
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    report()
