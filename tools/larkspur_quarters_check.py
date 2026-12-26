"""Check the Julian palace approaches, conditional greetings and two ways out."""
from PIL import Image
from . import larkspur_quarters_run as u,larkspur_quarters as s,larkspur_pub_check as pub,anemone_check as field
from .remaster import check

b,r,ROOT=u.b,u.r,s.FINAL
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


ITEMS={'guard':[(52444,0),(52444,1)],'brother':[(52087,0),(52087,1)],'name':[(52105,0)],
       'lady':[(52111,0)],'morning':[],'escape':[(52126,0),(52138,0),(52138,1),(52148,0),(52158,0),(52158,1),(52158,1)]}
ORIGIN={52444:(16,119),52087:(16,23),52105:(16,39),52111:(16,23),52126:(16,23),52138:(40,135),
        52148:(16,39),52158:(16,135)}
ACTIVE={'guard':(137751,138115),'morning':(137751,137935),'name':(137755,137960),
        'brother':(137755,138140),'lady':(137755,139944),'escape':(137755,139176)}
STORY={'guard':('44F',),'morning':('450',),'name':('43A',),'brother':('432','439'),
       'lady':('43A','43B','49F','4A1'),'escape':('43A','43C','431','B39','B3A','B3B')}


def approach(folder,digest):
    path=folder/'door'
    check(r.sha((path/f's{u.START}.bin').read_bytes())==u.STATE_SHA,'Wrong Julian checkpoint')
    check(r.sha((path/f'w{u.START}.bin').read_bytes())==u.RAM_SHA,'Wrong Julian RAM')
    tape=u.TAPE+b'\xff'*10
    rows=field.kc.read(path,digest,tape,[],u.FIRST)
    check(rows[u.START-u.FIRST][13]==u.RAM_SHA,'Wrong entrance trace')
    return rows


def read(folder,digest,route,name,en):
    buttons,shots=u.plan(route,en)
    sub=folder/route/name
    rows=field.kc.read(sub,digest,buttons,shots,u.START)
    data=bytearray((folder/f'door/w{u.START}.bin').read_bytes())
    data[0xf300:0xf308]=u.names.encoded(0,name)
    for addr,val in u.FLAGS.get(route,{}).items():
        data[addr]=val
    check(data==(sub/f'w{u.START}.bin').read_bytes()and rows[0][13]==r.sha(data),'Different role')
    first,last=ACTIVE[route]
    check(all(x[7]==str(int(first<=int(x[0])<last))for x in rows),'Changed return frame')
    check(tuple(x[1]for prev,x in zip(rows,rows[1:])if x[1]!=prev[1])==STORY[route],'Wrong branch')
    if route=='lady':
        check(rows[137957-u.START][1]=='49F'and rows[139710-u.START][1]=='4A1','Changed forest timing')
    if route=='escape':
        end=(sub/f'w{len(buttons)-1}.bin').read_bytes()
        check(rows[-1][2]=='05F'and end[0xf080]==6 and end[0xf4aa]==0x80,'Failed palace exit')
    return rows


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Different palace image')
    for addr,raw in s.event(b.read())['edits']:
        check(cart[addr:addr+len(raw)]==raw,'Changed palace script')
    orig=reference/'trial'
    check(approach(folder,digest)==approach(orig,s.SHA),'Different palace approach')
    count=frames=screens=0
    for route,name in u.cases():
        rows=read(folder,digest,route,name,True)
        check(rows==read(orig,s.SHA,route,name,True),'Changed combined quarters trace')
        keys,shots=u.plan(route,True)
        for file in ['core.json',*[f't{i}.png'for i in [*shots,len(keys)]]]:
            check((folder/route/name/file).read_bytes()==(orig/route/name/file).read_bytes(),'Different palace image')
        frames+=len(rows)
        screens+=len(shots)+1
        count+=1
    return dict(routes=count,frames=frames,screens=screens)


def artwork(folder,t,item,name):
    items=[item]
    if item[0]==52138:
        items.append((52126,0))
    if item[0]==52158:
        items.append((52148,0))
    who='Julian'if name in ('typed','stock')else name
    field.ink(folder,t,[(*ORIGIN[k],tuple(line.replace('@',who)for line in s.PAGES[k][i]))for k,i in items])


def verify(root=ROOT):
    info=s.event(b.read())
    report=probes(root)
    count=frames=panels=0
    seen=set()
    folders=[root/k for k in ('control','trial')]
    a,c=[approach(folder,digest)for folder,digest in zip(folders,(b.SHA,s.SHA))]
    check(a==c,'Approach changed')
    for route,name in u.cases():
        before,after=[path/route/name for path in folders]
        left,right=[read(folder,digest,route,name,en)for folder,digest,en in zip(folders,(b.SHA,s.SHA),(False,True))]
        for x,y in zip(left,right):
            check(x[:5]==y[:5]and x[7]==y[7]and x[9:13]==y[9:13],'Different palace gameplay')
            if x[8]!=y[8]:
                check(x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed575,'Wrong substitution')
        press={'guard':137929,'brother':137954,'escape':138874}.get(route)
        check([int(x[0])for x,y in zip(left,right)if x[14]!=y[14]]==
              (list(range(press,press+3))if press else []),'Wrong confirmation')
        items=ITEMS[route]
        hits={int(x[5],16)for x in right}&set(info['marks'])
        check(hits=={m for k,i in items for m in info['paths'][k]},'Incomplete letters')
        seen.update(hits)
        keys,shots=u.plan(route,True)
        for tick,item in zip(shots,items):
            check(int(right[tick-u.START][5],16)==info['waits'][item],'Wrong speech page')
            artwork(after,tick,item,name)
        for tick in [*shots,len(keys)-1]:
            a,c=[(path/f'w{tick}.bin').read_bytes()for path in (before,after)]
            check(a[0xf000:0xfb00]==c[0xf000:0xfb00],'Changed party or flags')
        for tick in [*shots[len(items):],len(keys)]:
            check((before/f't{tick}.png').read_bytes()==(after/f't{tick}.png').read_bytes(),'Changed surroundings')
        frames+=len(right)
        panels+=len(items)
        count+=1
    check(seen==set(info['marks']),'Missing palace letter')
    return dict(report,pairs=count,frames=frames,panels=panels,marks=len(seen))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Monika’s quarters</title><style>{STYLE}</style><main>
<small>LOANNE / JULIAN / SNES9X</small><h1>Monika’s quarters</h1>
<p>Julian walks from the palace checkpoint at 135,253. Both visits below use ordinary controls. The other routes exercise the same room with temporary flags.</p>''']
    for route,title,caption in [
        ('guard','44F · The attendant','Steam separates the two sentences. The trial adds one advance, and control returns on the same tick.'),
        ('lady','43B · An invitation','Both paths reach the forest on the same input. The last pair shows the still-untranslated follow-up in 49F.'),
        ('morning','450 · Alternate greeting','A role flag selects the already translated greeting. Both images must match.'),
        ('brother','439 · A day off','The Mikhail flag selects this advice. An additional advance matches Steam.'),
        ('name','43A · A quiet moment','At the earlier story stage, Monika calls Julian by his live name.'),
        ('escape','43C · A plea for help','The later story flag starts the escape. The remaster gives Julian two pages for his reply instead of three. The last pair shows Monika joining him outside.')]:
        if route=='morning':
            out.append('<h2>Separate story and role fixtures</h2>')
        out.append(f'<h2>{title}</h2><p>{caption}</p>')
        keys,shots=u.plan(route,True)
        for t in (shots[:2]if route=='lady'else [*shots,len(keys)]if route=='escape'else shots):
            out.append('<section>')
            for side,label in [('control','Before'),('trial','After')]:
                out.append(pic(root,root/side/route/'stock'/f't{t}.png',f'{label} · {t:,}'))
            out.append('</section>')
    out.append('<h2>Player name samples</h2><p>The name bytes are changed once for these checks. Both spellings use the same Bold font.</p>')
    for route,t in [('name',137919),('escape',137919),('escape',138459)]:
        out.append('<section>')
        for name in ('I','WWWWWWWW'):
            out.append(pic(root,root/'trial'/route/name/f't{t}.png',name))
        out.append('</section>')
    return ''.join(out)+'</main></html>'
