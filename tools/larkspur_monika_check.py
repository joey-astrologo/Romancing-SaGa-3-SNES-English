"""Confirm Monika's invitation and awakening, then verify Julian's unchanged route."""
from itertools import groupby
from . import larkspur_monika_run as u,larkspur_forest_check as forest,anemone_check as field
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
    check(r.sha(cart)==s.SHA and(root/'selector/sha256.txt').read_text()==s.SHA,'Wrong selector')
    lines=(root/'selector/lookups.tsv').read_text().splitlines()
    expected=(b.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines()
    for n,(lo,hi)in info['events'].items():
        expected[n]=f'{n:03X}\t75\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check(lines==expected,'Different selector')
    lotan_check.selector(lines)
    return dict(selectors=len(lines),**report)


PAIRS=((51181,0),(51186,0),(51193,0),(51193,0),(51205,0),(51210,0),(51213,0),(51213,1),
       (47142,0),(47145,0),(47152,0),(47152,1))
PC=('FB1207','FB1222','FB1232','FB124D','FB125D','FB1267','FB1281','FB128C',
    '437F8F','437F9F','437FB7','437FCE')
RETAIN={51186:51181,51193:51186,51205:51193,51210:51205,51213:51210,47145:47142}
ORIGIN={51181:(40,135),51186:(16,39),51193:(40,135),51205:(16,39),51210:(40,135),
        51213:(16,39),47142:(24,143),47145:(96,63),47152:(16,143)}
START=u.q.START


def read(folder,lead,name,digest,en):
    if lead=='julian'or not en:
        return forest.read(folder,lead,name,digest)
    keys,shots=u.plan(lead,en)
    rows=field.kc.read(folder,digest,keys,shots,START)
    state=bytearray((u.u.BASE.parent/f'w{START}.bin').read_bytes())
    check(r.sha(state)==u.q.RAM_SHA and r.sha(u.u.BASE.read_bytes())==u.q.STATE_SHA,'Changed doorway')
    state[0xda92:0xda94]=s.h('0422')
    state[0xf482],state[0xf485],state[0xf000]=0,0xc0,6
    state[0xf300:0xf308]=u.q.names.encoded(6,name)
    check((folder/f'w{START}.bin').read_bytes()==state and r.sha(state)==rows[0][13],'Changed Monika setup')
    check([(k,int(next(g)[0]))for k,g in groupby(rows,key=lambda x:x[1])]==
          [('B5B',137457),('422',137755),('423',137758),('49F',139219),('4A0',140990)],'Wrong Monika route')
    check(all(row[7]==str(int(137755<=int(row[0])<142386))for row in rows)
          and rows[-1][2:5]==['133','152','216'],'Changed cave exit')
    return rows


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong joined Monika trial')
    for pos,raw in s.event(b.read())['edits']:
        check(cart[pos:pos+len(raw)]==raw,'Changed script overlay')
    frames=visits=panels=0
    for lead,name in u.cases():
        prior,new=reference/'trial'/lead/name,folder/lead/name
        left,right=[read(path,lead,name,d,True)for path,d in ((prior,s.SHA),(new,digest))]
        check(left==right,'Changed Monika trace')
        keys,shots=u.plan(lead,True)
        for file in ['core.json',*[f't{i}.png'for i in [*shots,len(keys)]]]:
            check((prior/file).read_bytes()==(new/file).read_bytes(),'Changed Monika screenshot')
        visits+=1
        frames+=len(right)
        panels+=len(shots)+1
    return dict(routes=visits,frames=frames,screens=panels)


def artwork(folder,t,item,name):
    parts=[item]
    if item[0]in RETAIN:
        parts.append((RETAIN[item[0]],0))
    who='Monika'if name in ('stock','typed')else name
    field.ink(folder,t,[(*ORIGIN[n],tuple(row.replace('@',who)for row in s.PAGES[n][i]))for n,i in parts])


def pair(root,info,lead,name):
    old,new=[root/k/lead/name for k in ('control','trial')]
    left=read(old,lead,name,b.SHA,False)
    right=read(new,lead,name,s.SHA,True)
    keys,shots=u.plan(lead,True)
    if lead=='julian':
        check(left==right,'Changed other caller')
        changed=[]
    else:
        check([int(x[0])for x,y in zip(left,right)if x[14]!=y[14]]==list(range(u.SKIP,u.SKIP+3)),'Wrong Steam pause')
        for x,y in zip(left,right):
            check(x[:5]==y[:5]and x[7]==y[7]and x[9:13]==y[9:13],'Changed gameplay')
            if x[8]!=y[8]:
                check(x[8]=='1'and y[8]=='0'and 0x7ed56d<=int(x[5],16)<=0x7ed575,'Changed name call')
            if x[1]in ('423','4A0'):
                lo,end=info['events'][int(x[1],16)]
                check(lo<=int(y[5],16)<=end and end&65535==int(y[6],16),'Wrong script limits')
            elif x[0]=='140989':
                # 49F has returned, and 423's final 32 04 A0 is about to run.
                check(x[1]=='49F'and x[5:9]==['FB1299','129C','1','0']and
                      y[5:9]==['7589E2','89E5','1','0'],'Changed forest return')
            else:
                check(x[5:7]==y[5:7],'Changed common forest cursor')
        check(set(info['marks'])<={int(x[5],16)for x in right},'Missed block starts')
        changed=shots[:8]+shots[-4:]
        for tick,item,pc in zip(changed,PAIRS,PC):
            idx=tick-START
            check(left[idx][5]==pc and int(right[idx][5],16)==info['waits'][item],'Wrong palace or cave wait')
            artwork(new,tick,item,name)
    for t in [*shots,len(keys)]:
        if t not in changed:
            check((old/f't{t}.png').read_bytes()==(new/f't{t}.png').read_bytes(),'Different outside scene')
        tick=min(t,len(keys)-1)
        a,c=[(path/f'w{tick}.bin').read_bytes()for path in (old,new)]
        check(a[0xf000:0xfb00]==c[0xf000:0xfb00],'Changed party or flags')
    return len(right),len(changed)


def verify(root=ROOT):
    report=probes(root)
    info=s.event(b.read())
    count=frames=panels=0
    for lead,name in u.cases():
        n,m=pair(root,info,lead,name)
        frames+=n
        panels+=m
        count+=1
    for t in u.plan('monika',True)[1]:
        a,c=[(root/'trial/monika'/who/f't{t}.png').read_bytes()for who in ('stock','typed')]
        check(a==c,'Different typed Monika picture')
    return dict(report,pairs=count,frames=frames,panels=panels,marks=len(info['marks']))


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Monika · From Loanne to the cave</title><style>{STYLE}</style><main>
<small>423 / 49F / 4A0 / SNES9X</small><h1>Monika asks permission</h1>
<p>These are assisted visits from Julian’s palace checkpoint. The fixture sets Monika’s role and selects the alternate conversation. The palace still shows the original room and sprites. The game then runs the forest and cave transitions.</p>''']
    def pair(t,lead='monika'):
        out.append('<section>')
        for side,label in [('control','Before'),('trial','After')]:
            out.append(pic(root,root/side/lead/'stock'/f't{t}.png',f'{label} · {t:,}'))
        out.append('</section>')
    out.append('<h2>423 · Permission to leave</h2><p>Steam gives Monika one page to explain who will escort her. The trial holds that page across the two original advances. Both versions leave for the forest at 139,219.</p>')
    for t in u.plan('monika',True)[1][:8]:
        pair(t)
    out.append('<h2>49F · The common forest scene</h2><p>This scene was already translated. Its pictures must match.</p>')
    pair(139529)
    out.append('<h2>4A0 · In the cave</h2><p>“Baron!” retains its prior lettering. The warning now uses the name on the player’s file. Both recordings return control at 142,386 and take the same steps.</p>')
    for t in (141379,141559,141739,141919,142637):
        pair(t)
    out.append('<h2>Live name check</h2><p>These samples vary the eight name bytes in the assisted visit. The first pair compares the original name with Monika entered in English.</p>')
    for variants in ((('stock','Original Monika'),('typed','Typed Monika')),(('I','I'),('WWWWWWWW','WWWWWWWW'))):
        out.append('<section>')
        for name,label in variants:
            out.append(pic(root,root/'trial/monika'/name/'t141739.png',label))
        out.append('</section>')
    out.append('<h2>Julian’s ordinary route</h2><p>The same controller walk on Julian’s unmodified state continues to 4A1. All sampled frames and pictures match the control.</p>')
    pair(140465,'julian')
    return ''.join(out)+'</main></html>'
