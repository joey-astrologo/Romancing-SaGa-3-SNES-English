"""Paired tests and screenshots for Thomas's post-audience conversation."""
from concurrent.futures import ThreadPoolExecutor
from itertools import groupby
import json
import re
from . import cumin_thomas_run as run,cumin_thomas_cpu as cpu,latin
from .fennel_preview import STYLE,pic
from .remaster import check

v,c,r,t=run.v,run.c,run.r,run.t
ROOT=t.ROOT/'paired'
SHA='4e663a35e2caff346e5f2008061b3c488f47c21da8077aa0c5fb9e2345164608'
TRACE='5058fedb3fc91479e14e0906c71c46c7350a2bfc2ef3d3acaf56972b7f38dc09'
GAPS=(150,225)


def record(root=ROOT):
    base=c.read()
    trial=t.build(base)
    check(r.sha(trial)==SHA,'Unexpected image')
    run.replay(root)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(cpu.capture,root/'sorted',base,trial),pool.submit(run.pub.p.probes,root,trial),
              pool.submit(v.e.f.capture,root/'palace',trial,candidate=SHA)]
        for job in jobs:
            job.result()
    v.capture(root,'trial',trial,'walk')


def approach(root,info):
    for path in ('palace','trial/walk'):
        old,new=c.ROOT/'julian'/path,root/path
        check((old/'sha256.txt').read_text().strip()==c.SHA and (new/'sha256.txt').read_text().strip()==SHA,
              'Wrong controller approach')
        for p in old.iterdir():
            if p.suffix in ('.tsv','.bin','.z','.png','.json'):
                check(p.read_bytes()==(new/p.name).read_bytes(),'Changed Khalid route '+p.name)
    for folder,digest in ((c.FINAL,c.SHA),(root,SHA)):
        for part in ('selector','markers53'):
            check((folder/part/'sha256.txt').read_text().strip()==digest,'Wrong dispatch recording')
    lines=(c.FINAL/'selector/lookups.tsv').read_text().splitlines()
    check(len(lines)==3072 and lines[0x489]=='489\tFB\t3129\t3196\t1','Different native event')
    lines[0x489]='489\t53\tD700\tD882\t1'
    check(lines==(root/'selector/lookups.tsv').read_text().splitlines(),'Other selector change')
    mask=bytearray((c.FINAL/'markers53/routes.bin').read_bytes())
    for addr in info['marks']:
        i=addr-0x530000+1
        check(mask[i]==48,'Earlier letter overwritten')
        mask[i]=49
    check(len(mask)==229379 and len(info['marks'])==71 and mask==(root/'markers53/routes.bin').read_bytes(),
          'Changed script reader')


def window(im,x,y,lines):
    got={(u,w)for u in range(144)for w in range(48)if im.getpixel((x+u,y+w))==(255,255,255)}
    want={(u,w+j*16)for j,text in enumerate(lines)for u,w in latin.compose(text,t.a.batch.FONT)[0]}
    check(want==got,'Different lettering on '+str(lines))


def visit(folder,name,gap,trial,info):
    frames=run.shots(gap)
    schedule=run.times(gap)
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==(SHA if trial else c.SHA) and meta['core']=='Snes9x'
          and meta['frames']==max(frames)-v.TURN and meta['captures']=={str(n-v.TURN):s for n,s in frames.items()}
          and {p.stem for p in folder.glob('*.png')}==set(frames.values()),'Missing picture or wrong ROM')
    lines=[line.split()for line in (folder/'field.tsv').read_text().splitlines()]
    rows={int(a[0]):a for a in lines}
    check(len(rows)==len(lines) and list(rows)==list(range(v.TURN,max(frames)))and all(len(a)==15 for a in lines)
          and rows[79467][1]=='489' and rows[79468][1]=='491','Different conversation')
    check([n for n,a in rows.items()if a[14]!='None']==[i for n in [79465,*schedule]for i in range(n-1,n+2)]
          and all(a[14]in ('8','None')for a in lines),'Different presses')
    pauses=[0x53a70f]+(info['waits']if trial else[0xfb313c,0xfb3151,0xfb315c,0xfb317b,0xfb3181])
    check(all(int(rows[n][5],16)==pc and rows[n-50][5]==rows[n][5]!=rows[n+1][5]
              for n,pc in zip(schedule,pauses))and len(pauses)==6,'Missed a pause')
    end=schedule[-1]+209
    check(all(a[7]==str(int(79466<=n<end))for n,a in rows.items()),'Changed departure time')
    name_bytes=t.h('95e5a08e50505050')if name=='stock'else v.camp_widths.encoded(name)
    saved=[]
    for tick in (79463,79474,schedule[-1]-10,max(frames)):
        data=(folder/f'w{tick}.bin').read_bytes()
        check(len(data)==1280 and r.sha(data)==rows[tick-1][11],'Wrong party data')
        if tick>=79474:
            check(data[0]==3 and data[0x300:0x308]==name_bytes,'Lost edited name')
        saved.append(data)
    check(saved[1][0x482:0x485]==t.h('1a01c0')and saved[3][0x482:0x485]==t.h('2a01c0')
          and saved[1][0x4aa]==0x70 and saved[3][0x4aa]==0x74,'Changed quest flags')
    if trial:
        printed=[k for k,_ in groupby(int(a[5],16)for a in lines)if k in info['marks']]
        check(printed==(info['marks'][:-6]if name=='stock'else info['marks']),'Changed live name branch')
        live=[n for n,a in rows.items()if n>schedule[0]and a[5]=='7ED56D']
        check(len(live)==(2 if name=='stock'else 1),'Wrong number of live references')
        for tick,(pc,raw)in zip(live,info['calls'].items()):
            check(rows[tick][9].startswith(raw.hex())and int(rows[tick-1][5],16)+2==pc and
                  int(rows[tick+len(raw)+1][5],16)==pc,'Wrong live token')
        for i in range(6):
            im=v.pixels(folder/f'page{i}.png')
            text=(('Thomas'if name=='stock'else name)+'...',)if i==5 else t.q.PAGES[50639][0]
            window(im,32,39,text)
            if i:
                window(im,64,135,t.PAGES[50361][min(i-1,3)])
    return lines,saved


def verify(root=ROOT):
    base=c.read()
    trial=t.build(base)
    check(r.sha(trial)==SHA and trial==(root/'test.sfc').read_bytes(),'Wrong pub trial')
    info=t.event(base)
    approach(root,info)
    stats=cpu.verify(root/'sorted',base,trial)
    check(r.sha(b''.join((root/k/str(g)/name/'field.tsv').read_bytes()
          for k in ('control','trial')for g in GAPS for name in run.NAMES))==TRACE,'Changed field sample')
    records=[]
    for gap in GAPS:
        for name in run.NAMES:
            a,b=[root/key/str(gap)/name for key in ('control','trial')]
            old,prev=visit(a,name,gap,False,info)
            new,after=visit(b,name,gap,True,info)
            check(prev==after and len(old)==len(new) and all(x[:5]+x[7:8]+x[10:12]+x[13:]==y[:5]+y[7:8]+y[10:12]+y[13:]
                  for x,y in zip(old,new)),'Party, state, random cursor or input changed')
            delta=v.differences(a/'end.png',b/'end.png')
            check(delta==(45 if name=='Thomas'else 0),'New background difference')
            records.append(dict(gap=gap,name=name,frames=len(new),end=run.times(gap)[-1]+209,background=delta))
    return dict(sha256=SHA,parent=c.SHA,cpu=stats,cases=records,windows=len(records)*11,pictures=len(records)*14)


def gallery(stats,root=ROOT):
    check(stats['sha256']==SHA and stats['parent']==c.SHA and stats['windows']==176,'Wrong comparison')
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Thomas and Julian</title><style>{STYLE}</style>
<main><small>ROMANCING SAGA 3 / LOANNE / PRIVATE EMULATOR STUDY</small>
<h1>Thomas and Julian</h1>
<p>Julian has just announced that he plans to join the Princess Guard. Thomas tells him he is going to Pidona. Steam records 50361 and 50382 supply the complete exchange.</p>
<aside>These are assisted Snes9x captures. The test starts from Khalid’s walk to the table, selects Thomas’s branch and supplies his name. The ordinary Khalid walk was replayed separately and still matches Cumin. A controller visit with Thomas as the protagonist remains open.</aside>
<nav><a href="#conversation">Conversation</a><a href="#names">Edited names</a><a href="#outcome">Outcome</a><a href="results.json">Test data</a></nav>
<h2 id="conversation">A parting wish</h2>
<p>Thomas speaks in the lower box. Julian replies in the upper one. Each English page keeps the corresponding manual pause. Select a picture for its native resolution.</p>''']
    def figure(key,name,shot,caption):
        return pic(root,root/key/'150'/name/(shot+'.png'),caption)
    for i,title in enumerate(('Going to Pidona','An invitation','An uncertain future','Meeting again','Julian’s reply'),1):
        shot='page'+str(i)
        page.append('<section>'+figure('control','stock',shot,'Before · '+title)+
                    figure('trial','stock',shot,'English · '+title)+'</section>')
    page.append('''<h2 id="names">The three dots</h2>
<p>The keyboard version draws the name and dots together. The default and typed spelling of Thomas have identical lettering. The other examples check short and wide names.</p>''')
    for left,right in (('stock','Thomas'),('I','W'),('Li','WW'),('Luna','WWWWWWWW')):
        page.append('<section>'+''.join(figure('trial',name,'page5','Default · Thomas'if name=='stock'else'Keyboard · '+name)
                                       for name in (left,right))+'</section>')
    page.append('''<h2 id="outcome">Back at the table</h2><section>''')
    for side,title in [('control','Before'),('trial','English')]:
        page.append(figure(side,'Thomas','end',title+' · typed Thomas'))
    page.append(f'''</section><p>All 16 pairs preserve the party, departure flags and return to control at frame 80,724 or 81,249, depending on the input schedule. The two typed Thomas runs differ from their controls in 45 background pixels near the fire and shelf. The other 14 end pictures match exactly.</p>
<p>The test checks all 176 English windows against the Bold font, including the inactive speaker. The standard name and the seven edited names each use two reading speeds.</p>
<nav><a href="../../cumin/paired/index.html">Cumin</a><a href="../../cumin/progress.html">Project progress</a></nav>
<p>Trial SHA-256 <code>{SHA}</code></p></main></html>''')
    text='\n'.join(page)
    for url in re.findall(r'(?:href|src)="([^"]+)"',text):
        check((f'id="{url[1:]}"' in text if url.startswith('#') else (root/url).is_file()),'Missing link '+url)
    return text


if __name__=='__main__':
    data=verify()
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    (ROOT/'index.html').write_text(gallery(data))
    print(data['cpu'])
