"""Dream inventory trace checks and a real-time comparison of both native timers."""
import json
from . import foxglove_items_run as u,foxglove_muse_check as q,foxglove_pool as pool
from .remaster import check
t,r,ROOT=u.t,u.r,u.ROOT


def movie(folder):
    frames=json.loads((folder/'movie.json').read_text())
    check(len(frames)==len(u.MOVIE)and set(range(max(frames)+1))==set(frames),'Incomplete inventory movie')
    check(set(folder.glob('frame*.png'))=={folder/f'frame{i}.png'for i in set(frames)},'Missing movie frames')
    for pic in folder.glob('t*.png'):
        tick=int(pic.stem[1:])
        if tick in u.MOVIE:
            check(pic.read_bytes()==(folder/f'frame{frames[tick-u.MOVIE.start]}.png').read_bytes(),
                  'Different screenshot in playback')
    return frames


def gallery(root=ROOT):
    labels=('Original Japanese · 66 ticks','A · Original hold · 1.1 s','B · Longer hold · 2.7 s')
    samples=[movie(root/'7'/side)for side in u.SIDES.values()]
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Muse · A fading dream</title><style>
body{background:#151321;color:#e7e1fa;max-width:1320px;padding:2rem 3%;margin:auto;font:17px/1.5 system-ui}
b,h1,h2{color:#ffdb9a}section{display:flex;gap:1em;flex-wrap:wrap}article{flex:1;min-width:245px}
img{display:block;width:100%;image-rendering:pixelated;margin:.45em 0}button{font:inherit;border:0;
border-radius:5px;padding:.4em 1em;background:#ffdb9a;color:#161220;cursor:pointer}
aside{display:flex;align-items:center;gap:1em;margin:1em 0;flex-wrap:wrap}input{flex:1}
p{max-width:84ch}</style><main>
<b>PIDONA / 572 / REAL EMULATOR CAPTURES</b><h1>A fading dream</h1>
<p>All three recordings show the same Snes9x inputs. The assisted inventory contains the Dream Gem, Tapir’s Teardrop and Silver Glove. Only the opening message timer changes between English versions. Both still accept the same final A press.</p>
<aside><button id="play">Play at 1×</button><input type="range" aria-label="Playback position" id="scrub" min="0" max="800" value="0"><output id="frame">148300</output></aside><section>''']
    for label,side in zip(labels,u.SIDES.values()):
        out.append(f'<article>{label}<img alt="{label}" src="7/{side}/frame0.png"></article>')
    out.append('''</section><p>801 recorded frames at 60 frames per second. No sound. Drag the slider to inspect an individual frame.</p>
<h2>Steam 68005 · Opening message</h2>
<p>The 64-character message starts clearing automatically. B adds 96 ticks of reading time, about 1.6 seconds. The remaining item timers have their original durations.</p>''')
    for title,shots in (('',(148390,148390,148390)),('Steam 68014–68032 · Items',(148799,148799,148895)),
                        ('Steam 68036 · The Silver Glove stays',(148996,148996,148996))):
        out.append(f'<h2>{title}</h2><section>')
        for label,tick,side in zip(labels,shots,u.SIDES.values()):
            out.append(f'<article>{label}<img alt="Frame {tick}" src="7/{side}/t{tick}.png"></article>')
        out.append('</section>')
    out.append('<h2>Inventory after acceptance</h2><p>All eight combinations were tested with the same '
               'A press at tick 149000. The three columns show the actual contents of the tested slots '
               'at tick 149060, after the return to play. Other inventory slots are excluded.</p>'
               '<table><thead><tr><th>Before</th><th>Japanese</th><th>A</th><th>B</th></tr></thead><tbody>')
    def describe(data):
        names=dict(zip(t.IDS,('Dream Gem', "Tapir’s Teardrop", 'Silver Glove')))
        return ' + '.join(names[a] for a,n in zip(data[::2],data[1::2]) if n) or 'Empty'
    for mask in range(8):
        out.append('<tr><td>'+describe(u.bag(mask))+'</td>')
        for side in u.SIDES.values():
            w=(root/str(mask)/side/'w149060.bin').read_bytes()
            check(w[0xf4c5]==0x4e and w[0xf33a:0xf340]==
                  (t.h('bf01ff00ff00')if mask&4 else t.h('ff00')*3),'Unexpected item after acceptance')
            out.append('<td>'+describe(w[0xf33a:0xf340])+'</td>')
        out.append('</tr>')
    out.append('</tbody></table></main><script>const takes='+json.dumps(samples)+',folders='+json.dumps(list(u.SIDES.values()))+';')
    return ''.join(out)+'''
const views=[...document.querySelectorAll('section:first-of-type img')];
const play=document.getElementById('play'),scrub=document.getElementById('scrub'),clock=document.getElementById('frame');
const cache=takes.map((seq,i)=>Array.from({length:Math.max(...seq)+1},(_,k)=>{
 const pic=new Image();pic.src='7/'+folders[i]+'/frame'+k+'.png';return pic;
}));
let start=null,id=0;
function show(n){scrub.value=n;clock.textContent=n+148300;views.forEach((v,i)=>{v.src=cache[i][takes[i][n]].src;});}
function pause(){cancelAnimationFrame(id);start=null;play.textContent=Number(scrub.value)===800?'Replay at 1×':'Play at 1×';}
function step(now){const n=Math.max(0,Math.min(800,Math.floor((now-start)*0.06)));show(n);if(n===800)pause();else id=requestAnimationFrame(step);}
play.onclick=()=>{if(start!==null){pause();return;}if(Number(scrub.value)===800)show(0);
 start=performance.now()-Number(scrub.value)/0.06;play.textContent='Pause';id=requestAnimationFrame(step);};
scrub.oninput=()=>{pause();show(Number(scrub.value));};
</script></html>'''


def probes(root=ROOT,*,record=False,hold=80):
    def previous():
        d=t.m.d
        prev=d.parent.parent.parent
        return [*prev.f.layers(),prev.o.event(prev.f.read()),*d.parent.parent.layers(),*d.parent.layers(),*d.layers()]
    from types import SimpleNamespace
    layer=SimpleNamespace(event=lambda b:t.event(b,hold=hold),build=lambda b:t.build(b,hold=hold))
    return pool.probes(root/u.SIDES[hold],layer,t.m.d,previous,u.HASH[hold],record=record)


def panels(mask,hold):
    lead=96 if hold==80 else 0
    ledger={148390:t.WORDS[68005]}
    items=[]
    for i,num in enumerate((68014,68023,68032)):
        items.append(t.WORDS[num][0]if mask&(1<<i)else '')
        if items[-1]:
            ledger[(148530,148640,148799)[i]+lead]=tuple(items)
    if mask&4:
        ledger[148996]=t.WORDS[68036]
    return {tick:[(56,15+16*i,(t.center(line),),False)for i,line in enumerate(rows)if line]
            for tick,rows in ledger.items()}


def verify(root=ROOT,hold=80,*,control=None,image=None,relocated=None,control_root=None):
    control_root = root if control_root is None else control_root
    if relocated is None:
        base=t.m.d.read()
        info=t.event(base,hold=hold)
    else:
        check(control is not None and image is not None,'Missing relocated item pair')
        base,info=control,relocated
    if control is None:
        control=base
    if image is None:
        image=t.build(base,hold=hold)
        check(r.sha(image)==u.HASH[hold],'Wrong timing trial')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==base[p:p+len(d)]for p,d in info['edits']),
          'Changed dream items')
    ticks=pictures=0
    for mask in u.ALL:
        pair=[]
        for speed,cart in ((0,control),(hold,image)):
            lo,tape,shots=u.inputs(mask,speed)
            side=u.SIDES[speed]
            source = root if speed else control_root
            folder=source/str(mask)/side
            rows=q.c.wc.kc.read(folder,r.sha(cart),tape,shots,lo)
            if mask==7:
                movie(folder)
                check(rows[144853-lo][1:2]==['56A']and rows[144853-lo][5]=='FB7FAB','Wrong caller')
            else:
                check(rows[0][13]==r.sha((source/'7'/side/f'w{lo}.bin').read_bytes()),'Wrong items checkpoint')
            w=(folder/f'w{u.INSERT}.bin').read_bytes()
            end=(folder/'w149599.bin').read_bytes()
            bag=u.bag(mask)
            check(w[0xf33a:0xf340]==bag+t.h('ff00')*(3-len(bag)//2)and
                  end[0xf33a:0xf340]==(t.h('bf01ff00ff00')if mask&4 else t.h('ff00')*3),
                  'Wrong dream rewards')
            check(rows[147920-lo][1]=='572'and rows[147920-lo][8]=='1'and
                  rows[149058-lo][5:9]==['FB7FAF','7FB2','1','0']and rows[149059-lo][7]=='0'and
                  end[0xf4c5]==0x4e,'Missing 56A return')
            first=148346 if speed else 148340
            last=first+2*(speed or 32)+2
            wait=rows[first-lo][5]
            check(rows[first-lo-1][5]!=wait and rows[last-lo][5]!=wait and
                  all(row[5]==wait for row in rows[first-lo:last-lo]),'Wrong hold')
            if speed:
                panels_here=panels(mask,speed)
                for tick,items in panels_here.items():
                    lost,extra=q.pixels(folder,tick,items,False)
                    check(not lost and not extra,'Wrong item name or spacing')
                pictures+=len(panels_here)
                marks={m for n,path in info['paths'].items()if n==68005 or
                       mask&{68014:1,68023:2,68032:4,68036:4}[n] for m in path}
                check({int(x[5],16)for x in rows}&set(info['marks'])==marks,'Wrong ledger branch')
            pair.append(rows)
        q.c.wc.gameplay(*pair)
        check(pair[0][:147920-lo]==pair[1][:147920-lo],'Changed dream approach')
        check((folder/'t149600.png').read_bytes()==(control_root/str(mask)/'base/t149600.png').read_bytes(),
              'Changed item handoff')
        ticks+=len(rows)
    return dict(pairs=len(u.ALL),ticks=ticks,panels=pictures,marks=len(info['marks']))
