"""Recheck the local command screens and independently gate longer replays."""
import json
from PIL import Image,ImageChops
from . import caper_replay as m,caper_clock
from .fennel_preview import STYLE,pic
from .remaster import check

c,root=m.c,m.ROOT


def panel(case,tick):
    if case in m.CANCEL:
        row=m.CANCEL[case]
        prior=m.PANELS[case] if case!='fifth' else ('thomas',40853,{2:m.B,3:m.A,4:m.K},5,5)
        rows=dict(prior[2])
        if tick==m.inputs(case)[1][0]:
            rows[row]='Flee' if case in ('last','fifth') else 'Defend'
        return rows,prior[3],prior[4]
    if case=='thomas' and tick==25070:
        return {1:m.S},4,2
    for hero,n,rows,cells,count in m.PANELS.values():
        if tick==n and hero==('ellen' if case=='snow' else case):
            return rows,cells,count
    return {},0,0


def screen(folder,case,tick):
    a,b=[Image.open(folder/s/f't{tick}.png').convert('RGB')for s in ('control','trial')]
    check(a.size==b.size==(256,224),'Unexpected resolution')
    rows,width,count=panel(case,tick)
    delta=ImageChops.difference(a,b)
    if width==4:
        # A fifth cell adds 16 pixels including the new right edge.
        edge=(96,27,118,35+16*count)
        check(delta.crop(edge).getbbox(),'Missing wider panel')
        delta.paste((0,0,0),edge)
    for row,label in rows.items():
        y=31+16*row
        right=136 if width==7 else 112
        box=(30,y,right,y+16)
        if label not in ('Defend','Flee',m.K) or (row==4 and label!=m.K):
            check(delta.crop(box).getbbox(),'Unchanged command '+label)
        ink=c.q.brook.latin.compose(label,c.q.brook.batch.FONT)[0]
        color=b.getpixel((32+min(ink)[0],y+min(ink)[1]))
        check(color in [(222,222,222),(156,157,156)],'Wrong palette '+label)
        pixels={(i,j)for i in range(right-32)for j in range(16)if b.getpixel((32+i,y+j))==color}
        check(pixels==ink,f'Wrong Bold pixels {case} {tick} {label}')
        delta.paste((0,0,0),box)
    check(delta.getbbox()is None,f'Outside panel {case} {tick}')
    return c.r.sha(b.tobytes())


def route(case):
    keys,shots,state=m.inputs(case)
    start=int(state.stem[1:]) if state else 0
    d=root/case
    logs=[]
    for side,digest in [('control',c.q.SHA),('trial',c.SHA)]:
        p=d/side
        data=json.loads((p/'core.json').read_text())
        check(p.with_suffix('.keys').read_bytes()==keys and (p/'sha256.txt').read_text().strip()==digest and
              data['core']=='Snes9x' and data['frames']==len(keys)-start and
              data['captures']=={str(t-start):f't{t}'for t in shots},'Wrong paired input '+case)
        logs.append((p/'field.tsv').read_bytes().splitlines())
    check(len(logs[0])==len(logs[1])==len(keys)-start,'Missing samples')
    for tick,(a,b)in enumerate(zip(*logs),start):
        x,y=a.split(),b.split()
        check(len(x)==len(y)==15 and int(x[0])==tick and int(x[14])==keys[tick] and
              x[:13]+x[14:]==y[:13]+y[14:],f'Changed local route {case} {tick}')
    return dict(frames=len(keys)-start,keys=c.r.sha(keys),state=c.r.sha(state.read_bytes())if state else None,
                screens={str(n):screen(d,case,n)for n in shots})


def diagnostic(hero,directory=c.ROOT/'diagnostic',digest=None):
    path=directory/hero
    keys=c.parent.route(hero)[0][:65000]
    check(path.with_suffix('.keys').read_bytes()==keys and
          (path/'sha256.txt').read_text().strip()==(digest or c.SHA),'Different diagnostic inputs')
    before=(c.parent.ROOT/hero/'trial/field.tsv').read_bytes().splitlines()[:65000]
    after=(path/'field.tsv').read_bytes().splitlines()
    check(len(before)==len(after)==len(keys),'Incomplete diagnostic')
    first={}
    for tick,(old,new)in enumerate(zip(before,after)):
        x,y=old.split(),new.split()
        check(len(x)==len(y)==15 and int(y[0])==tick and int(y[-1])==keys[tick],'Missing diagnostic input')
        for name,span in (('field',slice(1,10)),('timer',slice(10,12)),('party',slice(12,13))):
            if x[span]!=y[span]:
                first.setdefault(name,tick)
    return first


def first_change(hero):
    tick=m.SITES[hero]
    copies=[]
    for side,digest in [('control',c.q.SHA),('trial',c.SHA)]:
        ref,lo,hi,ticks=m.transition_spec(hero,side)
        d=c.ROOT/'transition'/hero/side
        rows=(ref/'field.tsv').read_bytes().splitlines()[lo:hi]
        check((d/'sha256.txt').read_text().strip()==digest and
              d.with_suffix('.keys').read_bytes()==m.c.parent.route(hero)[0][:hi] and
              (d/'field.tsv').read_bytes().splitlines()==rows,'Detached transition '+hero)
        local={}
        for n in ticks:
            ram=(d/f'w{n}.bin').read_bytes()
            check(len(ram)==131072 and rows[n-lo].split()[12:14]==
                  [c.r.sha(ram[0xf000:0xf500]).encode(),c.r.sha(ram).encode()],'Unmatched work RAM')
            local[n]=ram
        copies.append(local)
    old,new=copies
    def difference(n):
        return {f'{i:04X}':[old[n][i],new[n][i]]for i in range(0xf000,0xf500)if old[n][i]!=new[n][i]}
    check(not difference(tick-1)and difference(tick),'Incorrect transition')
    return dict(frame=tick,changed=difference(tick),following=difference(tick+1))


def verify():
    cart=c.build(c.image())
    check(c.r.sha(cart)==c.SHA and cart==(root/'test.sfc').read_bytes(),'Mismatched command image')
    runs={name:route(name)for name in (*m.ROUTES,*m.CANCEL)}
    issues={h:diagnostic(h) for h in ('thomas','ellen','sarah')}
    return dict(sha256=c.SHA,parent=c.q.SHA,mesen=caper_clock.verify(),routes=runs,
                differences=issues,transitions={h:first_change(h)for h in issues},extended_match=not any(issues.values()))


def gallery(data,shortcut):
    from . import caper_fifth as fifth
    check(data['sha256']==c.SHA and shortcut['sha256']==fifth.SHA and
          data['parent']==shortcut['parent']==c.q.SHA and set(data['routes'])==set(m.CANCEL)|set(m.ROUTES)
          and len(data['mesen']['draws'])==32 and len(data['mesen']['widths'])==6
          and sum(row['frames']for row in shortcut['routes'].values())==541143 and
          not data['extended_match'] and all(data['differences'].values()),'Missing Caper evidence')
    body=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Caper · Battle commands</title>
<style>{STYLE}h3{{margin-top:2em}}section{{margin-bottom:1.25rem}}table{{width:100%;border-collapse:collapse}}
th,td{{text-align:left;padding:.5rem;border-bottom:1px solid #456}}td{{font-variant-numeric:tabular-nums}}</style>
<main><small>ROMANCING SAGA 3 / PRIVATE EMULATOR COMPARISON</small>
<h1>Battle commands in the forest</h1>
<nav><a href="#five">Fifth row</a><a href="#panels">Longer names</a><a href="#back">Pressing B</a>
<a href="#timing">Timing results</a><a href="../../cumin/progress.html">Overall progress</a></nav>
<aside>Two trials start from Caraway. The fifth-row shortcut fix passed all three full controller recordings. The wider command trial still changes later gameplay and stays out of the playable build.</aside>
<h2 id="five">Fifth-row shortcuts · verified separately</h2>
<p>These captures show the one-byte correction to the row limit. Select a screenshot for the original size. Both screens return to exactly the same pixels as Caraway after pressing B.</p>"""]
    def pair(d,n,caption,title):
        body.append(f'<h3>{caption}</h3><section>')
        for side,label in [('control','Before · Caraway'),('trial',title)]:
            body.append(pic(root,d/side/f't{n}.png',label+f' · {n:,}'))
        body.append('</section>')
    for name,(hero,label) in fifth.CASES.items():
        pair(fifth.ROOT/name,m.inputs(name)[1][0],label+' · '+hero.title()+'’s route','After · shortcut fix')
    body.append('''<p>The independent image matches all 541,143 logged frames and 58 screenshots from the three power-on runs. Separate button tests cover the shortcuts and the return to the command list.</p>
<h2 id="panels">Six commands · experimental</h2>
<p>Brusque Slice and Shadow Weave need more than the 64 pixels available on the shortest lists. The game now measures five cells for these names. The window gains 16 pixels on its right. The left edge, hand cursor and cost remain in place.</p>''')
    for name,title in [('first','Julian · Brusque Slice'),('short','Thomas · Shadow Weave'),
                       ('skills','Julian · Artful Slash moves down'),('sword','Khalid · Demilune moves down'),
                       ('below','Thomas · Rapid Volley first'),('new','Thomas · Shadow Weave first'),
                       ('pass','Sarah · At the snowy pass'),('last','Thomas · Id Break in fourth position')]:
        h,n,*_=m.PANELS[name]
        pair(root/('snow'if n>132000 else h),n,title,'Trial · combined commands')
    body.append('''<h2 id="back">Pressing B</h2><p>Eight checkpoint runs test canceling Defend or Flee. Each pair below shows two moments in the combined trial.</p>''')
    for name in m.CANCEL:
        body.append('<section>')
        for n,label in zip(m.inputs(name)[1],('Shortcut','After pressing B')):
            body.append(pic(root,root/name/'trial'/f't{n}.png',label+f' · {n:,}'))
        body.append('</section>')
    body.append('''<h2 id="timing">Timing results</h2>
<p>The paired Snes9x checks cover the first 25,070 frames from power-on on each route, a checkpoint at the pass and eight shortcut runs. The 32 Mesen command probes compare the full tile area. Six more probes check widths. The two shorter underlays finish one frame earlier in the isolated draw test.</p>
<aside>Continuing the same inputs for 65,000 frames exposes the following first differences. A party digest includes the timer. A difference alone cannot identify which statistic changed. The later field differences prevent promoting the combined trial.</aside>
<table><tr><th>Route</th><th>Party digest</th><th>Timer</th><th>Field or random cursor</th></tr>''')
    for h,v in data['differences'].items():
        body.append(f"<tr><th>{h.title()}</th><td>{v['party']:,}</td><td>{v['timer']:,}</td><td>{v['field']:,}</td></tr>")
    body.append('''</table><p>On Ellen’s route the location byte differs for one frame, then agrees again. The timer diverges 115 frames later. On the other two routes the first difference in the party block is confined to the play timer. The following pairs show the same input frame 351 frames after the first difference.</p>''')
    for hero,details in data['transitions'].items():
        pair(c.ROOT/'transition'/hero,details['frame']+351,hero.title()+' · longer replay','Trial · combined commands')
    body.append('''<nav><a href="../shortcut/results.json">Shortcut results</a><a href="results.json">Combined results</a>
<a href="../../../docs/caper.md">Test notes</a><a href="../../caraway-commands/joined/index.html">Caraway</a></nav></main></html>''')
    return ''.join(body)


if __name__=='__main__':
    from . import caper_fifth as fifth
    single=fifth.verify()
    combined=verify()
    (fifth.ROOT/'results.json').write_text(json.dumps(single,indent=2)+'\n')
    (root/'results.json').write_text(json.dumps(combined,indent=2)+'\n')
    (root/'index.html').write_text(gallery(combined,single))
