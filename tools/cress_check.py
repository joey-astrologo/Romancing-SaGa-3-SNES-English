"""Check the two kitchen conversations and recheck both older name paths."""
from itertools import groupby
import json
from . import cress as c
from .fennel_preview import STYLE,pic
from .remaster import check

t=c.run
q=t.b.prior
ROOT,SHA,PARENT=t.FINAL,t.SHA,t.PARENT


def evidence(folder,cart,mode,actor,name,cold):
    tape,shots=t.route(mode)
    lo=0 if cold else t.START
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==cart and meta['core']=='Snes9x'and
          meta['frames']==len(tape)-lo and meta['captures']=={str(n-lo):f't{n}'for n in (*shots,len(tape))}
          and set(folder.glob('*.png'))=={folder/f't{n}.png'for n in (*shots,len(tape))}
          and folder.with_suffix('.keys').read_bytes()==tape,'Wrong kitchen recording')
    raw=(folder/'field.tsv').read_bytes().splitlines()
    check(len(raw)==len(tape)-lo,'Short kitchen recording')
    samples=[*shots,len(tape)-1]
    if cold:
        check(c.r.sha(b'\n'.join(raw[:t.START])+b'\n')==q.FIELDS[mode][1] and
              c.r.sha((folder/f's{t.START}.bin').read_bytes())==t.prior.STATES[mode],'Changed palace journey')
        samples.append(t.START)
    rows=[r.decode().split()for r in raw[t.START-lo:]]
    check(all(len(row)==15 and int(row[0])==i and int(row[14])==tape[i]for i,row in enumerate(rows,t.START)),
          'Unexpected kitchen input')
    check(set(folder.glob('w*.bin'))=={folder/f'w{i}.bin'for i in samples},'Missing kitchen snapshot')
    for i in samples:
        ram=(folder/f'w{i}.bin').read_bytes()
        row=rows[i-t.START]
        check(len(ram)==131072 and c.r.sha(ram)==row[13] and c.r.sha(ram[0xf000:0xf500])==row[12] and
              ram[0xf000]==actor and ram[0xf300:0xf308]==q.assist.encoded(actor,name) and
              ram[0xf482:0xf488]==bytes.fromhex('c00000000000'),'Kitchen party changed')
    return rows


def gameplay(old,new,mode):
    delay=300 if mode=='later'else 0
    steps=[(t.START,'B5B','051','0'),(135280+delay,'B5B','04C','0'),(135936+delay,'B5B','052','0'),
           (136234+delay,'44D','052','1'),(136426+delay,'44D','052','0'),
           (136697+delay,'448','052','1'),(136889+delay,'448','052','0')]
    check(len(old)==len(new) and [(int(next(g)[0]),*k)for k,g in groupby(new,lambda v:(v[1],v[2],v[7]))]==steps,
          'Changed kitchen route')
    for x,y in zip(old,new):
        check(x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],'Changed kitchen gameplay at '+x[0])
        check(y[8]=='0'and (x[8]=='0'or x[8]=='1'and x[1]=='448'and x[5].startswith('7E')),'Unexpected lookup')
        if y[7]=='1':
            check(y[3:5]==(['216','128']if y[1]=='44D'else['104','144']),'Different speaker position')
    for shot,limit in zip(t.route(mode)[1],('53CE87','53E6DE')):
        for tick in (shot,shot+38,shot+39):
            row=new[tick-t.START]
            check(row[5:8]==[limit,limit[2:],'1'],'Missing wait before closing kitchen text')
    return [steps[4][0],steps[6][0]]


def pictures(a,z,mode,actor,name):
    tape,shots=t.route(mode)
    word=c.NAMES[actor]if name=='stock'else name
    for tick,k,at in zip(shots,(0x44d,0x448),((96,31),(16,15))):
        before,after=[q.k.v.pixels(d/f't{tick}.png')for d in (a,z)]
        box=q.ink(after,at,[line.replace('@',word)for line in c.LINES[k]])
        diff=q.k.ImageChops.difference(before,after)
        diff.paste((0,0,0),box)
        check(not diff.getbbox(),'Kitchen background changed')
    check((a/f't{len(tape)}.png').read_bytes()==(z/f't{len(tape)}.png').read_bytes(),'Kitchen exit changed')


def visit(mode,actor=0,name='stock',cold=True):
    pair=[]
    for side,cart in [('control',PARENT),('trial',SHA)]:
        d=ROOT/side/mode if cold else ROOT/'names'/side/str(actor)/name
        pair.append((d,evidence(d,cart,mode,actor,name,cold)))
    (a,old),(z,new)=pair
    returned=gameplay(old,new,mode)
    pictures(a,z,mode,actor,name)
    return dict(mode=mode,actor=actor,name=name,frames=len(t.route(mode)[0])if cold else len(new),returned=returned)


def unchanged(before,after,original,trial=SHA):
    check((before/'sha256.txt').read_text().strip()==original and
          (after/'sha256.txt').read_text().strip()==trial,'Unexpected earlier image')
    check(before.with_suffix('.keys').read_bytes()==after.with_suffix('.keys').read_bytes(),'Changed earlier input')
    files=lambda d:{p.name for p in d.iterdir()if p.suffix in ('.bin','.png','.tsv','.json')}
    items=files(before)
    check('field.tsv'in items and 'core.json'in items and items==files(after),'Missing earlier recordings')
    for file in items:
        check((before/file).read_bytes()==(after/file).read_bytes(),'Changed earlier recording '+str(after/file))
    return len((after/'field.tsv').read_bytes().splitlines())


def earlier():
    results=[]
    for actor,names in t.prior.t.NAMES.items():
        for name in names:
            results.append(unchanged(t.prior.ROOT/'assisted/trial'/str(actor)/name,
                                     ROOT/'earlier/guards'/str(actor)/name,PARENT))
    for role,name in q.assist.cases():
        results.append(unchanged(q.assist.ROOT/role/'trial'/name,ROOT/'earlier/palace'/role/'trial'/name,q.SHA))
    return dict(runs=len(results),frames=sum(results))


def verify():
    base=t.parent()
    check(c.r.sha(c.build(base))==SHA==c.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Cress')
    q.k.selectors(c.event(base),t.prior.ROOT,PARENT,ROOT,SHA,c.NATIVE,39)
    cold=[visit(mode)for mode in t.ROUTES]
    extra=[visit('yes',i,name,False)for i,name in t.cases()]
    for actor,name in enumerate(c.NAMES):
        folder=ROOT/'names/trial'/str(actor)
        for n in t.route('yes')[1]:
            left,right=[q.k.v.pixels(folder/v/f't{n}.png')for v in ('stock',name)]
            diff=q.k.ImageChops.difference(left,right)
            check(not diff.getbbox(),'Different typed '+name+' '+str(diff.getbbox()))
    return dict(parent=PARENT,sha256=SHA,records=c.RECORDS,cold=cold,assisted=extra,earlier=earlier(),
                frames=sum(v['frames']for v in cold),extra=sum(v['frames']for v in extra))


def gallery(data):
    check(data['sha256']==SHA and len(data['cold'])==2 and len(data['assisted'])==64,'Incomplete kitchen report')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · The palace kitchen</title>
<style>{STYLE}nav{{margin:1em 0}} details{{padding:1em 0}} summary{{cursor:pointer;color:#95ded6}}</style>
<main><small>ROMANCING SAGA 3 / CRESS / PRIVATE EMULATOR TRIAL</small>
<h1>A little extra meat</h1>
<nav><a href="#yes">Kitchen visit</a><a href="#later">Second route</a>
<a href="#names">All eight protagonists</a><a href="#custom">Custom spellings</a>
<a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>After Julian joins the Princess Guard, he can head downstairs and speak to both kitchen staff. The cook uses the party leader’s current name. The English line keeps the name beside “plate,” with the period attached.</p>
<aside>{data['frames']:,} frames per build from power-on · 64 additional pairs from a checkpoint<br>
{data['extra']:,} checkpoint frames per build · {data['earlier']['runs']} previous dialogue checks repeated</aside>''']
    for row,title in zip(data['cold'],['Julian accepts at once','Julian accepts after Monika asks']):
        mode=row['mode']
        body.append(f'<h2 id="{mode}">{title}</h2>')
        tape,shots=t.route(mode)
        for tick,returned,heading in zip(shots,row['returned'],['Everyone has a preference','The cook makes an exception']):
            body.append(f'<h3>{heading}</h3><p>Both builds return control at frame {returned:,}.</p><section>')
            for side,tag in [('control','Borage'),('trial','Cress')]:
                body.append(pic(ROOT,ROOT/side/mode/f't{tick}.png',tag+' · '+heading))
            body.append('</section>')
    body.append('''<h2 id="names">Eight leaders</h2><p>Each pair shows a default name, then the same spelling entered as a custom name. The two English pictures match exactly for all eight. These checks set the leader and name at a checkpoint. Only Julian’s two routes above were played from power-on.</p>''')
    for i,n in enumerate(c.NAMES):
        d=ROOT/'names/trial'/str(i)
        body.append('<section>')
        for v,label in [('stock','Default '),(n,'Typed ')]:
            body.append(pic(ROOT,d/v/'t136845.png',label+n))
        body.append('</section>')
    body.append('''<h2 id="custom">Short, long and edited names</h2>
<p>Open a character to see all six other spellings. Select any screenshot for the full frame.</p>''')
    for i,n in enumerate(c.NAMES):
        body.append(f'<details{" open"if not i else ""}><summary>{n}</summary><section>')
        for v in t.NAMES[2:]:
            body.append(pic(ROOT,ROOT/'names/trial'/str(i)/v/'t136845.png',n+' · '+v))
        body.append('</section></details>')
    body.append('''<h2>Earlier conversations</h2><p>The name reader also handles previous dialogue. Replaying the <a href="../../borage-guards/paired/index.html#names">guards</a> and the <a href="../../chicory-palace/paired/index.html#names">Princess Guard interview</a> reproduced every recorded screenshot and memory snapshot.</p>
<p><a href="../../../docs/cress.md">Test notes</a> · <a href="#yes">Back to the kitchen</a></p></main></html>''')
    return ''.join(body)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
