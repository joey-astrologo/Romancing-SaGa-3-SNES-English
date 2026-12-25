"""Reproduce the Myules cage from the assisted inn route, then vary the reply."""
from concurrent.futures import ThreadPoolExecutor
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch

from . import tarragon_show as c
from .remaster import check

t,r,inn=c.t,c.r,c.t.inn
pub=inn.pub
BASE=22515
STEPS=((21951,22225,4),(22321,22450,4),(22451,22483,6),
       (22483,22516,4),(22516,22527,7),(22530,22533,8),(22940,22943,8),(23000,23360,5))
SHOTS={21430:'go',21950:'outside',22160:'tent',22320:'cage',22515:'turn',
       22660:'free',22935:'reply',22990:'clear',23260:'return',23500:'out'}
ENTRY=inn.inn.ENTRY
MODES=('walk','0','1','2','3','4','5','7')


def worker(digest,mode,checkpoint,pulse=''):
    lib=pub.a.library()
    if mode=='walk':
        check(r.sha(Path(checkpoint).read_bytes())==inn.ENTRY_SHA,'Changed checkpoint')
        first=ENTRY
    else:
        first=BASE
    shots=({22660:'free',23010:'after'} if pulse else {n:key for n,key in SHOTS.items()if n>first})
    def buttons(tick,_,old):
        ram=lib.retro_get_memory_data(2)
        if tick==20505:
            check(ctypes.string_at(ram+0x78,3)==bytes.fromhex('9e55fc') and
                  ctypes.string_at(ram+0xf4b7,2)==bytes(2),'Different story gate')
            ctypes.memmove(ram+0xf4b7,b'\x01\x10',2)
        if tick==BASE+1 and mode=='walk':
            data=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(data,len(data)),'Cannot save cage approach')
            Path('turn.bin').write_bytes(data.raw)
        if tick in (22530,22910) and mode!='walk':
            check(ctypes.string_at(ram+0xf4be,1)==bytes([6 if tick==22530 else int(mode)]),'Different speaker')
            ctypes.memmove(ram+0xf4be,bytes([int(mode)if tick==22530 else 6]),1)
        if pulse and 22850<=tick<=22866:
            with Path('flags.bin').open('ab') as output:
                output.write(ctypes.string_at(ram+0xf000,0x500))
        if pulse and tick==int(pulse)+1:
            return pub.a.CORE.A
        if tick in (22529,22909,23499):
            Path(str(tick)+'.bin').write_bytes(ctypes.string_at(ram+0xf000,0x500))
        if 20850<=tick<=21452 and tick%150<3:
            return pub.a.CORE.A
        return next((k for l,u,k in (*inn.inn.STEPS,*STEPS)if l<=tick<u),None)
    with patch.object(pub,'ENTRY',first),patch.object(pub,'buttons',buttons),patch.object(pub,'shots',return_value=shots):
        pub.worker(digest,mode,checkpoint)


def capture(folder,image,mode):
    checkpoint=inn.CHECKPOINT if mode=='walk'else folder/'walk/turn.bin'
    pub.h._capture(folder/mode,image,r.sha(image),mode,str(checkpoint.resolve()),module='tools.tarragon_show_check')


def record(folder,base,trial):
    check(c.build(base)==trial,'Wrong pair')
    def side(key,image):
        for mode in MODES:
            capture(folder/key,image,mode)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,key,image)for key,image in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()
    pub.p.probes(folder,trial)


def edge(folder,base,trial,modes=('0','7','6')):
    for mode in modes:
        for key,image in [('control',base),('trial',trial)]:
            checkpoint=folder/key/'walk/turn.bin'
            stop=ready(int(mode),key=='trial')
            for n in (stop-1,stop,stop+1):
                pub.h._capture(folder/'edge'/key/mode/str(n),image,r.sha(image),mode,str(checkpoint.resolve()),
                               str(n),module='tools.tarragon_show_check')


def ready(k,trial):
    return (22858,22859,22859,22856,22860,22860,22860,22860)[k]+({0:5,7:2}.get(k,0)if trial else 0)


def ink(path,k):
    from PIL import Image
    from . import latin
    want={(40+x,95+16*i+y)for i,line in enumerate(c.LINES[k])
          for x,y in latin.compose(line,c.a.batch.FONT)[0]}
    with Image.open(path)as im:
        check(im.size==(256,224),'Different field resolution')
        got={(i%256,i//256)for i,color in enumerate(im.convert('RGB').getdata())
             if color==(255,255,255) and 39<=i%256<184 and 95<=i//256<143}
    check(want==got,'Wrong speech pixels '+str(path))
    return len(got)


def load(folder,digest,origin,shots):
    check((folder/'sha256.txt').read_text().strip()==digest,'Different emulator image')
    core=json.loads((folder/'core.json').read_text())
    expected={str(tick-origin):name for tick,name in shots.items()if tick>origin}
    check(core['core']=='Snes9x'and core['frames']==max(shots)-origin and core['captures']==expected and
          {v.stem for v in folder.glob('*.png')}==set(expected.values()),'Missing pictures')
    rows={int(row[0]):row for row in (x.split()for x in (folder/'field.tsv').read_text().splitlines())}
    check(list(rows)==list(range(origin,max(shots))) and all(len(x)==15 for x in rows.values()),'Broken trace')
    return rows


def history(rows,k,trial,info):
    start=22833 if trial else 22840
    end=ready(k,trial)
    suffix=('BC6'if k==3 else 'BC5')
    pc='53D495'if trial else'FC56DB'
    when=22838 if trial else 22843
    for n in range(22531,23500):
        v=rows[n]
        check(v[1]==('902'if n<start else'BC5'if n<when else suffix) and
              v[8]==str(int(start<=n<end-(6 if trial else 7))) and
              v[7]==str(int(n<22945)) and (v[5]==pc)==(n>=end) and
              v[2]==('1FB'if n<23146 else'1FA'),'Changed return or reply timing '+str(n))
    check(rows[start][5]==('53D496'if trial else'FCDCF9') and rows[22531][5]==('53D46A'if trial else'FC56A8')
          and (k!=3 or rows[when][5]==('53D68F'if trial else'FCDD16')) and
          rows[23499][3:5]==['224','336'],'Wrong transfer')
    if trial:
        seen=[int(v[5],16)for v in rows.values()if int(v[5],16)in info['marks']]
        check(seen==info['roles'][k],'Unexpected text blocks '+str(k))
    return end


def verify(folder,base,trial,*,reference=None):
    from . import parsley_pub_check
    check(trial==c.build(base),'Different scene build')
    if reference is None:
        reference=t.ROOT/'members'
    src,dst=r.sha(base),r.sha(trial)
    for d in ('selector','markers53'):
        check((reference/d/'sha256.txt').read_text().strip()==src,'Different original probe')
    info=c.event(base)
    routes=parsley_pub_check.routing(folder,dst,info,reference)
    cases={}
    for mode in MODES:
        k=6 if mode=='walk' else int(mode)
        origin=ENTRY if mode=='walk'else BASE
        old,new=(folder/key/mode for key in ('control','trial'))
        left=load(old,src,origin,SHOTS)
        right=load(new,dst,origin,SHOTS)
        if mode=='walk':
            check((old/'turn.bin').read_bytes()==(new/'turn.bin').read_bytes()and
                  r.sha((old/'turn.bin').read_bytes())=='72d1561bf833817155a55c6630f0e610bb3aa88a2c526446032fcb4f67099b5b',
                  'Wrong approach checkpoint')
            approved=(t.ROOT/'inn/female-go-wide/field.tsv').read_text()
            check((old/'field.tsv').read_text().startswith(approved) and len(approved.splitlines())==21950-ENTRY,
                  'Different inn decisions')
        times=(history(left,k,False,info),history(right,k,True,info))
        deltas=[]
        for n,v in left.items():
            w=right[n]
            check(v[2:5]==w[2:5] and v[7]==w[7] and v[9:11]==w[9:11] and v[13:]==w[13:] and
                  (n>=22531 or v==w),'Changed walking, activity, RNG, name or controller')
            if n>=BASE:
                key=next((btn for a,b,btn in STEPS if a<=n+1<b),None)
                check(v[14]==str(key),'Changed row input')
            if v[11]!=w[11]:
                deltas.append(n)
        expected=list(range(times[0]-1,times[1])) if k in (0,7) else []
        check(deltas==expected,'Changed party or quest')
        for tick in (22529,22909,23499):
            name=str(tick)+'.bin'
            state=(new/name).read_bytes()
            check(state==(old/name).read_bytes() and len(state)==1280 and
                  state[0x4b7:0x4b9]==bytes([1,0xf0 if tick==22529 else 0x20])and
                  state[0x490]==(0x10 if tick==22529 else 0)and state[0x4be]==(k if tick==22909 else 6)
                  and r.sha(state)==right[tick-1][11],'Wrong flags or role')
        changes=[f.stem for f in old.glob('*.png') if f.read_bytes()!=(new/f.name).read_bytes()]
        check(changes==['reply'],'Unexpected visual changes')
        cases[c.NAMES[k]]=dict(ready=times,frames=len(left),pictures=len(list(old.glob('*.png')))*2,
                               pixels=ink(new/'reply.png',k),markers=len(info['roles'][k]),delta=deltas)
    check(sum(v['markers']for v in cases.values())==len(info['marks'])==107,'Incomplete marker coverage')
    return dict(control=src,trial=dst,cases=cases,probe=routes)


def verify_edges(folder,base,trial):
    check(c.build(base)==trial,'Wrong edge images')
    result={}
    for k in (0,7,6):
        flags=[]
        for key,image in [('control',base),('trial',trial)]:
            stop=ready(k,key=='trial')
            for n in (stop-1,stop,stop+1):
                d=folder/'edge'/key/str(k)/str(n)
                rows=load(d,r.sha(image),BASE,{22660:'free',23010:'after'})
                check([i for i,v in rows.items()if 22840<i<22939 and v[14]!='None']==[n] and rows[n][14]=='8',
                      'Wrong early press')
                close=n+6 if n>stop else 22945
                check(all(rows[i][7]==str(int(i<close))for i in range(22840,23010)),'Unexpected early advance')
                if n==stop-1:
                    raw=(d/'flags.bin').read_bytes()
                    check(len(raw)==17*1280 and all(r.sha(raw[i*1280:(i+1)*1280])==rows[22849+i][11]
                          for i in range(17)),'Changed flag snapshots')
                    flags.append(raw)
        changed={(22849+i//1280,0xf000+i%1280,x,y) for i,(x,y)in enumerate(zip(*flags))if x!=y}
        expected={(n-1,0xf4b8,0x20,0xf0)for n in range(ready(k,False),ready(k,True))}
        expected.update((n,0xf490,0,16)for n in range(ready(k,False),ready(k,True)))
        check(changed==expected,'Unrelated changes in party, time or story state')
        result[c.NAMES[k]]=dict(first_press=[ready(k,False)+1,ready(k,True)+1],deltas=sorted(changed))
    return result


def gallery(folder,report):
    from .fennel_preview import STYLE,pic
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Myules · The blue tent</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / MYULES / PRIVATE EMULATOR STUDY</small>
<h1>The empty cage</h1><p>Open the blue tent’s cage and the fairy flies off. All eight heroes react differently in the Steam release. The new English text uses those exact replies in the original small window.</p>
<nav><a href="#walk">Katarina</a><a href="#others">Seven other reactions</a><a href="#town">Back outside</a><a href="results.json">Verification data</a></nav>
<h2 id="walk">Katarina investigates</h2>
<p>The saved inn approach uses two story flags to trigger the nighttime choice. From “Let’s go!” onward this run uses only controller inputs. All pictures come from Snes9x. Select a picture to see its native pixels.</p>''']
    def pair(first,second):
        page.append('<section>')
        for title,key in [first,second]:
            page.append(pic(folder,folder/'trial/walk'/(key+'.png'),title))
        page.append('</section>')
    pair(('The inn choice','go'),('Walk north past the red tents','tent'))
    pair(('Approach from the left','turn'),('The fairy takes flight','free'))
    for mode in MODES:
        k=6 if mode=='walk'else int(mode)
        name=c.NAMES[k]
        if k==0:
            page.append('''<h2 id="others">Other heroes</h2><aside>The replay changes only the speaker ID at the cage. Katarina’s sprite remains on screen. These are assisted checks of each reply.</aside>''')
        page.append('<h2>'+name+'</h2><section>')
        for key,title in [('control','Japanese'),('trial','Steam English')]:
            page.append(pic(folder,folder/key/mode/'reply.png',title+' · frame 22935'))
        page.append('</section>')
    page.append('''<h2 id="town">Back outside</h2><p>One press closes the reply on each route. Julian’s and Monika’s extra lines add five and two frames before input is accepted. The same controller recording closes all windows at frame 22945 and returns to town at 23146.</p>''')
    pair(('The cage stays empty','clear'),('Outside the tent','return'))
    page.append('<p>There are 107 text blocks across eight replies. The pixel checks include every punctuation mark.</p><code>'+report['trial']+'</code></main></html>')
    (folder/'index.html').write_text(''.join(page))
    (folder/'results.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    worker(*sys.argv[1:])
