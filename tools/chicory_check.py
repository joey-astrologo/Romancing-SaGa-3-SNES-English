"""Power-on, name, side-branch, treasury and return checks for the palace."""
from itertools import groupby
import json
from . import chicory_assist as assist,carob_check as k
from .fennel_preview import STYLE,pic
from .remaster import check

c=assist.c
t=c.run
ROOT,SHA,PARENT=t.FINAL,t.SHA,t.PARENT
FIELDS={'yes':('da9b713d4ec7ad27e4e406b984f7818db484861cc384f083ce5dfe02a9417c5f','31288a43e81deaaddd1d5324de72da1f996a852ad9976e5c49bcd41d04346054'),
        'later':('52402fba7a05b77af7be8ab7806b8f396c0e79e854d0ad3c85b50cc1bcd9b2ab','f81d2e2434d7eab61fa0ec407ecf47a22b34ce7d4ebf30b524fc0db5ab02587b'),
        'no':('4e71bfd2194b1557e1217d58847476064f952e1eed3c18c67275989b000c119c','77d745ede49bef8195e9c52490bd2aa4239d76398ec151c86af37e17b0157272')}
RETURNS={'yes':134702,'later':135002,'no':135132,'B60':82877,'B61':82940}
REDS={(255,198,197),(255,222,222),(255,149,148),(255,174,172)}


def plan(mode,name):
    hero=mode in t.ROUTES
    mikhail=mode.startswith('B60')
    def page(n,i=0):
        actor=c.ACTORS.get(n)
        edited=(actor==0 and hero or actor==6 and mode=='B61')and name not in ('stock','typed')
        word=name if edited else c.NAMES.get(actor,'')
        return tuple(line.replace('@',word)for line in c.PAGES[n][i])
    bottom=(64,135)if hero else (48,111)if mikhail else (64,143)
    top=(16,47)if hero else (16,15)if mikhail else (16,39)
    lady=(40,63)if hero else (32,111)if mikhail else (32,39)
    greet=page(73007)
    why=(*greet,*page(73013))
    invitation=page(72953,1)
    rec=page(72972)
    close=(*rec,*page(72972,1))
    pairs=[[(bottom,greet)],[(top,page(72953)),(bottom,greet)],[(top,invitation),(bottom,greet)],
           [(top,invitation),(bottom,why)],[(top,(*invitation[2:],*rec)),(bottom,why)],[(top,close),(bottom,why)]]
    if hero:
        result={133215:[((96,119),page(72155))]}
        result.update(zip((133820,133970,134120,134270,134360,134420),pairs))
        result[134580]=[(top,close),(bottom,(*page(72188),*page(72190)),int(mode!='yes'))]
        if mode!='yes':
            result[134730]=[(lady,page(72841))]
            result[134880]=[(lady,page(72841)),(bottom,(*page(72206),*page(72208)),int(mode=='no'))]
    else:
        result=dict(zip((80600,80900,81200,81500,81670,81800),pairs))
        result[82100]=[(top,close),(bottom,page(73022))]
        result[82400]=[(lady,page(72841))]
        result[82700]=[(bottom,('', '          Understood.'))]
        if not mikhail:
            result[82700].append((lady,page(72841)))
    return result


def ink(im,position,lines,selected=None):
    x,y=position
    width,height=(224,64)if x==16 else(144,48)
    pixels=im.crop((x,y,x+width,y+height))
    seen={(i%width,i//width):p in REDS for i,p in enumerate(pixels.getdata())if p in REDS or p==(255,255,255)}
    expected={(u,v+16*i):selected==i for i,line in enumerate(lines)if line
              for u,v in k.previous.latin.compose(line,c.s.a.batch.FONT)[0]}
    check(seen==expected,'Different lettering '+str((position,lines,len(seen),len(expected),list(seen.items()^expected.items())[:2])))
    return x,y,x+width,y+height


def screens(a,b,mode,name,end):
    count=0
    deltas=[]
    for tick,entries in plan(mode,name).items():
        trial=k.v.pixels(b/f't{tick}.png')
        diff=None
        if tick not in (134360,81670):
            diff=k.ImageChops.difference(k.v.pixels(a/f't{tick}.png'),trial)
        for entry in entries:
            box=ink(trial,*entry)
            if diff is not None:
                diff.paste((0,0,0),box)
            count+=1
        if diff is not None and diff.getbbox():
            changed=[(i%256,i//256)for i,p in enumerate(diff.getdata())if p!=(0,0,0)]
            offset=72 if mode.startswith('B60')else 0
            check(all(3<=y-offset<15 and (56<=x<65 or 192<=x<201)for x,y in changed),'Changed scene '+str(tick))
            deltas.append([tick,len(changed)])
    check((a/f't{end}.png').read_bytes()==(b/f't{end}.png').read_bytes(),'Different end screen')
    return count,deltas


def evidence(folder,tape,lo,points,trial,field=None):
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==(SHA if trial else PARENT)and
          meta['core']=='Snes9x'and meta['frames']==len(tape)-lo and
          meta['captures']=={str(n-lo):f't{n}'for n in (*points,len(tape))}and
          set(folder.glob('*.png'))=={folder/f't{n}.png'for n in (*points,len(tape))}and
          folder.with_suffix('.keys').read_bytes()==tape,'Wrong recording')
    data=(folder/'field.tsv').read_bytes()
    if field:
        check(c.r.sha(data)==field,'Changed full recording')
    lines=data.splitlines()
    check(len(lines)==len(tape)-lo,'Short recording')
    start=lo or t.START
    rows=[x.decode().split()for x in lines[start-lo:]]
    check(all(len(row)==15 and int(row[0])==tick and int(row[14])==tape[tick]for tick,row in enumerate(rows,start)),
          'Wrong controller trace')
    return rows,c.r.sha(b'\n'.join(lines[:start-lo]))


def gameplay(old,new,mode):
    check(len(old)==len(new),'Different lengths')
    extra=134375 if mode in t.ROUTES else 81699
    delta=3 if mode in t.ROUTES else 5
    for x,y in zip(old,new):
        tick=int(x[0])
        check(x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],'Gameplay changed at '+x[0])
        if x[8]!=y[8]:
            check(int(x[8])==int(y[8])+1 and x[1]in ('B5A','B6E','B6F','B68')and x[5].startswith('7E'),
                  'Unexpected stack depth at '+x[0])
        check((x[14]=='255'and y[14]=='8')if extra<=tick<extra+delta else x[14]==y[14],'Unexpected inputs')
    outcome='B60'if mode.startswith('B60')else mode
    expected={'yes':'B5A B71 B6E B72 B6F B5B','later':'B5A B71 B6E B72 B6F B68 B5B',
              'no':'B5A B71 B6E B72 B6F B68','B60':'B71 B6E B72 B6F B73 B68','B61':'B71 B6E B72 B6F B73 B68'}
    begin=132650 if mode in t.ROUTES else 80497
    tail=new[begin-int(new[0][0]):]
    check([v for v,g in groupby(row[1]for row in tail)]==expected[outcome].split(),'Wrong event sequence')
    check(all(int(row[7])==int(int(row[0])<RETURNS[outcome])for row in tail),'Late return')
    target={'yes':['051','104','296'],'later':['051','104','296'],'no':['04B','248','152'],
            'B60':['04F','136','120'],'B61':['056','104','296']}
    check(new[-1][2:5]==target[outcome]and new[-1][8]=='0','Wrong exit position')
    return RETURNS[outcome]


def waits(rows,mode,info):
    table=info['waits']
    shared=[*table[0xb71],*table[0xb6e],*table[0xb72],*table[0xb6f]]
    if mode in t.ROUTES:
        presses=[133227,133850,134000,134150,134300,134375,134450,134600,134750,134900]
        first,yes,no=table[0xb5a]
        expect=[first,*shared,yes]
        if mode!='yes':
            expect.extend([*table[0xb68],no])
        else:
            presses=presses[:-2]
    else:
        presses=[80649,80949,81249,81549,81699,81849,82149,82449,82749]
        expect=[*shared,*table[0xb73],*table[0xb68],*table[0xb61 if mode=='B61'else 0xb60]]
    check(len(expect)==len(presses),'Wrong number of pauses')
    for tick,pc in zip(presses,expect):
        i=tick-int(rows[0][0])
        check(rows[i-10][5]==rows[i][5]==rows[i+1][5]==f'{pc:06X}'!=rows[i+2][5],
              'Wrong pause at '+str(tick))


def snapshots(a,b,old,rows,mode,name):
    initial=int(rows[0][0])
    def memory(d,tick):
        return (d/f'w{tick}.bin').read_bytes()
    common={int(rows[-1][0])}
    if initial==t.START:
        common.update([t.START,134600])
        if mode!='yes':
            common.add(134900)
    if mode.startswith('B60'):
        common.update([82840,82841])
    for folder,trial in ((a,False),(b,True)):
        required=common.union(plan(mode,name))
        if not trial:
            required.difference_update([134360,81670])
        check(set(folder.glob('w*.bin'))=={folder/f'w{n}.bin'for n in required},'Missing or extra snapshots')
        for tick in required:
            ram=memory(folder,tick)
            row=(rows if trial else old)[tick-initial]
            check(len(ram)==131072 and c.r.sha(ram)==row[13]and c.r.sha(ram[0xf000:0xf500])==row[12],
                  'Party snapshot changed')
            if mode in t.ROUTES:
                check(ram[0xf300:0xf308]==assist.encoded(0,name),'Wrong Julian name')
            if mode=='B61'and tick>=80496:
                check(ram[0xf000]==6 and ram[0xf300:0xf308]==assist.encoded(6,name),'Wrong Monika name')
    flags=memory(b,int(rows[-1][0]))[0xf482:0xf488].hex()
    check(flags=={'yes':'c00000000000','later':'c00000000000','no':'c11110000000',
                  'B61':'200000f00000'}.get(mode,'200000000000'),'Unexpected palace flags')
    return flags


def treasury(a,b,rows,name,nested):
    start=65535 if name=='carry'else 0
    for folder,pc in ((a,0xfcd41d),(b,0x53cd50)):
        for tick,amount in ((82840,start),(82841,start+1000000)):
            ram=(folder/f'w{tick}.bin').read_bytes()
            check(int.from_bytes(ram[0xef01:0xef05],'little')==1000000 and
                  int.from_bytes(ram[0xf31c:0xf320],'little')==amount and
                  int.from_bytes(ram[0x78:0x7b],'little')==pc+2*(tick-82840)and ram[0x77]==int(nested),
                  'Changed treasury command')
            if nested:
                check(ram[0xd51d:0xd522]==c.h('280efb280e'),'Lost return address')
    if nested:
        check(rows[-1][5:9]==['530E28','0E28','0','0'],'Changed end of nested script')
    return [start,start+1000000]


def visit(info,role,name='stock',cold=False):
    mode='no'if role=='julian'else role
    pair=[]
    for trial,d in enumerate(('control','trial')):
        if cold:
            folder=ROOT/d/role
            tape,points,lo=t.tape(role,bool(trial)),t.points(role,bool(trial)),0
        else:
            folder=assist.ROOT/role/d/name
            lo,_,tape,points=assist.case(role,bool(trial))
        rows,prefix=evidence(folder,tape,lo,points,trial,FIELDS[role][trial]if cold else None)
        pair.append((folder,rows,prefix))
    (a,old,x),(b,new,y)=pair
    check(x==y,'Different approach')
    if role=='B60-nested':
        check(old[-1][5:9]==['FC0E28','0E28','0','0'],'Changed nested control')
    end=gameplay(old,new,mode)
    waits(new,mode,info)
    flags=snapshots(a,b,old,new,mode,name)
    total=treasury(a,b,new,name,role=='B60-nested')if role.startswith('B60')else None
    count,bg=screens(a,b,mode,name,len(tape))
    return dict(role=role,name=name,returned=end,flags=flags,treasury=total,frames=len(tape)-lo,windows=count,
                pictures=2*len(points)+1,background=bg)


def verify():
    base=t.parent()
    check(c.r.sha(c.build(base))==SHA==c.r.sha((ROOT/'test.sfc').read_bytes()),'Wrong Chicory')
    info=c.event(base)
    k.selectors(info,t.prev.ROOT,PARENT,ROOT,SHA,c.NATIVE,186)
    cold=[visit(info,mode,cold=True)for mode in t.ROUTES]
    extra=[visit(info,role,name)for role,name in assist.cases()]
    for role,points in [('julian',(133215,134730)),('B61',(81200,81670,81800))]:
        for n in points:
            a,b=[(assist.ROOT/role/'trial'/name/f't{n}.png').read_bytes()for name in ('stock','typed')]
            check(a==b,'Typed name differs from default')
    return dict(parent=PARENT,sha256=SHA,records=list(c.PAGES),cold=cold,assisted=extra,
                frames=sum(x['frames']for x in cold),extra=sum(x['frames']for x in extra),
                windows=sum(x['windows']for x in cold+extra),pictures=sum(x['pictures']for x in cold+extra))


def gallery(data):
    check(data['parent']==PARENT and data['sha256']==SHA and len(data['assisted'])==16,'Unverified palace')
    body=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · The Princess Guard</title>
<style>{STYLE}nav{{margin:1em 0}} h2{{scroll-margin-top:1em}}</style>
<main><small>ROMANCING SAGA 3 / CHICORY / PRIVATE EMULATOR TRIAL</small>
<h1>Will Julian join the Princess Guard?</h1>
<nav><a href="#offer">The offer</a><a href="#choices">Three outcomes</a>
<a href="#names">Custom names</a><a href="#others">Mikhail and Monika</a>
<a href="results.json">Measurements</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<p>Julian can agree at once, reconsider when Monika asks, or turn her down. Each route starts from power-on with a fresh save area. Both acceptances lead to the same room. Declining twice sends Julian back to Loanne.</p>
<aside>{data['frames']:,} frames per build from power-on · {data['extra']:,} more in 16 checkpoint comparisons<br>
{data['pictures']} screenshots · {data['windows']} English windows checked · 13 Steam entries across nine scripts</aside>
<h2 id="offer">The offer</h2>
<p>Each pair starts with Savory. Chicory adds the English text. Select any picture to open the original frame.</p>''']
    def pair(mode,tick,label,assisted=False):
        body.append('<section>')
        for d,tag in [('control','Savory'),('trial','Chicory')]:
            folder=assist.ROOT/mode/d/'stock'if assisted else ROOT/d/mode
            body.append(pic(ROOT,folder/f't{tick}.png',tag+' · '+label))
        body.append('</section>')
    for tick,label in [(133215,'At the door'),(133820,'Julian greets Mikhail'),(133970,'Mikhail welcomes Julian'),
                       (134120,'The new Princess Guard'),(134270,'Julian asks why')]:
        pair('yes',tick,label)
    body.append('''<p>Steam gives Mikhail a pause after he names the two people who recommended Julian. Pressing A once more advances to the rest of his reply. The old invitation scrolls out of the top two rows.</p><section>''')
    for n,label in [(134360,'Chicory · Before the extra press'),(134420,'Chicory · After the extra press')]:
        body.append(pic(ROOT,ROOT/f'trial/no/t{n}.png',label))
    body.append('''</section><h2 id="choices">Three outcomes</h2>''')
    for result,title,desc in zip(data['cold'],['My pleasure.','You can rely on me.', 'I’m sorry.'],
            ['Julian accepts immediately.', 'He declines and then agrees when Monika asks.', 'He declines twice.']):
        mode=result['role']
        body.append(f"<h3>{title}</h3><p>{desc} Both builds return control at frame {result['returned']:,}.</p>")
        if mode!='no':
            pair(mode,134580,'First choice')
        if mode=='later':
            pair(mode,134730,'Monika asks Julian')
        if mode!='yes':
            pair(mode,134880,'Second choice')
        pair(mode,135253,'Loanne'if mode=='no'else 'Inside the palace')
    body.append('''<h2 id="names">Custom names</h2>
<p>These checks set the name in memory at a checkpoint. The default and manually spelled versions produced identical pictures at both of Julian’s greetings and in Mikhail’s invitation and recommendation to Monika.</p>''')
    for role,tick,names in [('julian',133215,assist.NAMES),('julian',134730,('I','WWWWWWWW')),
                            ('B61',81200,('stock','typed','I','WWWWWWWW')),('B61',81800,('Luna','WWWWWWWW'))]:
        body.append('<section>')
        for name in names:
            who='Julian'if role=='julian'else 'Monika'
            label={'stock':'Default '+who,'typed':'Typed '+who}.get(name,name)
            body.append(pic(ROOT,assist.ROOT/role/'trial'/name/f't{tick}.png',label))
        body.append('</section>')
    body.append('''<h2 id="others">Mikhail and Monika</h2>
<p>Two other versions of the scene use the same conversation. These runs select the branch through a temporary flag after the throne fight. Monika’s runs also set the leader and her name. They test the conversation from a checkpoint. The full journeys to this point remain to be played.</p>''')
    for mode,title in [('B60','Mikhail'),('B61','Monika')]:
        body.append(f'<h3>{title}</h3>')
        for tick,label in [(81200,'Invitation'),(82100,'Julian hesitates'),(82400,'Monika replies'),(82700,'Understood.'),(83600,'After the interview')]:
            pair(mode,tick,label,True)
    body.append('''<aside>On Mikhail’s route the treasury rose from 0 to 1,000,000 and from 65,535 to 1,065,535 on both builds. The nested return preserved its saved address. The inactive text cursor retained a different bank after the script ended. All 19 pairs finished with identical screens.</aside>
<p><a href="../../../docs/chicory.md">Test notes and limitations</a> · <a href="#offer">Back to the offer</a></p></main></html>''')
    return ''.join(body)


def report():
    data=verify()
    html=gallery(data)
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(html)


if __name__=='__main__':
    report()
