"""Match both spoken titles to Bold and the rest of the battle to Peony."""
from itertools import zip_longest
import json
from . import orchid as q, orchid_clock, peony_check as p, redwood_boss as z
from .fennel_preview import STYLE,pic
from .remaster import check

ROOT,r,t=q.FINAL,q.r,q.t
SHA,PARENT=q.SHA,q.PARENT
FIELDS=('01266542450a64e941dd2cd01398c77377c6caba817b4b895a99b5d439ef1434',
        '2a36e00d303ea9f154cb1132caf365e4ee37f46ff5ef0a92756750a3417c7691')
BOSS=('062586f5d533e2cc694998e239ba5d899c5fdc534089e82d01e130109695fb1c',
      '34506f659eed59c34b1d59988417f6bbeed368700347b04b24bea71dff56b0d8')
VISIBLE={n:i for start,i in q.START.items()for n in range(start+(8 if i else 10),start+(41 if i else 42))}
TRANSIENT={23543:[0x8645],24818:[0x92b8,0x92b9],25242:[0xaa49],30205:[0x2528],30209:[0x34a1],
           30211:[0x2168,0x2169],30376:[0x2468,0x2469],30377:[0x41dd,0x41de],30386:[0x3cf1],
           30392:[0x1283e,0x1283f],30407:[0x10bc4]}
INK,PAPER=b'\xc3\x18',b'\x4b\x7b'


def paint(raw,i):
    row=q.ROWS[i]
    top=(row[2]>>8)*8-1
    left,right=q.PAPER[i]
    old,mark=row[6:8]
    pts=q.d.points(row[4],mark)
    check(mark-max(x for x,y in pts if x!=mark)==4 and
          (min(x for x,y in pts)-left,right-1-mark)==((34,34),(17,18))[i],'Changed spacing')
    want=bytearray(raw)
    for y in range(16):
        pos=(top+y)*512
        check(raw[pos+2*old:pos+2*old+2]==(INK if y in q.d.center.MARK else PAPER),'Lost original mark')
        for x in range(left,right):
            a=pos+2*x
            check(raw[a:a+2]in (INK,PAPER),'Unexpected bubble color')
            want[a:a+2]=INK if (x,y)in pts else PAPER
    return want


def cold(root):
    tape,shots,ram,states=q.schedule()
    fields=[]
    dirs=[root/tag for tag in p.SIDES]
    for d,digest,expected in zip(dirs,(PARENT,SHA),FIELDS):
        rows,_=p.p.read(d,digest,tape,shots,ram+states,0)
        check(r.sha((d/'field.tsv').read_bytes())==expected and
              r.sha((d/'s21790.bin').read_bytes())=='1f48824358b6696909e407c9c0597f2a23888e4d9488216dcaa5d08668fc8052',
              'Different victory trace')
        p.iris_check.lettering(d/'t30770.png',6)
        replay=root/'fight'/d.name
        restored,_=p.p.read(replay,digest,tape,[22624,22860],[],21790)
        check(restored==rows[21790:]and all((replay/f't{n}.png').read_bytes()==(d/f't{n}.png').read_bytes()
              for n in (22624,22860,len(tape))),'Detached replay')
        fields.append(rows)
    a,b=fields
    check((dirs[0]/'field.tsv').read_bytes()==(p.ROOT/'victory/field.tsv').read_bytes()and
          a[:22615]==b[:22615] and all(x[:13]+x[14:]==y[:13]+y[14:]for x,y in zip(a,b))and
          b[30240][1]=='B45'and b[-1][1:6]==['B59','04F','136','192','55545E'],'Different gameplay')
    for n in shots+[len(tape)]:
        old,new=[(d/f't{n}.png').read_bytes()for d in dirs]
        check((old!=new)==(n in (22624,22860)),'Wrong capture '+str(n))
    return fields


def memory(dirs,fields):
    frames=range(21790,30977)
    changed=0
    extra={}
    art={row[-2]+j+x for row in q.ROWS for j in (0,512)for x in range(row[-3])}
    for (n,x),(u,y)in zip_longest(*(p.STREAM(d/'memory.z',131072,frames)for d in dirs)):
        check(n==u and r.sha(x)==fields[0][n][13]and r.sha(y)==fields[1][n][13],'Wrong memory snapshot')
        dif=z.changes(x,y)
        changed+=bool(dif)
        rare=[a for a in dif if a>=0x2000 and a not in art]
        if rare:
            extra[n]=rare
    check(extra==TRANSIENT and changed==6431 and set(dif)==set(range(0x1f72,0x1f76)),'Unexpected memory change')
    return changed


def video(dirs):
    logs=[]
    for d,sha in zip(dirs,BOSS):
        check(r.sha((d/'boss.tsv').read_bytes())==sha,'Different staging trace')
        logs.append([v.split()for v in (d/'boss.tsv').read_text().splitlines()])
    check((dirs[0]/'boss.tsv').read_bytes()==(p.ROOT/'win/trial/boss.tsv').read_bytes(),'Different control')
    frames=range(21791,30240)
    starts={}
    prior=None
    staging=0
    for (n,x),(u,y),a,b in zip_longest(*(p.STREAM(d/'screens.z',114688,frames)for d in dirs),*logs):
        check(n==u and a[:3]==b[:3]==[str(n),'256','224'] and a[3]==r.sha(x) and b[3]==r.sha(y) and
              len(a)==len(b)==13 and a[5:9]==b[5:9] and a[11:]==b[11:],'Different battle state')
        staging+=a[4]!=b[4]
        match=next((i for i,row in enumerate(q.ROWS)if a[9:12]==['fd%04x'%row[0],'%04x'%row[2],'%04x'%row[3]]),None)
        if match is not None and prior!=match:
            check(a[6]=='%04x'%q.ROWS[match][1],'Wrong owner')
            starts[n]=match
        prior=match
        if n in VISIBLE:
            check(x!=y and y==paint(x,VISIBLE[n]),'Incorrect lettering at '+str(n))
        else:
            check(x==y,'Unexpected image change at '+str(n))
    check(starts==q.START and staging==451,'Different speech schedule')
    return dict(frames=len(frames),visible=len(VISIBLE),windows=len(starts),staging=staging)


def earlier(root,cart):
    keys=t.t.adjusted(cart)
    a,b=p.ROOT/'town',root/'town'
    rows,_=p.p.read(b,SHA,keys,t.t.t.LONG_SHOTS,t.t.t.LONG_SAMPLES,0)
    check(rows[-1][1:5]==['882','006','208','168'],'Missed Pidona')
    for path in [a/'field.tsv',*a.glob('*.png')]:
        check(path.read_bytes()==(b/path.name).read_bytes(),'Different Pidona route')
    a,b=p.ROOT/'khalid/trial',root/'khalid'
    check((b/'sha256.txt').read_text().strip()==SHA and
          q.q.f.digest(b)==q.q.f.digest(a)=='c5b77fbd4a3c3ac6e5c9721e5f8f8678ee4243ab7f3cf1dc842a03e0bc6603a2',
          'Different Khalid route')
    for path in [*a.glob('*.tsv'),*a.glob('*.png'),*a.glob('*.bin')]:
        check(path.read_bytes()==(b/path.name).read_bytes(),'Different Khalid evidence')
    return dict(town=len(keys),khalid=76480)


def verify(root=ROOT):
    cart=q.build(q.parent())
    check(r.sha(cart)==SHA and cart==(root/'test.sfc').read_bytes(),'Different Orchid cartridge')
    fields=cold(root)
    dirs=[root/'fight'/tag for tag in p.SIDES]
    return dict(parent=PARENT,sha256=SHA,victory=len(fields[0]),clocks=orchid_clock.verify(root/'clocks'),
                **earlier(root,cart),**video(dirs),memory=memory(dirs,fields))


def gallery(data,root=ROOT):
    check(data['parent']==PARENT and data['sha256']==SHA and data['windows']==12 and data['visible']==389 and
          data['frames']==8449 and data['clocks']['snake']==data['clocks']['slash']==0,'Incomplete speech comparison')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Snake Shot and Artful Slash</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / ORCHID / PRIVATE EMULATOR TRIAL</small>
<h1>Two attacks in the throne room</h1>
<nav><a href="#snake">Snake Shot</a><a href="#slash">Artful Slash</a><a href="#checks">Replay checks</a>
<a href="#next">Still in Japanese</a><a href="../../peony/final/index.html">Command lists</a>
<a href="../../cumin/progress.html">Overall progress</a></nav>
<p>On Katarina’s route, Mikhail and Khalid now call out the same names you see when picking their attacks. Each pair comes from matching controller inputs after power-on. Select a screenshot to open the original capture.</p>
<aside>12 announcements · 389 frames with new lettering · 8,060 frames identical</aside>''']
    for n,anchor,title,note in [
        (22624,'snake','Mikhail · Snake Shot','Seven appearances of 32 frames each. The lettering has 34 clear pixels on either side.'),
        (22860,'slash','Khalid · Artful Slash','Five appearances of 33 frames each. The lettering has 17 clear pixels on the left and 18 on the right.')]:
        out.append(f'<h2 id="{anchor}">{title}</h2><p>{note}</p><section>')
        for side,label in zip(p.SIDES,('Before · Peony','After · Orchid')):
            out.append(pic(root,root/side/f't{n}.png',f'{label} · frame {n:,}'))
        out.append('</section>')
    out.append('''<h2 id="checks">What stayed the same</h2>
<p>The exclamation mark retains its original shape, with three clear pixels after the last letter. We checked every changed image against the Bold lettering and every pixel outside the bubbles against Peony.</p>
<p>Both attacks returned on the same master clock in the Mesen tests. The 30,977-frame Snes9x routes agreed on inputs, random-number position, party data, rewards and the return to dialogue. Work memory differed during drawing and briefly at other sampling points. Four stack bytes differed at the end.</p>
<p>The earlier routes matched through Pidona and Khalid’s palace visit. <a href="results.json">Measurements</a> · <a href="../../../docs/orchid.md">Test notes</a></p>
<h2 id="next">Still in Japanese</h2><p>The enemy’s final words use a separate window. The next scene returns to the translated field dialogue.</p><section>''')
    out.append(pic(root,root/'trial/t29715.png','Evil Ogre · final words'))
    out.append(pic(root,root/'trial/t30770.png','After the battle · the reunion'))
    return ''.join(out)+'</section></main></html>'


if __name__=='__main__':
    data=verify()
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(gallery(data))
