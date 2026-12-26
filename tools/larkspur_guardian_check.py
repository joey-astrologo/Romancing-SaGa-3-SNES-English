"""Checks for the castle-to-ship route, live Julian names and Monika's shared departure."""
from itertools import groupby
from . import larkspur_guardian_run as u,anemone_check as field
from .remaster import check

s,r=u.s,u.r
CASES=('stock',*u.NAMES,'farewell')
PANELS={149352:(16,135,51691,0),149902:(16,135,51627,0),159580:(16,135,51627,0),
        154340:(16,15,48167,0),154530:(16,15,48167,1),154695:(16,15,48167,2),
        154930:(16,15,48167,2),155110:(16,15,48187,1),155290:(16,15,48187,2),
        158260:(64,135,48303,0)}
WAITS={149352:(51691,0),149902:(51627,0),159580:(51627,0),154340:(48167,0),154530:(48167,1),
       154930:(48187,0),155110:(48187,1)}


def plan(key):
    if key=='stock':
        return u.START,*u.plan()
    if key=='farewell':
        return u.ship.prior.START,*u.monika()
    check(key in u.NAMES,'Unknown test name')
    return u.NAME_AT,*u.named()


def panel(folder,t,key):
    x,y,k,j=PANELS[t]
    items=[(x,y,s.TEXT[k].split('/')[j].split('|'))]
    if t==154930:
        name='Julian'if key in ('stock','typed')else key
        rows=s.TEXT[48187].split('/')[0].replace('@',name).split('|')
        items.extend([(112,31,rows[:1]),(16,47,rows[1:])])
    field.ink(folder,t,items)


def visit(folder,key,digest,english=True):
    start,keys,shots=plan(key)
    rows=field.kc.read(folder,digest,keys,shots,start)
    expected=['4B8','4B4']if key in u.NAMES else (
        ['453','418','419','428','429','427','4B8','4B4','4B9','4BA'] if key=='stock'else
        ['4A1','4A5','4A6','4AB','4B0','4B1','4AD','885','B37','4AF','453','418','422','424',
         '418','422','425','426','427','4B9','4B8'])
    actual=[k for k,g in groupby(rows,key=lambda x:x[1])]
    check(actual==expected,'Changed route '+key+' '+str(actual))
    if key=='stock':
        check(rows[0][13]=='391be1bcf40f787c40b966c94d7d76078951da16dc164880aae1e3f9b2667a87'and
              rows[158316-start][7]=='0'and rows[158315-start][7]=='1'and rows[-1][2:5]==['237','544','328'],
              'Different escort route')
    if key=='farewell':
        check(rows[161673-start][7]=='1'and rows[161674-start][7]=='0'and rows[-1][2:5]==['238','240','304'],
              'Changed farewell')
    else:
        check(rows[155345-start][7]=='1'and rows[155346-start][7]=='0'and
              (folder/'w154930.bin').read_bytes()[0xf300:0xf308]==u.ENCODE(0,key),'Wrong live name or wait')
    if english:
        for t in shots:
            if t in PANELS:
                panel(folder,t,key)
    return rows


def joined(folder,cart,digest,*,reference=s.FINAL):
    check(r.sha(cart)==digest,'Wrong joined escort cartridge')
    s.p.check_reader(cart)
    for a,raw in s.event(s.parent.read())['edits']:
        check(cart[a:a+len(raw)]==raw,'Changed escort overlay')
    frames=photos=0
    for k in CASES:
        a,b=reference/'trial'/k,folder/k
        src=visit(a,k,s.SHA)
        trial=visit(b,k,digest)
        check(src==trial,'Different escort trace '+k)
        frames+=len(trial)
        for pic in a.glob('t*.png'):
            check(pic.read_bytes()==(b/pic.name).read_bytes(),'Different escort image')
            photos+=1
    return dict(visits=len(CASES),frames=frames,screens=photos)

def routing(root,info):
    from . import larkspur_pool_check as probe,lotan_check
    before=s.parent.FINAL/'pool'
    table=(before/'cpu/routes.bin').read_bytes()
    check(r.sha(table)=='6f3581404b2a29f2cea523a920a591734ae7315c887ff799f6361d025f8e0cae'and
          (before/'cpu/sha256.txt').read_text()==s.parent.SHA,'Different Hyssop markers')
    marks=[s.p.FIRST+i for i,bit in enumerate(table[-65536:])if bit==49]
    check(len(marks)==1307 and not set(marks).intersection(info['marks']),'Changed previous marks')
    cart=s.build(s.parent.read())
    check(r.sha(cart)==s.SHA,'Wrong voyage trial')
    marks+=info['marks']
    s.p.validate(cart,marks)
    d=root/'routing'
    reference,old=probe.trace(before/'cpu',s.parent.SHA)
    actual,new=probe.trace(d/'cpu',s.SHA)
    expected=bytearray(reference)
    additions=set(info['marks'])
    for i,(bank,offset,depth)in enumerate(probe.CASES):
        if bank==0x73 and depth<16 and s.p.FIRST+offset in additions:
            expected[i]=49
    for pc in additions:
        expected[len(expected)-65536+pc-s.p.FIRST]=49
    check(actual==expected,'Changes outside the new marks')
    check(all(x-y in (0,40,-40)for i,(x,y)in enumerate(zip(new,old))if actual[i]==reference[i]),
          'Timing changed outside voyage')
    result=dict(probes=len(actual),hits=len(marks),legacy=reference[-131072:-65536].count(b'1'))
    expected=(before/'selector/lookups.tsv').read_text().splitlines()
    for n,(a,z)in info['events'].items():
        expected[n]=f'{n:03X}\t73\t{a&65535:04X}\t{z&65535:04X}\t1'
    check((d/'selector/sha256.txt').read_text()==s.SHA and
          (d/'selector/lookups.tsv').read_text().splitlines()==expected,'Changed script selector')
    lotan_check.selector(expected)
    return dict(result,selectors=len(expected))


def verify(root=s.FINAL):
    info=s.event(s.parent.read())
    status=routing(root,info)
    total=images=0
    seen=set()
    for k in CASES:
        old,new=root/'control'/k,root/'trial'/k
        start,tape,shots=plan(k)
        a,b=visit(old,k,s.parent.SHA,False),visit(new,k,s.SHA)
        changes=[]
        for x,y in zip(a,b):
            t=int(x[0])
            check(x[:5]+x[7:8]+x[9:10]+x[11:12]+x[14:]==y[:5]+y[7:8]+y[9:10]+y[11:12]+y[14:],
                  'Different route, money, controls or activity')
            if t<(159327 if k=='farewell'else 149197):
                check(x==y,'Different approach')
            if x[8]!=y[8]:
                check(x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed576,'Other call stack')
            if x[10:13]!=y[10:13]:
                changes.append(t)
                check(k=='stock'and(int(x[10])&0xffffff)==(int(y[10])&0xffffff),'Different clock')
            seen.add(int(y[5],16))
        check(changes==(list(range(158040,158078))if k=='stock'else []),'Different clock phase')
        if k=='stock':
            before=(old/'w158260.bin').read_bytes()[0xf000:0xf500]
            for t in changes:
                for row in (a[t-start],b[t-start]):
                    m=bytearray(before)
                    m[0x30a:0x30e]=int(row[10]).to_bytes(4,'little')
                    check(r.sha(m)==row[12],'Changed party beyond F30D')
        for t in [*shots,len(tape)]:
            if t not in PANELS:
                check((old/f't{t}.png').read_bytes()==(new/f't{t}.png').read_bytes(),'Different outside scene '+k+str(t))
            else:
                images+=1
            if t in WAITS:
                check(int(b[t-start][5],16)==info['waits'][WAITS[t]],'Lost manual wait')
            if k=='typed':
                check((new/f't{t}.png').read_bytes()==(new.parent/'stock'/f't{t}.png').read_bytes()
                      if t!=len(tape)else (new/f't{t}.png').read_bytes()==(new.parent/'I'/f't{t}.png').read_bytes(),
                      'Typed Julian differs')
        total+=len(a)
    check(set(info['marks'])<=seen,'Missing escort glyphs')
    return dict(status,frames=total,panels=images,visits=len(CASES))


def fast(root=s.FINAL):
    tape,shots=u.monika(fast=True)
    normal,_=u.monika()
    check([t for t,(a,b)in enumerate(zip(normal,tape))if a!=b]==[159564,159565,159566],'Not a single tap')
    lo=u.ship.prior.START
    rows=[]
    for tag,digest in [('trial',s.SHA),('control',s.parent.SHA)]:
        rows.append(field.kc.read(root/'fast'/tag,digest,tape,shots,lo))
    trial,control=rows
    check(all(x==y for x,y in zip(trial[:159327-lo],control[:159327-lo])),'Changed approach')
    check([trial[t-lo][5]for t in (159564,159566,159594,159596)]==['732A99','732AA2','732AA2','732AA3']and
          [control[t-lo][5]for t in (159564,159566)]==['FB173B','FB173C'],'Changed wait response')
    for rows,exited,stairs in ((trial,161674,163631),(control,161646,163623)):
        check(rows[exited-lo-1][7]=='1'and rows[exited-lo][7]=='0'and rows[stairs-lo-1][1]=='4B9'and
              rows[stairs-lo][1]=='4B8'and rows[-1][2:5]==['238','240','304']and
              rows[-1][7]=='0'and rows[-1][9]=='883'and rows[-1][11]=='2112','Changed departure')
    for t in (162444,163879,len(tape)-1):
        a,b=[(root/'fast'/tag/f'w{t}.bin').read_bytes()for tag in ('trial','control')]
        check([(j,a[j]-b[j])for j in range(0xf000,0xf500)if a[j]!=b[j]]==[(0xf30d,2)],'Changed party')
    return 28,8,2


def gallery(root=s.FINAL):
    from .fennel_preview import STYLE,pic
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Julian’s assignment</title><style>{STYLE}</style><main>
<small>LOANNE · THE VOYAGE · Snes9x</small><h1>Julian’s assignment</h1>
<p>Julian’s controller walk starts at the cave, returns to Mikhail’s room, boards the ship
and continues through the cargo scene. The comparison shows five Steam records in four scripts.</p>''']
    def pair(t,key='stock',note=''):
        html.append('<p>'+note+'</p><section>')
        for side,title in [('control','Hyssop'),('trial','English trial')]:
            html.append(pic(root,root/side/key/f't{t}.png',f'{title} · {t:,}'))
        html.append('</section>')
    pair(149352,note='429 · Steam 51691')
    pair(149902,note='427 · Steam 51627 · The farewell keeps both sentences on one page.')
    html.append('<h2>The other speaker window</h2><p>Monika’s earlier cave fixture supplies her role. This caller arrives with the narrow preset. The local wide window keeps the full farewell visible. Both versions advance at 159,594.</p>')
    pair(159580,'farewell','The same farewell on Monika’s route')
    html.append('<h2>The captain’s quarters</h2>')
    for t in (154340,154530,154695,154930,155110,155290):
        pair(t,note='4B4 · Steam '+('48167'if t<154930 else'48167 + 48187'if t==154930 else'48187'))
    html.append('<h2>A live name</h2><p>The last sentence about the map stays visible while Monika asks what’s wrong. Only the eight name bytes change in the spelling tests.</p><section>')
    for key in u.NAMES:
        html.append(pic(root,root/'trial'/key/'t154930.png','Typed Julian'if key=='typed'else key))
    html.append('</section><h2>The noise below</h2>')
    pair(158260,note='4B9 · Steam 48303 · The existing cargo conversation leads here.')
    pair(158536,note='The deck after the last advance')
    return ''.join(html)+'</main></html>'
