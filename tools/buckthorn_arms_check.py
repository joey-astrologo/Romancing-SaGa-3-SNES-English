"""Frame and command-level verification for the four-cell unarmed list."""
from functools import lru_cache
import json
from . import buckthorn_arms_run as run
from .remaster import check

m,u,t,r=run.m,run.u,run.t,run.r
c,j,q=t.c,t.c.j,t.c.q
TIME={
    'initial':dict(punch=(-36,-36),punchalias=(100,60),punchtwo=(414,374),punchwide=(288,288),
                   punchbank=(562,),punchowner=(-36,-36),eye=(-66,-74),eyealias=(390,376),
                   eyetwo=(522,516),eyelength=(618,626),eyebank=(750,),eyeowner=(-66,-74)),
    'restore':dict(sword=(40,),blade=(40,),other=(40,),punch=(-56,),punchalias=(556,),
                   punchforest=(556,),punchstreet=(556,),punchpalace=(380,),punchtwo=(1000,),
                   punchlength=(-56,),punchwide=(596,),punchbank=(726,),punchowner=(-56,),
                   eye=(144,),eyealias=(490,),eyeforest=(490,),eyestreet=(490,),eyepalace=(292,),
                   eyetwo=(972,),eyelength=(972,),eyewide=(600,),eyebank=(730,),eyeowner=(144,))}
SLIP={'initial':{'punchwide'},'restore':{'punchalias','punchforest','punchstreet','punchpalace',
                                       'punchtwo','punchwide','punchbank'}}
STAGING={'entry':[(145667,98)],'steady':[(145681,84),(146232,537),(146832,48)],
         'quick':[(145681,84),(146232,185)],'attack':[(145681,84),(146232,48)],
         'skill':[(145681,84),(146232,78)]}
RAM={'steady':648,'quick':208,'attack':49,'skill':79}
WRITES=(*j.SLOTS[:-4],(0x975,0x976),(0x9ae,0x9b0),(0x98a,0x98b),(0x9c6,0x9c8),(0x9fc,0x9fd),
        *((x,x+width)for x,width in ((0x8a30,112),(0x8c30,112),(0x8e30,128),(0x9030,128))))
FIRST=(145673,145699,145759,145799)


def probes(root,images,mode):
    restore=mode=='restore'
    rows=run.cases(restore)
    folders=[root/'probes'/mode/side for side in u.SIDES]
    c.probe.requests(folders,run.text(rows))
    count=0
    for key,(src,owner,origin,width,length,event,bank)in rows.items():
        paths=[folder/key for folder in folders]
        for path,digest in zip(paths,images):
            c.probe.linked(path,digest)
        check((paths[0]/'before.bin').read_bytes()==(paths[1]/'before.bin').read_bytes(),'Changed staging '+key)
        prefix='5E696'if restore else'C238'
        calls=[[row.split()for row in (path/'draw.tsv').read_text().splitlines()
                if row.split()[1].startswith(prefix)]for path in paths]
        points=['5E6963','5E6967']if restore else ['C2380F','C23813']+([]if bank==127 else ['C23817'])
        check(all([row[1]for row in lines]==points for lines in calls)and
              calls[0][0]==calls[1][0]and calls[0][0][2:8]==[f'{bank:02X}{src:04X}',f'{origin:04X}',
              f'{width:04X}',f'{owner:04X}',f'{(origin-1028)//512:02X}',f'{length:02X}'],'Request '+key)
        shifts=[]
        for n,(a,z)in enumerate(list(zip(*calls))[1:]):
            check(a[:12]+a[14:]==z[:12]+z[14:]and int(z[13])-int(a[13])==int(key in SLIP[mode]and n==0),
                  'Changed return '+key)
            shifts.append(int(z[12])-int(a[12]))
        check(tuple(shifts)==TIME[mode].get(key,(0,)*len(shifts)),'Unexpected clock '+key)
        raw=bytearray((paths[0]/'after.bin').read_bytes())
        if key in ('punch','punchowner','eye','eyeowner')or restore and key=='punchlength':
            i=m.SRC.index(src)
            count+=1
            size=m.WIDTH[i]
            data=m.b.d.c.cc.strips(m.TITLE[i],size)
            for line in range(2):
                at=48+1024*i+512*line
                raw[at:at+size]=data[size*line:size*(line+1)]
        check(len(raw)==5120 and raw==(paths[1]/'after.bin').read_bytes(),'Changed buffer '+key)
    return dict(requests=len(rows),active=count,clocks={key:list(value)for key,value in TIME[mode].items()},one_scanline=sorted(SLIP[mode]))


def region(key,tick):
    if 145673<=tick<=145763:
        shift=(tick-145757)*32+1 if tick>=145758 else 0
        return shift,0,24 if tick==145673 else 32
    if tick<146242 or key=='entry':
        return None
    n=run.KEYS[key][0]
    if key in ('attack','skill'):
        if tick>=146281+(30 if key=='skill'else 0):
            return None
    else:
        if tick>=146284+n*8:
            if 146847<=tick<146880 and key=='steady':
                return min(0,32*(tick-146849)),0,32
            return None
        if tick>=146282+n*8:
            return -32*(tick-146281-n*8),0,32
        for start in (146281,146281+6*n):
            if start<=tick<start+n+1:
                return 0,16,32
        if tick==146281+3*n:
            return 0,0,32,16,24
        if 146282+3*n<=tick<=146282+4*n:
            return 0,0,24 if tick==146282+4*n else 16
    return 32 if tick==146249 else max(0,32*(146249-tick)),0,32


@lru_cache(maxsize=2)
def shape(i):
    brook=m.b.d.c.cc.brook
    ink,width=brook.latin.compose(m.TITLE[i],brook.batch.FONT)
    check((len(ink),width)==((166,33),(275,56))[i],'Changed Bold')
    edge={(x+a,y+b)for x,y in ink for a,b in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    return ink,edge


def pixels(a,z,visible):
    if visible is None:
        check(a==z,'Unrelated picture')
        return
    check(a!=z,'Expected unarmed list')
    shift,ymin,ymax,*hidden=visible
    expected=bytearray(a)
    for y in range(ymin,ymax):
        if hidden and hidden[0]<=y<hidden[1]:
            continue
        ink,edge=shape(y//16)
        for x in range(max(-1,-32-shift),min(56,224-shift)):
            pos=(y+31)*512+2*(x+32+shift)
            old,new=a[pos:pos+2],z[pos:pos+2]
            point=(x,y%16)
            check((new==q.c.c.INK)==(point in ink) and (point not in edge or new==q.c.c.EDGE),
                  f'Glyph or outline {x},{y}')
            check(old==new or old in (q.c.c.INK,q.c.c.EDGE)or point in ink or point in edge,'Changed background')
            expected[pos:pos+2]=new
    check(expected==z,'Changed outside the two command rows')


def fields(paths,images,tape,lo,changes):
    q.h.linked(paths,images,tape)
    logs=j.fields(paths,lo,changes)
    for rows in logs:
        check(len(rows)==len(tape)-lo and all(int(row.split()[0])==k and
              int(row.split()[14])==tape[k]for k,row in enumerate(rows,lo)),'Changed input schedule')
    return logs


def approach(root,images):
    start=u.visit.u.START
    check(r.sha(u.visit.u.STATE.read_bytes())==u.visit.u.STATE_SHA,'Changed starting checkpoint')
    tape,shots=u.visit.plan('walk')
    paths=j.pair(root,'walk')
    data=fields(paths,images,tape,start,[(145668-start,98)])
    check(data[0][0].split()[13].decode()==u.visit.u.RAM_SHA,'Changed first state')
    for tick in (*shots,len(tape)):
        check(len({(p/f't{tick}.png').read_bytes()for p in paths})==1,'Different cave approach')
    for p,lines in zip(paths,data):
        check(r.sha((p/f'w{u.START}.bin').read_bytes())==lines[u.START-start].split()[13].decode(),
              'Wrong forked state')
    paths=j.pair(root,'approach')
    short=fields(paths,images,tape[:run.ENTRY+3],start,[])
    check(all(a==b[:len(a)] for a,b in zip(short,data)) and len({(p/f's{run.ENTRY}.bin').read_bytes()
          for p in paths})==1,'Entry branch changed')
    return data


def samples(paths,logs,lo,entry):
    ticks=run.ONSET if entry else run.samples(paths[0].name)
    expected=range(145668,145673) if entry else range(146232,146238)
    changed=[]
    for tick in ticks:
        cpu=[(p/f's{tick}.bin').read_bytes()[:119]for p in paths]
        check(all(len(state)==119 and state[33:37]==b'CPU:'and state[92:96]==b'REG:'for state in cpu),
              'Missing CPU sample')
        if cpu[0]!=cpu[1]:
            changed.append(tick)
        mem=[(p/f'w{tick}.bin').read_bytes()for p in paths]
        check(all(len(raw)==131072 and r.sha(raw).encode()==lines[tick-lo].split()[13]
              for raw,lines in zip(mem,logs)),'Unlinked RAM')
        if mem[0]!=mem[1]:
            check(all(any(begin<=off<end for begin,end in WRITES)
                      for off,(a,z)in enumerate(zip(*mem))if a!=z),'Changed memory '+str(tick))
            if tick not in expected:
                check(mem[0][0x98a]==mem[1][0x98a],'Changed caller scratch')
    check(changed==list(expected),'Changed post-render CPU '+str(changed))
    return len(ticks),changed


def transfer(key,t):
    if t==145668:
        return ['fd2da7','0604','fd2da7','0606']
    if t==146232 or t==146832 and key=='steady':
        return ['fd2da6','0604','fd2da7','0606']
    if key in ('quick','steady'):
        n=run.KEYS[key][0]
        if t in (run.CUT+n,run.CUT+7*n):
            return ['fd9a0e','0404','fd9a0e','0406']
        if t==run.CUT+4*n:
            return ['fd2da8','0604','fd2da8','0606']


def clip(root,images,key,walk,export):
    entry=key=='entry'
    tape=u.visit.plan('walk')[0]if entry else run.buttons(key)
    lo=run.ENTRY if entry else u.START
    paths=j.pair(root,key)
    changes=[(8,98)]if entry else [(0,86),(146232-lo,RAM[key])]
    logs=fields(paths,images,tape,lo,changes)
    check(all(lines[:u.CUT-lo]==ref[lo-u.visit.u.START:]for lines,ref in zip(logs,walk)),
          'Changed route overlap')
    n,shifted=samples(paths,logs,lo,entry)
    if key=='attack':
        check([lines.split()[1]for lines in logs[0][146814-lo:146827-lo]]==
              [b'4A1',b'B45']+[b'B41']*10+[b'000'],'Changed attack ending')
    if key=='skill':
        check(all(row.split()[1]==b'4A1'for row in logs[0]),'Changed skill ending')
    times=range(lo+1,len(tape))
    traces=[q.c.c.log(path,'boss.tsv')for path in paths]
    check(all(len(data)==len(times)for data in traces),'Missing combat frames')
    streams=[q.c.c.STREAM(path/'screens.z',114688,times)for path in paths]
    changed=0
    for i,tick in enumerate(times):
        (ta,a),(tz,z)=[next(stream)for stream in streams]
        x,y=[trace[i]for trace in traces]
        check(ta==tz==tick and x[:4]==[str(tick),'256','224',r.sha(a)] and y[3]==r.sha(z)
              and x[:3]+x[5:9]+x[11:]==y[:3]+y[5:9]+y[11:],'Changed video or state '+str(tick))
        check((x[4]!=y[4])==any(begin<=tick<begin+n for begin,n in STAGING[key]),'Staging '+str(tick))
        delta=transfer(key,tick)
        check((x[9:11]+y[9:11]==delta if delta else x[9:11]==y[9:11]),'Pointer '+str(tick))
        visible=region(key,tick)
        if visible:
            check(x[6]=='153d','Wrong owner')
            changed+=1
        try:
            pixels(a,z,visible)
        except ValueError as problem:
            raise ValueError(f'{key} {tick} {problem}') from problem
        if tick in (FIRST if entry else run.SHOTS[key]):
            for label,raw in zip(u.SIDES,(a,z)):
                q.c.export_picture(root/f'{key}-{tick}-{label}.png',raw,export)
    return dict(frames=len(times),changed=changed,samples=n,cpu_inside_draw=shifted)


def verify(root,base,trial,*,prior=None,export=False):
    check(m.apply(base)==trial and (root/'test.sfc').read_bytes()==trial,'Wrong cartridge')
    images=[r.sha(base),r.sha(trial)]
    probes_out={key:probes(root,images,key)for key in ('initial','restore')}
    walk=approach(root,images)
    checks={key:clip(root,images,key,walk,export)for key in ('entry',*run.KEYS)}
    earlier={}
    if prior is not None:
        earlier=dict(thomas=t.e.thomas(prior/'long',trial),later=list(t.extended(prior/'extended',trial)),
                     palace=c.palace(prior,trial))
    return dict(control=images[0],trial=images[1],approach=len(walk[0]),branches=checks,
                probes=probes_out,frames=sum(row['frames']for row in checks.values()),
                changed=sum(row['changed']for row in checks.values()),prior=earlier)


def render(root,report):
    review=q.c.d.review
    parts=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Julian’s unarmed commands</title>
<style>{review.STYLE} .detail{{overflow:hidden;position:relative;aspect-ratio:116/72}} .detail img{{width:220.69%;position:absolute;left:0;top:0;margin:0;image-rendering:pixelated}}</style>
<main><small>ROMANCING SAGA 3 / BUCKTHORN / BATTLE COMMANDS</small>
<h1>Punch and Eye Gouge</h1>
<p>The flame below the stairs in Godwin’s cave opens Julian’s unarmed list. These paired Snes9x replays start from the same controller checkpoint before the encounter. Both rows use the exact Steam names.</p>
<aside>The first white pixel of each command sits three pixels inside the left border. Eye Gouge leaves nine pixels on the right. The hand, highlight, border and WP display keep their original positions.</aside>
<p>Control <code>{report['control']}</code><br>Trial <code>{report['trial']}</code></p>"""]

    def pair(key,tick,caption,zoom=False):
        parts.append(f'<h2>{caption} · {tick:,}</h2><section>')
        for side,label in zip(u.SIDES,('Before','After')):
            path=root/f'{key}-{tick}-{side}.png'
            block=review.pic(root,path,label)
            if zoom:
                closeup=f'<div class="detail"><img src="{path.name}" alt="Command detail"></div>'
                block=block.replace('<a href=',closeup+'<a href=')
            parts.append(block)
        parts.append('</section>')

    pair('entry',145699,'First list',True)
    pair('steady',146277,'Return to the unarmed list',True)
    pair('steady',146579,'Cancel Defend on Eye Gouge',True)
    for key,title,labels in [
            ('entry','The list slides out',('Initial transfer','First list','Slide to the right','Broadsword list')),
            ('steady','Restore, switch and reopen',('Broadsword','Before switching','Transfer starts','Sliding in',
                'Punch selected','Flee','Cancel Flee','Eye Gouge selected','Defend','Cancel Defend',
                'Defend on Punch','Cancel Defend','Other weapon','Reopened')),
            ('quick','Inputs every 16 frames',('Flee','Cancel Flee','Defend','Restore Eye Gouge',
                'Restore Punch','Slide to the left','Switch weapons')),
            ('attack','Confirm Punch',('Select Punch',)+('Same encounter',)*7),
            ('skill','Confirm Eye Gouge',('Select Eye Gouge',)+('Same encounter',)*7)]:
        parts.append(f'<details><summary>{title}</summary>')
        for tick,label in zip(FIRST if key=='entry'else run.SHOTS[key],labels):
            pair(key,tick,label)
        parts.append('</details>')
    parts.append(f"""<p>Across {report['frames']:,} frame pairs including repeated branches, only the two rows change on {report['changed']:,} frames. The game refreshes each line in two halves, so one transition frame can briefly combine old and new lettering. Both replays use the same refresh schedule.</p>
<p>Separate Mesen checks use assisted draw requests. Some returns differ by a fraction of a frame. The controller checks compare CPU samples after each draw and require identical encounter state and input timing.</p>
<p><a href="results.json">Measured frame counts and timing differences</a></p></main></html>""")
    return '\n'.join(parts)


def publish(root,base,trial,*,prior=None):
    report=verify(root,base,trial,prior=prior,export=True)
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text(render(root,report))
    return report
