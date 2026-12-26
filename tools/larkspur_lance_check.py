"""Confirm both party additions, the two ways to leave and exact dialogue pixels."""
from PIL import Image,ImageChops
from . import larkspur_lance_run as u, larkspur_pub_check as pub, larkspur_table as table, anemone_check as field
from .remaster import check

s,r,b,ROOT=u.s,u.r,u.b,u.s.FINAL


def probes(root=ROOT,*,record=False):
    return pub.probes(root,record=record,overlay=s)


DEPTH={'stock':(16,19),'Khalid':(18,23),'Luna':(16,19),'I':(13,13),'WWWWWWWW':(20,27)}
EXITS={'accept':78631,'decline':77851,'cancel':77905}
SPEAKER={50179:(48,39),50190:(80,135),50197:(48,39),50199:(48,55),50205:(80,135),50212:(80,135),
         50221:(96,135),50225:(96,135),50238:(64,39)}
NATIVE={50179:0x2f54,50190:0x2f62,50199:0x2f76,50205:0x2f87,50212:0x2f9a,50221:0x2fb2,50238:0x2fe1}
LAMP=((104,44,111,51),(104,56,111,63),(218,36,230,47))


def pages(route):
    items=[(50179,0),(50190,0),(50199,0)]
    if route=='accept':
        return items+[(50212,0),(50221,0),(50225,0),(50225,1),(50238,0),(50238,1)]
    return items+([(50199,0)]if route=='cancel'else [])+[(50205,0)]


def artwork(folder,name,route,tick,item):
    line,page=item
    selected=50197 if route!='decline'and tick==77670 else 50199
    who='Khalid'if name=='stock'else name
    parts=[item]
    if line==50190:
        parts.append((50179,0))
    if line==50199:
        parts.extend([(50190,0),(50197,0)])
    wanted=set()
    for k,i in parts:
        x,y=SPEAKER[k]
        for n,row in enumerate(s.PAGES[k][i]):
            color=(255,255,255)
            if k==selected:
                color=(255,246,246)if tick==77760 else(255,24,24)if selected==50199 else(255,48,49)
            wanted.update((dx,dy,color)for dx,dy in pub.ink.ink(row.replace('@',who),x,y+n*16))
    im=pub.image(folder,tick)
    actual={(i%256,i//256,c)for i,c in enumerate(im.getdata())if c[0]==255 and abs(c[1]-c[2])<=2}
    check(wanted==actual,f'Wrong letters {name} {route} {tick} {len(actual)} vs {len(wanted)}')


def read(folder,name,route,digest,en):
    buttons,shots=u.inputs(route,en)
    rows=field.kc.read(folder,digest,buttons,shots,u.START)
    start=(folder/f'w{u.START}.bin').read_bytes()
    check(r.sha(start)==rows[0][13]and start[0xf300:0xf308]==u.names.encoded(4,name),'Wrong name')
    restored=bytearray(start)
    restored[0xf300:0xf308]=u.names.encoded(4,'stock')
    check(r.sha(restored)=='45f4cc5ad574eec3049b11da54ee182d1e42e1d2bc44834717d0f2402b2854bc',
          'Wrong Cumin table')
    end=(folder/f'w{len(buttons)-1}.bin').read_bytes()
    expect=(1,2,'1aa1c0')if route=='accept'else(0,0,'1111c0')
    check((end[0xf080],end[0xf100],end[0xf482:0xf485].hex())==expect and
          end[0xf300:0xf308]==start[0xf300:0xf308],'Different party')
    menu='75BB20'if en else'FB2F76'
    wait=[int(row[0])for row in rows if row[5]==menu]
    check(wait==list(range(77536,77786 if route=='cancel'else 77697)),'Changed choice gate')
    check(rows[77221-u.START][1]=='482'and rows[77223-u.START][1]=='485'and
          all(x[7]==str(int(77221<=int(x[0])<EXITS[route]))for x in rows),'Missed Khalid route')
    if route=='accept':
        check(rows[77704-u.START][1]=='486'and rows[-1][1]=='B3C','Skipped the sisters')
    else:
        check(rows[-1][1]=='485','Unexpected party join')
    return rows


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong Lance build')
    for addr,raw in s.event(b.read())['edits']:
        check(cart[addr:addr+len(raw)]==raw,'Changed Lance overlay')
    frames=screens=0
    for name in u.NAMES:
        for route in u.ROUTES:
            tape,shots=u.inputs(route,True)
            old,new=reference/'trial'/name/route,folder/name/route
            rows=read(new,name,route,digest,True)
            check(rows==read(old,name,route,s.SHA,True),'Changed joined Lance trace')
            for filename in ['core.json',*[f't{i}.png'for i in [*shots,len(tape)]]]:
                check((old/filename).read_bytes()==(new/filename).read_bytes(),'Changed joined Lance screen')
            screens+=len(shots)+1
            frames+=len(rows)
    return dict(frames=frames,screens=screens,routes=len(u.NAMES)*len(u.ROUTES))


def lamp_proof(old,new,route,name,tick):
    a,c=[pub.image(path,tick)for path in (old,new)]
    d=ImageChops.difference(a,c)
    raw=sum(bool(any(pixel))for pixel in d.getdata())
    check(raw==(62 if name in ('stock','Khalid')else 58),'Unexpected lamp count')
    native=120415 if route=='accept'else 120438 if route=='cancel'and name=='stock'else 120439
    if name not in ('stock','Khalid'):
        native+=2
    with Image.open(table.FINAL/f'lamps/frame{native}.png')as source:
        for box in LAMP:
            check(source.convert('RGB').crop(box).tobytes()==c.crop(box).tobytes(),'Unknown pub light phase')
            d.paste((0,0,0),box)
    check(not d.getbbox(),'Different end scene')


def verify(root=ROOT):
    info=s.event(b.read())
    report=probes(root)
    count=frames=screens=0
    for name in u.NAMES:
        hits=set()
        for route in u.ROUTES:
            old,new=[root/k/name/route for k in ('control','trial')]
            left=read(old,name,route,b.SHA,False)
            right=read(new,name,route,s.SHA,True)
            hits.update(field.compare((left,right))&set(info['marks']))
            check([int(x[0])for x,y in zip(left,right)if x[14]!=y[14]]==
                  ([78445,78446,78447]if route=='accept'else []),'Different controller')
            stack=[(x,y)for x,y in zip(left,right)if x[8]!=y[8]]
            check(len(stack)==DEPTH[name][int(route!='accept')]and
                  all(x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed575 for x,y in stack),
                  'Different substitutions')
            buttons,shots=u.inputs(route,True)
            check(len(shots)==len(pages(route)),'Wrong Lance count')
            for t,item in zip(shots,pages(route)):
                k,i=item
                pc=(0x2fc6 if i else 0x2fbc)if k==50225 else NATIVE[k]
                check(int(left[t-u.START][5],16)==0xfb0000+pc and
                      int(right[t-u.START][5],16)==info['waits'][item],'Wrong Lance hold')
                artwork(new,name,route,t,item)
                if t==78420:
                    continue
                before,after=[(path/f'w{t}.bin').read_bytes()for path in (old,new)]
                check(before[0xf000:0xfb00]==after[0xf000:0xfb00]and
                      before[0xd3bf:0xd3c2]==after[0xd3bf:0xd3c2],'Different party or choice')
            lamp_proof(old,new,route,name,len(buttons))
            count+=1
            frames+=len(right)
            screens+=len(shots)
        check(hits==set(info['marks']),'Incomplete Lance display')
    return dict(report,pairs=count,frames=frames,panels=screens,marks=len(info['marks']))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Khalid · A trip to Lance</title><style>{STYLE}</style><main>
<small>LOANNE / 482 → 485 → 486 / SNES9X</small><h1>A trip to Lance</h1>
<p>At the pub, Khalid walks around the table and speaks to Sarah before Ellen. The controller resumes from the original Cumin checkpoint. All three routes keep his default name.</p>''']
    def panel(route,t,prior=None):
        out.append('<section>')
        for side,time in [('control',prior or t),('trial',t)]:
            out.append(pic(root,root/side/'stock'/route/f't{time}.png',f'{"Before"if side=="control"else"After"} · {time:,}'))
        out.append('</section>')
    for title,route,ts in [
            ('485 · An invitation','accept',(77338,77488,77670)),
            ('Take care · Both sisters stay','decline',(77670,77820,78000)),
            ('Press B, then Down · The offer stays open','cancel',(77760,77875)),
            ('486 · An unexpected reply','accept',(77820,77970,78120,78270)),
            ('Sarah and Ellen join Khalid','accept',(78420,78570,78900))]:
        out.append(f'<h2>{title}</h2>')
        if ts[0]==78420:
            out.append('<p>Steam adds a pause after “Definitely!” Both comparisons use the same Japanese page. Control returns at 78,631 in both recordings.</p>')
        for t in ts:
            panel(route,t,78570 if t==78420 else None)
    out.append('<h2>Live names · assisted spellings</h2><p>Only the eight player-name bytes change before the walk. These two replies use the same Bold lettering as the original name.</p>')
    for tick in (77488,77820):
        out.append('<section>')
        for name in ('I','WWWWWWWW'):
            out.append(pic(root,root/'trial'/name/'decline'/f't{tick}.png',name))
        out.append('</section>')
    return ''.join(out)+'</main></html>'
