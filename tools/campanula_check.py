"""Read-only verification by default. Publish separately to the local study folder."""
import json
from . import campanula as m, campanula_run as u, brunnera_check as q
from .remaster import check

r=u.r
ROOT=u.ROOT/'ordered'
SHA='b07f132bd41e0f50c7b6767e85b7e5f65047625cb822581912be9ac035f06b37'
MOVES={'steady':(39165,39345,61),'fast':(39077,39125,17),'reopen':(39285,39465,61)}
RESTORES={'steady':(201,381),'fast':(69,117),'reopen':(321,501)}
RAM={'steady':((12,444),),'fast':((12,136),),'reopen':((12,21),(95,481))}
SLIDE={39046:32,39047:64,39048:96,39132:96,39133:64,39134:32}
SLOTS=((0x91d,0x91e),(0x962,0x968),(0x96a,0x96d),(0x972,0x975),(0x97e,0x97f),
       (0x982,0x983),(0x9a8,0x9ab),(0x9ad,0x9ae),(0x9fa,0x9fc),(0xa77,0xa97),
       (0x1f28,0x1f69),*((a,a+176)for a in (0x9230,0x9430,0x9630,0x9830)))


def pair(root,key):
    return [root/s/key for s in u.SIDES]


def fields(paths,start,changes):
    a,b=[(p/'field.tsv').read_bytes().splitlines()for p in paths]
    check(len(a)==len(b)>0,'Incomplete traces')
    seen=[]
    for i,(x,y)in enumerate(zip(a,b),start):
        if x!=y:
            l,r=x.split(),y.split()
            check(len(l)==len(r)==15 and int(l[0])==i and l[:13]+l[14:]==r[:13]+r[14:],
                  'Game state or inputs changed '+str(i))
            seen.append(i)
    check(seen==[start+t+j for t,n in changes for j in range(n)],'Unexpected RAM intervals')
    return a,b


def power(root,images,tape,shots,previous):
    paths=pair(root,'cold')
    q.h.linked(paths,images,tape)
    traces=fields(paths,0,u.WINDOWS)
    check(len(traces[0])==len(tape) and all(row.startswith(str(i).encode()+b' ')for i,row in enumerate(traces[0])),
          'Cold trace length')
    for tick in (*shots,len(tape)):
        a,b=[(path/f't{tick}.png').read_bytes()for path in paths]
        check(a==b,'Different journey picture '+str(tick))
    for tick in (*u.CUTS,153960):
        a,b=[(path/f's{tick}.bin').read_bytes()for path in paths]
        check(a[:119]==b[:119]and a[33:37]==b'CPU:'and a[92:96]==b'REG:','CPU drift '+str(tick))
    if previous:
        for hero in u.PREVIOUS:
            paths=pair(root,hero)
            q.h.linked(paths,images,u.sister.s.approach(hero)[:65001])
            check(len(fields(paths,0,())[0])==65001,'Previous trace length')
            for key in ('t65001.png','s22000.bin','s29000.bin'):
                a,b=[(p/key).read_bytes()for p in paths]
                check(a==b,'Different '+hero+' snapshot')
    return traces


def visible(name,t,lo):
    if name not in MOVES:
        return (0,1)if lo+19<=t<lo+38 else()
    if t<39041 or(name=='reopen' and 39049<=t<39132):
        return ()
    a,b,n=MOVES[name]
    if a<=t<a+n:
        return (1,)
    if b<=t<b+n:
        return (0,)
    return (0,1)


def pixels(a,b,rows,offset=0):
    if not rows:
        check(a==b,'Change outside command window')
        return
    out=bytearray(a)
    for index in rows:
        _,_,row,_,title,_,_=m.SKILLS[index]
        ink,width=m.cc.brook.latin.compose(title,m.cc.brook.batch.FONT)
        edge={(x+i,y+j)for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
        check((min(x for x,y in ink)+2,79-max(x for x,y in ink))==((3,8),(3,16))[index],'Changed margins')
        changed=False
        for y in range(16):
            for x in range(max(-2,offset-32),80):
                j=(31+16*row+y)*512+2*(32+x-offset)
                old,new=a[j:j+2],b[j:j+2]
                check((new==q.c.c.INK)==((x,y)in ink)and ((x,y)not in edge or new==q.c.c.EDGE),
                      'Wrong ink or outline '+title+' '+str((x,y)))
                check(new==old or (x,y) in ink or (x,y)in edge or old in (q.c.c.INK,q.c.c.EDGE),
                      'Unexpected panel change '+str((x,y)))
                changed|=old!=new
                out[j:j+2]=new
        check(changed,'Missing command '+title)
    check(out==b,'Pixels outside command names')


def draw_changes(name,lo):
    early=lo<80000
    first='fd2877'if early else'fd2879'
    changes={11:(first,'0804',first,'0806'),
             12:('fd286b','0a04','fd286b','0a06')if early else('fd286c','0a04','fd286e','0a06')}
    if name in MOVES:
        a,b=RESTORES[name]
        changes[a],changes[b]=changes[11],changes[12]
        if name=='reopen':
            changes.update({94:('fd2875','0804','fd2874','0804'),95:('fd286a','0a04','fd286b','0a06')})
    return changes


# One pending byte during the Knee Split or following actor-header draw.
INFLIGHT={47256:(0x9a6d,255,245),48908:(0x843e,252,0),50468:(0x844d,85,0),51998:(0x844d,85,0),
          59366:(0x9a6a,255,240),59368:(0x843e,252,0),63636:(0x9a6a,255,240),63638:(0x843d,133,0)}


def samples(paths,traces,ticks,lo,shift):
    changed=[]
    for t in ticks:
        a,b=[(path/f's{t}.bin').read_bytes()[:119]for path in paths]
        check(all(x[33:37]==b'CPU:'and x[92:96]==b'REG:'for x in (a,b)),'CPU sample missing')
        if a!=b:
            changed.append(t-lo)
        x,y=[(path/f'w{t}.bin').read_bytes()for path in paths]
        check(len(x)==len(y)==131072 and all(r.sha(data).encode()==log[t-lo].split()[13]for data,log in zip((x,y),traces)),
              'Detached work RAM sample')
        if x!=y:
            other=[(i,old,new)for i,(old,new)in enumerate(zip(x,y))if old!=new and not any(a<=i<b for a,b in SLOTS)]
            check(other==([INFLIGHT[t]]if t in INFLIGHT else []),'Unrelated RAM '+str(t))
            if t in INFLIGHT:
                at=INFLIGHT[t][0]
                check(len({(p/f'w{t+1}.bin').read_bytes()[at]for p in paths})==1,'Stale transfer byte')
    check(changed==shift,'CPU phase '+str((lo,changed)))


def clip(root,name,images,tape,cold,export):
    paths=pair(root,name)
    branch=name in MOVES
    lo=u.CUTS[0]if branch else int(name)
    if branch:
        keys,ticks=u.keys(tape,name)
        expected=RAM[name]
        shift={'fast':[83,99,131],'steady':[259,319,379,439],
               'reopen':[139,199,259,319,379,439,499,559]}[name]
        shots=[n-1 for n in ticks]
    else:
        keys=tape[:lo+72]
        ticks=[lo+j for j in (10,11,12,13,14,15,16,17,23,46,65)]
        expected=((12,dict(u.WINDOWS)[lo+12]),)
        shift=list(range(12,18))
        shots=[lo+21]
    q.h.linked(paths,images,keys)
    logs=fields(paths,lo,expected)
    hi=len(keys)
    check(len(logs[0])==hi-lo and all(a[:u.ANCHOR-lo]==b[lo:u.ANCHOR] if branch else a==b[lo:hi]
          for a,b in zip(logs,cold)),'Detached replay '+name)
    samples(paths,logs,ticks,lo,shift)
    draw=draw_changes(name,lo)
    range_=range(lo+1,hi)
    video=[q.c.c.log(p,'boss.tsv')for p in paths]
    check(all(len(j)==len(range_)for j in video),'Video length')
    streams=[q.c.c.STREAM(path/'screens.z',114688,range_)for path in paths]
    count=0
    stages={'reopen':((39033,21),(39116,482))}.get(name,((lo+11,hi-lo-11 if branch else (27 if lo in (51982,56382,59352)else 26)),))
    for i,t in enumerate(range_):
        (ta,a),(tb,b)=[next(g)for g in streams]
        x,y=[log[i]for log in video]
        check(ta==tb==t and x[:4]==[str(t),'256','224',r.sha(a)]and y[3]==r.sha(b) and
              x[:3]+x[5:9]+x[11:]==y[:3]+y[5:9]+y[11:],'Video or actor changed '+str(t))
        check((x[4]!=y[4])==any(start<=t<start+n for start,n in stages),'Unexpected graphics staging '+str(t))
        if t-lo in draw:
            check(tuple(x[9:11]+y[9:11])==draw[t-lo],'Changed in-flight command '+str(t))
        else:
            check(x[9:11]==y[9:11],'Unexpected command '+str(t))
        rows=visible(name,t,lo)
        if rows:
            check(x[6]=='154c','Unexpected actor')
            count+=1
        try:
            pixels(a,b,rows,SLIDE.get(t,0)if name=='reopen'else 0)
        except ValueError as err:
            raise ValueError(f'{name} frame {t} {err}')from err
        if t in shots:
            for side,raw in zip(u.SIDES,(a,b)):
                q.c.export_picture(root/f'{name}-{t}-{side}.png',raw,export)
    return [len(range_),count,shots]


def expected_skill(key):
    for i,prefix in enumerate(('slice','art')):
        extra=('otheractor','snow','square','palace')if i==0 else('otheractor','snow')
        if key==prefix or key in (prefix+s for s in extra):
            return i
    return None


def check_draw(paths,images,mode,opts):
    restore=mode=='restore'
    q.h.g.requests(paths,''.join(key+''.join(f' {v:X}'for v in row)+'\n'for key,row in opts.items()))
    active=0
    clocks={}
    for key,row in opts.items():
        src,actor,origin,width,length,event,bank=row
        dirs=[path/key for path in paths]
        for directory,digest in zip(dirs,images):
            q.h.g.linked(directory,digest)
        check((dirs[0]/'before.bin').read_bytes()==(dirs[1]/'before.bin').read_bytes(),'Changed input staging')
        x,y=[[(line.split())for line in (path/'draw.tsv').read_text().splitlines()
              if line.split()[1].startswith('5E696'if restore else'C238')]for path in dirs]
        check(len(x)==len(y)==(2 if restore or bank==0x7f else 3)and x[0]==y[0]and
              x[0][1:8]==['5E6963'if restore else'C2380F',f'{bank:02X}{src:04X}',f'{origin:04X}',
                          f'{width:04X}',f'{actor:04X}',f'{(origin-1028)//512:02X}',f'{length:02X}'],
              'Changed call '+key)
        deltas=[]
        for old,new in zip(x[1:],y[1:]):
            check(old[:12]+old[14:]==new[:12]+new[14:],'Changed draw frame, pointer, register or stack '+key)
            deltas.append([int(new[i])-int(old[i])for i in (12,13)])
        if any(delta!=[0,0]for delta in deltas):
            clocks[key]=deltas
        i=expected_skill(key)
        expected=bytearray((dirs[0]/'after.bin').read_bytes())
        if i is not None:
            active+=1
            _,ptr,n,_,title,_,_=m.SKILLS[i]
            check((ptr,n,width)==(src,(origin-1028)//512,5),'Incorrect row')
            mask=m.cc.strips(title,176)
            for j in range(2):
                off=48+n*1024+512*j
                expected[off:off+176]=mask[j*176:j*176+176]
        check(len(expected)==5120 and (dirs[1]/'after.bin').read_bytes()==expected,'Incorrect staging '+key)
    check(active==8,'Wrong draw count')
    return clocks


def assisted(root,images):
    summary={}
    for mode in ('initial','restore'):
        opts=u.cases(mode=='restore')
        paths=[root/'probes'/mode/tag for tag in u.SIDES]
        clocks=check_draw(paths,images,mode,opts)
        check(r.sha(json.dumps(clocks,sort_keys=True).encode())==CLOCKS[mode],'Unverified timing '+mode)
        summary[mode]=dict(requests=len(opts),translated=8,clock_shifts=clocks)
    return summary


def verify(root,base,trial,tape=None,shots=None,*,previous=True,export=False):
    from . import campanula_order as rows
    check(rows.apply(base)==trial,'Changed sword overlay')
    if tape is None:
        tape,shots=u.parent.f.cold_inputs()
    images=(r.sha(base),r.sha(trial))
    cold=power(root,images,tape,shots,previous)
    details={name:clip(root,name,images,tape,cold,export)for name in (*map(str,u.CUTS),*u.BRANCHES)}
    return dict(control=images[0],trial=images[1],journey=len(tape),changed_ram=sum(n for _,n in u.WINDOWS),
                earlier_frames=len(u.PREVIOUS)*65001 if previous else 0,draws=assisted(root,images),
                ordinary_lists=len(u.WINDOWS),video=sum(v[0]for v in details.values()),
                changed_video=sum(v[1]for v in details.values()),details=details)


def render(root,report):
    review=q.c.d.review
    title='Julian’s Longsword commands'
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>{review.STYLE} .zoom{{overflow:hidden;position:relative;aspect-ratio:116 / 96}}.zoom img{{width:220.69%;position:absolute;left:-6.90%;top:-24%;margin:0}}</style>
<main><small>ROMANCING SAGA 3 / CAMPANULA / PRIVATE COMPARISON</small><h1>{title}</h1>
<p>Brusque Slice and Artful Slash use their Steam spellings in the original five-cell panel. Both start three pixels from the inner edge. Their right margins are eight and sixteen pixels. The cursor, WP and cost stay where they were.</p>
<aside>These Snes9x frames come from Thomas’s controller route. The last three sections branch from that walk to check shortcuts and weapon changes. Select any full capture to enlarge it.</aside>
<p>Control <code>{report['control']}</code><br>Trial <code>{report['trial']}</code></p>''']
    def compare(name,tick,label,zoom=False):
        out.append(f'<h2>{label} · {tick:,}</h2><section>')
        for side,caption in zip(u.SIDES,('Before','After')):
            path=root/f'{name}-{tick}-{side}.png'
            snippet=review.pic(root,path,caption)
            if zoom:
                snippet=snippet.replace('<a href=',f'<div class="zoom"><img src="{path.name}" alt="Enlarged command list"></div><a href=')
            out.append(snippet)
        out.append('</section>')
    for i,lo in enumerate(u.CUTS):
        if i==1:
            out.append('<details><summary>Other 17 appearances on the ordinary route</summary>')
        compare(str(lo),lo+21,'Sword list',i==0)
    out.append('</details>')
    for name,heading in (('fast','Rapid selection'),('steady','Normal selection'),('reopen','Switch weapons and return')):
        labels=['Down','Down','Defend','B restores Brusque Slice','Down','Flee','B restores Artful Slash']
        if name=='reopen':
            labels[2],labels[5]='Flee','Defend'
            labels=['Next weapon','Return to Longsword',*labels]
        out.append(f'<details><summary>{heading}</summary>')
        for tick,label in zip(report['details'][name][2],labels):
            compare(name,tick,label)
        out.append('</details>')
    out.append('<p><a href="results.json">Recorded timings and comparison counts</a></p></main></html>')
    return '\n'.join(out)


def publish(root,base,trial,tape=None,shots=None,*,previous=True):
    report=verify(root,base,trial,tape,shots,previous=previous,export=True)
    (root/'index.html').write_text(render(root,report))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


CLOCKS={'initial':'ee2d78caad68010d088054666f146aa2bac925e581198e828070c83d0c29360c',
        'restore':'d05d980586f2c77ee87f6349c88828cfb28adf7012c948c1b90cd84ab8466a3a'}
