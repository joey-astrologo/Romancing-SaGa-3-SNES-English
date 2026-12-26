"""Check the Purslane Broadsword trial without mutating earlier runs."""
import json
from functools import lru_cache

from . import balsam_rail as b, balsam_run as u, daphne_check as probe
from .remaster import check

j,r=b.d.campanula_check,b.r
q=j.q
VIDEO={'steady':((145783,79),(145923,59),(146043,65),(146183,42),(146307,33)),
       'quick':((145783,35),(145835,15),(145867,85)), 'strike':((145783,48),)}
STAGING={'steady':((145768,92),(145920,60),(146040,70),(146172,58),(146292,48)),
         'quick':((145768,48),(145832,16),(145864,90)), 'strike':((145768,63),)}
RESTORE={'steady':(145920,146040),'quick':(145832,145864),'strike':()}
SAMPLES={'steady':571,'quick':207,'strike':68}
SHOTS={'steady':(145800,145857,145917,145977,146037,146097,146105,146157,146217,146277,146337),
       'quick':(145829,145845,145861,145877,145941,145957),'strike':(145890,146090,146277,146364)}
SLOTS=(*j.SLOTS[:-4],(0x9c6,0x9c7),(0x8a30,0x8b10),(0x8c30,0x8d10))
ACTIVE=('broad','broadowner','broadsnow','broadhighbyte')


def palace(root,trial):
    p=b.parent.combat
    return p.palace_routes(root/'routes',trial,b.parent.FINAL/'routes',p.ROOT/'long')


def trace(paths,images,tape,lo,span):
    q.h.linked(paths,images,tape)
    logs=j.fields(paths,lo,((145769-lo,span),))
    for lines in logs:
        check(len(lines)==len(tape)-lo and all(int(row.split()[0])==t and
              int(row.split()[14])==tape[t]for t,row in enumerate(lines,lo)),'Incomplete inputs')
    return logs


def walk(root,images):
    tape,shots=u.visit.plan('walk')
    start=u.visit.u.START
    paths=j.pair(root,'walk')
    logs=trace(paths,images,tape,start,31)
    check(r.sha(u.visit.u.STATE.read_bytes())==u.visit.u.STATE_SHA and
          logs[0][0].split()[13].decode()==u.visit.u.RAM_SHA,'Changed start')
    for name in [*(f't{tick}.png'for tick in shots),f's{u.START}.bin',f'w{u.START}.bin']:
        check(len({(path/name).read_bytes()for path in paths})==1,'Changed approach '+name)
    return [rows[u.START-start:]for rows in logs]


def samples(paths,logs,ticks):
    changed=[]
    for t in ticks:
        states=[(path/f's{t}.bin').read_bytes()[:119]for path in paths]
        check(all(len(raw)==119 and raw[33:37]==b'CPU:' and raw[92:96]==b'REG:' for raw in states),
              'Missing CPU data')
        if states[0]!=states[1]:
            changed.append(t)
        a,both=[(path/f'w{t}.bin').read_bytes()for path in paths]
        check(all(len(raw)==131072 and r.sha(raw).encode()==log[t-u.START].split()[13]
                  for raw,log in zip((a,both),logs)),'Stale memory sample')
        if a!=both:
            check(all(any(start<=i<stop for start,stop in SLOTS)
                      for i,(x,y)in enumerate(zip(a,both))if x!=y),'Unrelated memory '+str(t))
    check(changed==list(range(145769,145775)),'Unexpected CPU phase '+str(changed))


def offset(key,t):
    if not any(lo<=t<lo+n for lo,n in VIDEO[key]):
        return None
    for lo,shifts in [(145783,(-96,-64,-32)),(146307,(-96,-64,-32)),
                      (146222,(-32,-64,-96)),(146183,(224,192,160,128,96,64,32,32)),
                      (145946 if key=='quick'else 146102,(33,65,97,129,161,193))]:
        if lo<=t<lo+len(shifts):
            return shifts[t-lo]
    return 0


@lru_cache(maxsize=1)
def alphabet():
    brook=b.d.c.cc.brook
    ink,width=brook.latin.compose('Broadsword',brook.batch.FONT)
    edge={(x+i,y+k)for x,y in ink for i,k in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    check((len(ink),width,min(x for x,y in ink),max(x for x,y in ink))==(313,63,1,61),'Changed Bold metrics')
    return ink,edge


def pixels(a,z,shift):
    if shift is None:
        check(a==z,'Changed unrelated picture')
        return
    ink,edge=alphabet()
    expected=bytearray(a)
    changed=0
    for y in range(16):
        for x in range(max(-2,-32-shift),min(104,224-shift)):
            pos=512*(31+y)+2*(32+x+shift)
            old,new=a[pos:pos+2],z[pos:pos+2]
            check((new==q.c.c.INK)==((x,y)in ink) and ((x,y)not in edge or new==q.c.c.EDGE),
                  'Incorrect ink or outline '+str((x,y,shift)))
            if old!=new:
                check(old in (q.c.c.INK,q.c.c.EDGE)or (x,y)in ink or (x,y)in edge,'Changed panel')
                expected[pos:pos+2]=new
                changed+=1
    check(expected==z and changed>0 and (shift!=0 or changed==640),'Unexpected panel area')


def clip(root,key,images,approach,export):
    paths=j.pair(root,key)
    keys=u.buttons(key)
    logs=trace(paths,images,keys,u.START,SAMPLES[key])
    check(all(log[:u.CUT-u.START]==ref for log,ref in zip(logs,approach)),'Wrong cave branch')
    if key=='strike':
        check([row.split()[1]for row in logs[0][-6:]]==[b'4A1',b'B45']+[b'B41']*4,
              'Unverified battle outcome')
    samples(paths,logs,u.samples(key))
    window=range(u.START+1,len(keys))
    notes=[q.c.c.log(p,'boss.tsv')for p in paths]
    check(all(len(data)==len(window) for data in notes),'Incomplete battle trace')
    streams=[q.c.c.STREAM(path/'screens.z',114688,window)for path in paths]
    changed=0
    for i,t in enumerate(window):
        (ta,a),(tz,z)=[next(stream)for stream in streams]
        x,y=[log[i]for log in notes]
        check(ta==tz==t and x[:4]==[str(t),'256','224',r.sha(a)] and y[3]==r.sha(z)
              and x[:3]+x[5:9]+x[11:]==y[:3]+y[5:9]+y[11:],'Changed video or battle '+str(t))
        check((x[4]!=y[4])==any(lo<=t<lo+n for lo,n in STAGING[key]),'Changed staging clock '+str(t))
        if t==145768 or key=='steady' and t in (146172,146292):
            check(x[9:11]+y[9:11]==['fd02ca','0404','fd02cb','0406'],'Changed skip')
        elif any(lo<=t<lo+2 for lo in RESTORE[key]):
            check(x[9]==y[9] and (x[10],y[10])==('0404','0406'),'Changed restore')
        else:
            check(x[9:11]==y[9:11],'Changed draw '+str(t))
        shift=offset(key,t)
        if shift is not None:
            check(x[6]=='153d','Wrong actor')
            changed+=1
        try:
            pixels(a,z,shift)
        except ValueError as error:
            raise ValueError(f'{key} frame {t} {error}')from error
        if t==u.CUT-1:
            for side,raw in zip(u.SIDES,(a,z)):
                q.c.export_picture(root/side/'walk'/f't{u.CUT}.png',raw,False)
        if t in SHOTS[key]:
            for side,raw in zip(u.SIDES,(a,z)):
                q.c.export_picture(root/f'{key}-{t}-{side}.png',raw,export)
    return dict(frames=len(window),changed=changed,samples=len(u.samples(key)),shots=list(SHOTS[key]))


def draws(root,images,mode):
    restore=mode=='restore'
    opts=u.cases(restore)
    sides=[root/'probes'/mode/side for side in u.SIDES]
    probe.requests(sides,''.join(key+''.join(f' {v:X}'for v in row)+'\n'for key,row in opts.items()))
    clocks={}
    active=[]
    mask=b.d.battle_cedar.panel('Broadsword')
    for key,(src,actor,origin,width,length,event,bank) in opts.items():
        paths=[path/key for path in sides]
        for path,digest in zip(paths,images):
            probe.linked(path,digest)
        check((paths[0]/'before.bin').read_bytes()==(paths[1]/'before.bin').read_bytes(),'Changed input staging')
        prefix='5E696'if restore else'C238'
        calls=[[line.split()for line in (p/'draw.tsv').read_text().splitlines()
                if line.split()[1].startswith(prefix)]for p in paths]
        pcs=['5E6963','5E6967']if restore else ['C2380F','C23813']+([]if bank==0x7f else ['C23817'])
        first=calls[0][0]
        check(all([row[1]for row in rows]==pcs for rows in calls) and first==calls[1][0]and
              first[2:8]==[f'{bank:02X}{src:04X}',f'{origin:04X}',f'{width:04X}',f'{actor:04X}',
                           f'{(origin-1028)//512:02X}',f'{length:02X}'],'Changed input '+key)
        changes=[]
        for old,new in list(zip(*calls))[1:]:
            check(old[:12]+old[13:]==new[:12]+new[13:],'Changed registers, stack, scanline or frame '+key)
            changes.append(int(new[12])-int(old[12]))
        if any(changes):
            clocks[key]=changes
        if event==0xb4a:
            check((paths[0]/'draw.tsv').read_bytes()==(paths[1]/'draw.tsv').read_bytes(),
                  'Unmatched palace caller '+key)
        expected=bytearray((paths[0]/'after.bin').read_bytes())
        if key in ACTIVE:
            check((bank,src,origin,width,length)==(0xfd,0x2c8,0x404,7,8)and event not in (0xb4a,0xb3c),
                  'Changed target '+key)
            active.append(key)
            for i in (0,1):
                start=48+i*512
                expected[start:start+224]=mask[i*224:i*224+224]
        check(len(expected)==5120 and (paths[1]/'after.bin').read_bytes()==expected,'Panel or edge mismatch '+key)
    check(tuple(active)==ACTIVE,'Missing weapon case')
    return dict(requests=len(opts),translated=len(active),clock_shifts=clocks)


def verify(root,base,trial,*,earlier=False,export=False):
    check(b.aligned(base)==trial and (root/'test.sfc').read_bytes()==trial,'Wrong overlay')
    images=[r.sha(base),r.sha(trial)]
    approach=walk(root,images)
    branches={key:clip(root,key,images,approach,export)for key in u.KEYS}
    probes={mode:draws(root,images,mode)for mode in ('initial','restore')}
    for mode,results in probes.items():
        check(results['clock_shifts']==TIMING[mode],'Unexpected draw timing '+mode)
    return dict(control=images[0],trial=images[1],approach=u.CUT-u.visit.u.START,branches=branches,
                video=sum(v['frames']for v in branches.values()),changed=sum(v['changed']for v in branches.values()),
                probes=probes,prior=palace(root,trial)if earlier else {})


def render(root,report):
    review=q.c.d.review
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Broadsword in Godwin’s cave</title>
<style>{review.STYLE} .zoom{{overflow:hidden;position:relative;aspect-ratio:140 / 68}}.zoom img{{width:182.857%;position:absolute;left:-2%;top:0;margin:0}}</style>
<main><small>ROMANCING SAGA 3 / BALSAM / PRIVATE COMPARISON</small><h1>Julian’s Broadsword</h1>
<p>The flame on the way to Monika opens a second sword list. Broadsword uses the Steam item name and the same Bold left edge as Parry. The original seven-cell panel and right border stay in place.</p>
<aside>Both Snes9x recordings resume the same controller checkpoint. The comparisons below use ordinary inputs. Open any full view for a larger picture.</aside>
<p>Control <code>{report['control']}</code><br>Trial <code>{report['trial']}</code></p>''']

    def compare(key,t,label,zoom=False):
        out.append(f'<h2>{label} · {t:,}</h2><section>')
        for side,caption in zip(u.SIDES,('Before','After')):
            path=root/f'{key}-{t}-{side}.png'
            snippet=review.pic(root,path,caption)
            if zoom:
                snippet=snippet.replace('<a href=',f'<div class="zoom"><img src="{path.name}" alt="Enlarged panel"></div><a href=')
            out.append(snippet)
        out.append('</section>')

    compare('steady',u.CUT,'First list',True)
    labels=('Select Broadsword','Defend','B restores Broadsword','Flee','B restores Broadsword',
            'Weapon list slides to the right','Longsword','Back from Longsword','Unarmed list still in Japanese',
            'Back from the unarmed list')
    for key,title,captions in [('steady','Weapon switches and cancellation',labels),
                               ('quick','Rapid inputs every 16 frames',['Quick selection']*6),
                               ('strike','Battle outcome',['Attack','97 damage','Julian falls','End of the encounter'])]:
        out.append(f'<details><summary>{title}</summary>')
        for t,label in zip((t for t in SHOTS[key]if t!=u.CUT),captions):
            compare(key,t,label)
        out.append('</details>')
    out.append(f"""<p>Across {report['video']:,} frame pairs, only the weapon pixels change on {report['changed']} frames.
    The same attack leads to the same loss. The separate Mesen checks use assisted draw requests to test other actors, sizes and prior commands.</p>
    <p><a href="results.json">Frame counts and draw timing</a></p></main></html>""")
    return '\n'.join(out)


def publish(root,base,trial,*,earlier=False):
    report=verify(root,base,trial,earlier=earlier,export=True)
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text(render(root,report))
    return report


TIMING={'initial':{**{k:[6,-2]for k in ACTIVE},'sword':[-130,-86]},
        'restore':{**{k:[-2]for k in ACTIVE},'blade':[170],'sword':[170],'broadorigin':[294],
                   'broadnarrow':[372],'broadwide':[372],'broadlength':[574],
                   'broadsquare':[116],'broadbank':[590]}}
