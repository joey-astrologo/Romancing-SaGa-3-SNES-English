"""Private build and regression checks for timed army reports."""
from html import escape
from . import army_prefetch as renderer,checkpoint
from .remaster import check

base,r,t,w=renderer.base,renderer.r,renderer.t,renderer.w
cues=renderer.cues
beats=cues.beats
ROOT=r.WORK/'bergenia'
SHA='74dc2bcedab5a1dcad3174fe4f61b704afead5981dc539dd91e6640b066256f3'
HASHES=base.SHA,SHA


def read():
    return checkpoint.staged('Bergenia',SHA)


def previous(cart):
    inherited=base.base.shared(cart,HASHES)
    for root,key,n,pictures in [(t.ROOT,'survey',15168,103),(t.ROOT,'direct',2451,87),
            (t.ROOT,'wrapped',411,19),(w.ROOT,'long',2782,99)]:
        before,after=base.base.folders(key,root,HASHES)
        data=(before/'samples.tsv').read_bytes()
        check(len(data.splitlines())==n and data==(after/'samples.tsv').read_bytes(),'Static samples '+key)
        shots=sorted(before.glob('*.png'))
        check(len(shots)==pictures,'Missing '+key)
        for f in shots:
            check(f.read_bytes()==(after/f.name).read_bytes(),'Changed '+str(f))
        inherited.append(n)
    return inherited


def visible(i,plan,ticks,tick):
    # A capture follows the final draw by one frame. After a scroll, the
    # previous two rows move up with the native map.
    records,lines=plan
    count=sum(f<tick for f in ticks)
    cursor=[v[0]for v in records]
    page=lines[0][-1]
    current={}
    first=0
    for title,y,planes,end,number in lines:
        if count<=first:
            break
        if number!=page:
            current.clear()
            page=number
        stop=cursor.index(end)+1
        if count<stop:
            parts=cues.pulses(i,title,stop-first)
            check(parts,'Capture inside a fast line')
            left=min(x for x,j in planes[0])-1
            current[y]=w.lettering(parts[count-first-1],left,i in (75,180))
            break
        current[y]=planes[0]
        first=stop
    bottom=max(7,max(current))
    first_scroll=(i,tick)in ((69,116),(180,397),(180,417))
    pixels={(x,(y+7-bottom)*8-1+j-int(first_scroll))
            for y,ink in current.items()if bottom-y<6 for x,j in ink}
    return {(x,y)for x,y in pixels if y>=24}


def verify(cart):
    from PIL import Image
    check(r.sha(cart)==SHA,'Timed build')
    plans=cues.plans(cart)
    ticks=beats.inspect(base.read())
    shots=beats.schedule()
    paths=base.base.folders('beats',beats.ROOT,HASHES)
    records={}
    for key,n in [('survey',6082),('beats',3053)]:
        records[key]=len(base.base.samples(key,n,{},HASHES,beats.ROOT))
    for i,times in shots.items():
        for j,tick in enumerate(times):
            a,b=[Image.open(p/f'{i}-{j}.png').convert('RGB')for p in paths]
            if i==36:
                check(a.tobytes()==b.tobytes(),'Changed number')
                continue
            base.same_art(a,b)
            expected=visible(i,plans[i],ticks[i],tick)
            seen={(x,y)for y in range(23,71)for x in range(56,200)if b.getpixel((x,y))==(255,255,255)}
            if i in beats.PAUSES:
                arrow=(192,63,200,71)
                check(a.crop(arrow).tobytes()==b.crop(arrow).tobytes(),'Changed input arrow')
                seen={p for p in seen if p[0]<192 or p[1]<63}
            check(expected==seen,f'Ink {i}/{j}, lost {len(expected-seen)}, extra {len(seen-expected)}')
    return dict(timed=len(plans),draws=sum(len(v[0])for v in plans.values()),shots=sum(map(len,shots.values())),
                samples=records,previous=previous(cart))


TITLES={65:'Radom’s letter',181:'Battle report · five survivors',180:'Inside the castle gate',
        62:'Cavalry ambush',75:'Trebuchets',96:'Weather in Loanne',66:'Front Charge',
        69:'A warning',21:'Info Leak',187:'The gate closes',236:'Goblin attack',
        36:'Live number',**{i:f'Battle report · {186-i} left'for i in range(182,187)}}


def player():
    import json
    times=beats.schedule()
    options=''.join(f'<option value="{i}">{i} · {title}</option>'for i,title in TITLES.items())
    prefix='../army-beats/'
    pictures=''.join(f'<figure><figcaption>{caption}</figcaption><img src="{prefix}{h[:8]}/beats/65-0.png" '
                     f'width="256" height="224" alt="{caption}"></figure>'
                     for h,caption in zip(HASHES,('Cowslip · before','Bergenia · after')))
    for h in HASHES:
        for i,steps in times.items():
            for k in range(len(steps)):
                check((beats.ROOT/h[:8]/'beats'/f'{i}-{k}.png').is_file(),'Missing playback frame')
    return f'''<aside id="cue">
    <style>#cue button,#cue select{{background:#0e222a;color:#fff;border:1px solid #95ded6;
    padding:.45em .7em;font:inherit;border-radius:.3em;max-width:100%}}
    #cue button:disabled{{opacity:.45}}#cue img{{height:auto}}#cue input{{width:100%;accent-color:#ffdaa1}}
    #cue nav{{align-items:center;margin:.7em 0}}</style>
    <label>Message <select id="scene">{options}</select></label>
    <nav><button id="prev">Previous</button><button id="play">Play</button>
    <button id="next">Next</button><output id="frame"></output></nav>
    <input type="range" min="0" value="0" id="position" aria-label="Capture">
    <section>{pictures}</section>
    <small>Selected frames from assisted Snes9x encounters. Playback holds each capture until the next
    sampled frame at 60 frames per second. Silent. Button presses in 66, 180 and 236 are scripted.</small>
    </aside><script>
    const steps={json.dumps(times)}, builds={json.dumps([h[:8]for h in HASHES])};
    '''+"""
    const byId=id=>document.getElementById(id);
    const scene=byId('scene'),slider=byId('position'),play=byId('play');
    const images=document.querySelectorAll('#cue img');
    let at=0, timer=null, cache=[];
    function stop(){
      clearTimeout(timer);timer=null;play.textContent='Play';
    }
    function show(k){
      const i=scene.value, times=steps[i];
      at=Math.max(0,Math.min(k,times.length-1));
      slider.value=at;
      images.forEach((image,j)=>image.src=cache[j][at].src);
      byId('prev').disabled=at===0;byId('next').disabled=at===times.length-1;
      byId('frame').textContent=(at+1)+' / '+times.length+' · frame '+times[at];
    }
    function choose(){
      stop();
      const i=scene.value;
      slider.max=steps[i].length-1;
      cache=builds.map(h=>steps[i].map((frame,k)=>{
        const img=new Image();
        img.src='../army-beats/'+h+'/beats/'+i+'-'+k+'.png';
        return img;
      }));
      show(0);play.disabled=steps[i].length<2;
    }
    function advance(){
      const times=steps[scene.value];
      if(at+1>=times.length){stop();return;}
      play.textContent='Pause';
      timer=setTimeout(()=>{show(at+1);advance();},(times[at+1]-times[at])*1000/60);
    }
    play.onclick=()=>{
      if(timer!==null){stop();return;}
      if(byId('next').disabled)show(0);
      advance();
    };
    scene.onchange=choose;
    byId('prev').onclick=()=>{stop();show(at-1);};
    byId('next').onclick=()=>{stop();show(at+1);};
    slider.oninput=()=>{stop();show(Number(slider.value));};
    choose();
    </script>"""


def review(cart):
    proof=verify(cart)
    paths=base.base.folders('beats',beats.ROOT,HASHES)
    pairs=[(f'{i} · {caption}',*(p/f'{i}-{k}.png'for p in paths))
           for i,k,caption in [(181,4,'Five intruders'),(186,4,'None left'),(186,5,'Reclaiming the room'),
                (65,27,'Radom signs the message'),(62,5,'A surprise attack'),(75,4,'Trebuchet report'),
                (96,4,'SFC weather report'),(180,6,'First button wait'),(180,8,'Second button wait'),
                (180,12,'After two scrolls'),(236,3,'Goblin reinforcements'),(187,1,'After the gate closes')]]
    body="""<p>All sixteen timed army messages now have English. Fourteen use Steam text.
    The weather report and the goblin attack use draft translations for missing English.
    The live counter in 36 still uses the original number display.</p>"""+player()+"""
    <p>The four beats of “Battle report!” and the letters of Radom’s message follow the original
    sound cues. The long siege report in 180 carries “gate rooms.” into the next window.
    The same three button waits and two scrolls remain in place.</p>
    <p>We compared 9,135 samples for this group and 36,260 for earlier army screens.
    Each recording starts from the same saved encounter. Full campaigns and hardware checks
    remain for final testing.</p>"""
    return 'Timed army messages',body,pairs,[('Fixed notices',base.ROOT/'index.html'),
                                          ('Original directory',w.src.ROOT/'index.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Bergenia',ROOT,base,renderer.changes,SHA,review))
