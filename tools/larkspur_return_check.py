"""Check each audience from the throne room entrance through the exit."""
from itertools import groupby
from . import larkspur_return_run as u,anemone_check as field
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


STATE={
    'pair':'e8541690c552013fc642d0f2f3e2baa877b007b59828060110dfd6915219b02a',
    'trio':'c72a148fa621a1f1a4cd41b212d92eaca7261436133ac9840d7a4f4d26feecac',
    'julian':'47caea67b31aafaafe5b20eaeaa3b3cd8820ff5340e82cc1e7d3ab72754a42ee',
    'julian3':'f1f2486c7eda1242f7dc83d702232780ff88cde2d4ef843c6dbbbc068e215ffb',
    'monika':'289b2f3fbf9748aa8d2b26f5da6dc5f7735e6bf377d4b3d2838d4940d04a1569',
    'monika3':'b8d679e7113433fc180f2cf0c60472a82e82e6d28c4d770752fc72d6d5e9e337'}
EXITS={'pair':146915,'trio':148315,'julian':150228,'julian3':151059,'monika':151129,'monika3':151960}
TRIO=['4A2','4A3','4A4','8BD','8C1','8C0','B4D','B39','B3A','B3C']


def path(route):
    if route in u.NATURAL:
        return ['4A1','4A7','B39','B3A','B3B',*(TRIO if route=='trio'else []),'4AA']
    monika=route.startswith('monika')
    end=['4AC']if u.three(route)else ['4B0','4B1']if monika else ['4B0']
    return ['4A1','4A5',*(['4A6']if monika else []),'4AB',*end]


def visit(folder,route,name,digest,en):
    tape,shots=u.plan(route,en)
    lo,state=u.start(route,name)
    rows=field.kc.read(folder,digest,tape,shots,lo)
    entry=u.ENTRY[route]
    lead=6 if route.startswith('monika')else 0
    trio=u.three(route)
    prefix=path(route)
    check(r.sha(u.checkpoint(route).read_bytes())==STATE[route],'Wrong saved audience')
    expected=prefix if name=='stock'else prefix[-1:]
    check([k for k,_ in groupby(x[1]for x in rows)]==
          [*expected,'4AE'if trio else'4AD','885','B37',*(['4AF']if lead else [])],
          'Changed court visit '+route)
    check(rows[entry-lo][1]==('4AE'if trio else '4AD')and
          all(x[7]==str(int(int(x[0])<EXITS[route]))for x in rows[entry-lo:])and
          rows[-1][2:5]==['056'if lead else'051','104','296'],'Changed palace exit')
    state_at_entry=(folder/f'w{entry}.bin').read_bytes()
    check(rows[entry-lo][13]==r.sha(state_at_entry)and state_at_entry[0xf300:0xf308]==u.u.q.names.encoded(lead,name)
          and state_at_entry[0xf319]==(2+int(trio)if route in u.NATURAL else 1),'Wrong court name or party size')
    if name=='stock':
        check(rows[entry-lo-1][13]==r.sha((u.checkpoint(route).parent/f'w{entry-1}.bin').read_bytes()),
              'Changed approach to audience')
    else:
        check((folder/f'w{lo}.bin').read_bytes()==(state.parent/f'w{lo}.bin').read_bytes(),
              'Wrong spelling test setup')
    return rows


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong audience trial')
    for pos,raw in s.event(b.read())['edits']:
        check(cart[pos:pos+len(raw)]==raw,'Changed audience overlay')
    screens=frames=routes=0
    for route,name in u.cases():
        old,new=reference/'trial'/route/name,folder/route/name
        left=visit(old,route,name,s.SHA,True)
        right=visit(new,route,name,digest,True)
        check(left==right,'Changed audience trace '+route+' '+name)
        tape,shots=u.plan(route)
        for file in ['core.json',*[f't{t}.png'for t in [*shots,len(tape)]]]:
            check((old/file).read_bytes()==(new/file).read_bytes(),'Changed joined audience picture')
        routes+=1
        screens+=len(shots)+1
        frames+=len(right)
    return dict(routes=routes,frames=frames,screens=screens)


def pages(route):
    event=0x4ae if u.three(route)else 0x4ad
    return [(k,j)for k in s.JOBS[event]for j in range(len(s.PAGES[k]))]


def artwork(folder,t,item,route,name):
    k,j=item
    lead=6 if route.startswith('monika')else 0
    text=list(s.PAGES[k][j])
    for tag,(idx,label)in s.TAGS.items():
        use=name if lead==idx and name not in ('stock','typed')else label
        text=[v.replace(tag,use)for v in text]
    x,y=(56,159)if k==48083 else (16,63)
    field.ink(folder,t,[(x,y,tuple(text))])


def pair(root,info,route,name):
    old,new=[root/k/route/name for k in ('control','trial')]
    left=visit(old,route,name,b.SHA,False)
    right=visit(new,route,name,s.SHA,True)
    keys,shots=u.plan(route)
    prior=u.plan(route,False)[1]
    entry=u.ENTRY[route]
    lo,_=u.start(route,name)
    check([int(x[0])for x,y in zip(left,right)if x[14]!=y[14]]==
          [t+35+j for t in shots if t not in prior for j in range(3)],'Unexpected advances')
    first,end=info['events'][0x4ae if u.three(route)else 0x4ad]
    for x,y in zip(left,right):
        check(x[:5]==y[:5]and x[7]==y[7]and x[9:13]==y[9:13],'Changed gameplay')
        if int(x[0])<entry:
            check(x==y,'Changed walk before audience')
            continue
        if x[8]!=y[8]:
            check(x[1]=='885'and 0x7ed56d<=int(x[5],16)<=0x7ed575 and x[8]=='1'and y[8]=='0',
                  'Unexpected character lookup')
        if y[5].startswith('75'):
            check(first<=int(y[5],16)<=end and int(y[6],16)==(end&65535),'Wrong relocated script')
        else:
            check(x[5:7]==y[5:7],'Changed call or return')
    for t,item in zip(shots,pages(route)):
        check(int(right[t-lo][5],16)==info['waits'][item],'Wrong manual page')
        artwork(new,t,item,route,name)
    for t in [*prior,len(keys)-1]:
        a,c=[(folder/f'w{t}.bin').read_bytes()for folder in (old,new)]
        check(a[0xf000:0xfb00]==c[0xf000:0xfb00],'Changed quest flags')
    check((old/f't{len(keys)}.png').read_bytes()==(new/f't{len(keys)}.png').read_bytes(),'Different palace picture')
    return len(right),len(shots),{int(x[5],16)for x in right[entry-lo:]}


def verify(root=ROOT):
    report=probes(root)
    info=s.event(b.read())
    pairs=frames=screens=0
    seen=set()
    for route,name in u.cases():
        count,n,marks=pair(root,info,route,name)
        frames+=count
        screens+=n
        pairs+=1
        seen.update(marks)
    check(set(info['marks'])<=seen,'Missing name or ordinary blocks')
    for route in ('pair','monika'):
        for t in u.plan(route)[1]:
            check(len({(root/'trial'/route/name/f't{t}.png').read_bytes()for name in ('typed','stock')})==1,
                  'Typed and standard names differ')
    return dict(report,pairs=pairs,frames=frames,panels=screens,marks=len(info['marks']))
def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Back in Loanne · Audiences</title><style>{STYLE}</style><main>
<small>4AD / 4AE · SNES9X</small><h1>Back in Loanne</h1>
<p>Both routes start at Julian’s cave entrance. The controller leads him to Monika, then out of the cave. The second route also recruits the minstrel. Each pair shows the same input moment. Where Steam adds pages, the original stays at its first wait.</p>''']
    def panel(route,name,t,side,label):
        return pic(root,root/side/route/name/f't{t}.png',label)
    for route,title in [('pair','4AD · Julian and Monika'),('trio','4AE · With the minstrel')]:
        out.append('<h2>'+title+'</h2>')
        tape,shots=u.plan(route)
        jp=u.plan(route,False)[1]
        for tick in [*shots,len(tape)]:
            prev=tick if tick==len(tape)else max(t for t in jp if t<=tick)
            out.append('<section>'+panel(route,'stock',prev,'control',f'Original · {prev:,}')+
                       panel(route,'stock',tick,'trial',f'English · {tick:,}')+'</section>')
    out.append('<h2>Live names · assisted</h2><p>These samples change the name bytes at the entrance to the audience. The alternate lead follows the isolated Godwin route. Julian and Monika each keep their own names when the other character leads.</p>')
    for route,person,page in [('pair','Julian',1),('monika','Monika',2)]:
        tick=u.plan(route)[1][page]
        for names in (('stock','typed'),('I','WWWWWWWW')):
            out.append('<section>')
            for name in names:
                label={'stock':'Original '+person,'typed':'Typed '+person}.get(name,name)
                out.append(panel(route,name,tick,'trial',label))
            out.append('</section>')
    out.append('<h2>After Godwin · assisted</h2><p>The two assisted exits from 4AC enter the same audience and return to the correct room for each lead. The party-count change applies only to the earlier 4AC selection.</p><section>')
    for route in ('julian3','monika3'):
        out.append(panel(route,'stock',len(u.plan(route)[0]),'trial','Room 051 · Julian'if route=='julian3'else'Room 056 · Monika'))
    return ''.join(out)+'</section></main></html>'
