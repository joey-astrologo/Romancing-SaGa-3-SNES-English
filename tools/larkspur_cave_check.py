"""Validate Julian's cave visits, the assisted role branches and three choices."""
from itertools import groupby
from . import larkspur_cave_run as u,larkspur_pub_check as pub,anemone_check as field
from .remaster import check

s,r=u.s,u.r
b,ROOT=s.m.b,s.FINAL


def probes(root=ROOT,*,record=False):
    from . import directory_trial as d,lotan_check,cosmos_check as cc
    base=s.parent()
    info=s.event(base)
    cart=s.build(base)
    if record:
        root.mkdir(parents=True,exist_ok=True)
        cc.run.probe(root/'bank',cart,fixture='cosmos.lua')
        d.sweep(root,cart,[],direct=True)
    marks=[m for layer in b.fields()for m in layer['marks']if m>>16==0x75]+s.m.event(b.read())['marks']+info['marks']
    report=cc.probes(root/'bank',s.SHA,marks)
    for address,raw in s.p.edits(b.f.n.read(),marks):
        check(cart[address:address+len(raw)]==raw,'Wrong Cosmos bitmap or hook')
    check(r.sha(cart)==s.SHA and(root/'selector/sha256.txt').read_text()==s.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(s.m.FINAL/'selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Different selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)


EXITS={'exit':141016,'both':142918,'cancel':143374,'monika':143430,'julian':143430}
SONGS={'new':[(143373,'8BF'),(143374,'8C5'),(143375,'8C6')],'old':[(143403,'8C1')]}


def trace(folder,route,digest,en):
    tape,shots=u.plan(route,en)
    rows=field.kc.read(folder,digest,tape,shots,u.START)
    start=bytearray((u.STATE.parent/f'w{u.START}.bin').read_bytes())
    check(r.sha(u.STATE.read_bytes())==u.STATE_SHA and r.sha(start)==u.RAM_SHA,'Wrong cave entrance')
    for addr,raw in u.setup(route).items():
        start[addr:addr+len(raw)]=raw
    check((folder/f'w{u.START}.bin').read_bytes()==start and rows[0][13]==r.sha(start),'Wrong cave role')
    visits=[(u.START,'4A1')]
    if route=='exit':
        visits.append((140874,'4A9'))
    else:
        visits.append((142416,'4A2'))
        if route!='monika':
            visits.append((142420,'4A3'))
        if route=='both':
            visits.append((142421,'4A4'))
        visits.append((142597 if route=='both'else 143104,'8BD'))
        visits.extend(SONGS.get(route,[]))
    check([(int(next(g)[0]),event)for event,g in groupby(rows,key=lambda x:x[1])]==visits,'Wrong encounter')
    check(all(z[7]==str(int(visits[1][0]<=int(z[0])<EXITS.get(route,len(tape))))for z in rows),'Changed field return')
    if route=='both':
        pc='7593D4'if en else'FB389E'
        check([int(z[0])for z in rows if z[5]==pc]==list(range(142461,142527)),'Wrong timed hold')
        check(rows[142532-u.START][5]==('7593E7'if en else'FB38A2'),'Wrong manual wait')
    return rows


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong joined image')
    for pos,raw in s.event(s.parent())['edits']:
        check(cart[pos:pos+len(raw)]==raw,'Changed cave overlay')
    frames=screens=0
    for route in u.ROUTES:
        old,new=reference/'trial'/route,folder/route
        tape,shots=u.plan(route)
        left,right=trace(old,route,s.SHA,True),trace(new,route,digest,True)
        check(left==right,'Changed joined cave walk')
        for file in ['core.json',*[f't{n}.png'for n in [*shots,len(tape)]]]:
            check((old/file).read_bytes()==(new/file).read_bytes(),'Changed combined picture')
        frames+=len(right)
        screens+=len(shots)+1
    return dict(routes=len(u.ROUTES),frames=frames,screens=screens)


def artwork(folder,route,t):
    parts=[]
    if route=='exit':
        parts=[(47444,0,40,39)]
    elif route=='both':
        if t<=142549:
            parts=[(47274,0,16,135)]
            if t==142549:
                parts.append((47280,0,16,183))
        elif t==142719:
            parts=[(47285,0,16,135),(17319,0,16,151)]
        else:
            parts=[(17319,0,16,135)]
    else:
        monika=route=='monika'
        if t<=143229:
            parts.append((47216 if monika else 47244,0,96,135))
        if t in (142719,142889,143059):
            parts.append((47220 if monika else 47252,(t-142719)//170,16,15))
        if t>=143229:
            parts.extend([(47236 if monika else 47266,0,16,15),(17319,0,16,31)])
    selected=None
    if t in (142834,142904,143344,143414,143386):
        x,y=(16,151)if route=='both'else (96,135)
        parts.extend((n,0,x,y+i*16)for i,n in enumerate((17323,17325,17327)))
        selected={142834:17323,142904:17327,143344:17323,143414:17327,143386:17325}[t]
    pulse={142834:(149,148),142904:(141,139),143344:(182,180),143414:(174,172),143386:(141,139)}
    if route=='monika':
        pulse.update({143344:(165,164),143414:(157,156)})
    want=set()
    for k,page,x,y in parts:
        color=(255,*pulse[t])if k==selected else(255,255,255)
        for i,row in enumerate(s.PAGES[k][page]):
            want.update((a,b,color)for a,b in pub.ink.ink(row,x,y+16*i))
    im=pub.image(folder,t)
    got={(i%256,i//256,c)for i,c in enumerate(im.getdata())if c[0]==255 and abs(c[1]-c[2])<=2}
    check(got==want,f'Changed {route} text at {t}')


def pair(root,info,route):
    old,new=[root/k/route for k in ('control','trial')]
    left,right=trace(old,route,s.m.SHA,False),trace(new,route,s.SHA,True)
    tape,shots=u.plan(route)
    check([int(x[0])for x,y in zip(left,right)if x[14]!=y[14]]==
          ([]if route in ('exit','both')else list(range(142924,142927))),'Wrong added advance')
    for x,y in zip(left,right):
        check(x[:5]==y[:5]and x[7]==y[7]and x[9:13]==y[9:13],'Changed gameplay')
        if x[8]!=y[8]:
            check(x[1]=='4A9'and x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed570,
                  'Changed fixed name')
        n=int(y[1],16)
        if n in info['events']:
            if n==0x8bd and y[7]=='0':
                n={'monika':0x4a2,'both':0x4a4}.get(route,0x4a3)
            lo,hi=info['events'][n]
            check(lo<=int(y[5],16)<=hi and int(y[6],16)==hi&65535,'Bad script cursor')
        else:
            check(x[5:7]==y[5:7],'Changed original cursor')
    panels=0
    for t in [*shots,len(tape)]:
        if t==len(tape)or t>=EXITS.get(route,len(tape)):
            check((old/f't{t}.png').read_bytes()==(new/f't{t}.png').read_bytes(),'Changed closing frame')
        else:
            artwork(new,route,t)
            panels+=1
        if t==143059:
            continue  # The original two-page explanation is still at its second pause.
        tick=min(t,len(tape)-1)
        a,c=[(path/f'w{tick}.bin').read_bytes()for path in (old,new)]
        check(a[0xf000:0xfb00]==c[0xf000:0xfb00],'Changed party, flags or inventory')
    return len(right),panels,{int(y[5],16)for y in right}


def verify(root=ROOT):
    report=probes(root)
    info=s.event(s.parent())
    frames=panels=0
    seen=set()
    for route in u.ROUTES:
        count,shots,hit=pair(root,info,route)
        frames+=count
        panels+=shots
        seen.update(hit)
    check(set(info['marks'])<=seen,'Missed English blocks')
    return dict(report,pairs=len(u.ROUTES),frames=frames,panels=panels,marks=len(info['marks']))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Godwin’s cave · The minstrel</title><style>{STYLE}</style><main>
<small>4A2–4A4 / 4A9 / 8BD · SNES9X</small><h1>The minstrel in Godwin’s cave</h1>
<p>Seven visits from Julian’s cave entrance. The two assisted visits are identified below. Each pair compares the same tick unless an extra Steam pause is shown. The earlier Monika pilot remains unchanged.</p>''']
    def pair(route,t,prior=None):
        out.append('<section>')
        for side,label,tick in [('control','Before',prior or t),('trial','After',t)]:
            out.append(pic(root,root/side/route/f't{tick}.png',f'{label} · {tick:,}'))
        out.append('</section>')
    out.append('<h2>4A9 · Wrong exit</h2><p>Julian tries to leave. His warning ends on A and the next steps still work.</p>')
    for t in (140984,141158):
        pair('exit',t)
    out.append('<h2>4A3 · Julian finds the minstrel</h2><p>Julian walks past the snakes and speaks to the prisoner on the second floor. Steam splits the long answer into two pages. The Japanese page shown twice stays up until the same final A press.</p>')
    for t in (142549,142719,142889,143059,143229):
        pair('julian',t,142889 if t==143059 else None)
    out.append('<h2>8BD · Three answers</h2><p>Each selection keeps the original action. The first two visits stop at the handoff to the original song routines. The third returns to the cave floor. B also closes the menu.</p>')
    for route,t in [('new',143344),('old',143386),('julian',143414),('julian',143528),('cancel',143574)]:
        pair(route,t)
    out.append('<h2>4A2 · Monika alone · assisted</h2><p>This sample changes the role, lead and name on the same Julian checkpoint. The on-screen sprite remains Julian’s. The additional English pause has the same placement as on his route.</p>')
    for t in (142549,142719,142889,143059,143229):
        pair('monika',t,142889 if t==143059 else None)
    out.append('<h2>4A4 · Together · assisted</h2><p>This visit sets only the check for Monika alongside Julian. The same lower window opens at its four-row size. The joke pauses for 66 samples and then waits for a button. The response menu scrolls just the lead-in off the top.</p>')
    for t in (142484,142549,142719,142834,142904):
        pair('both',t)
    return ''.join(out)+'</main></html>'
