"""Separate checks for Julian's actual doors and Mikhail's assisted script outcomes."""
from itertools import groupby
import json
from PIL import Image
from . import hibiscus_shadow as m, hibiscus_shadow_probe as cpu, hibiscus_military_check as ink
from . import lotan_check, quince_check, redbud
from .remaster import check

run,r,j,ROOT=m.run,m.r,m.j,m.PAIR
DORMANT=('walk-west','walk-east','away')
# (Tape, frame, Steam ID, page, left, top) at native display resolution.
SHOTS=(
    ('break',137265,52477,0,16,23),
    ('order',137510,52555,0,48,55),
    ('order',137845,52568,0,72,127),
    ('order',137959,52568,1,72,127),
    ('order',138230,52578,0,48,39),
    ('bune',137250,52657,0,16,95),
    ('bune',137555,52664,0,16,23),
    ('ryblov',137265,52603,0,16,95),
    ('ryblov',137540,52603,1,16,95),
    ('ryblov',137880,52612,0,16,23),
    ('ryblov',138510,52620,0,16,95),
    ('ryblov',139200,52626,0,16,23),
    ('ryblov',139530,52626,1,16,55),
    ('ryblov',139965,52626,2,16,23),
    ('both',140073,52626,2,16,23),
)


def frame(folder,tick):
    img=Image.open(folder/f't{tick}.png').convert('RGB')
    check(img.size==(256,224),'Wrong field geometry')
    return img


def pixels(root):
    widths={}
    for name,t,line,page,x,y in SHOTS:
        img=frame(root/name,t)
        values=[]
        for i,text in enumerate(m.PAGES[line][page]):
            words=ink.ink(text)
            width=max(u for u,_ in words)+1
            top=y+16*i
            ink.expect(img,(x,top,x+width+2,top+16),words)
            values.append(width)
        widths[f'{line}.{page+1}']=values
    for name,lines,x,y in [('break',(52481,52483),16,55),('order',(52536,52539),48,39)]:
        for active,tick in enumerate((137210,137290)):
            img=frame(root/(name+'-second'),tick)
            for i,line in enumerate(lines):
                text=m.PAGES[line][0][0]
                words=ink.ink(text)
                width=max(u for u,_ in words)+1
                box=(x,y+16*i,x+width+2,y+16*i+16)
                got={(k%(width+2),k//(width+2)):v for k,v in enumerate(img.crop(box).getdata())
                     if v[0]==255 and abs(v[1]-v[2])<=3}
                check(got.keys()==words and len(set(got.values()))==1 and
                      (next(iter(got.values()))!=(255,255,255))==(i==active),'Wrong button '+str(line))
                widths[f'{line}.1']=[width]
    check(len(widths)==sum(len(pages)for pages in m.PAGES.values()),'Unseen page')
    return widths


def trace(folder,digest,tape,shots):
    check((folder/'sha256.txt').read_text().strip()==digest and folder.with_suffix('.keys').read_bytes()==tape,
          'Wrong tape or ROM')
    core=json.loads((folder/'core.json').read_text())
    check(core['core']=='Snes9x'and core['frames']==len(tape)-run.START and
          core['captures']=={str(i-run.START):f't{i}'for i in [*shots,len(tape)]},'Wrong capture list')
    rows=[s.split()for s in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==len(tape)-run.START and
          all(len(v)==15 and int(v[0])==t and int(v[14])==tape[t]for t,v in enumerate(rows,run.START)),'Bad trace')
    ram={}
    for tick in [run.START,*shots,len(tape)-1]:
        data=(folder/f'w{tick}.bin').read_bytes()
        check(len(data)==0x20000 and rows[tick-run.START][12:14]==[r.sha(data[0xf000:0xf500]),r.sha(data)],
              'Incorrect RAM sample')
        ram[tick]=data
    for tick in [*shots,len(tape)]:
        frame(folder,tick)
    return rows,ram


def joined(root,cart,digest,*,reference=ROOT,sarah=False):
    check(r.sha(cart)==digest,'Wrong combined image')
    info=m.event(j.read())
    for at,raw in info['edits']:
        if sarah and at==m.CODE:
            from . import primula_names
            check(info['fallback']==at+len(raw)-4==0x6b0a87 and raw[-4:]==m.h('5c8c1cc0'),
                  'Changed bedroom continuation')
            primula_names.check_installed(cart)
            raw=raw[:-4]+m.h('5c000b6b')
        check(cart[at:at+len(raw)]==raw,'Different bedroom edit '+hex(at))
    samples=images=visits=0
    for name,_,tape,shots in run.plans(True):
        old,new=[path/'trial'/name for path in (reference,root)]
        trace(old,m.SHA,tape,shots)
        trace(new,digest,tape,shots)
        for f in ['core.json','field.tsv',*[f't{tick}.png'for tick in [*shots,len(tape)]]]:
            check((old/f).read_bytes()==(new/f).read_bytes(),'Changed bedroom visit '+name+' '+f)
        samples+=len(tape)-run.START
        images+=len(shots)+1
        visits+=1
    return dict(visits=visits,samples=samples,screens=images,widths=pixels(root/'trial'))


def routing(root,image,info):
    origin=j.FINAL/'safety/routing/selector'
    want=(origin/'lookups.tsv').read_text().splitlines()
    check((origin/'sha256.txt').read_text().strip()==m.PARENT and
          (root/'selector/sha256.txt').read_text().strip()==m.SHA,'Wrong selector cartridges')
    for n,(lo,hi)in info['events'].items():
        want[n]=f'{n:03X}\t4D\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    got=(root/'selector/lookups.tsv').read_text().splitlines()
    check(want==got,'Wrong selector response')
    lotan_check.selector(got)
    marks=redbud.verify_markers(image,[*j.fields(),info])
    return dict(bank=quince_check.probes(root/'bank',m.SHA,marks,kitchen=True),
                guards=cpu.verify(root/'guard',image),selectors=len(got))


def window(name,tick):
    if name.startswith('break') or (name=='bune'and tick==137555):
        return [(4,19,252,91)]
    if name.startswith('order'):
        if tick<=137510:
            return [(48,39,192,87)]
        return [(72,127,216,175)]+([(36,19,204,88)]if tick==138230 else[])
    if (name=='bune' or tick in (137265,138510)):
        return [(4,91,252,163)]
    return [(4,19,252,91)]


def periods(rows):
    result={}
    for key,group in groupby(rows,key=lambda v:v[5]):
        segment=list(group)
        if len(segment)>10:
            result[key]=[int(segment[0][0]),int(segment[-1][0])]
    return result


def visit(root,info,prior,current):
    from PIL import ImageChops
    name,case,oldkeys,oldshots=prior
    _,_,keys,shots=current
    left,right=root/'control'/name,root/'trial'/name
    a,ram=trace(left,m.PARENT,oldkeys,oldshots)
    b,other=trace(right,m.SHA,keys,shots)
    check(len(a)==len(b)and [i for i,(s,t)in enumerate(zip(oldkeys,keys))if s!=t]==
          ([137885,137886,137887]if name=='order'else[]),'Unexpected press')
    native=name in DORMANT
    if native:
        check(a==b,'Dormant WRAM difference '+name)
    doors={**info['events'],**info['redirected']}
    for x,y in zip(a,b):
        check(x[:5]+x[7:13]==y[:5]+y[7:13],'Changed game outcome '+name+' '+x[0])
        if x[5:7]!=y[5:7]:
            lo,hi=doors[int(x[1],16)]
            check(lo<=int(y[5],16)<=hi and int(y[6],16)==hi&65535,'Unexpected resume '+name)
        else:
            check(x==y,'Early WRAM change '+name)
    for tick in ram:
        check(ram[tick][0xf000:0xfb00]==other[tick][0xf000:0xfb00],'Changed party or flags')
    for tick in [*oldshots,len(keys)]:
        delta=ImageChops.difference(frame(left,tick),frame(right,tick))
        if not native and tick!=len(keys):
            for box in window(name,tick):
                delta.paste((0,0,0),box)
        check(delta.getbbox()is None,'Changed surrounding pixels '+name+' '+str(tick))
    initial=other[run.START]
    expected=bytearray((root/'trial/walk-west'/f'w{run.START}.bin').read_bytes()[0xf000:0xfb00])
    if case!='stock':
        expected[0x484]=12
        for p,value in run.SETTINGS[case].items():
            expected[p-0xf000]=value
    check(initial[0xf000:0xfb00]==expected and initial[0xf000]==0,'Wrong assisted controls')
    final=other[len(keys)-1]
    changes={p:final[p]for p in range(0xf000,0xf500)if initial[p]!=final[p] and not 0xf30a<=p<0xf30e}
    check(changes=={'order':{0xf4e3:128},'break':{0xf01a:9},'bune':{0xf4ae:48,0xf4d6:80},
                    'both':{0xf4c3:2,0xf4d6:80},'ryblov':{0xf4c3:2,0xf4d6:80}}.get(name,{}),
          'Unexpected bedroom writes '+name)
    before,after=periods(a),periods(b)
    if name in ('both','ryblov'):
        check(before['FB207E']==[139714,140041]and after['4D69C8']==[139732,140041]and
              before['FB2084']==after['4D69D1']==[140047,140114],'Manual or timed Ryblov pages changed')
    leave=[int(y[0])for x,y in zip(b,b[1:])if x[7]=='1'and y[7]=='0']
    check(len(leave)==1,'Missing return')
    return dict(frames=len(a),screens=[len(oldshots)+1,len(shots)+1],exit=leave[0],
                result=b[-1][1:5],writes=changes,control=before,trial=after)


def taps(root):
    exits={}
    for name,tick,tape,shots in run.boundaries():
        stops=[]
        states=[]
        for side,digest,start,cursor in [('control',m.PARENT,137143,'FB1EF8'),('trial',m.SHA,137149,'4D9DC1')]:
            rows,memory=trace(root/'boundary'/side/name,digest,tape,shots)
            waits=[int(x[0])for x in rows if x[5]==cursor]
            accepted=name=='held'or tick>=start+3
            last=start+17 if name=='held'else tick+1 if accepted else len(tape)-1
            check(waits==list(range(start,last+1)),'Wrong rest prompt input latency')
            stop=next((int(x[0])for x in rows if int(x[0])>start and x[7]=='0'),None)
            check(bool(stop)==accepted and memory[len(tape)-1][0xf01a]==(9 if accepted else 1),'Unexpected rest selection')
            stops.append(stop)
            states.append([x[1:5]+x[7:13]for x in rows])
        if name=='held':
            check(stops==[137800,137806],'Different held repeat')
        elif tick==137145 or tick>=137152:
            check(states[0]==states[1],'Different common rest result')
        else:
            check(stops[0]and stops[1]is None,'Expected only earlier rest prompt to respond')
        exits[str(tick)]=stops
    return exits


def verify(root=ROOT):
    image=(root/'test.sfc').read_bytes()
    info=m.event(j.read())
    check(r.sha(image)==m.SHA and image==m.q.yew.join(j.read(),j.read(),info['edits']),'Wrong bedroom build')
    check(set(j.gate.native_calls(image))==set(j.gate.native_calls(j.read()))|set(m.GATES.values()),
          'Changed native callers')
    data={old[0]:visit(root,info,old,new)for old,new in zip(run.plans(False),run.plans(True))}
    return dict(parent=m.PARENT,trial=m.SHA,records=m.RECORDS,doors=info['redirected'],direct=info['events'],
                markers=len(info['marks']),widths=pixels(root/'trial'),visits=data,
                frames=sum(v['frames']for v in data.values()),
                screens=[sum(v['screens'][i]for v in data.values())for i in range(2)],
                boundary=taps(root),routing=routing(root,image,info),outpost=j.fight.verify(root/'fight',image))


def gallery(data,root=ROOT):
    from .fennel_preview import header,pic
    check(data['trial']==m.SHA,'Different gallery')
    html=[header('Behind the palace doors','LOANNE · 452–456').replace('FENNEL','BEDROOM'),
          '''<p>Julian walks into each room from a saved palace checkpoint. His normal visit
          passes through without a prompt in both versions. The comparisons below turn on
          the event flags for Mikhail’s room, without replacing Julian or changing the doors.</p>
          <p>Both versions complete each visit on the same frame. The English order adds
          one press of A for the second Steam page. <a href="results.json">Timing, masks and flags</a></p>''']
    def pair(title,name,tick,old=None):
        html.append('<h3>'+title+'</h3><section>'+pic(root,root/'control'/name/f't{old or tick}.png',
                    f'Jonquil · {old or tick:,}')+pic(root,root/'trial'/name/f't{tick}.png',
                    f'English · {tick:,}')+'</section>')
    html.append('<h2>Choices</h2><p>Down selects the second option. Pressing B produces the same result in each menu.</p>')
    pair('Take a break · 52477, 52481, 52483','break',137265)
    pair('Not now','break-second',137290)
    html.append('<p>The English question takes six more frames to draw. Taps at 137,146–137,151 still arrive too early in English. Both versions accept A three frames after the choices finish appearing.</p>')
    pair('Call for Shadow · 52536, 52539','order',137210)
    pair('Do nothing','order-second',137290)
    html.append('<h2>Leaving the castle</h2><p>Both English pages of the order share one Japanese screen. The full reply remains visible until the player presses A.</p>')
    pair('Calling Shadow · 52555','order',137510)
    pair('The errand · 52568','order',137845)
    pair('The cover story · 52568','order',137959,137845)
    pair('Shadow replies · 52578','order',138230)
    html.append('<h2>The Ryblov Army</h2><p>Steam’s second page occupies the existing wait for the speaker change. Both versions use nine advances. The final English instruction stays on screen until A, then remains in place during the original short timer.</p>')
    for title,tick in [('The report · 52603',137265),('Identity · 52603',137540),('Ludwig · 52612',137880),
                       ('The reply · 52620',138510),('Acting alone · 52626',139200),
                       ('Without Ludwig · 52626',139530),('Waiting for A · 52626',139965)]:
        pair(title,'ryblov',tick,137265 if tick==137540 else None)
    pair('After A, during the 32-unit timer · both reports available','both',140073)
    html.append('<h2>Mt. Taftan</h2><p>The Ryblov report takes priority when both flags are set. This second pair uses only the Buné flag.</p>')
    pair('Discovery · 52657','bune',137250)
    pair('Praise · 52664','bune',137555)
    html.append('</main></html>')
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(html))
    return root/'index.html'


if __name__=='__main__':
    print(gallery(verify()))
