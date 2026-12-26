"""Verify the rescue's saved caller, five name holds and subsequent town walks."""
from itertools import groupby
import json
from . import iris as i, throne_return as ret, grant_check, latin
from .fennel_preview import STYLE,pic
from .remaster import check

ROOT,SHA,PARENT,t,p=i.FINAL,i.SHA,i.PARENT,i.t,i.prior
RESCUE='c249f29fc72d130a28bca16d44e63952228b496292b9670f8cf9e263bcc8905b'
SHOTS=t.LONG_SHOTS[2:8]


def lettering(path,index):
    names=tuple(ret.NAMES[k][0]+','for k in ret.SLOTS[:-1])+('and Sarah.',)
    lines=(*ret.OPEN,*names,*ret.CLOSE)
    visible=lines[:4+index+(index==6)][-4:]
    expected={(16+x,63+y+16*j)for j,line in enumerate(visible)for x,y in latin.compose(line,ret.a.batch.FONT)[0]}
    seen={(n%256,n//256)for n,b in enumerate(grant_check.foreground(path))if b}
    check(seen==expected,'Incorrect name pixels '+str(path))
    return len(seen)


def holds(rows,off,trial):
    section=rows[off+12000:off+12295]
    starts=[int(v[0])-off for v in section if v[5]=='7ED56D']
    check(starts==[12035,12079,12123,12167,12211]+([]if trial else[12215]),'Unexpected name lookup')
    for tick,slot in zip(starts,ret.SLOTS):
        size=len(bytes.fromhex(ret.NAMES[slot][1]))
        seq=rows[tick+off:tick+off+size+1]
        check(all(v[5:9]==[f'{0x7ed56d+j:06X}',f'{0xd56d+size:04X}','1','2']
                  for j,v in enumerate(seq)),'Wrong nested reader')
    waits=[(key,int(g[0][0])-off,len(g))for key,group in groupby(section,lambda v:v[5])if len(g:=list(group))>4]
    end=12277 if trial else 12281
    check(waits==[('5552F4',12014,17),('5552FA',12042,36),('5552FF',12086,36),('555304',12130,36),
                  ('555309',12173,36),('555317',end-60,36),('55537E',end,12295-end)],'Changed speech holds')


def route(path):
    plain=path=='ordinary'
    if plain:
        tape,shots,samples,off=i.ordinary(),t.LONG_SHOTS,t.LONG_SAMPLES,0
        dirs=[ROOT/side/path for side in ('control','trial')]
    else:
        tape,shots,samples,off=t.carry(path)
        dirs=[p.ROOT/'long/trial'/path,ROOT/path]
    pair=[]
    for trial,(d,digest)in enumerate(zip(dirs,[PARENT,SHA])):
        rows,ram=p.read(d,digest,tape,shots,samples,0,not plain,not plain)
        if plain:
            check(i.r.sha((d/'s11824.bin').read_bytes())==RESCUE,'Wrong rescue checkpoint')
        flag=0 if plain else p.SLOTS[t.BED[path][1]]
        p.gear(ram[11821+off],'hidden',flag)
        p.gear(ram[11822+off],'taken',flag)
        p.gear(ram[11824+off],'taken',240)
        check(ram[12050+off][0xd51b:0xd527]==bytes.fromhex('590b96d35396d3f852556f5b'),'Wrong second caller')
        holds(rows,off,trial)
        pair.append(rows)
    old,new=pair
    # The stock second Sarah lookup and its four ticks disappear. Both
    # versions are waiting at the same manual pause on the recorded tap.
    stop=20036+off if path=='left'else len(tape)
    for n in range(stop):
        a,b=old[n],new[n]
        if 12214<=n-off<=12280:
            check(a[:5]+a[7:8]+a[9:13]+a[14:]==b[:5]+b[7:8]+b[9:13]+b[14:],'Different speech result')
        else:
            check(a[:13]==b[:13],'Different route at '+str(n))
    check(old[-1][:13]==new[-1][:13] and new[-1][1:5]==
          (['882','006','208','168']if plain else['B3B','05F','328','256']),'Different ending')
    def events(rows):
        return [k for k,g in groupby(v[1]for v in rows)]
    check(events(old)==events(new)and events(new).count('8BE')==3,'Different town sequence')
    if plain:
        check(new[19651][1]=='8BE'and old[19651][1]=='8BE','Missed Tatyana')
    for n in (*shots,len(tape)):
        if n-off not in SHOTS and (path!='left'or n-off<19651):
            a,b=[(d/f't{n}.png').read_bytes()for d in dirs]
            check(a==b,'Different surrounding screen')
    pixels=[lettering(dirs[1]/f't{n+off}.png',j)for j,n in enumerate(SHOTS,1)]
    return dict(path=path,frames=len(new),firstContact=[next(int(v[0])for v in rows if v[1]=='8BE')for rows in pair],
                pixels=pixels,finalParty=new[-1][12])


def direct():
    check(i.r.sha((ROOT/'s71902.bin').read_bytes())==i.STATE,'Wrong direct caller')
    info=ret.compile_event(ret.SOURCE.read_bytes())
    edits=[]
    for tag,digest in [('control',PARENT),('trial',SHA)]:
        folder=ROOT/tag
        d=folder/'khalid'
        rows=[v.split()for v in (d/'field.tsv').read_text().splitlines()]
        check((d/'sha256.txt').read_text().strip()==digest and len(rows)==4578 and
              rows[0][1:9]==['B59','04F','104','128','555200','5B6F','1','0']and
              rows[-1][1]=='B69','Wrong Khalid route')
        check([int(v[0])for v in rows if v[5]=='7ED56D'and int(v[0])<72570]==
              [72235,72279,72323,72367,72411]and all(v[8]=='1'for v in rows
              if v[5]=='7ED56D'and int(v[0])<72570),'Wrong direct reader')
        for j,stamp in enumerate(ret.STAMPS):
            lettering(d/f't{stamp}.png',j)
        edits.append(ret.verify_edits(folder,info,candidate=digest))
    check(edits[0]==edits[1],'Different edited names')
    for name in ('khalid',*edits[0]):
        def files(tag):
            return {f.name:f.read_bytes()for f in (ROOT/tag/name).iterdir()if f.name not in ('sha256.txt','log')}
        check(files('control')==files('trial'),'Different direct replay '+name)
    return edits[1]


def verify():
    cart=i.build(i.parent())
    check(i.r.sha(cart)==SHA and cart==(ROOT/'test.sfc').read_bytes(),'Wrong Iris image')
    return dict(parent=PARENT,sha256=SHA,edits=direct(),walks=[route(path)for path in ('ordinary','left','right')])


def gallery(data):
    walks=data['walks']
    check(data['sha256']==SHA and len(walks)==3 and len(data['edits'])==9,'Missing speech recordings')
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · The five heroes</title>
<style>{STYLE}nav{{margin:1em 0}}</style><main>
<small>ROMANCING SAGA 3 / IRIS / PRIVATE EMULATOR TRIAL</small>
<h1>Five names in Mikhail’s victory speech</h1>
<nav><a href="#roll">The full speech</a><a href="#routes">Later encounters</a>
<a href="#live">Edited names</a><a href="results.json">Measurements</a>
<a href="../../poppy-gear/final/index.html">Hiding the gear</a></nav>
<p>Katarina’s rescue calls the speech from inside another event. The game was looking up the rescue address when it needed the speech address. That left Japanese names inside the English lines and a stray “h.” after Sarah. Iris uses the same Bold lettering already seen on Khalid’s route.</p>''']
    def pair(n,caption):
        out.append('<section>')
        for side,label in [('control','Before'),('trial','After')]:
            out.append(pic(ROOT,ROOT/side/'ordinary'/f't{n}.png',label+' · '+caption))
        out.append('</section>')
    pair(12245,'The last four names')
    out.append('''<aside>The final line starts in the same column as the other names. Five pixels separate “and” from “Sarah.”</aside>
<h2 id="roll">From Khalid to Sarah</h2>
<p>The game holds each name for 36 frames. It used to read Sarah twice. Skipping the extra lookup brings the final hold and the next pause forward by four frames. The same button press advances the speech.</p>''')
    for n,caption in zip(SHOTS,('Khalid','Thomas','Julian','Ellen','Sarah','The closing lines')):
        if n!=12245:
            pair(n,caption)
    out.append(f'''<h2 id="routes">Through Myules and on to Pidona</h2>
<p>Three paired walks from power-on cover {sum(x['frames']for x in walks):,} frames per build. The original walk meets Tatyana at frame 19,651 and reaches Pidona with the same inputs. All 18 speech captures match the expected English pixels.</p>''')
    pair(19651,'First contact in Myules')
    pair(34700,'Pidona')
    out.append('''<p>Both cabinet walks restore the same equipment. On the right, Tatyana arrives at the same time in both versions. On the left, first contact moves from frame 20,583 to 20,945. The same events play and both versions finish with the same party, inventory, flags and position.</p>
<h2 id="live">Khalid’s route and edited names</h2>
<p>The direct speech already worked. Those captures and nine assisted name edits match the earlier build exactly. The edited examples use a checkpoint and temporary player data.</p>''')
    for a,b in [('edit4-Luna','edit3-Tim'),('edit0-Jo','edit1-I'),('edit2-I','edit2-WWWWWWWW')]:
        out.append('<section>')
        for folder in (a,b):
            slot=int(folder[4])
            out.append(pic(ROOT,ROOT/'trial'/folder/f'speech{ret.SLOTS.index(slot)+1}.png',
                           ret.NAMES[slot][0]+' entered as '+folder.split('-')[1]))
        out.append('</section>')
    out.append('<p><a href="../../../docs/iris.md">Test notes</a> · <a href="../../cumin/progress.html">Overall progress</a></p></main></html>')
    return ''.join(out)


def report():
    data=verify()
    (ROOT/'index.html').write_text(gallery(data))
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')


if __name__=='__main__':
    report()
