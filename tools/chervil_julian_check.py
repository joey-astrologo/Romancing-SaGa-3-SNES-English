"""Live controller walk and separately labelled branch and keyboard studies."""
import ctypes
import json
from pathlib import Path
from itertools import groupby
import sys
from unittest.mock import patch

from . import chervil_scene_check as e,chervil_julian as q,camp_widths,latin
from .remaster import check

r,pub=q.r,e.pub
ROOT=q.ROOT/'retimed'
SHA='0142fb1042710760523687197788f8792c1fb25f6facfd5a5b8fe4225f92cb7d'
TURN=79461
ROLES={'Ellen':(1,0x48d,80670),'Sarah':(2,0x48a,80441),'Thomas':(3,0x489,80724)}
MODES=('walk','slow',*e.EDITS,*ROLES)
PAGES={'Ellen':7,'Sarah':5,'Thomas':6}


def taps(mode,trial):
    gap=225 if mode=='slow'else 150
    return ([]if trial else[79615])+[79465+gap*i for i in range(2,PAGES.get(mode,4)+2)]


def shots(mode,trial):
    steps=taps(mode,trial)
    images={n-15:f'page{i}'for i,n in enumerate(steps)}
    if mode=='walk':
        images.update({76994:'ellen',78650:'north',79400:'party',79461:'table'})
    images[steps[-1]+240]='end'
    return images


def worker(digest,key,mode,checkpoint):
    check(key in ('control','trial')and mode in MODES,'Invalid case')
    trial=key=='trial'
    origin=e.ENTRY if mode=='walk'else TURN
    timed=taps(mode,trial)
    frames=shots(mode,trial)
    lib=pub.a.library()
    actions=e.f.actions()[0]
    def buttons(n,_,old):
        ram=lib.retro_get_memory_data(2)
        if n==TURN+1 and mode=='walk':
            buf=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(buf,len(buf)),'Could not save table')
            Path('turn.bin').write_bytes(buf.raw)
        if n==79465:
            check(ctypes.string_at(ram+0xf482,3)==q.h('1a01c0') and ctypes.string_at(ram+0xf300,8)==q.h('9ba9e5d950505050'),
                  'Wrong pub state')
            if mode in e.EDITS:
                ctypes.memmove(ram+0xf300,camp_widths.encoded(mode),8)
            if mode in ROLES:
                role=ROLES[mode][0]
                tags=bytearray(q.h('1a0100'))
                i=role//2
                tags[i]=(tags[i]&0xf0|12)if role%2 else(tags[i]&15|0xc0)
                ctypes.memmove(ram+0xf482,bytes(tags),3)
        if n==79472 and mode in ROLES:
            check(ctypes.string_at(ram+0xd51b,2)==q.h('9104'),'Did not reach the shared script')
            ctypes.memmove(ram+0xf482,q.h('1a01c0'),3)
        if n in (79463,79474,timed[-1]-10,max(frames)):
            Path(f'w{n}.bin').write_bytes(ctypes.string_at(ram+0xf000,1280))
        if n<=76480:
            return actions[n-e.f.a.FIRST]
        if any(t<=n<t+3 for t in (*e.taps(True),79465,*timed)):
            return 8
        return next((key for lo,hi,key in (*e.STEPS[:8],(79400,79445,5),(79445,79456,6))if lo<=n<hi),None)
    with patch.object(pub,'ENTRY',origin),patch.object(pub,'buttons',buttons),patch.object(pub,'shots',return_value=frames):
        pub.worker(digest,mode,checkpoint)


def capture(root,key,image,mode,*,reference=e.ROOT):
    if mode=='walk':
        state=(reference if key=='control'else root)/'palace/address.bin'
    else:
        state=root/key/'walk/turn.bin'
    pub.h._capture(root/key/mode,image,r.sha(image),key,mode,str(state.resolve()),module='tools.chervil_julian_check')


def scenes(root,base,trial,*,reference=e.ROOT):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2)as pool:
        for mode in MODES:
            jobs=[pool.submit(capture,root,key,image,mode,reference=reference)for key,image in [('control',base),('trial',trial)]]
            for job in jobs:
                job.result()


if __name__=='__main__':
    worker(*sys.argv[1:])


def record(root,base,trial,*,reference=e.ROOT):
    from . import chervil_julian_probe as p
    check(q.build(base)==trial,'Wrong candidate')
    e.f.capture(root/'palace',trial,candidate=r.sha(trial))
    pub.p.probes(root,trial)
    p.record(root/'cpu',base,trial)
    scenes(root,base,trial,reference=reference)


def routing(root,base,trial,info,reference):
    for d,image in [(reference,base),(root,trial)]:
        for probe in ('selector','markers53'):
            check((d/probe/'sha256.txt').read_text().strip()==r.sha(image),'Wrong routing probe')
    slots=(reference/'selector/lookups.tsv').read_text().splitlines()
    check(len(slots)==3072 and slots[0x491]=='491\tFB\t338F\t33AF\t1' and
          slots[0x48c]=='48C\tFB\t3228\t326C\t1','Changed native events')
    for n,(lo,hi)in info['events'].items():
        slots[n]=f'{n:03X}\t53\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check((root/'selector/lookups.tsv').read_text().splitlines()==slots,'Different event table')
    bits=bytearray((reference/'markers53/routes.bin').read_bytes())
    for pc in info['marks']:
        i=pc-0x530000+1
        check(bits[i]==48,'Marker collision')
        bits[i]=49
    check(len(bits)==229379 and (root/'markers53/routes.bin').read_bytes()==bits,'Different routing')
    return len(bits)


def pixels(path):
    from PIL import Image
    with Image.open(path)as im:
        check(im.size==(256,224)and im.format=='PNG','Wrong capture size')
        return im.convert('RGB')


def ink(folder,mode):
    total=0
    for i in range(1 if mode in ROLES else 4):
        im=pixels(folder/f'page{i}.png')
        top=q.PAGES[50639][0]
        if i==3:
            top=(*q.PAGES[50472][0][:2],(mode if mode in e.EDITS else'Khalid')+'.')
        boxes=[(32,39,top)]
        if i:
            boxes.append((64,135,q.PAGES[50459][int(i>1)]))
        for x,y,rows in boxes:
            got={(u,v)for u in range(144)for v in range(48)if im.getpixel((x+u,y+v))==(255,255,255)}
            want={(u,v+16*j)for j,line in enumerate(rows)for u,v in latin.compose(line,q.a.batch.FONT)[0]}
            check(got==want,f'Different text on {mode} page {i}, row origin {y}')
            total+=1
    return total


def read(folder,digest,mode,trial,info):
    frames=shots(mode,trial)
    origin=e.ENTRY if mode=='walk'else TURN
    core=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==digest and core['core']=='Snes9x'and
          core['captures']=={str(n-origin):k for n,k in frames.items()}and core['frames']==max(frames)-origin and
          {f.stem for f in folder.glob('*.png')}==set(frames.values()),'Wrong capture')
    rows={int(x[0]):x for x in (line.split()for line in (folder/'field.tsv').read_text().splitlines())}
    check(list(rows)==list(range(origin,max(frames)))and all(len(row)==15 for row in rows.values()),'Broken field trace')
    timed=taps(mode,trial)
    _,caller,end=ROLES.get(mode,(4,0x48c,timed[-1]+78))
    shared={0x489:79468,0x48a:79467,0x48c:79469,0x48d:79470}[caller]
    check(rows[shared-1][1]==f'{caller:03X}'and rows[shared][1]=='491' and rows[shared][8]=='1'and
          rows[shared][5]==('53A6C0'if trial else'FB338F')and
          all(v[7]==str(int(79466<=n<end))for n,v in rows.items()if n>=TURN),'Changed transfer or end')
    check([n for n,v in rows.items()if n>=TURN and v[14]!='None']==[u for n in [79465,*timed]for u in range(n-1,n+2)]
          and all(v[14]in ('8','None')for n,v in rows.items()if n>=TURN),'Different input')
    pauses=info['waits']if trial else[0xfb3393,0xfb33ae,0xfb3239,0xfb324d,0xfb3259]
    if mode in ROLES:
        pauses=pauses[:1 if trial else 2]
    check(all(int(rows[n][5],16)==pc and rows[n-50][5]==rows[n][5]!=rows[n+1][5]
              for n,pc in zip(timed,pauses)),'Missed manual wait')
    if trial:
        marks=set(info['marks'])
        expected=[p for p in info['marks']if mode not in ROLES or p<info['events'][0x491][1]]
        check([pc for pc,_ in groupby(int(v[5],16)for v in rows.values())if pc in marks]==expected,'Missing blocks')
        live=[n for n,v in rows.items()if shared<n<=(timed[0]if mode in ROLES else timed[-1])and v[5]=='7ED56D']
        check(len(live)==(2 if mode in ROLES else 4),'Missing live references')
        for n,(pc,token)in zip(live,info['calls'].items()):
            raw=q.h(q.TOKENS[token][1])
            if token=='Khalid' and mode in e.EDITS:
                raw=camp_widths.encoded(mode)[:len(mode)]
                pc=info['actors'][0]
            step=2 if token=='Princess Guard'else 1
            check(rows[n][9].startswith(raw.hex())and int(rows[n-1][5],16)+2==pc and
                  [int(rows[n+j][5],16)for j in range(len(raw)//step+1)]==list(range(0x7ed56d,0x7ed56e+len(raw),step))
                  and int(rows[n+len(raw)//step+1][5],16)==pc,'Bad live reference '+token)
    saved=[]
    for n in (79463,79474,timed[-1]-10,max(frames)):
        data=(folder/f'w{n}.bin').read_bytes()
        check(len(data)==1280 and rows[n-1][11]==r.sha(data)and data[0]==4 and data[0x319]==2 and data[0x80]==1,
              'Wrong hero or missing Ellen')
        saved.append(data)
    check(saved[1][0x482:0x485]==q.h('1a01c0')and saved[3][0x482:0x485]==q.h('2a01c0')and
          [i for i,(x,y)in enumerate(zip(saved[1],saved[3]))if x!=y and i not in (0x30c,0x30d)]==[0x482,0x4aa]and
          saved[1][0x4aa]==0x70 and saved[3][0x4aa]==0x74,'Different departure flags')
    return rows,saved,end


def differences(a,b,*,upper=False):
    changes=[(i%256,i//256)for i,(x,y)in enumerate(zip(pixels(a).getdata(),pixels(b).getdata()))if x!=y]
    check(all((y<23 and (56<=x<64 or 170<=x<182))or (upper and 32<=x<176 and 39<=y<87)
              for x,y in changes),'Unexpected pixels outside the upper text and fire')
    return len(changes)


def verify(root,base,trial,*,reference=e.ROOT):
    from . import chervil_julian_probe as p
    info=q.event(base)
    check(q.c.yew.join(base,base,info['edits'])==trial,'Different overlay')
    src,dst=r.sha(base),r.sha(trial)
    count=routing(root,base,trial,info,reference)
    for d,digest in [(reference,src),(root,dst)]:
        check((d/'palace/sha256.txt').read_text().strip()==digest,'Power-on identity mismatch')
    for f in (reference/'palace').iterdir():
        if f.suffix in ('.tsv','.bin','.png','.json','.z'):
            check(f.read_bytes()==(root/'palace'/f.name).read_bytes(),'Different power-on route '+f.name)
    report=dict(control=src,trial=dst,markers=len(info['marks']),routing=count,cpu=p.verify(root/'cpu',base,trial),cases={})
    for mode in MODES:
        a,b=(root/tag/mode for tag in ('control','trial'))
        left,before,end=read(a,src,mode,False,info)
        right,after,finish=read(b,dst,mode,True,info)
        check(end==finish and before==after and left.keys()==right.keys()and
              all(v[1:5]==right[n][1:5] and v[7]==right[n][7]and v[10:12]==right[n][10:12]and v[13]==right[n][13]
                  for n,v in left.items()),'Different gameplay, party or RNG')
        check(all(v==right[n]for n,v in left.items()if n<79466),'Changed approach')
        if mode=='walk':
            old=[v.split()for v in (reference/'trial/walk/field.tsv').read_text().splitlines()if int(v.split()[0])<79444]
            check([v for n,v in left.items()if n<79444]==old and (a/'turn.bin').read_bytes()==(b/'turn.bin').read_bytes(),
                  'Different original route')
        if mode in ROLES:
            for i in range(1,PAGES[mode]):
                differences(a/f'page{i+1}.png',b/f'page{i}.png',upper=True)
        extra=differences(a/'end.png',b/'end.png')
        check(extra=={'Sarah':4,'Thomas':45}.get(mode,0),'Different final picture')
        report['cases'][mode]=dict(frames=len(left),end=end,pictures=len(shots(mode,False))+len(shots(mode,True)),
                                   windows=ink(b,mode),palette=extra)
    return report


def gallery(root,report):
    from .fennel_preview import STYLE,pic
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Loanne · Julian’s plans</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / LOANNE / PRIVATE EMULATOR STUDY</small>
<h1>Julian’s plans</h1>
<p>At the pub, Ellen has just joined Khalid. He walks around the table and speaks to Julian, the man with green hair. Both recordings start on the same controller route. Select a picture to inspect its original pixels.</p>
<nav><a href="#talk">Conversation</a><a href="#names">Edited names</a><a href="#others">Other branches</a><a href="results.json">Checks</a></nav>
<section>''']
    def shot(side,mode,name,label):
        page.append(pic(root,root/side/mode/(name+'.png'),label))
    shot('trial','walk','party','Ellen joins')
    shot('trial','walk','table','Khalid turns toward Julian')
    page.append('''</section><h2 id="talk">A change of plans</h2>
<p>The Japanese script opens with Julian addressing Khalid by name. Steam starts with the announcement. The English recording leaves it visible through the original greeting press and advances once at the end. Both sides then use the same inputs.</p><section>''')
    shot('control','walk','page0','Original greeting · 491')
    shot('control','walk','page1','Original announcement · 491')
    page.append('</section>')
    for i,label in enumerate(('Julian · 50639','Khalid · 50459','Khalid · 50459, continued','Julian · 50472')):
        page.append(f'<h2>{label}</h2><section>')
        shot('control','walk',f'page{i+1}','Japanese')
        shot('trial','walk',f'page{i}','Steam English')
        page.append('</section>')
    page.append('''<h2>Julian leaves</h2>
<p>Julian walks away. Ellen stays with Khalid. Control returns at tick 80293 in both recordings and at 80668 with more reading time.</p><section>''')
    for side,label in [('control','Original'),('trial','Translated')]:
        shot(side,'walk','end',label)
    page.append('''</section><h2 id="names">The last period</h2>
<p>Only the default spelling above is unassisted. For these extra checks the test substitutes a keyboard name just before Khalid talks to Julian. Even the eight wide letters fit the same row.</p>''')
    modes=('walk',*e.EDITS)
    for n in range(0,len(modes),2):
        page.append('<section>')
        for mode in modes[n:n+2]:
            shot('trial',mode,'page3','Default Khalid'if mode=='walk'else'Edited · '+mode)
        page.append('</section>')
    page.append('''<h2 id="others">The other three callers</h2>
<p>These assisted probes temporarily change the caller flags at the table. Khalid is still in the party. The shared announcement is in English. The following replies remain in Japanese. Sarah and Ellen scroll the shared window. Thomas opens the lower one.</p>''')
    for mode,(_,event,end)in ROLES.items():
        page.append(f'<h2>{mode} branch · {event:03X}</h2><section>')
        shot('control',mode,'page2','Original continuation')
        shot('trial',mode,'page1','Same continuation after the translation')
        page.append('</section>')
    page.append('<code>'+report['trial']+'</code></main></html>')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
