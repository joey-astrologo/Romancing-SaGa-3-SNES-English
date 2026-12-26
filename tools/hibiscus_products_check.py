"""Confirm live item notifications, native state transitions and the idle path."""
import json
from PIL import ImageChops
from . import hibiscus_products as m, hibiscus_development_check as dev,lotan_check
from .remaster import check

r,run,p,mil=m.r,m.run,dev.policy,dev.mil
ROOT=m.ROOT/'paired'
NATIVE={'weapon':0xfc5865,'armor':0xfc58a1}
CODE={'weapon':0x90c,'armor':0x90d}
BOX=(16,15,240,79)


def pixels(a,b,tick,item,labels):
    old,new=[p.pixel(path/f't{tick}.png')for path in (a,b)]
    delta=ImageChops.difference(old,new)
    if item is not None:
        if item in labels:
            wanted=mil.ink(labels[item][0]+'!',0,16)
        else:
            cells={8:2,9:7}[item]
            first=old.crop((16,15,18+cells*14,31))
            wanted={(i%first.width,i//first.width+16)for i,v in enumerate(first.getdata())if v==(255,255,255)}
            wanted|=mil.ink('!',cells*16,16)
        mil.expect(new,BOX,mil.ink(m.PREFIX)|wanted)
        delta.paste((0,0,0),BOX)
    check(delta.getbbox()is None,'Surrounding pixels changed '+a.name+' '+str(tick))


def progress(info,kind,item):
    """Predict the exact per-frame draw trace including every 45, 4E and glyph."""
    start,end=info['events'][CODE[kind]]
    data=dict(info['edits'])[start]
    pc=30
    while pc<end-start:
        addr=start+pc
        op=data[pc]
        if op==0x2c:
            check(addr==info['waits'][kind],'Wrong end of line')
            return
        yield addr
        if 0x50<=op<0x60:
            check(addr in info['marks'],'Drawing at an unmarked address')
            pc+=1
            while data[pc]>=128:
                pc+=1
        elif op==0x24:
            pc+=1
        elif op==0x45:
            check(data[pc+1]==16,'Wrong comparison register')
            pc+=3 if data[pc+2]==item else 5
        elif op==0x4e:
            check(data[pc+1]>0,'Empty branch')
            pc+=2+data[pc+1]
        else:
            check(data[pc:pc+2]==b'\x3a\0'and not start<=info['positions'].get(item,-1)<end,
                  'Unexpected live item')
            pc+=2
    raise ValueError('Missing pause')


def shifts(a,b,info,kind,item,reply):
    p1,p2=NATIVE[kind],info['events'][CODE[kind]][0]
    wait1,wait2=p1+43,info['waits'][kind]
    def locate(rows,pc):
        return p.wait(rows,f'{pc:06X}')
    t=locate(a,p1+30)
    check(locate(b,p2+30)==t,'Changed draw start')
    before,after=locate(a,wait1),locate(b,wait2)
    draw=[int(row[5],16)for row in b[t-run.t.SEAT:after-run.t.SEAT]if row[8]=='1']
    check(draw==list(progress(info,kind,item)),'Different item dispatch')
    for rows,pc in ((a,wait1),(b,wait2)):
        check([k for k,row in enumerate(rows,run.t.SEAT)if int(row[5],16)==pc][-1]==reply+1,'Wrong reply tick')
    return dict(kind=kind,item=item,name=info['labels'].get(item,(None,))[0],before=before,after=after,
                shift=after-before,reply=reply)


def same_location(x,y,info):
    if x[5:7]==y[5:7]:
        return True
    for kind,start in NATIVE.items():
        stop=start+60
        a,b=info['events'][CODE[kind]]
        def inside(row,lo,hi):
            return ((lo<=int(row[5],16)<hi and int(row[6],16)==hi&65535 and row[8]=='1')or
                    row[8]=='2'and row[5].startswith('7ED5')and row[1]==f'{CODE[kind]:03X}')
        if inside(x,start,stop)and inside(y,a,b):
            if x[8]==y[8]=='1':
                l=int(x[5],16)-start
                k=int(y[5],16)-a
                if l<30 or k<30:
                    return l==k
                if l>43 or k>b-a-17:
                    return l-60==k-(b-a)
            return True
    return False


def outcome(case,before,after):
    check(before[0xf4cc:0xf4cf]==bytes(case),'Incorrect pending products')
    expected=bytearray(before)
    for kind,item in run.active(case):
        armor=kind=='armor'
        expected[0xf4cc+armor]=255
        expected[0xf36a+item]+=2
        order=m.d.run.SERIES[kind]
        if item in order:
            bit=20*armor+order.index(item)
            expected[0xf4dc+bit//8]|=128>>(bit%8)
    check(expected[0xf30e:0xfb00]==after[0xf30e:0xfb00],'Wrong warehouse, unlock, countdown or other fields')


def pair(root,name,case,info,*,parent=m.PARENT,candidate=m.SHA):
    tape,shots=run.plan(case)
    left,right=(root/side/name for side in ('control','trial'))
    a,old=p.panel.trace(left,parent,tape,shots)
    b,new=p.panel.trace(right,candidate,tape,shots)
    for x,y in zip(a,b):
        check(x[:5]+x[7:8]+x[9:13]+x[14:]==y[:5]+y[7:8]+y[9:13]+y[14:],
              'Changed inputs, scene, time, random cursor or save '+name+' '+x[0])
        check(same_location(x,y,info)and(x[8]==y[8]or x[5].startswith('7ED5')or y[5].startswith('7ED5')),
              'Changed control flow '+name+' '+x[0])
    for tick,ram in new.items():
        check(ram[0xf000:0xfb00]==old[tick][0xf000:0xfb00],'Changed saved state')
    check(b[-1][5]=='539290','Missing Work menu')
    outcome(case,new[run.t.SEAT],new[len(tape)-1])
    rows=[]
    for i,(kind,item)in enumerate(run.active(case)):
        tick=shots[i+1]
        check(old[tick][0xef00]==new[tick][0xef00]==item,'Wrong active product')
        raw=r.rom_bytes()[0x3d0280+item*8:0x3d0288+item*8].rstrip(b'\x50')
        check(old[tick][0xd56d:0xd56d+len(raw)]==raw,'Wrong native name')
        if item not in info['labels']:
            check(new[tick][0xd56d:0xd56d+len(raw)]==raw,'Wrong live item')
        rows.append(dict(shifts(a,b,info,kind,item,(136900,137240)[i]),tick=tick))
        pixels(left,right,tick,item,info['labels'])
    for tick in (shots[0],len(tape)):
        pixels(left,right,tick,None,info['labels'])
    return dict(name=name,rows=rows,frames=len(a),screens=len(shots)+1)


def boundaries(root,info,parent,candidate):
    out={}
    for name,case,tape,shots in run.boundaries():
        tick=int(name.split('-')[0])
        results=[]
        for side,digest,wait,pc in [('control',parent,136570,'FC58CC'),
             ('trial',candidate,136599,f"{info['waits']['armor']:06X}")]:
            where=root/'boundary'/side/name
            rows,memory=p.panel.trace(where,digest,tape,shots)
            check(p.wait(rows,pc)==wait,'Changed readiness')
            ready=tick>=wait+2
            check(rows[-1][5]==('539290'if ready else pc),'Changed tap acceptance')
            last=memory[len(tape)-1]
            check(last[0xf36a+case.armor]==2 and last[0xf4cd]==(255 if ready else case.armor),
                  'Wrong pending or delivered amount')
            results.append(ready)
        out[name]=results
    return out


def visits(root=ROOT,parent=m.PARENT,candidate=m.SHA):
    info=m.event(m.base.read())
    entries=[pair(root,n,c,info,parent=parent,candidate=candidate)for n,c in run.cases()]
    names={row['item']for e in entries for row in e['rows']if row['name']}
    check(names==set(info['labels']),'Incomplete product matrix')
    shifts=[row['shift']for e in entries for row in e['rows']if row['name']]
    return dict(parent=parent,trial=candidate,records=m.RECORDS,events=info['events'],markers=len(info['marks']),
                visits=entries,boundary=boundaries(root,info,parent,candidate),shifts=[min(shifts),max(shifts)],
                **{key:sum(v[key]for v in entries)for key in ('frames','screens')})


def gallery(root,summary):
    from .fennel_preview import header,pic
    from html import escape
    lines=[header('Workshop deliveries','ASSISTED LOANNE VISITS').replace('FENNEL','GOVERNMENT'),
        '''<p>The two completion notices use the original game’s pending weapon or armor.
        Each screenshot pair uses the same buttons on Sundew and the guarded English trial.
        These visits supply work access and pending IDs at a shared throne checkpoint.</p>
        <p>Two copies of each product arrive in the warehouse before the notice closes. The English line
        may need longer to appear. A tap two frames after the text reaches its pause
        advances the notice in both versions. An earlier held press needs releasing.</p>''']
    entries={e['name']:e for e in summary['visits']}
    def panel(case,index=0):
        row=entries[case]['rows'][index]
        title=row['name']or 'Injected item outside this research list'
        tick=row['tick']
        lines.append(f"<h3>{escape(title)} · {row['kind']} {row['item']:02X}</h3>")
        lines.append(f"<p>Frame {tick:,}. The English pause starts {row['shift']} frames later.</p><section>"+''.join(
            pic(root,root/k/case/f't{tick}.png',tag)for k,tag in [('control','Sundew'),('trial','Guarded English')])+'</section>')
    lines.append('<h2>Two pending orders</h2>')
    panel('first')
    panel('first',1)
    lines.append('<h2>Longest pause shift</h2>')
    panel('armor-6A')
    lines.append('''<h2>Unassigned products</h2>
    <p>Two exceptional proposal states can write IDs 05 and 04. These visits supply those
    values directly. Natural reachability remains unconfirmed.</p>''')
    panel('unassigned')
    panel('unassigned',1)
    lines.append('''<h2>Native fallback</h2>
    <p>Two deliberately invalid orders preserve their Japanese lookup and the new
    English prefix. Neither belongs to the supported product list.</p>''')
    panel('fallback')
    panel('fallback',1)
    lines.append('<details><summary>All 41 regular orders</summary>')
    for case in entries:
        if '-' in case and not case.endswith('pending'):
            panel(case)
    lines.append('</details><p><a href="results.json">Per-visit timings and costs</a></p></main></html>')
    (root/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
    (root/'index.html').write_text('\n'.join(lines))
    return root/'index.html'
