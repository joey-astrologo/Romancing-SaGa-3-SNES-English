"""Compare approaches, scripted battle, two landings and field controls."""
from itertools import groupby
from . import larkspur_shipwreck_run as u,anemone_check as field
from .remaster import check

s,r=u.s,u.r
MONIKA=[(48529,72,63),(48539,96,63),(48539,96,63),(48542,16,47),(48542,16,47),
        (48548,16,47),(48548,16,47),(48556,16,47),(48575,96,63),(48586,40,31),
        (48595,16,127),(48606,40,31)]
BEFORE={'julian':[0xfb45f0,0xfb45f6],'monika':[0x420000+n for n in (
    0x71f7,0x7209,0x720a,0x7228,0x7229,0x7246,0x7247,0x725b,0x728a,0x72ac,0x7386,0x73a8)]}
AFTER={'julian':[0x733486,0x7334b3],'monika':[0x730000+n for n in (
    0x3c44,0x3c6a,0x3c6d,0x3cec,0x3ced,0x3d43,0x3d44,0x3e02,0x3e32,0x3e6e,0x3f48,0x3f6a)]}
STATE={'julian':'54f2fed3b58060154e325638aa7a36530bf9d852275792d6757ce200439ede38',
       'monika':'2e106794e25f7b908c6ea305e17beac1d46fe960977999de48e6f25254e5b882'}


def visit(folder,lead,digest,english=True):
    data=u.tape(lead)
    shots=u.shots(lead)
    start=u.g.TALK[lead]
    check(r.sha((u.g.s.FINAL/'trial'/lead/'stock'/f's{start}.bin').read_bytes())==STATE[lead],
          'Wrong reunion state')
    rows=field.kc.read(folder,digest,data,shots,start)
    j=lead=='julian'
    expected=(['4B8','4BF']if j else['4B9','4BE'])+['B39','B3A','B3B']+(['4B9']if j else[])
    expected+=['4BB','B42','B43','B44','B45','B41','B47','B37','4C1'if j else'4C0']
    check([k for k,g in groupby(rows,key=lambda x:x[1])]==expected,'Changed battle path')
    first=u.ARRIVE[lead]
    exited=167978 if j else 182739
    check(rows[first-start-1][1]=='B37'and
          [int(x[0])for x in rows if x[1]==expected[-1]and x[7]=='1']==list(range(first,exited)),
          'Changed shore event')
    check(rows[-1][2:5]==(['0C3','896','152']if j else['21C','280','280'])and
          rows[-1][7:10]==['0','0','629'if j else'809']and rows[-1][11]=='2112','Changed shore walk')
    t=u.TURNS[lead]
    for tick in (t-1,t,first-6,len(data)-1):
        m=(folder/f'w{tick}.bin').read_bytes()
        check(r.sha(m)==rows[tick-start][13],'Wrong RAM sample')
        if tick<=t:
            for i,value in enumerate(u.HP[lead]):
                pc=0x2014+128*i
                target=value if tick<t else 1 if i<5 else 999
                check(m[pc:pc+4]==target.to_bytes(2,'little')*2,'Wrong battle fixture')
            party='c00000a0'if j else'a00001c0'
        elif tick<first:
            party='c0000000'if j else'000001c0'
        else:
            party='c0000060'if j else'600001c0'
        check(m[0xf482:0xf486]==s.h(party),'Changed party')
    check([int(rows[t-start][5],16)for t in shots[1:]]==(AFTER if english else BEFORE)[lead],
          'Changed wait or speaker')
    if j:
        check(len([x for x in rows if x[5]==('733486'if english else'FB45F0')])==130,'Changed pause')
        if english:
            for i,t in enumerate(shots[1:]):
                lines=[s.TEXT[48644],s.TEXT[48646][:-1]][:i+1]
                field.ink(folder,t,[(16,23,lines)])
    elif english:
        for (k,x,y),t in zip(MONIKA,shots[1:]):
            field.ink(folder,t,[(x,y,s.TEXT[k][:-1].split('|'))])
    return rows


def joined(folder,cart,digest,*,reference=s.FINAL):
    check(r.sha(cart)==digest,'Wrong joined landing cartridge')
    s.p.check_reader(cart)
    for a,raw in s.event(s.parent())['edits']:
        check(cart[a:a+len(raw)]==raw,'Changed landing overlay')
    frames=photos=0
    for lead in u.LEADS:
        a,b=reference/'trial'/lead,folder/lead
        src=visit(a,lead,s.SHA)
        trial=visit(b,lead,digest)
        check(src==trial,'Different shore trace '+lead)
        frames+=len(trial)
        for pic in a.glob('t*.png'):
            check(pic.read_bytes()==(b/pic.name).read_bytes(),'Different landing image')
            photos+=1
    return dict(visits=len(u.LEADS),frames=frames,screens=photos)


def routing(root,info):
    from . import larkspur_pool_check as probe,lotan_check
    before=s.storm.FINAL/'routing'
    table=(before/'cpu/routes.bin').read_bytes()
    check(r.sha(table)=='c428d1dd54ced168047621622b7b72864a946c8e8aff384e0bc0c0d7508f2c2b'and
          (before/'cpu/sha256.txt').read_text()==s.storm.SHA,'Different Storm markers')
    marks=[s.p.FIRST+i for i,bit in enumerate(table[-65536:])if bit==49]
    check(len(marks)==1603 and not set(marks).intersection(info['marks']),'Changed previous marks')
    cart=s.build(s.parent())
    check(r.sha(cart)==s.SHA,'Wrong voyage trial')
    marks+=info['marks']
    s.p.validate(cart,marks)
    d=root/'routing'
    reference,old=probe.trace(before/'cpu',s.storm.SHA)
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
    for lead in u.LEADS:
        old,new=root/'control'/lead,root/'trial'/lead
        keys,shots=u.tape(lead),u.shots(lead)
        a,b=visit(old,lead,s.storm.SHA,False),visit(new,lead,s.SHA)
        for x,y in zip(a,b):
            check(x[:5]+x[7:13]+x[14:]==y[:5]+y[7:13]+y[14:],
                  'Different route, party, controls or activity')
            if int(x[0])<u.ARRIVE[lead]:
                check(x==y,'Different approach or battle')
            seen.add(int(y[5],16))
        same=[shots[0],len(keys)]
        if lead=='monika':
            same.extend(t for t,(k,x,y)in zip(shots[1:],MONIKA)if k in s.OLD)
        for t in same:
            check((old/f't{t}.png').read_bytes()==(new/f't{t}.png').read_bytes(),'Changed pilot or return')
        total+=len(a)
        images+=len(shots)-1
    check(set(info['marks'])<=seen,'Missing landing glyphs')
    return dict(status,frames=total,panels=images,visits=len(u.LEADS))


def gallery(root=s.FINAL):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Washed ashore</title><style>{STYLE}</style><main>
<small>WEDDING VOYAGE · Snes9x</small><h1>Washed ashore</h1>
<p>Seven more Steam records appear after the battle on deck. Four already translated passages in Faros retain their original pictures. Both controllers first find the missing companion and climb the central stairs.</p>
<aside>The dialogue test sets each enemy’s HP to 1 and both allies to 999 at the first command. Monika also uses the earlier cave setup. These are test inputs only. The encounters play out with the original commands and victory sequence.</aside>
<h2>The common battle</h2><section>''']
    for lead in u.LEADS:
        out.append(pic(root,root/'trial'/lead/f't{u.TURNS[lead]}.png',lead.title()+' · assisted fight'))
    out.append('</section>')
    for lead in u.LEADS:
        j=lead=='julian'
        out.append('<h2>'+('Julian’s search · 4C1'if j else'Monika in Faros · 4C0')+'</h2>')
        shots=u.shots(lead)
        if j:
            out.append('<p>The first line stays visible while Julian pauses for 130 samples. The second line then waits for the player.</p>')
        else:
            out.append('<p>Three speaker changes still require a second tap. The wider window keeps the full replies on screen. The original compact window returns for “Julian...”</p>')
        for k,t in zip(([48644,48646]if j else [a for a,x,y in MONIKA]),shots[1:]):
            if t in (179983,180425,180875):
                continue
            out.append('<h3>Steam '+str(k)+(' · unchanged' if k in s.OLD else'')+'</h3><section>')
            for tag,label in [('control','Before'),('trial','After')]:
                out.append(pic(root,root/tag/lead/f't{t}.png',f'{label} · {t:,}'))
            out.append('</section>')
        out.append('<h3>Movement after the last line</h3><section>')
        t=len(u.tape(lead))
        for tag,label in [('control','Before'),('trial','After')]:
            out.append(pic(root,root/tag/lead/f't{t}.png',f'{label} · {t:,}'))
        out.append('</section>')
    return ''.join(out)+'</main></html>'
