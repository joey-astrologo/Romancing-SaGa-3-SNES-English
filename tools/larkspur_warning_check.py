"""Proof that the solo staircase replies stay on the ship."""
from itertools import groupby
from . import larkspur_warning_run as u,anemone_check as field
from .remaster import check

s,r=u.s,u.r


def visit(folder,lead,digest,english=True,name='stock'):
    data,shots=u.plan(lead)
    start=u.g.BEFORE[lead]
    rows=field.kc.read(folder,digest,data,shots,start)
    j=lead=='julian'
    expected=([('4BA','0',158535),('4BB','1',159170),('4BC','1',159172),('4BC','0',159435)]if j else
              [('4BA','0',166735),('4B9','1',167430),('4B9','0',167576),('4BB','1',168389),
               ('4BD','1',168393),('4BD','0',168654)])
    calls=[(k,b,int(next(v)[0]))for(k,b),v in groupby(rows,lambda x:(x[1],x[7]))]
    check(calls==expected,'Changed warning timeline')
    check(rows[-1][2:5]==['237','216','288']and rows[-1][7:10]==['0','0','883']and
          rows[-1][11]=='2112','Changed return')
    for t in (start,shots[0],len(data)-1):
        m=(folder/f'w{t}.bin').read_bytes()
        check(r.sha(m)==rows[t-start][13]and m[0xf300:0xf308]==u.g.g.ENCODE(0 if j else 6,name)and
              m[0xf482:0xf486]==s.h('c0000030'if j else'300001c0'),'Wrong solo route')
    addr,tick=(('7337BE',159190)if j else('7337E3',168401))if english else (
               ('FB4408',159188)if j else('FB4416',168403))
    check([int(x[0])for x in rows if x[5]==addr]==list(range(tick,u.PRESS[lead]+2)),'Wrong wait')
    if english:
        field.ink(folder,shots[0],[(16,15,s.TEXT[48441 if j else 48452].split('|'))])
    return rows


def joined(folder,cart,digest,*,reference=s.FINAL):
    check(r.sha(cart)==digest,'Wrong joined warning cartridge')
    s.p.check_reader(cart)
    for a,raw in s.event(s.parent())['edits']:
        check(cart[a:a+len(raw)]==raw,'Changed warning overlay')
    frames=photos=0
    for lead in u.LEADS:
        a,b=reference/'trial'/lead,folder/lead
        src=visit(a,lead,s.SHA)
        trial=visit(b,lead,digest)
        check(src==trial,'Different staircase trace '+lead)
        frames+=len(trial)
        for pic in a.glob('t*.png'):
            check(pic.read_bytes()==(b/pic.name).read_bytes(),'Different staircase image')
            photos+=1
    return dict(visits=len(u.LEADS),frames=frames,screens=photos)


def routing(root,info):
    from . import larkspur_pool_check as probe,lotan_check
    before=s.shore.FINAL/'routing'
    table=(before/'cpu/routes.bin').read_bytes()
    check(r.sha(table)=='e7f031381c61d716c67809051258ac91057690680a0f4555c676d9207a916bed'and
          (before/'cpu/sha256.txt').read_text()==s.shore.SHA,'Different Shipwreck markers')
    marks=[s.p.FIRST+i for i,bit in enumerate(table[-65536:])if bit==49]
    check(len(marks)==1778 and not set(marks).intersection(info['marks']),'Changed previous marks')
    cart=s.build(s.parent())
    check(r.sha(cart)==s.SHA,'Wrong voyage trial')
    marks+=info['marks']
    s.p.validate(cart,marks)
    d=root/'routing'
    reference,old=probe.trace(before/'cpu',s.shore.SHA)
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
    info=s.event(s.parent())
    status=routing(root,info)
    total=images=0
    seen=set()
    for path,name in ((root,'stock'),(root/'luna','Luna')):
        for lead in u.LEADS:
            old,new=path/'control'/lead,path/'trial'/lead
            keys,shots=u.plan(lead)
            a,b=visit(old,lead,s.shore.SHA,False,name),visit(new,lead,s.SHA,name=name)
            for x,y in zip(a,b):
                check(x[:5]+x[7:8]+x[9:13]+x[14:]==y[:5]+y[7:8]+y[9:13]+y[14:],
                      'Different route, party, controls or activity')
                if int(x[0])<(159172 if lead=='julian'else 168393):
                    check(x==y,'Different stair approach')
                if x[8]!=y[8]:
                    check(x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed576,
                          'Other call stack')
                seen.add(int(y[5],16))
            check((old/f't{len(keys)}.png').read_bytes()==(new/f't{len(keys)}.png').read_bytes(),
                  'Changed return')
            if name!='stock':
                for d in (old,new):
                    for t in [*shots,len(keys)]:
                        check((d/f't{t}.png').read_bytes()==(root/d.parent.name/lead/f't{t}.png').read_bytes(),
                              'Wrong passenger name')
            total+=len(a)
            images+=len(shots)
    check(set(info['marks'])<=seen,'Missing warning glyphs')
    return dict(status,frames=total,panels=images,visits=images)


def gallery(root=s.FINAL):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Going back for the missing passenger</title><style>{STYLE}</style><main>
<small>WEDDING VOYAGE · Snes9x</small><h1>Going back for the missing passenger</h1>
<p>Try the central stairs before finding the other passenger and the game sends you back. Both routes stay on the same floor and skip the deck battle. The edited-name controls confirm that the warning refers to the absent companion.</p>''']
    for lead in u.LEADS:
        j=lead=='julian'
        data,shots=u.plan(lead)
        out.append('<h2>'+('Julian · 4BC · Steam 48441'if j else'Monika · 4BD · Steam 48452')+'</h2>')
        out.append('<p>'+('Julian reaches the stairs under controller input and advances with A.'if j else'Monika uses the earlier cave fixture and advances with B.')+'</p>')
        for t in [*shots,len(data)]:
            out.append('<section>')
            for tag,label in [('control','Before'),('trial','After')]:
                out.append(pic(root,root/tag/lead/f't{t}.png',f'{label} · {t:,}'))
            out.append('</section>')
    out.append('<aside>Both warnings retain the original pause. Julian’s wait opens two samples later, Monika’s opens two earlier. The same taps return control on the same frame in both versions.</aside>')
    return ''.join(out)+'</main></html>'
