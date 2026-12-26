"""Check live Loanne departure, invitation and recruitment scenes on Carnation."""
from functools import lru_cache
from PIL import Image,ImageChops
from . import larkspur_cross_run as u, larkspur_pub_check as pub, larkspur_table as table, anemone_check as field
from .remaster import check

s,b,r,ROOT=u.s,u.b,u.r,u.s.FINAL


def probes(root=ROOT,*,record=False):
    from . import directory_trial as d,lotan_check,cosmos_check as cc
    base=b.read()
    info=s.event(base)
    cart=s.build(base)
    if record:
        root.mkdir(parents=True,exist_ok=True)
        cc.run.probe(root/'bank',cart,fixture='cosmos.lua')
        d.sweep(root,cart,[],direct=True)
    marks=[m for layer in b.fields()for m in layer['marks']if m>>16==0x75]+info['marks']
    report=cc.probes(root/'bank',s.SHA,marks)
    for address,raw in s.p.edits(b.f.n.read(),marks):
        check(cart[address:address+len(raw)]==raw,'Wrong Cosmos bitmap or hook')
    check(r.sha(cart)==s.SHA and(root/'selector/sha256.txt').read_text()==s.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(b.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Different selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)

SPEAKER={49018:(80,135),49036:(48,39),49051:(80,135),49059:(48,39),
         49407:(80,31),49422:(96,135),49449:(80,31),49463:(96,135),49471:(80,31),
         49775:(64,135),49787:(32,39),49794:(64,135),49805:(32,39),49812:(32,39),49822:(16,39),49834:(48,135)}
RETAIN={49036:49018,49051:49036,49059:49051,49422:49407,49449:49422,49463:49449,49471:49463,49787:49775,49794:49787}
NATIVE={'khalid':(0x2418,0x2422,0x2440,0x2452,0x245b,0x246d,0x247e),
        'thomas':(0x27ab,0x27b5,0x27bf,0x27da,0x27e9,0x27fc,0x280c,0x2815,0x2827,0x2837),
        'accept':(0x2b4b,0x2b5b,0x2b6b,0x2b8d,0x2bb6,0x2bce),
        'decline':(0x2b4b,0x2b5b,0x2b6b,0x2b7c),'cancel':(0x2b4b,0x2b5b,0x2b6b,0x2b6b,0x2b7c)}
ACTIVE={'khalid':(77166,78362),'thomas':(115654,117330),'accept':(115588,116582),
        'decline':(115588,116232),'cancel':(115588,116232)}
PARTY={'khalid':(0,0,'1110c0'),'thomas':(0,0,'111c00'),'accept':(1,2,'1aac10')}
CUMIN=('055d1ad3582810e7738f10e0df6f27d6b6e05fc4369b84d2a287a708290b7cfd',
       '0704e8e7ac778e24782ce6683507f0cea6f0c29bd2da8cd92c5b39cff67b5812')


def pages(route):
    if route in ('khalid','thomas'):
        lines=s.JOBS[0x46a if route=='khalid'else 0x473]
    else:
        lines=(49775,49787,49794)+{'accept':s.JOBS[0x480],'decline':(49805,),'cancel':(49794,49805)}[route]
    return [(k,i)for k in lines for i in range(len(s.PAGES[k]))]


def artwork(folder,route,name,tick,item):
    who=('Khalid'if route=='khalid'else'Thomas')if name=='stock'else name
    line,page=item
    parts=[item]
    if line in RETAIN:
        parts.append((RETAIN[line],-1))
    want=set()
    for k,i in parts:
        x,y=SPEAKER[k]
        for n,row in enumerate(s.PAGES[k][i]):
            color=(255,255,255)
            if k==49794:
                selected=int(route!='accept'and tick==116044)
                if n==selected:
                    color=(255,97,98)if tick==115986 else (255,165,164)if selected else(255,141,139)
            want.update((a,b,color)for a,b in pub.ink.ink(row.replace('@',who),x,y+16*n))
    im=pub.image(folder,tick)
    got={(i%256,i//256,c)for i,c in enumerate(im.getdata())if c[0]==255 and abs(c[1]-c[2])<=2}
    check(want==got,f'Changed {route} {name} {item} at {tick} {len(want)} vs {len(got)}')


def read(folder,route,name,digest):
    state,lo,tape,shots=u.plan(route)
    rows=field.kc.read(folder,digest,tape,shots,lo)
    khalid=route=='khalid'
    first,last=ACTIVE[route]
    check(r.sha(state.read_bytes())==CUMIN[khalid]and
          all(x[7]==str(int(first<=int(x[0])<last))for x in rows),'Wrong route')
    start=bytearray((folder/f'w{lo}.bin').read_bytes())
    check(rows[0][13]==r.sha(start)and start[0xf300:0xf308]==u.t.names.encoded(4 if khalid else 3,name),
          'Wrong initial name')
    end=(folder/f'w{len(tape)-1}.bin').read_bytes()
    check((end[0xf080],end[0xf100],end[0xf482:0xf485].hex())==PARTY.get(route,(0,0,'111c10'))and
          end[0xf300:0xf308]==start[0xf300:0xf308],'Wrong party')
    if khalid:
        start[0xf300:0xf308]=u.t.names.encoded(4,'stock')
        check(r.sha(start)=='45f4cc5ad574eec3049b11da54ee182d1e42e1d2bc44834717d0f2402b2854bc','Wrong Cumin turn')
    else:
        start[0xf300:0xf308]=u.t.names.encoded(3,'Luna')
        check(start==(state.parent/f'w{lo}.bin').read_bytes(),'Changed Thomas start')
    return rows


def joined(folder,cart,digest,*,reference=ROOT,only_natural=False):
    check(r.sha(cart)==digest,'Wrong joined image')
    for addr,raw in s.event(b.read())['edits']:
        check(cart[addr:addr+len(raw)]==raw,'Changed pub overlay')
    frames=screens=cases=0
    for route,name in u.cases(only_natural):
        _,_,tape,shots=u.plan(route)
        old,new=reference/'trial'/route/name,folder/route/name
        rows=read(new,route,name,digest)
        check(rows==read(old,route,name,s.SHA),'Changed joined trace')
        for filename in ['core.json',*[f't{i}.png'for i in [*shots,len(tape)]]]:
            check((old/filename).read_bytes()==(new/filename).read_bytes(),'Changed joined screen')
        screens+=len(shots)+1
        frames+=len(rows)
        cases+=1
    return dict(frames=frames,screens=screens,routes=cases)


@lru_cache(maxsize=3)
def phases(dx,dy):
    from .larkspur_lance_check import LAMP
    boxes=tuple((x,y+max(0,-dy-y),w,h)for x,y,w,h in LAMP)
    moved=tuple((x+dx,y+dy,w+dx,h+dy)for x,y,w,h in boxes)
    known=set()
    for t in range(120251,120449):
        with Image.open(table.FINAL/f'lamps/frame{t}.png')as im:
            known.add(tuple(im.convert('RGB').crop(box).tobytes()for box in boxes))
    return moved,known


def lamp_proof(old,new,route,tick):
    a,c=[pub.image(path,tick)for path in (old,new)]
    d=ImageChops.difference(a,c)
    check(sum(bool(any(p))for p in d.getdata())=={'khalid':45,'accept':58}.get(route,62),'Wrong lamp count')
    boxes,known=phases(*{'khalid':(0,-40),'thomas':(-48,32)}.get(route,(-48,0)))
    check(tuple(c.crop(box).tobytes()for box in boxes)in known,'Unknown lamp phase')
    for box in boxes:
        d.paste((0,0,0),box)
    check(not d.getbbox(),'Wrong field graphics')


def pair(root,route,name,info):
    old,new=[root/k/route/name for k in ('control','trial')]
    left=read(old,route,name,b.SHA)
    right=read(new,route,name,s.SHA)
    state,lo,tape,shots=u.plan(route)
    calls=[]
    for x,y in zip(left,right):
        check(x[2:5]==y[2:5]and x[7]==y[7]and x[9:13]==y[9:13]and x[14]==y[14],'Changed gameplay')
        tick=int(x[0])
        if route=='thomas'and tick>=115985:
            check(x[1]=='B8B'and y[1]=='473','Wrong suffix dispatch')
        else:
            check(x[1]==y[1],'Different event')
        if x[8]!=y[8]:
            check(x[8]=='1'and y[8]=='0','Changed call depth')
            if not 0x7ed56d<=int(x[5],16)<=0x7ed575:
                calls.append((tick,x[5]))
        if int(y[1],16)in info['events']:
            first,end=info['events'][int(y[1],16)]
            check(first<=int(y[5],16)<=end and end&65535==int(y[6],16),'Changed bounds')
    check(calls==([(115985+i,'FCD9'+v)for i,v in enumerate(('CD','D2','D7','DC','DD','DE'))]
                  if route=='thomas'else []),'Wrong suffix call')
    if route in ('accept','decline','cancel'):
        for pc,start,end in (('FB2B4B',115618,115748),('FB2B6B',115932,116068)):
            for rows,target in [(left,pc),(right,{'FB2B4B':'755DD9','FB2B6B':'755E73'}[pc])]:
                check([int(x[0])for x in rows if x[5]==target]==list(range(start,end)),'Offer timing')
    items=pages(route)
    check(len(items)==len(shots)==len(NATIVE[route]),'Missing page')
    for t,item,pc in zip(shots,items,NATIVE[route]):
        check(int(left[t-lo][5],16)==0xfb0000+pc and
              int(right[t-lo][5],16)==info['waits'][item],'Wrong crossed plans hold')
        artwork(new,route,name,t,item)
    for t in [*shots,len(tape)-1]:
        a,c=[(d/f'w{t}.bin').read_bytes()for d in (old,new)]
        check(a[0xf000:0xfb00]==c[0xf000:0xfb00]and a[0xd3bf:0xd3c2]==c[0xd3bf:0xd3c2],'Changed recruitment')
    lamp_proof(old,new,route,len(tape))
    marks={int(x[5],16)for x in right}&set(info['marks'])
    check(marks=={m for k,i in items for m in info['paths'][k]},'Missed blocks')
    return len(right),len(items),marks


def verify(root=ROOT):
    info=s.event(b.read())
    report=probes(root)
    count=frames=screens=0
    seen=set()
    for route,name in u.cases():
        n,m,hits=pair(root,route,name,info)
        count+=1
        frames+=n
        screens+=m
        seen.update(hits)
    check(seen==set(info['marks']),'Incomplete pub routes')
    return dict(report,pairs=count,frames=frames,panels=screens,marks=len(seen))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Crossed travel plans</title><style>{STYLE}</style><main>
<small>LOANNE / PUB / SNES9X</small><h1>Crossed travel plans</h1>
<p>Both recordings start at the same pub checkpoint and use the same buttons. Khalid keeps his default name. Thomas uses Luna from the keyboard. Player names in the final section are separate test inputs.</p>''']
    def panel(route,tick,name):
        out.append('<section>')
        for side,title in [('control','Before'),('trial','After')]:
            out.append(pic(root,root/side/route/name/f't{tick}.png',f'{title} · {tick:,}'))
        out.append('</section>')
    for route,title,desc,skip in [
        ('khalid','46A · Khalid talks to Thomas','Thomas offers Khalid a trip to Pidona.',0),
        ('thomas','473 · Thomas talks to Khalid',
        'Steam gives Thomas two pages for his answer and Khalid three for his. The Japanese text gives Thomas three and Khalid two. The change of speaker at 116,430 follows the Steam pauses.',0),
        ('accept','47F → 480 · Thomas talks to Ellen','The invitation brings Ellen and Sarah into the party.',0),
        ('decline','47F · Say goodbye','Down highlights the second choice. The two sisters stay.',2),
        ('cancel','47F · Press B, then Down','B leaves the choice open. Down and A still select the farewell.',2)]:
        out.append(f'<h2>{title}</h2><p>{desc}</p>')
        _,_,keys,shots=u.plan(route)
        for tick in [*shots[skip:],len(keys)]:
            panel(route,tick,u.NATURAL[route])
    out.append('<h2>Player names · assisted spellings</h2><p>These recordings change only the eight name bytes before resuming the walk.</p>')
    for route,tick in [('khalid',77302),('thomas',115790),('decline',116204)]:
        out.append('<section>')
        for name in ('I','WWWWWWWW'):
            out.append(pic(root,root/'trial'/route/name/f't{tick}.png',f'{name} · {tick:,}'))
        out.append('</section>')
    return ''.join(out)+'</main></html>'
