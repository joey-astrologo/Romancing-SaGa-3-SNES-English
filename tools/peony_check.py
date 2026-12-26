"""Compare Mikhail's battle commands on both routes down to the sliding panels."""
from itertools import zip_longest
import json
from . import peony_run as m, peony_clock, poppy_check as p, iris_check
from .fennel_preview import STYLE,pic
from .remaster import check

t,q,r,ROOT=m.t,m.q,m.r,m.ROOT
SHA,PARENT=q.SHA,q.PARENT
SIDES=('control','trial')
STREAM=q.f.q.n.z.stream
NORMAL=(22300,22417)
PANELS={
    'win':[NORMAL,(23620,23657),(24780,24817),(25940,25977),(27060,27097),(28260,28297),(29020,29057)],
    'cancel':[NORMAL,(22580,22596)],'pass':[(22300,22422),(22506,22536)],'reverse':[(22300,22536)],
    'target':[NORMAL,(22495,22536)],'back':[NORMAL,(22760,22776)]
}
DIGESTS={
    'win':'3f0df67f8c91c2f6861a74a58354b3d586112d277232500d9ffdb15cc4ccd0f8',
    'cancel':'0c06e3df25569aea3b5547476e6b4053b3730537f780e10f513d8c399bfa11f4',
    'pass':'9467be7f388799f1313a0b4a31f714de8fcfe0c7994fca876a55ef1305b56d3b',
    'reverse':'f0f851956d4ecc11ea9dfea39603086f7c366601b930a9ec7b6e3ad055d10c1d',
    'target':'0285005b1458c6121a9a717ef56e85268edfabfd226ff088711eda834f871434',
    'back':'a35f6980c0ef3f8b1025ec728722218c3021745721461e0ab04c760f9cd05a7f'
}


def moving(before,after,shift):
    changed=set()
    letters=set()
    for i in range(256*224):
        x,y=i%256+shift,i//256
        v=after[2*i:2*i+2]
        if v!=before[2*i:2*i+2]:
            changed.add((x,y))
        if 32<=x<168 and 31<=y<79 and v==b'\xfb\xde':
            letters.add((x,y))
    return changed,letters


def stationary(before,after,first):
    for y in range(224):
        line=y*512
        if 31<=y<47 or 63<=y<79:
            check(before[line:line+62]==after[line:line+62]and
                  before[line+336:line+512]==after[line+336:line+512],'Changed command rail')
        else:
            check(before[line:line+512]==after[line:line+512],'Changed neighbouring pixels')
    q.f._ink(after,2)
    q.f._ink(after,3,8 if first else 16)
    if not first:
        q.f._ink(after,4)


def compare(case,full):
    dirs=[ROOT/case/tag for tag in SIDES]
    keys=m.tape(case)
    win=case=='win'
    fields=[]
    logs=[]
    for side,(d,sha)in enumerate(zip(dirs,(PARENT,SHA))):
        rows,ram=p.read(d,sha,keys,[22416]if win else [],[22291,22295,22416],m.LO)
        fields.append(rows)
        check(ram[22291][0x9aa:0x9ad].hex()=='1004fd'and ram[22291][0x97e:0x982].hex()=='04040900'and
              all(w[0x99e:0x9a0].hex()=='5b15'for n,w in ram.items()if n<=22416),'Wrong third position')
        if win:
            check(rows==full[side][m.LO:m.END]and
                  (d/'t22416.png').read_bytes()==(m.source(SIDES[side])/'t22416.png').read_bytes(),'Detached victory')
        logs.append([line.split()for line in (d/'boss.tsv').read_text().splitlines()])
    p.equal(*fields)
    check(r.sha(b''.join((d/name).read_bytes()for d in dirs for name in ('boss.tsv','field.tsv')))==DIGESTS[case],
          'Different turn or memory evidence '+case)
    frames=range(m.LO+1,min(len(keys),m.END-1))
    intervals=PANELS[case]
    visible={i for a,b in intervals for i in range(a,b+1)}
    opening={a for a,b in intervals}
    samples=0
    for (n,x),(u,y),a,b in zip_longest(*(STREAM(d/'screens.z',114688,frames)for d in dirs),*logs):
        check(n==u and a[:3]==b[:3]==[str(n),'256','224']and a[3]==r.sha(x)and b[3]==r.sha(y)and
              a[5:9]==b[5:9]and len(a)==len(b)==13,'Different party, turn or frame')
        check((x!=y)==(n in visible),'Changed visibility at '+str(n))
        samples+=a[4]!=b[4]
        if n not in visible:
            continue
        check(a[6]=='155b','Wrong command owner')
        if case=='pass'and n==22418:
            reference=moving(x,y,0)
        if case=='pass'and (22419<=n<=22422 or 22506<=n<=22509):
            # The menu moves left by 32 pixels per frame, then returns.
            shift=32*min(n-22418,22510-n)
            for pts,want in zip(moving(x,y,shift),reference):
                check(pts=={v for v in want if v[0]>=shift},'Distorted sliding menu')
        else:
            stationary(x,y,n in opening)
    return dict(case=case,frames=len(frames),visible=len(visible),windows=len(intervals),memory=samples)


def khalid():
    dirs=[ROOT/'khalid'/tag for tag in SIDES]
    manifests=('832151f37b732cb820e5e5e5c2815722d6f0442d763a2e73a9b55fc7866c411d',
               'c5b77fbd4a3c3ac6e5c9721e5f8f8678ee4243ab7f3cf1dc842a03e0bc6603a2')
    for d,sha,digest in zip(dirs,(PARENT,SHA),manifests):
        check((d/'sha256.txt').read_text().strip()==sha and q.f.digest(d)==digest,'Changed Khalid evidence')
    a,b=dirs
    for name in ['turns.tsv','frames.tsv','boss.tsv','battle.tsv','trace.tsv','points.tsv',
                 *[v.name for v in a.glob('*.png')]]:
        check((a/name).read_bytes()==(b/name).read_bytes(),'Changed Khalid route '+name)
    old,new=[[v.split()for v in (d/'field.tsv').read_text().splitlines()]for d in dirs]
    check(len(old)==len(new)==24851 and old[-1][1]=='B69'and
          all(x[:12]+x[13:]==y[:12]+y[13:]for x,y in zip(old,new)),'Different Khalid field state')
    changed={int(u[0])for u,v in zip(old,new)if u!=v}
    seen=set()
    for (n,x),(u,y)in zip_longest(*(STREAM(d/'memory.z',131072,q.f.STEPS)for d in dirs)):
        check(n==u,'Different Khalid sample')
        if x!=y:
            check(x[:0x1f5e]==y[:0x1f5e]and x[0x1f5f:]==y[0x1f5f:]and y[0x1f5e]-x[0x1f5e]in (18,36),
                  'Different Khalid memory outside the saved table index')
            seen.add(n)
    check(len(changed)==len(seen)==55,'Unexpected Khalid index count')
    turns=(a/'turns.tsv').read_text().splitlines()
    check(turns[65561-8000].split()[2]=='154c','Wrong original position')
    return dict(frames=76480,images=len(q.f.STEPS),stack=len(seen))


def cold():
    keys,shots,ram,states=t.victory()
    pair=[]
    dirs=[m.source(tag)for tag in SIDES]
    for d,sha in zip(dirs,(PARENT,SHA)):
        rows,_=p.read(d,sha,keys,shots,ram+states,0)
        check(r.sha((d/'s21790.bin').read_bytes())=='1f48824358b6696909e407c9c0597f2a23888e4d9488216dcaa5d08668fc8052',
              'Different throne checkpoint')
        iris_check.lettering(d/'t30770.png',6)
        pair.append(rows)
    a,b=pair
    check(a[:22291]==b[:22291]and all(x[:13]+x[14:]==y[:13]+y[14:]for x,y in zip(a,b))and
          b[30240][1]=='B45'and b[-1][1:6]==['B59','04F','136','192','55545E'],'Different victory')
    for n in shots+[len(keys)]:
        left,right=[(d/f't{n}.png').read_bytes()for d in dirs]
        check((left!=right)==(n==22416),'Unexpected screen change at '+str(n))
    return pair


def town(cart):
    keys=t.t.adjusted(cart)
    before,after=t.ROOT/'town',ROOT/'town'
    for d,sha in zip((before,after),(PARENT,SHA)):
        rows,_=p.read(d,sha,keys,t.t.t.LONG_SHOTS,t.t.t.LONG_SAMPLES,0)
        check(rows[-1][1:5]==['882','006','208','168'],'Missed Pidona')
    for name in ['field.tsv',*[v.name for v in before.glob('*.png')]]:
        check((before/name).read_bytes()==(after/name).read_bytes(),'Different Pidona walk')
    return len(keys)


def verify():
    base=q.parent()
    cart=q.build(base)
    check(r.sha(cart)==SHA and cart==(ROOT/'test.sfc').read_bytes(),'Wrong Peony')
    full=cold()
    results=[compare(case,full)for case in m.CASES]
    return dict(parent=PARENT,sha256=SHA,walks=results,khalid=khalid(),victory=len(full[0]),town=town(cart),
                frames=sum(v['frames']for v in results),visible=sum(v['visible']for v in results),
                windows=sum(v['windows']for v in results),clocks=peony_clock.verify())


SAMPLES={22435:'Choosing the Evil Ogre',22624:'Snake Shot',22860:'Artful Slash',
         23100:'Evil Ogre under Headbutt',29715:'The last words before defeat'}


def export(root=ROOT):
    for tick,frame in STREAM(root/'win/trial/screens.z',114688,range(21791,30240)):
        if tick in SAMPLES:
            q.f.q.n.z.gate.a.CORE.png(root/f'next{tick}.png',frame,256,224,512,2)


def gallery(data):
    check(data['parent']==PARENT and data['sha256']==SHA and data['windows']==16 and
          data['visible']==1167 and len(data['clocks'])==29,'Incomplete throne comparison')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Mikhail’s battle commands</title>
<style>{STYLE}figure+figure{{margin-bottom:1rem}}table{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}}
td,th{{padding:.35em;border-bottom:1px solid #43616b;text-align:right}}td:first-child,th:first-child{{text-align:left}}</style>
<main><small>ROMANCING SAGA 3 / PEONY / PRIVATE EMULATOR TRIAL</small>
<h1>Mikhail’s turn</h1>
<nav><a href="#order">Party order</a><a href="#return">Changing a command</a><a href="#battle">Victory</a>
<a href="#remaining">Still in Japanese</a><a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>On Katarina’s escape route, Mikhail acts third. His shorter list now shows the same Estoc and Snake Shot lettering as his four-command list on Khalid’s route. Lightspeed, the cursor and the cost stay in place.</p>
<aside>{data['frames']:,} frames checked in six battle recordings · {data['windows']} menu appearances · {data['visible']:,} frames with changed lettering</aside>''']
    def pair(a,b):
        out.append('<section>')
        for path,label in (a,b):
            out.append(pic(ROOT,path,label))
        out.append('</section>')
    pair((t.ROOT/'victory/trial/t22416.png','Before · Lotus · Mikhail acts third'),
         (ROOT/'victory/t22416.png','After · Peony · Mikhail acts third'))
    out.append('''<h2 id="order">Khalid’s route</h2>
<p>Here Mikhail acts second and has learned Feint. All 11,137 sampled images match, including each menu as it opens.</p>''')
    pair(*[(ROOT/'khalid'/side/'mikhail.png',label+' · Mikhail acts second')for side,label in zip(SIDES,('Before','After'))])
    out.append('''<h2 id="return">Changing a command</h2>
<p>Choose Snake Shot, then back out of target selection with B. The menu remembers the selection. Further tests return to earlier party members and slide between panels.</p>''')
    pair(*[(ROOT/'target'/side/'t22537.png',label+' · Back from target selection')for side,label in zip(SIDES,('Before','After'))])
    out.append('<table><thead><tr><th>Input</th><th>Frames</th><th>Menus</th><th>Changed frames</th></tr></thead><tbody>')
    names=['Winning fight','Back one turn','Right then left','Up then down','Cancel target','Back two turns']
    for row,title in zip(data['walks'],names):
        out.append(f"<tr><td>{title}</td><td>{row['frames']:,}</td><td>{row['windows']}</td><td>{row['visible']:,}</td></tr>")
    out.append('''</tbody></table><p>The five shorter replays start before the same fight. They repeat the first menu. The winning route alone has seven appearances across 8,449 battle frames.</p>
<h2 id="battle">After victory</h2><p>Both games win on frame 30,240. The pictures below are consecutive moments in the English trial. The separate 34,700-frame walk to Pidona matches Lotus throughout.</p>''')
    pair((ROOT/'victory/t30770.png','Mikhail thanks the party'),(ROOT/'victory/t30977.png','Khalid replies'))
    out.append('''<p>On Katarina’s route the new labels change the working tiles and draw timing. Both assisted command draws finish on the same frame and scanline. On Khalid’s route a saved table index differs in 55 memory samples. Neither route changes the observed turn order, party or result.</p>
<h2 id="remaining">Still in Japanese</h2>
<p>The game draws the selected command and the spoken name of the attack separately. These are actual frames from the same winning fight. They identify the next work.</p>''')
    pair(*[(ROOT/f'next{n}.png',SAMPLES[n])for n in (22624,22860)])
    pair(*[(ROOT/f'next{n}.png',SAMPLES[n])for n in (22435,23100)])
    pair((ROOT/'next29715.png',SAMPLES[29715]),(ROOT/'victory/t25600.png','Katarina’s party in combat'))
    out.append('''<p><a href="../../../docs/peony.md">Test notes</a> · <a href="../../lotus-meeting/final/index.html">The reunion before the fight</a></p></main></html>''')
    return ''.join(out)


def report():
    data=verify()
    export()
    (ROOT/'index.html').write_text(gallery(data))
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    report()
