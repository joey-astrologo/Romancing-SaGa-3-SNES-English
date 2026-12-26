"""Check the natural rescue and the isolated Godwin paths."""
from itertools import groupby
from . import larkspur_rescue_run as u,anemone_check as field
from .remaster import check

s,r=u.s,u.r
b,ROOT=s.b,s.FINAL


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
    check(r.sha(cart)==s.SHA and(root/'selector/sha256.txt').read_text()==s.SHA,'Different selector image')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(b.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Different selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)


RETURN={'rescue':143771,'julian':146520,'monika':147420}
HANDOFF=('75829D','7582A3','7582A8','7582AB')
ORIGIN={47293:(72,31),47300:(88,135),47305:(72,31),47327:(16,135),
        47341:(16,15),47355:(88,135),47363:(72,31),47381:(96,135)}
RETAIN={47300:(47293,0),47305:(47300,0),47341:(47327,1),47363:(47355,1)}


def visit(folder,route,name,digest,en):
    tape,shots=u.plan(route,en)
    start=u.start(route,name)
    rows=field.kc.read(folder,digest,tape,shots,start)
    role=u.changes(route,name)
    state=u.state(route,name)
    initial=bytearray((state.parent/f'w{start}.bin').read_bytes())
    check(r.sha(initial)==(u.u.RAM_SHA if start==u.u.START else u.STARTS[start][2]),'Changed approach')
    for k,v in role.items():
        initial[k:k+len(v)]=v
    check(initial==(folder/f'w{start}.bin').read_bytes()and r.sha(initial)==rows[0][13],'Incorrect setup')
    events=[(start,'4A1')]
    if route=='walk':
        check(rows[u.FAR-start][13]==u.STARTS[u.FAR][2]and rows[-1][2:5]==['135','176','352'],
              'Wrong flame approach')
    elif route=='rescue':
        events.extend([(143213,'4A7'),(143759,'B39'),(143761,'B3A'),(143768,'B3B')])
        if name=='stock':
            check(rows[u.NEAR-start][13]==u.STARTS[u.NEAR][2],'Wrong rescue approach')
        final=(folder/f'w{len(tape)-1}.bin').read_bytes()
        check(final[0xf080]==6 and final[0xf485]==0xa0 and final[0xf300:0xf308]==u.q.names.encoded(0,name),
              'Wrong rescue outcome')
    else:
        events.append((145803,'4A5'))
        if route.startswith('monika'):
            events.append((145973,'4A6'))
        if route.endswith('_pair'):
            events.append(((147248 if en else 147244)if route=='monika_pair'else 146343,'4AB'))
    check([(int(next(g)[0]),k)for k,g in groupby(rows,key=lambda x:x[1])]==events,'Wrong event sequence')
    first=events[1][0]if len(events)>1 else len(tape)
    check(all(x[7]==str(int(first<=int(x[0])<RETURN.get(route,len(tape))))for x in rows),'Changed return')
    return rows


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong joined trial')
    for pos,raw in s.event(b.read())['edits']:
        check(cart[pos:pos+len(raw)]==raw,'Wrong Godwin scripts')
    screens=frames=cases=0
    for route,name in u.cases():
        old,new=reference/'trial'/route/name,folder/route/name
        left=visit(old,route,name,s.SHA,True)
        right=visit(new,route,name,digest,True)
        check(left==right,'Changed joined trace '+route+' '+name)
        tape,shots=u.plan(route)
        for file in ['core.json',*[f't{t}.png'for t in [*shots,len(tape)]]]:
            check((old/file).read_bytes()==(new/file).read_bytes(),'Changed joined picture')
        cases+=1
        frames+=len(right)
        screens+=len(shots)+1
    return dict(routes=cases,frames=frames,screens=screens)


def art(folder,route,name,t):
    if route=='rescue':
        item=(47381,int(t==143720))
    elif t==145940:
        item=(47293,0)
    elif route.startswith('monika'):
        k=(t-146120)//180
        item=((47327,47341,47355,47363)[k//2],k%2)
    else:
        item=(47300,0)if t==146120 else(47305,int(t==146480))
    parts=[item]
    if item[0]in RETAIN:
        parts.append(RETAIN[item[0]])
    who='Julian'if name in ('stock','typed')else name
    field.ink(folder,t,[(*ORIGIN[k],tuple(line.replace('@',who)for line in s.PAGES[k][i]))for k,i in parts])


def pair(root,info,route,name):
    old,new=[root/k/route/name for k in ('control','trial')]
    left=visit(old,route,name,b.SHA,False)
    right=visit(new,route,name,s.SHA,True)
    tape,shots=u.plan(route)
    if route=='walk':
        check(left==right,'Changed ordinary encounter')
    check([int(x[0])for x,y in zip(left,right)if x[14]!=y[14]]==
          ([143570,143571,143572]if route=='rescue'else []),'Changed controllers')
    for x,y in zip(left,right):
        t=int(x[0])
        check(x[0]==y[0]and x[2:5]==y[2:5]and x[7]==y[7]and x[9:13]==y[9:13],'Changed gameplay')
        if x[1]!=y[1]:
            check(route=='monika_pair'and 147244<=t<147248 and x[1]=='4AB'and x[5]=='436D76'and
                  y[1]=='4A6'and y[5]==HANDOFF[t-147244],'Unaccounted handoff')
        if x[8]!=y[8]:
            check(x[1]=='4A7'and x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed575,
                  'Unexpected player lookup')
        n=int(y[1],16)
        if n in info['events']:
            lo,hi=info['events'][n]
            check(lo<=int(y[5],16)<=hi and int(y[6],16)==hi&65535,'Wrong text bounds')
        elif n==0xb3b and t>=143771:
            check(x[5:7]==['FC3A2D','3A2D']and y[5:7]==['FC96B5','96B5'],'Changed recruitment return')
        else:
            check(x[5:7]==y[5:7],'Unexpected cursor change')
    for t in [*shots,len(tape)]:
        if route=='walk'or t==len(tape):
            check((old/f't{t}.png').read_bytes()==(new/f't{t}.png').read_bytes(),'Different outside scene')
        else:
            art(new,route,name,t)
        tick=min(t,len(tape)-1)
        a,c=[(path/f'w{tick}.bin').read_bytes()for path in (old,new)]
        check(a[0xf000:0xfb00]==c[0xf000:0xfb00],'Changed party or flags')
    return len(right),len(shots)if route!='walk'else 0,{int(x[5],16)for x in right}


def verify(root=ROOT):
    report=probes(root)
    info=s.event(b.read())
    pairs=frames=panels=0
    seen=set()
    for route,name in u.cases():
        n,k,marks=pair(root,info,route,name)
        frames+=n
        panels+=k
        pairs+=1
        seen.update(marks)
    check(set(info['marks'])<=seen,'Missed text blocks')
    check(len({(root/'trial/rescue'/name/'t143360.png').read_bytes()for name in ('stock','typed')})==1,
          'Different typed Julian')
    return dict(report,pairs=pairs,frames=frames,panels=panels,marks=len(info['marks']))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Monika’s rescue · Godwin’s hideout</title><style>{STYLE}</style><main>
<small>4A5 / 4A6 / 4A7 · SNES9X</small><h1>Monika’s rescue</h1>
<p>Julian reaches Monika on the original cave state using the controller alone. Her English reply follows the two Steam pages. The Japanese middle page is shown separately.</p>''']
    def pair(route,t):
        out.append('<section>')
        for side,label in [('control','Before'),('trial','After')]:
            out.append(pic(root,root/side/route/'stock'/f't{t}.png',f'{label} · {t:,}'))
        out.append('</section>')
    pair('rescue',143360)
    out.append('<section>'+pic(root,root/'control/rescue/stock/t143540.png','Japanese only · 143,540')+
               '<p>The SFC has a separate thank-you here. On the English cartridge Monika is already describing Godwin’s whereabouts.</p></section>')
    pair('rescue',143720)
    pair('rescue',143995)
    out.append('<h2>Live name · assisted spellings</h2><p>Four tests change the stored name at the same point in the walk. Original and typed Julian match exactly.</p>')
    for first,last in [('typed','Luna'),('I','WWWWWWWW')]:
        out.append('<section>')
        for name in (first,last):
            out.append(pic(root,root/'trial/rescue'/name/'t143360.png','Typed Julian'if name=='typed'else name))
        out.append('</section>')
    out.append('<h2>Unassisted control · the flame encounter</h2><p>These visits take the other fork and reach a battle. Every recorded frame’s WRAM matches. The Broadsword label is still Japanese here.</p>')
    pair('walk',145433)
    pair('walk',145800)
    out.append('<h2>4A5 · Julian confronts Godwin · assisted</h2><p>The test moves the flame 32 pixels right so Julian can walk to Godwin. This isolates the conversation from the preceding battle. The cartridge keeps the original encounter.</p>')
    for t in u.plan('julian')[1]:
        pair('julian',t)
    out.append('<h2>4A6 · Monika’s appeal · assisted</h2><p>The alternate role uses the same room and sprites. Every sentence retains Steam punctuation. Both versions wait for the player to advance.</p>')
    for t in u.plan('monika')[1]:
        pair('monika',t)
    out.append('<h2>With the other character present · assisted</h2><p>These tests set the other character’s presence flag. Both enter the original next scene. The final English words on Monika’s branch take four more frames to draw before the same wait.</p>')
    for route in ('julian_pair','monika_pair'):
        pair(route,len(u.plan(route)[0]))
    return ''.join(out)+'</main></html>'
