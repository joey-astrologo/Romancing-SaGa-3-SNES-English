"""Automatic reply timing on an isolated Snes9x checkpoint at the counter."""
import ctypes
import json
import sys
from pathlib import Path
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from . import rosemary_pub_check as c, rosemary_pub_wide as w
from .remaster import check

a,r=w.a,w.r
ROOT=w.ROOT/'pace'
START,STOP=23208,23430
NAMES=('robin','minstrel','repeat')
TIMERS={'A':(16,16),'B':(64,48)}


def worker(digest,mode,state):
    lib=a.library()
    core=a.CORE
    original=core.run
    frames=[]
    seen={}
    def movie(*args,**kwargs):
        button=core.button
        now=0
        def press(frame,hero):
            nonlocal now
            now=c.ENTRY+frame
            return button(frame,hero)
        class Tap:
            def __getattr__(self,name):
                return getattr(lib,name)
            def retro_set_video_refresh(self,callback):
                @type(callback)
                def collect(ptr,width,height,pitch):
                    callback(ptr,width,height,pitch)
                    if ptr and START<=now<STOP:
                        raw=ctypes.string_at(ptr,pitch*height)
                        data=b''.join(raw[i*pitch:i*pitch+2*width]for i in range(height))
                        key=r.sha(data)
                        if key not in seen:
                            seen[key]=len(seen)
                            core.png(Path(f'frame{seen[key]}.png'),data,width,height,2*width,2)
                        frames.append((now,seen[key]))
                self.refresh=collect
                lib.retro_set_video_refresh(self.refresh)
        with patch.object(core,'button',press),patch.object(ctypes,'CDLL',return_value=Tap()):
            original(*args,**kwargs)
    with patch.object(c,'ACCEPT',(*c.ACCEPT,'repeat')),patch.object(c,'ROUTES',(*c.ROUTES,'repeat')),\
         patch.object(core,'run',movie),patch.object(c,'shots',return_value={22995:'select',23260:'full',23500:'end'}):
        c.worker(digest,mode,state)
    check([tick for tick,k in frames]==list(range(START,STOP)),'Missing video frames')
    Path('movie.json').write_text(json.dumps([k for tick,k in frames]))


def images():
    base=w.d.parent()
    center=w.d.build(base)
    return {'before':base,'center':center,**{k:w.build(center,timers=t)for k,t in TIMERS.items()}}


def record(folder=ROOT):
    carts=images()
    def job(pair):
        key,mode=pair
        image=carts[key]
        entry=c.ROOT/('control'if key=='before'else'trial')/'natural/entry.bin'
        c.c.pub.h._capture(folder/key/mode,image,r.sha(image),mode,str(entry.resolve()),module='tools.rosemary_pub_pace')
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(job,[(k,m)for k in carts for m in NAMES]))


def gallery(folder=ROOT):
    from .fennel_preview import STYLE,pic
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Myules · Two longer replies</title><style>{STYLE}
button{{font:inherit;background:#ffdaa1;border:0;padding:.6em 1em;border-radius:5px;margin:1em 0;cursor:pointer}}
button:disabled{{opacity:.6}} img{{aspect-ratio:256/224}}</style><main>
<small>MYULES / ASSISTED CHECKPOINTS · PRIVATE STUDY</small><h1>Two longer replies</h1>
<p>After the bartender tries to remove an ally, the game briefly shows the ally’s
answer. Both English trials use the full Steam wording in a taller bubble.
A keeps the stock timing command. B adds reading time for these two characters.</p>
<p>Each button plays synchronized silent Snes9x footage at 60 frames per second.
The stills return after playback. All footage starts at the same point in the
pub. Robin and Minstrel are temporary replacements for Souffle in the party.</p>''']
    data={}
    for mode,title,durations in (('robin','Robin · Steam 16132',(38,134)),('minstrel','Minstrel · Steam 16139',(37,101))):
        html.append(f'<h2>{title}</h2><section>')
        data[mode]={}
        for key,t in zip('AB',durations):
            data[mode][key]=json.loads((folder/key/mode/'movie.json').read_text())
            html.append(f'<figure><figcaption>{key} · {t} frames · {t/60:.2f} s</figcaption>'
                        f'<img id="{mode}{key}" alt="{mode}, version {key}" src="{key}/{mode}/full.png"></figure>')
        html.append(f'''</section><button onclick="play('{mode}',this)">Play both timings</button>
<details><summary>Original Japanese and new English</summary><section>''')
        html.append(pic(folder,folder/'center'/mode/'full.png','Before'))
        html.append(pic(folder,folder/'B'/mode/'full.png','English'))
        html.append('</section></details>')
    html.append('''<h2>Tatyana</h2><p>The longer versions keep the small bubble for
Tatyana. The added checks make it appear two ticks later. Her full line stays
visible for 39 frames in both versions.</p><section>''')
    html.append(pic(folder,folder/'before/repeat/full.png','Japanese · 38 frames'))
    html.append(pic(folder,folder/'B/repeat/full.png','English · 39 frames'))
    html.append('</section></main><script>const data='+json.dumps(data)+'''
async function play(m,b){
 b.disabled=true
 const label=b.innerText
 b.innerText="Loading captures…"
 const cache={}
 const keys=['A','B']
 try {
  await Promise.all(keys.map(async k=>{
   cache[k]={}
   await Promise.all([...new Set(data[m][k])].map(async v=>{
     const im=new Image()
     im.src=k+'/'+m+'/frame'+v+'.png'
     cache[k][v]=im
     await im.decode()
   }))
  }))
  b.innerText="Playing…"
  const start=performance.now()
  function frame(t){
    const i=Math.max(0,Math.floor((t-start)*.06))
    if(i<data[m].A.length){
      keys.forEach(k=>document.getElementById(m+k).src=cache[k][data[m][k][i]].src)
      requestAnimationFrame(frame)
    }else{
      keys.forEach(k=>document.getElementById(m+k).src=k+'/'+m+'/full.png')
      b.innerText=label
      b.disabled=false
    }
  }
  requestAnimationFrame(frame)
 }catch(e){b.innerText="Could not load frames · retry";b.disabled=false}
}
</script></html>''')
    (folder/'index.html').write_text(''.join(html))


def record_b(folder,base,trial):
    check(w.matched(base)==trial,'Unexpected longer reply build')
    for mode in c.ROUTES:
        c.capture(folder,trial,mode)
    c.c.pub.p.probes(folder,trial)


# Inclusive video frames with the complete line, then the first inactive tick.
SAMPLES={
    'before':((23227,23264,23325),(23231,23268,23329),(23228,23265,23326)),
    'center':((23227,23264,23325),(23231,23268,23329),(23229,23266,23327)),
    'A':((23236,23273,23334),(23238,23274,23335),(23231,23269,23330)),
    'B':((23236,23369,23430),(23238,23338,23399),(23231,23269,23330)),
}


def foreground(path):
    from PIL import Image
    with Image.open(path)as im:
        check(im.size==(256,224)and im.format=='PNG','Invalid timing picture')
        pixels=im.crop((24,108,202,170)).convert('RGB').getdata()
        return {(24+i%178,108+i//178)for i,rgb in enumerate(pixels)if rgb==(255,255,255)}


def letters(mode):
    if mode=='repeat':
        return {(67+x,127+y)for x,y in w.d.latin.compose('No way!',a.batch.FONT)[0]}
    text,origins=(w.ROBIN,(82,71))if mode=='robin' else(w.MINSTREL,(84,91))
    return {(origins[i]+x,119+i*16+y)for i,line in enumerate(w.d.REFUSALS[text])
            for x,y in w.d.latin.compose(line.strip(),a.batch.FONT)[0]}


def verify_movies(folder=ROOT):
    results={}
    original={}
    for key,image in images().items():
        results[key]={}
        for idx,mode in enumerate(NAMES):
            path=folder/key/mode
            first,last,release=SAMPLES[key][idx]
            rows=[v.split() for v in (path/'field.tsv').read_text().splitlines()]
            check((path/'sha256.txt').read_text()==r.sha(image)and len(rows)==23500-c.ENTRY and
                  all(len(v)==15 and int(v[0])==n and v[14]==str(c.c.together(n+1,a.CORE.button))and
                      v[7]==str(int(n<release))for n,v in enumerate(rows,c.ENTRY)),'Wrong refusal controller')
            if key in TIMERS:
                check(rows[-1][5:9]==['53563F','563F','0','0'],'Unfinished refusal')
            if key=='before':
                original[mode]=rows
            check(all(u[2:5]==v[2:5] and u[10:12]==v[10:12] and u[13:]==v[13:]
                      for u,v in zip(original[mode],rows)),'Different automatic outcome')
            data=(path/'w23399.bin').read_bytes()
            check(data[0x319:0x31c]==b'\x02\x34\x08' and r.sha(data)==rows[23399-c.ENTRY][11],
                  'Different refusal party')
            movie=json.loads((path/'movie.json').read_text())
            check(len(movie)==STOP-START and
                  (path/f'frame{movie[23260-START]}.png').read_bytes()==(path/'full.png').read_bytes(),
                  'Incomplete timing movie')
            ref=foreground(path/'full.png')
            if key in TIMERS or (key=='center' and mode=='repeat'):
                check(ref==letters(mode),'Wrong line in '+mode)
            else:
                check(len(ref)==(49,94,57)[idx],'Different original refusal')
            full={n for n in set(movie)if foreground(path/f'frame{n}.png')==ref}
            check([START+i for i,k in enumerate(movie)if k in full]==list(range(first,last+1)),
                  'Wrong visible time '+mode)
            results[key][mode]=last-first+1
    return results


def probes(folder,reference,info,digest):
    for key in ('selector','markers53'):
        check((folder/key/'sha256.txt').read_text().strip()==digest,'Wrong probe cartridge')
    slots=(reference/'selector/lookups.tsv').read_text().splitlines()
    check(len(slots)==3072 and slots[0x4d0]=='4D0\tFB\t4961\t498A\t1','Different original 4D0')
    slots[0x4d0]='4D0\t53\t5590\t563F\t1'
    check((folder/'selector/lookups.tsv').read_text().splitlines()==slots,'Different selectors')
    data=bytearray((reference/'markers53/routes.bin').read_bytes())
    for pc in info['marks']:
        idx=pc-0x530000+1
        check(data[idx]==48,'Unexpected prior marker')
        data[idx]=49
    check(len(data)==229379 and data==(folder/'markers53/routes.bin').read_bytes(),'Different dispatch table')
    return len(data)


def verify_b(folder,base,trial,*,reference=c.ROOT):
    check(trial==w.matched(base),'Different optional build')
    digest=r.sha(trial)
    info=w.event(base,timers=TIMERS['B'])
    result=dict(sha256=digest,parent=r.sha(base),marks=len(info['marks']),
                routing=probes(folder,reference,info,digest),cases={})
    for mode in c.ROUTES:
        before,after=reference/'trial'/mode,folder/mode
        x,y=c.read(before,r.sha(base),mode),c.read(after,digest,mode)
        photos=set(c.shots(mode).values())
        changed={k for k in photos if (before/(k+'.png')).read_bytes()!=(after/(k+'.png')).read_bytes()}
        if mode=='natural':
            check((before/'field.tsv').read_text().splitlines()[:23212]==
                  (after/'field.tsv').read_text().splitlines()[:23212],'Early difference in cold approach')
        if mode not in ('natural','robin','minstrel'):
            check(not changed and x==y,'Non-refusal changed '+mode)
        else:
            idx=('robin','minstrel','natural').index(mode)
            start=(23214,23216,23212)[idx]-c.ENTRY
            release=SAMPLES['B'][idx][2]
            check(x[:start]==y[:start] and x[start][5]=='FB4961' and y[start][5]=='535590' and
                  all(u[2:5]==v[2:5]and u[9:12]==v[9:12]and u[13:]==v[13:]and int(v[7])==(int(v[0])<release)
                      for u,v in zip(x,y)),'Changed activity or party on '+mode)
            # The power-on campaign comparisons stop at tick 23399.
            # Robin is still walking back then. The movie continues until 23499.
            last=['535635','563F','1','0']if mode=='robin'else ['53563F','563F','0','0']
            check(y[-1][5:9]==last and
                  changed==({'refusal','end'},{'refusal'},set())[idx],'Different final response')
            expect=(info['marks'][:11],info['marks'][11:],[])[idx]
            check([int(v[5],16)for v in y if int(v[5],16)in info['marks']]==expect and
                  foreground(after/'refusal.png')==letters(NAMES[idx]),'Wrong text on '+mode)
            if mode=='natural':
                check(y[23219-c.ENTRY][5]=='535360','Missed original small bubble')
        result['cases'][mode]=dict(changed=sorted(changed),pictures=len(photos))
    return result


if __name__=='__main__':
    worker(*sys.argv[1:])
