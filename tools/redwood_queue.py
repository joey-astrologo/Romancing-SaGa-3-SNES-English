"""Busy secondary queue on entering Skills from the Equipment selector."""
from . import redwood_skills as s
from .remaster import check

r=s.r
ROOT=r.WORK/'redwood-queue'
driver=s.skill.d.names


def edits(base):
    check(r.sha(base)==s.SHA,'Expected the Redwood Skills repair')
    # Wait one menu tick, preserving the native NMI service. Do not retry a second time.
    code=bytes.fromhex('a903 8d7f3d 6405 a505 f0fc ad2837 c9ff d0e8 80d6')
    check(base[0x5da205:0x5da207]==bytes.fromhex('d010') and
          base[0x5da21d:0x5da21d+len(code)]==bytes(len(code)),'Changed busy handler')
    return [(0x5da206,b'\x16'),(0x5da21d,code)]


def apply(base):
    return driver.yew.join(base,base,edits(base))


def pair(root,base,image):
    with s.skill.d.ThreadPoolExecutor(2) as pool:
        tasks=[pool.submit(driver.capture,root/side,rom,driver.batteries()['roll4'],
                           driver='redwood_queue.lua') for side,rom in [('before',base),('after',image)]]
        for task in tasks:
            task.result()


SHA='5172490fe7f6077b1adbe212c1483a945cc3572c16b3b7b8823cb44b83be16b8'
ROUTES=('busy/equipment','busy/direct','normal/equipment')


def replay(root):
    base=(s.ROOT/'test.sfc').read_bytes()
    image=apply(base)
    check(r.sha(image)==SHA,'Changed conditional branch')
    for route in ROUTES:
        pair(root/route,base,image)


def verify(root=ROOT/'retry'):
    base=(s.ROOT/'test.sfc').read_bytes()
    check(r.sha(apply(base))==SHA,'Unexpected queue diagnostic')
    result={}
    for route in ROUTES:
        a,b=[root/route/k for k in ('before','after')]
        busy,direct=route.startswith('busy/'),route.endswith('/direct')
        start=1142 if direct else 1652
        for p,digest in ((a,s.SHA),(b,SHA)):
            check((p/'sha256.txt').read_text()==digest and
                  (p/'initial.srm').read_bytes()==driver.batteries()['roll4']==(p/'final.srm').read_bytes(),
                  'Wrong battery or image')
        def pairs(key):
            return [[(f,v) for f,k,v in r.read_trace(p) if k==key] for p in (a,b)]
        old,new=pairs('state')
        check(old==new and len(old)==2681,'Changed state')
        old,new=pairs('queue')
        check(old==new==[(start-1,'00FF 0000 0002 00')],'Expected an empty natural queue')
        old,new=pairs('occupied')
        check(old==new==([(start-1,'3BB0 0002 '+('2814' if direct else '0000')+' 00')] if busy else []),
              'Unexpected forced request')
        old,new=[[(f,v.split()[0],*v.split()[3:]) for f,v in rows] for rows in pairs('dma')]
        if busy:
            job=(start,'C5F4E0','7760','7E372C','0002')
            check(old.count(job)==new.count(job)==1,'Interrupted existing request')
            fresh=(start+1,'5DA279','6800','D7F600','06C0')
            check(new.count(fresh)==1 and old==[i for i in new if i!=fresh],'Wrong retry')
        else:
            check(old==new and old.count((start,'5DA279','6800','D7F600','06C0'))==1,'Changed natural DMA')
        old,new=[[(f,v.rsplit(' ',1)[0]) for f,v in rows] for rows in pairs('beam')]
        delta=[(x,y) for x,y in zip(old,new) if x!=y]
        check(len(old)==len(new) and delta==([((start,'15 245'),(start,'15 230')),
              ((start+1,'15 234'),(start+1,'15 260'))] if busy else []),'Changed display schedule')
        line=[v for f,v in pairs('beam')[1] if f==start+int(busy) and v.startswith('15 ')]
        check(len(line)==1 and int(line[0].split()[1])<=260,'Late unblank')
        for f in [300,*range(720,3361,60)]:
            check((a/f'{f}.party').read_bytes()==(b/f'{f}.party').read_bytes(),'Party or RNG changed')
            v=bytearray((a/f'{f}.vram').read_bytes())
            if busy and not direct and 1680<=f<=2760:
                atlas=s.skill.category.pack()[0]
                check(v[0x6800:0x6ec0]!=atlas,'Forced case did not reproduce')
                v[0x6800:0x6ec0]=atlas
            check(len(v)==65536 and v==(b/f'{f}.vram').read_bytes(),'Unexpected graphics')
        if direct:
            for i in range(10):
                s.skill.screen(a,b,1200+90*i,cursor=i)
        else:
            s.skill.screen(a,b,1680)
        result[route]=dict(states=2681,frames=46,refresh_frame=start+int(busy),unblank=line[0])
    return result


def gallery(root=ROOT/'retry'):
    import json
    report=verify(root)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Skills queue diagnostic</title><style>
body{max-width:1100px;margin:auto;padding:3%;font:17px/1.5 system-ui;background:#152933;color:#f4edcf}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(400px,100%),1fr));gap:25px}
figure{margin:0}a,small{color:#a9e8d9}img{width:100%;image-rendering:pixelated}</style>
<main><small>SKILLS / DIAGNOSTIC ONLY</small><h1>What happens if the transfer queue is occupied?</h1>
<p>The first pair uses the ordinary route. The second deliberately inserts a two-byte transfer at the instant Skills opens after Equipment. The last pair tests direct entry with the same intervention.</p>
<p>The retry preserves the first request and restores all labels. The display resumes near the end of scanline 260. This change remains experimental.</p>''']
    for route,label,f in [('normal/equipment','Souffle after Equipment · ordinary route',1680),
                         ('busy/equipment','Souffle after Equipment · forced contention',1680),
                         ('busy/direct','Katarina direct · forced contention',1200)]:
        page.append(f'<h2>{label}</h2><section>')
        for side,title in (('before','Redwood Skills'),('after','Conditional retry')):
            path=f'{route}/{side}/{f}.png'
            page.append(f'<figure><figcaption>{title}</figcaption><a href="{path}"><img src="{path}" alt="{label} {title}"></a></figure>')
        page.append('</section>')
    (root/'index.html').write_text(''.join(page)+'<p><a href="results.json">Results</a></p></main></html>')
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
