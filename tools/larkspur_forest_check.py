"""Two callers, their distinct name branches and the unchanged forest exit."""
from itertools import groupby
from . import larkspur_forest as s,larkspur_forest_run as u,anemone_check as field
from .remaster import check

b,r,ROOT=s.b,s.r,s.FINAL

def probes(root=ROOT,*,record=False):
    from . import directory_trial as d,lotan_check,cosmos_check as cc
    base=s.parent()
    info=s.event(base)
    cart=s.build(base)
    if record:
        root.mkdir(parents=True,exist_ok=True)
        cc.run.probe(root/'bank',cart,fixture='cosmos.lua')
        d.sweep(root,cart,[],direct=True)
    marks=[m for layer in b.fields()for m in layer['marks']if m>>16==0x75]+s.q.event(b.read())['marks']+info['marks']
    report=cc.probes(root/'bank',s.SHA,marks)
    for address,raw in s.p.edits(b.f.n.read(),marks):
        check(cart[address:address+len(raw)]==raw,'Wrong Cosmos bitmap or hook')
    check(r.sha(cart)==s.SHA and(root/'selector/sha256.txt').read_text()==s.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(s.q.FINAL/'selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Different selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)


HEAD=(47038,47048,47057,47065)
ORIGIN={47038:(16,23),47048:(16,143),47057:(16,39),47065:(16,143),47182:(144,103),47194:(64,135)}
PAGES={**s.PAGES,47065:("I'm, uh...","I'm no good with books.")}
MIDDLE={'julian':(138249,138429,138609,138789),'monika':(139529,139709,139889,140069)}
TARGET={'julian':('49F',137957,'4A1',139710,140601),'monika':('49F',139219,'4A0',140990,142386)}
FINAL={'julian':['131','136','392'],'monika':['133','152','216']}
NATIVE=('447CD1','447CEB','447CFC','447D49','FB377C','FB3799')


def plan(lead):
    return u.plan()if lead=='julian'else u.altplan()


def read(folder,lead,name,digest):
    tape,shots=plan(lead)
    rows=field.kc.read(folder,digest,tape,shots,u.q.START)
    mono=lead=='monika'
    state=bytearray((u.BASE.parent/f'w{u.q.START}.bin').read_bytes())
    check(r.sha(state)==u.q.RAM_SHA and r.sha(u.BASE.read_bytes())==u.q.STATE_SHA,'Changed approach')
    if mono:
        state[0xda92:0xda94]=s.h('0422')
        state[0xf482],state[0xf485],state[0xf000]=0,0xc0,6
    state[0xf300:0xf308]=u.q.names.encoded(6 if mono else 0,name)
    check((folder/f'w{u.q.START}.bin').read_bytes()==state and rows[0][13]==r.sha(state),'Changed forest setup')
    scene,starts,tail,next_tick,done=TARGET[lead]
    timeline=[(k,int(next(items)[0]))for k,items in groupby(rows,key=lambda x:x[1])]
    check(timeline==[('B5B',137457),('422'if mono else'43A',137755),
                     ('423',137758)if mono else('43B',137756),(scene,starts),(tail,next_tick)],
          'Wrong callers or transitions')
    check(all(row[7]==str(int(137755<=int(row[0])<done))for row in rows) and rows[-1][2:5]==FINAL[lead],
          'Different forest exit')
    return rows


def joined(folder,cart,digest,*,reference=ROOT/'journey'):
    check(r.sha(cart)==digest,'Different combined image')
    for p,d in s.event(s.parent())['edits']:
        check(cart[p:p+len(d)]==d,'Changed forest edits')
    frames=panels=tests=0
    for lead,name in u.cases():
        a,b=reference/'trial'/lead/name,folder/lead/name
        left,right=read(a,lead,name,s.SHA),read(b,lead,name,digest)
        check(left==right,'Different joined forest trace')
        keys,shots=plan(lead)
        for file in ['core.json',*[f't{t}.png'for t in [*shots,len(keys)]]]:
            check((a/file).read_bytes()==(b/file).read_bytes(),'Different joined forest image')
        frames+=len(right)
        panels+=len(shots)+1
        tests+=1
    return dict(routes=tests,frames=frames,screens=panels)


def pair(root,info,lead,name):
    a,b=[root/k/lead/name for k in ('control','trial')]
    left=read(a,lead,name,s.q.SHA)
    right=read(b,lead,name,s.SHA)
    for x,y in zip(left,right):
        check(x[:5]==y[:5] and x[7]==y[7] and x[9:13]==y[9:13]and x[14]==y[14],'Different forest gameplay')
        if x[8]!=y[8]:
            check((x[1],x[8],y[8])in (('49F','2','1'),('4A1','1','0')) and 0x7ed56d<=int(x[5],16)<=0x7ed575,'Changed forest stack')
        if x[1]=='49F'and s.TAIL<=int(x[5],16)<=s.LIMIT:
            check(int(x[5],16)+info['delta']==int(y[5],16),'Changed retained sequence')
    mono=lead=='monika'
    who='Julian'if mono or name in ('typed','stock')else name
    ticks=(*MIDDLE[lead],*(()if mono else(139944,140465)))
    for tick,k,pc in zip(ticks,(*HEAD,47182,47194),NATIVE):
        pos=tick-u.q.START
        check(left[pos][5]==pc and int(right[pos][5],16)==
              (info['waits'][k]if k!=47065 else int(pc,16)+info['delta']),'Wrong page gate')
        show=[k]+({47048:[47038],47065:[47057]}.get(k,[]))
        field.ink(b,tick,[(*ORIGIN[i],tuple(row.replace('@',who)for row in PAGES[i]))for i in show])
    tape,shots=plan(lead)
    for tick in [*shots,len(tape)]:
        t=min(tick,len(tape)-1)
        before,after=[(folder/f'w{t}.bin').read_bytes()for folder in (a,b)]
        check(before[0xf000:0xfb00]==after[0xf000:0xfb00],'Different forest data')
        if tick not in ticks:
            check((a/f't{tick}.png').read_bytes()==(b/f't{tick}.png').read_bytes(),'Different surrounding frame')
    if not mono:
        idx=140180-u.q.START
        check(left[idx][5]=='FB3796'and right[idx][5]=='75779A'and
              (b/'w140465.bin').read_bytes()[0xf492]==16,'Changed cave stage')
    hits={int(x[5],16)for x in right}&set(info['marks'])
    expected=set(info['marks'])
    for first,middle,last in info['branches'].values():
        lo,hi=(middle,last)if mono else(first,middle)
        expected-={p for p in info['marks']if lo<=p<hi}
    if mono:
        expected={p for p in expected if p<info['events'][0x4a1][0]}
    check(hits==expected,'Missed forest glyphs')
    return len(right),len(ticks),hits


def verify(root=ROOT):
    info=s.event(s.parent())
    report=probes(root)
    count=frames=panels=0
    seen=set()
    for lead,name in u.cases():
        length,shots,hits=pair(root/'journey',info,lead,name)
        count+=1
        frames+=length
        panels+=shots
        seen.update(hits)
    check(seen==set(info['marks']),'Incomplete forest coverage')
    return dict(report,pairs=count,frames=frames,panels=panels,marks=len(seen))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Julian and Monika · Out of the palace</title><style>{STYLE}</style><main>
<small>49F / 4A1 / SNES9X</small><h1>Out of the palace</h1>
<p>Julian’s controller route continues from Monika’s door through the forest and into the cave. Both sides use the identical buttons and wait for the original timed reactions.</p>''']
    def pair(lead,name,t):
        out.append('<section>')
        for side,label in [('control','Before'),('trial','After')]:
            out.append(pic(root,root/'journey'/side/lead/name/f't{t}.png',f'{label} · {t:,}'))
        out.append('</section>')
    out.append('<h2>49F · Julian and Monika</h2>')
    for t in (137919,*MIDDLE['julian'],138969):
        pair('julian','stock',t)
    out.append('<h2>4A1 · Looking for Monika</h2><p>The cave flag still changes on tick 140,181. Three additional blocks finish drawing before the arrow appears. Both recordings return control on 140,601.</p>')
    for t in (139944,140465,140864):
        pair('julian','stock',t)
    out.append('<h2>Live names · Assisted spelling</h2><p>Julian’s name changes twice in the forest. A question mark follows the last letter on the first page.</p>')
    for t in (138249,138609):
        out.append('<section>')
        for name in ('I','WWWWWWWW'):
            out.append(pic(root,root/'journey/trial/julian'/name/f't{t}.png',f'{name} · {t:,}'))
        out.append('</section>')
    out.append('<h2>423 → 49F → 4A0 · Assisted role</h2><p>This test assigns the alternate speaker and Monika’s role at the door. With Luna as her name, both mentions of Julian still say Julian. The later 4A0 scene retains its previous translation coverage.</p>')
    for t in [*MIDDLE['monika'],141739,142637]:
        pair('monika','Luna',t)
    return ''.join(out)+'</main></html>'
