"""Verify both unassisted wins and all stages of the last-attacker message."""
from functools import lru_cache
from itertools import zip_longest
from tempfile import TemporaryDirectory
from pathlib import Path
import json
from . import battle_names, azalea_run as m, orchid_check as c
from .fennel_preview import STYLE,pic
from .remaster import check

a,r,ROOT,SHA=m.a,m.r,m.ROOT,m.SHA
PARENT=a.PARENT
DIGESTS=(PARENT,SHA)
STATE='f0cb84a15432f057d590495703f01b6f3af0ae872c8012fc5a232c2e8d3e2c8a'
STREAM=c.p.STREAM
STEPS=tuple(n for n in a.STEPS if n)
FIGHT=range(21791,30240)
BOSS=(c.BOSS[1],'45ff5cd91ae20c9ad3791c3268fb6552b7269e41b9a891f84b1a0b8ce84bf4aa')
FIELD=(c.FIELDS[1],'37805e1c89ceff57207db2070f85e68b6aa3e7d7261cf547e362ce23d18cd93b')
MANIFEST=('c5b77fbd4a3c3ac6e5c9721e5f8f8678ee4243ab7f3cf1dc842a03e0bc6603a2',
          '84f7dc9d2e181c8302fd849f7bfd9d902c879ecbce65d8df9664aac5696c8833')
INK,EDGE=b'\xfb\xde',b'\xc3\x18'


def text_at(i,case):
    name=m.CASES[case][1]or case.title()
    count=len(name)if m.CASES[case][1]else 4
    if not 0<=i<count+134:
        return None
    end=min(count,i+1)
    phrase=min(10,max(0,i-count-59))
    return name[:(end*len(name)+count-1)//count],a.LINE[:STEPS[phrase-1]]if phrase else ''


@lru_cache(None)
def points(lines):
    ink=set()
    for j,line in enumerate(lines):
        if line:
            ink.update((x,y+16*j)for x,y in a.latin.compose(line,a.batch.FONT)[0])
    outline={(x+dx,y+dy)for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    return ink,outline


def window(x,y,lines):
    if lines is None:
        check(x==y,'Changed frame outside the message')
        return
    check(x!=y and x[:31*512]==y[:31*512]and x[63*512:]==y[63*512:],'Changed vertical boundary')
    for j in range(31,63):
        k=j*512
        edge=k+(60 if j<47 else 64)
        check(x[k:edge]==y[k:edge]and x[k+352:k+512]==y[k+352:k+512],'Changed panel edge')
    ink,outline=points(lines)
    # The blue panel is translucent. Check every foreground pixel and its
    # outline without treating the animated background as a solid color.
    seen=set()
    for j in range(32):
        left=(31+j)*512+64
        line=y[left:left+288]
        seen.update((i,j)for i in range(144)if line[2*i:2*i+2]==INK)
    check(seen==ink,'Wrong lettering for '+str(lines))
    for i,j in outline:
        off=(31+j)*512+64+2*i
        check(y[off:off+2]==EDGE,'Missing outline')


def log(d,name):
    return [line.split()for line in (d/name).read_text().splitlines()]


def pictures(dirs,frames,start,case='mikhail',ledger=None,*,export=False):
    sample=29730 if not ledger else 71275 if start==71185 else None
    visible=0
    for (n,x),(u,y)in zip_longest(*(STREAM(d/'screens.z',114688,frames)for d in dirs)):
        check(n==u,'Wrong sample')
        if ledger:
            for rows,raw in zip(ledger,(x,y)):
                check(rows[n-frames[0]][:4]==[str(n),'256','224',r.sha(raw)],'Wrong video hash')
        if n==sample:
            for d,raw in zip(dirs,(x,y)):
                dest=d/'preview.png' if not ledger else dirs[1].parent/('khalid-'+('old' if d==dirs[0]else 'new')+'.png')
                with TemporaryDirectory()as tmp:
                    path=Path(tmp)/'capture.png'
                    c.z.gate.a.CORE.png(path,raw,256,224,512,2)
                    if export:
                        dest.write_bytes(path.read_bytes())
                    check(path.read_bytes()==dest.read_bytes(),'Unlinked preview')
        lines=text_at(n-start,case)
        window(x,y,lines)
        visible+=lines is not None
    return visible


def equal(a,b):
    check(len(a)==len(b) and all(x[:13]+x[14:]==y[:13]+y[14:]for x,y in zip(a,b)),'Changed route')


def cold(root):
    keys,shots,ram,states=m.schedule()
    fields=[]
    dirs=[root/'route'/tag for tag in m.SIDES]
    for d,digest,expected in zip(dirs,DIGESTS,FIELD):
        rows,_=c.p.p.read(d,digest,keys,shots,ram+states,0)
        check(r.sha((d/'field.tsv').read_bytes())==expected and r.sha((d/'s29638.bin').read_bytes())==STATE,
              'Different cold boot')
        replay=root/'fight'/d.name
        restored,_=c.p.p.read(replay,digest,keys,[22624,22860],[],21790)
        check(restored==rows[21790:] and rows[30240][1]=='B45' and rows[-1][1]=='B59','Detached victory')
        c.p.iris_check.lettering(d/'t30770.png',6)
        fields.append(rows)
    equal(*fields)
    for n in shots+[len(keys)]:
        x,y=[(d/f't{n}.png').read_bytes()for d in dirs]
        check((x!=y)==(29640<n<=29778),'Unexpected capture '+str(n))
    return fields


def victory(root,fields):
    dirs=[root/'fight'/tag for tag in m.SIDES]
    ledgers=[log(d,'boss.tsv')for d in dirs]
    for d,expected in zip(dirs,BOSS):
        check(r.sha((d/'boss.tsv').read_bytes())==expected,'Changed battle log')
    check(all(x[:3]+x[5:]==y[:3]+y[5:]for x,y in zip(*ledgers)),'Changed boss state')
    seen=pictures(dirs,FIGHT,29640,ledger=ledgers)
    for (n,x),(u,y)in zip_longest(*(STREAM(d/'memory.z',131072,range(21790,30977))for d in dirs)):
        check(n==u and r.sha(x)==fields[0][n][13]and r.sha(y)==fields[1][n][13],'Different replay memory')
        check((x!=y)==(29640<=n<=29909)and all(0x1f00<=i<0x2000 or 0x9fa<=i<=0x9fc or
              any(k<=i<k+288 for k in (0x8a40,0x8c40,0x8e40,0x9040))for i in c.z.changes(x,y)),
              'Unexpected memory difference')
    return seen


def actors(root,export=False):
    counts={}
    for case,(owner,name)in m.CASES.items():
        dirs=[root/'actors'/case/tag for tag in m.SIDES]
        traces=[]
        for tag,d,digest in zip(m.SIDES,dirs,DIGESTS):
            expected=a.e.encode(name.ljust(8))if name else a.h('8791a99650505050')
            tape=a.q.schedule()[0][:m.HI]
            meta=json.loads((d/'core.json').read_text())
            rows=log(d,'field.tsv')
            check((d/'sha256.txt').read_text().strip()==digest and d.with_suffix('.keys').read_bytes()==tape and
                  meta['core']=='Snes9x'and meta['frames']==len(rows)==m.HI-m.LO and
                  all(len(v)==15 and int(v[0])==i and int(v[14])==tape[i]for i,v in enumerate(rows,m.LO)),
                  'Unexpected assisted route')
            traces.append(rows)
            initial=bytearray((root/'route'/tag/'w29638.bin').read_bytes())
            initial[0x9b8:0x9ba]=owner.to_bytes(2,'little')
            initial[0xf300:0xf308]=expected
            check(r.sha(initial)==rows[0][13],'Unexpected probe changes')
            blank=initial[0x8a00:0x8e00]
            for n,raw in STREAM(d/'memory.z',131072,range(m.LO,m.HI)):
                check(r.sha(raw)==rows[n-m.LO][13]and raw[0xf300:0xf308]==expected,'Changed live name')
                lines=text_at(n-29640,case)
                if tag=='trial' and lines:
                    check(raw[0x8a00:0x8e00]==battle_names.staged(blank,lines[0]),'Stray pixels around name')
                    if lines[1]:
                        check(raw[0x8e40:0x8f60]+raw[0x9040:0x9160]==a.mask(len(lines[1])),'Changed phrase tiles')
        equal(*traces)
        counts[case]=pictures(dirs,range(m.LO,m.HI),29640,case,export=export)
    check((root/'actors/katarina/trial/preview.png').read_bytes()==(root/'actors/typed/trial/preview.png').read_bytes(),
          'Default and typed names differ')
    return counts


def khalid(root,export=False):
    dirs=[a.q.FINAL/'khalid',root/'khalid']
    for d,sha,digest in zip(dirs,DIGESTS,MANIFEST):
        check((d/'sha256.txt').read_text().strip()==sha and a.q.q.f.digest(d)==digest,'Changed campaign')
    for path in [*dirs[0].glob('*.png'),*dirs[0].glob('cpu*.bin'),*(dirs[0]/s for s in ('trace.tsv','battle.tsv','points.tsv','entry.bin'))]:
        check(path.read_bytes()==(dirs[1]/path.name).read_bytes(),'Changed earlier campaign '+path.name)
    old,new=[log(d,'field.tsv')for d in dirs]
    check(len(old)==len(new)==24851 and new[-1][1]=='B69' and
          all(x[:12]+x[13:]==y[:12]+y[13:]for x,y in zip(old,new)),'Changed palace outcome')
    stack=0
    for x,y in zip_longest(*(log(d,'turns.tsv')for d in dirs)):
        check(x[:7]==y[:7]and (x==y or int(x[0])>=71322),'Changed palace turns')
        stack+=x!=y
    check(stack==14,'Unexpected saved stack samples')
    frames=a.q.q.f.STEPS
    seen=pictures(dirs,frames,71185,ledger=[log(d,'frames.tsv')for d in dirs],export=export)
    for (n,x),(u,y)in zip_longest(*(STREAM(d/'memory.z',131072,frames)for d in dirs)):
        check(n==u and x[0xf000:0xf500]==y[0xf000:0xf500]and (x==y or n>=71184),'Different palace memory')
    check(all(0x9fa<=i<=0x9fc or 0x1f00<=i<0x2000 for i in c.z.changes(x,y)),'Unexpected final residue')
    for d,rows in zip(dirs,(old,new)):
        state=(d/'address.bin').read_bytes()
        start=state.index(b'RAM:131072:')+11
        check(len(state)==823407 and r.sha(state[start:start+131072])==rows[71902-51629][12],'Detached address state')
    return seen


def town(root,cart):
    keys=a.t.t.adjusted(cart)
    old,new=a.q.FINAL/'town',root/'town'
    rows,_=c.p.p.read(new,SHA,keys,a.t.t.t.LONG_SHOTS,a.t.t.t.LONG_SAMPLES,0)
    check(rows[-1][1:5]==['882','006','208','168'],'Missed Pidona')
    for path in [old/'field.tsv',*old.glob('*.png')]:
        check(path.read_bytes()==(new/path.name).read_bytes(),'Changed Pidona route')
    return len(keys)


def verify(root=ROOT,*,export=False):
    cart=a.build(a.parent())
    check(r.sha(cart)==SHA and cart==(root/'test.sfc').read_bytes(),'Wrong cartridge')
    fields=cold(root)
    return dict(parent=PARENT,sha256=SHA,katarina=len(fields[0]),khalid=76480,town=town(root,cart),
                visible=[victory(root,fields),khalid(root,export)],actors=actors(root,export),
                frames=len(FIGHT)+len(a.q.q.f.STEPS)+len(m.CASES)*(m.HI-m.LO))


def gallery(data,root=ROOT):
    check(data['parent']==PARENT and data['sha256']==SHA and data['visible']==[138,138]and
          data['frames']==20930 and set(data['actors'])==set(m.CASES),'Missing Azalea evidence')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · The Evil Ogre’s last words</title>
<style>{STYLE}section+section{{margin-top:1.3em}}.stages{{grid-template-columns:repeat(auto-fit,minmax(min(235px,100%),1fr))}}</style>
<main><small>ROMANCING SAGA 3 / AZALEA / PRIVATE EMULATOR TRIAL</small>
<h1>The Evil Ogre’s last words</h1>
<nav><a href="#timing">Text timing</a><a href="#names">Live names</a><a href="#checks">Replay checks</a>
<a href="../../orchid/final/index.html">Attack announcements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>The Evil Ogre names the character who landed the final blow. On both recorded journeys Mikhail finishes the fight, so the window reads “Mikhail is way too strong...” The English comes from the Steam battle text.</p>
<aside>Two wins from power-on · 138 frames of dialogue in each · No change in the victory frame</aside>''']
    def pair(old,new,label):
        out.append('<section>'+pic(root,old,'Before · Orchid · '+label)+pic(root,new,'After · Azalea · '+label)+'</section>')
    pair(root/'route/control/t29715.png',root/'route/trial/t29715.png','Katarina’s route')
    pair(root/'khalid-old.png',root/'khalid-new.png','Khalid’s route')
    out.append('''<h2 id="timing">How the text appears</h2>
<p>The game writes the name first, waits about one second, then reveals the second line in ten steps. The completed message stays up for 65 frames on these recordings.</p><section class="stages">''')
    for n,label in [(29642,'Name appears'),(29655,'Pause after the name'),(29709,'Second line'),(29715,'Complete reply')]:
        out.append(pic(root,root/'route/trial'/f't{n}.png',f'{label} · {n:,}'))
    out.append('''</section><h2 id="names">When someone else finishes the fight</h2>
<p>These are assisted Snes9x tests. We changed the last attacker or the saved name in working memory at the same checkpoint. Both versions of Katarina below are pixel-identical once the text is complete.</p>''')
    for row in [(('katarina','Default name · Katarina'),('typed','Typed name · Katarina')),
                (('khalid','Another attacker · Khalid'),('mixed','Custom name · Luna')),
                (('short','One letter · I'),('wide','Eight letters · WWWWWWWW'))]:
        out.append('<section>')
        for key,label in row:
            out.append(pic(root,root/'actors'/key/'trial/preview.png',label))
        out.append('</section>')
    out.append('''<h2 id="checks">What the replays cover</h2>
<p>20,930 paired video frames cover the two battles and seven assisted tests. The checks follow each letter, its outline, both borders and the return to gameplay. No pictures outside the message changed.</p>
<p>The two campaigns agree on party data, random-number readings and event positions. Emulator snapshots can differ internally. The earlier Pidona walk still matches. Console testing remains open.</p>
<nav><a href="results.json">Measurements</a><a href="../../../docs/azalea.md">Test notes</a>
<a href="../../nutmeg-ogre/index.html">Separate enemy panel trials</a></nav></main></html>''')
    return ''.join(out)


if __name__=='__main__':
    results=verify(export=True)
    (ROOT/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    (ROOT/'index.html').write_text(gallery(results))
