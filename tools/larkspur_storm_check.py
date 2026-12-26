"""Bank, timing, name and party checks for the two ship reunion events."""
from itertools import groupby
from . import larkspur_storm_run as u,anemone_check as field
from .remaster import check

s,r=u.s,u.r


def panel(folder,t,lead,name,full):
    live=lead.title()if name in ('stock','typed')else name
    def lines(k):
        return s.TEXT[k].rstrip('/').replace('@',live).replace('#',live).split('|')
    if lead=='julian':
        items=[(96,31,lines(48491)),(16,135,lines(48496))]
        if full:
            items.append((16,151,lines(48503)))
    else:
        items=[(16,47,lines(48463))]
        if full:
            items.extend([(160,63,lines(48473)[:1]),(16,79,lines(48473)[1:])])
    field.ink(folder,t,items)


def visit(folder,lead,name,digest,english=True):
    tape,shots=u.plan(lead,name)
    t=u.TALK[lead]
    start=u.BEFORE[lead]if name=='stock'else t
    rows=field.kc.read(folder,digest,tape,shots,start)
    j=lead=='julian'
    calls=['4B8','4BF']if j else['4B9','4BE']
    expected=(['4BA']if name=='stock'else[])+calls+['B39','B3A','B3B']
    check([k for k,g in groupby(rows,key=lambda x:x[1])]==expected,'Changed ship script path')
    check(rows[-1][1:5]==(['B3B','238','336','304']if j else['B3B','237','544','376'])and
          rows[-1][7:10]==['0','0','883']and rows[-1][11]=='2112','Changed exit')
    stamps=[(int(next(v)[0]),k)for k,v in groupby(rows[t-start:],lambda z:(z[1],z[7]))]
    check(stamps==[(t,(calls[0],'0')),(t+2,(calls[1],'1')),(159867 if j else 168382,('B39','1')),
                   (159869 if j else 168384,('B3A','1')),(159876 if j else 168391,('B3B','1')),
                   (159916 if j else 168431,('B3B','0'))],'Changed event timing')
    ram=(folder/f'w{t}.bin').read_bytes()
    after=(folder/f'w{len(tape)-1}.bin').read_bytes()
    check(r.sha(ram)==rows[t-start][13]and ram[0xf300:0xf308]==u.g.ENCODE(0 if j else 6,name)
          and ram[0xf300:0xf308]==after[0xf300:0xf308],'Changed name')
    check((ram[0xf482:0xf486],after[0xf482:0xf486])==(
          (s.h('c0000030'),s.h('c00000a0'))if j else(s.h('300001c0'),s.h('a00001c0'))),
          'Wrong companion')
    if english:
        stall,paused='732DF0 732E5E'.split()if j else '73318D 733218'.split()
        first,wait=((159393,159548)if j else(167902,168063))
        for tick in shots:
            panel(folder,tick,lead,name,tick==shots[1])
    else:
        stall,paused='FB4477 FB448B'.split()if j else 'FB4434 FB4447'.split()
        delta=((0,2,0,-3,4)if j else(0,3,1,-2,5))[u.NAMES.index(name)]
        first,wait=((159392+delta,159537+delta)if j else(167897+delta,168041+delta))
    check([int(a[0])for a in rows if a[5]==stall]==list(range(first,first+130))and
          [int(a[0])for a in rows if a[5]==paused]==list(range(wait,t+505)),
          'Changed wait or early exit')
    return rows


def joined(folder,cart,digest,*,reference=s.FINAL):
    check(r.sha(cart)==digest,'Wrong joined reunion cartridge')
    s.p.check_reader(cart)
    for a,raw in s.event(s.parent())['edits']:
        check(cart[a:a+len(raw)]==raw,'Changed reunion overlay')
    frames=photos=0
    for lead,name in u.CASES:
        a,b=reference/'trial'/lead/name,folder/lead/name
        src=visit(a,lead,name,s.SHA)
        trial=visit(b,lead,name,digest)
        check(src==trial,'Different reunion trace '+lead+' '+name)
        frames+=len(trial)
        for pic in a.glob('t*.png'):
            check(pic.read_bytes()==(b/pic.name).read_bytes(),'Different reunion image')
            photos+=1
    return dict(visits=len(u.CASES),frames=frames,screens=photos)


def routing(root,info):
    from . import larkspur_pool_check as probe,lotan_check
    before=s.guardian.FINAL/'routing'
    table=(before/'cpu/routes.bin').read_bytes()
    check(r.sha(table)=='a3b9c3d662da153070425b676419f883656ddbbbf7cb8f5cffdda4fd3671415e'and
          (before/'cpu/sha256.txt').read_text()==s.guardian.SHA,'Different Guardian markers')
    marks=[s.p.FIRST+i for i,bit in enumerate(table[-65536:])if bit==49]
    check(len(marks)==1506 and not set(marks).intersection(info['marks']),'Changed previous marks')
    cart=s.build(s.parent())
    check(r.sha(cart)==s.SHA,'Wrong voyage trial')
    marks+=info['marks']
    s.p.validate(cart,marks)
    d=root/'routing'
    reference,old=probe.trace(before/'cpu',s.guardian.SHA)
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
    for lead,name in u.CASES:
        old,new=root/'control'/lead/name,root/'trial'/lead/name
        keys,shots=u.plan(lead,name)
        a,b=visit(old,lead,name,s.guardian.SHA,False),visit(new,lead,name,s.SHA)
        for x,y in zip(a,b):
            t=int(x[0])
            check(x[:5]+x[7:8]+x[9:13]+x[14:]==y[:5]+y[7:8]+y[9:13]+y[14:],
                  'Different route, party, controls or activity')
            if t<u.TALK[lead]+2:
                check(x==y,'Different approach')
            if x[8]!=y[8]:
                check(x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed576,
                      'Other call stack')
            seen.add(int(y[5],16))
        check((old/f't{len(keys)}.png').read_bytes()==(new/f't{len(keys)}.png').read_bytes(),
              'Different post-join walk')
        if name=='typed':
            for t in shots:
                check((new/f't{t}.png').read_bytes()==(new.parent/'stock'/f't{t}.png').read_bytes(),
                      'Typed and default names differ')
        total+=len(a)
        images+=len(shots)
    check(set(info['marks'])<=seen,'Missing reunion glyphs')
    return dict(status,frames=total,panels=images,visits=len(u.CASES))


def gallery(root=s.FINAL):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Returning from the cargo hold</title><style>{STYLE}</style><main>
<small>WEDDING VOYAGE · Snes9x</small><h1>Returning from the cargo hold</h1>
<p>Both routes keep the first warning on screen through the ship’s rumble and wait for the player after the last sentence. These captures show the same controller presses on the two versions.</p>''']
    for lead in u.LEADS:
        j=lead=='julian'
        keys,shots=u.plan(lead,'stock')
        out.append('<h2>'+('Julian · 4BF'if j else'Monika · 4BE')+'</h2>')
        out.append('<p>'+('Julian returns to the captain’s cabin under controller input. Steam 48491, 48496 and 48503 supply the two windows.'if j else'Monika finds Julian on the lower deck. Her route starts with the earlier assisted cave setup. Steam 48463 and 48473 share one window.')+'</p>')
        for t,label in zip([*shots,len(keys)],['The warning','Waiting for A or B','Back in control with the companion']):
            out.append('<h3>'+label+'</h3><section>')
            for tag,title in [('control','Before'),('trial','English')]:
                out.append(pic(root,root/tag/lead/'stock'/f't{t}.png',f'{title} · {t:,}'))
            out.append('</section>')
        out.append('<h3>Live player names</h3><p>These variations replace only the eight name bytes just before talking. The short I case advances with B.</p><section>')
        for name in u.NAMES[1:]:
            out.append(pic(root,root/'trial'/lead/name/f't{shots[-1]}.png','Typed '+lead.title()if name=='typed'else name))
        out.append('</section>')
    out.append('<aside>The 130-frame rumble delay is unchanged. The final wait opens 11 frames later for Julian and 22 later for Monika with stock names. Both versions accept the same taps and return control at the same time. Monika’s second line keeps a slightly wider space between the two sentences where the rumble ends.</aside>')
    return ''.join(out)+'</main></html>'
