"""Controller path from Khalid's post-battle audience to Ellen's departure."""
import ctypes
import json
from pathlib import Path
from itertools import groupby
import sys
from unittest.mock import patch
from . import chervil_scene as q, chervil_scene_probe as cpu, throne_farewell as f, camp_widths
from .remaster import check

r=q.r
pub=q.c.scene.inn.pub
ROOT=q.ROOT/'safe'
ORIGINAL=q.c.FINAL/'palace/trial'
ENTRY=f.t.ENTRY
TURN=76994
STEPS=((76481,76628,5),(76628,76709,6),(76709,76775,4),
       (76836,76921,4),(76921,76947,6),(76947,76970,4),(76970,76995,6),(77010,77013,8),
       (79400,79565,5),(79570,79597,7),(79600,79664,5))
EDITS=('I','W','Li','WW','Luna','Khalid','WWWWWWWW')
SHA='fd6f4e9c1920095dd62f20ade88b24212072bfd50964f02d357f897308994ed9'


def taps(trial,slow=False):
    if trial:
        return [77280+i*150+15*(i>=3)+15*(i>=6)+int(slow)*60*i for i in range(14)]
    return [77280+i*180+int(slow)*60*i for i in range(12)]


def shots(mode,trial):
    pauses=taps(trial,mode=='slow')
    if mode in EDITS:
        return {pauses[10]-10:'name',pauses[-1]-10:'last',79400:'together'}
    frames={n-10:f'page{i}'for i,n in enumerate(pauses)}
    if mode=='walk':
        frames.update({76480:'palace',76628:'street',76892:'pub',76994:'table',77130:'leave',
                       79400:'together',79685:'door',79830:'outside'})
    else:
        frames[pauses[-1]+135]='together'
    return frames


def worker(digest,key,mode,checkpoint):
    check(key in ('control','trial')and mode in ('walk','slow',*EDITS),'Invalid Loanne case')
    trial=key=='trial'
    origin=ENTRY if mode=='walk'else TURN
    frames=shots(mode,trial)
    timed=taps(trial,mode=='slow')
    lib=pub.a.library()
    actions=f.actions()[0]
    def buttons(n,_,old):
        ram=lib.retro_get_memory_data(2)
        if n==TURN+1 and mode=='walk':
            buf=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(buf,len(buf)),'Could not save table')
            Path('turn.bin').write_bytes(buf.raw)
        if n==77010 and mode in EDITS:
            check(ctypes.string_at(ram+0xf000,1)==b'\4'and
                  ctypes.string_at(ram+0xf300,8)==bytes.fromhex('9ba9e5d950505050'),'Wrong Khalid')
            ctypes.memmove(ram+0xf300,camp_widths.encoded(mode),8)
        if n in (77010,timed[-1]-8,timed[-1]+26,timed[-1]+125,79820):
            Path(f'w{n}.bin').write_bytes(ctypes.string_at(ram+0xf000,1280))
        if n<=76480:
            return actions[n-f.a.FIRST]
        if any(t<=n<t+3 for t in timed):
            return 8
        return next((key for lo,high,key in STEPS if lo<=n<high and (mode!='slow'or n<79400)),None)
    with patch.object(pub,'ENTRY',origin),patch.object(pub,'buttons',buttons),patch.object(pub,'shots',return_value=frames):
        pub.worker(digest,mode,checkpoint)


def capture(root,key,image,mode):
    if mode=='walk':
        state=(ORIGINAL if key=='control'else root/'palace')/'address.bin'
    else:
        state=root/key/'walk/turn.bin'
    pub.h._capture(root/key/mode,image,r.sha(image),key,mode,str(state.resolve()),module='tools.chervil_scene_check')


def scenes(root,base,trial):
    for key,image in [('control',base),('trial',trial)]:
        for mode in ('walk','slow',*EDITS):
            capture(root,key,image,mode)


def record(root,base,trial):
    check(q.build(base)==trial,'Wrong candidate')
    f.capture(root/'palace',trial,candidate=r.sha(trial))
    pub.p.probes(root,trial)
    cpu.record(root/'cpu',base,trial)
    scenes(root,base,trial)



def routing(root,base,trial,info,reference):
    for d,image in [(reference,base),(root,trial)]:
        for f in ('selector','markers53'):
            check((d/f/'sha256.txt').read_text().strip()==r.sha(image),'Wrong routing probe')
    reference_slots=(reference/'selector/lookups.tsv').read_text().splitlines()
    check(len(reference_slots)==3072 and reference_slots[0x481]=='481\tFB\t2BE8\t2D4E\t1','Wrong original')
    lo,hi=info['events'][0x481]
    reference_slots[0x481]=f'481\t53\t{lo&65535:04X}\t{hi&65535:04X}\t1'
    check((root/'selector/lookups.tsv').read_text().splitlines()==reference_slots,'Different event table')
    bits=bytearray((reference/'markers53/routes.bin').read_bytes())
    for pc in info['marks']:
        i=pc-0x530000+1
        check(bits[i]==48,'Overlapping marker')
        bits[i]=49
    check(len(bits)==229379 and (root/'markers53/routes.bin').read_bytes()==bits,'Marker dispatch changed')
    return len(bits)


def ink(folder,mode):
    from PIL import Image
    from . import latin
    boxes={False:(64,135,144,48),True:(16,23,224,64)}
    pages=[(n in (49875,49890,49920,49943),page)for n,seq in q.PAGES.items()for page in seq]
    shown={}
    total=0
    for i,(top,lines)in enumerate(pages):
        shown[top]=lines
        if mode in EDITS and i==10:
            shown[top]=(lines[0],mode+'.')
        if mode in EDITS and i not in (10,13):
            continue
        shot=('name'if i==10 else'last')if mode in EDITS else f'page{i}'
        with Image.open(folder/(shot+'.png'))as im:
            check(im.size==(256,224),'Different image resolution')
            pixels=im.convert('RGB')
            for box,rows in shown.items():
                x,y,w,h=boxes[box]
                got={(col,row)for col in range(w)for row in range(h)if pixels.getpixel((x+col,y+row))==(255,255,255)}
                want={(u,v+16*k)for k,text in enumerate(rows)for u,v in latin.compose(text,q.a.batch.FONT)[0]}
                check(got==want,'Different ink '+str(folder/shot)+' '+str(box))
                total+=1
    return total


def read(folder,digest,mode,trial,info):
    frames=shots(mode,trial)
    first=ENTRY if mode=='walk'else TURN
    core=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==digest and core['core']=='Snes9x'and
          core['captures']=={str(n-first):k for n,k in frames.items()}and
          core['frames']==max(frames)-first and {f.stem for f in folder.glob('*.png')}==set(frames.values()),
          'Wrong capture')
    rows={int(x[0]):x for x in (line.split()for line in (folder/'field.tsv').read_text().splitlines())}
    check(list(rows)==list(range(first,max(frames)))and all(len(row)==15 for row in rows.values()),'Broken field trace')
    presses=taps(trial,mode=='slow')
    last=presses[-1]
    pc='53A2C8'if trial else'FB2BE8'
    transitions=[(n,v[1],v[5])for n,v in rows.items()if n>77009 and rows[n-1][1]!=v[1]]
    check(transitions==[(77011,'477','FB2908'),(77014,'481',pc),(last+11,'B39','FCC77F'),
                        (last+13,'B3A','FCC784'),(last+20,'B3B','FCC7B4')],'Missing transfer')
    check(all(v[7]==str(int(77011<=n<last+23))for n,v in rows.items()if n>=TURN),
          'Different interaction length')
    check([n for n,v in rows.items()if n>77020 and v[14]=='8']==[k for p in presses for k in range(p-1,p+2)],
          'Missing controller advance')
    waits=info['waits']if trial else [0xfb0000+int(u,16) for u in
           '2c13 2c3d 2c59 2c80 2c97 2cb0 2cc6 2cd4 2ce8 2cfb 2d10 2d3d'.split()]
    check(all(int(rows[n][5],16)==address and rows[n-50][5]==rows[n][5]!=rows[n+1][5]
              for n,address in zip(presses,waits)),'Different manual wait')
    if trial:
        marks=set(info['marks'])
        check([pc for pc,_ in groupby(int(v[5],16)for v in rows.values()) if pc in marks]==info['marks'],'Changed text path')
        live=[n for n,v in rows.items()if n>77010 and v[5]=='7ED56D']
        expected=list(info['calls'])
        if mode in EDITS:
            expected[-1]=info['actors'][0]
        check(len(live)==len(expected)==6,'Missing live name')
        for n,pc,token in zip(live,expected,info['calls'].values()):
            raw=camp_widths.encoded(mode)[:len(mode)]if token=='Khalid'and mode in EDITS else q.h(q.TOKENS[token][1])
            check(rows[n][9].startswith(raw.hex()) and int(rows[n-1][5],16)+2==pc and
                  int(rows[n+len(raw)+1][5],16)==pc,'Wrong live name '+token)
    state=[]
    for n in (77010,last-8,last+26,last+125):
        data=(folder/f'w{n}.bin').read_bytes()
        check(r.sha(data)==rows[n-1][11] and len(data)==1280 and data[0]==4 and
              data[0x319]==(1 if n<last else 2)and data[0x80]==int(n>=last)and
              data[0x482:0x484]==(b'\x11\x11'if n==77010 else b'\x11\x01'if n<last else b'\x1a\x01'),
              'Unexpected party change')
        state.append(data)
    return rows,state


def verify(root,base,trial,*,reference=q.c.FINAL,original=ORIGINAL,continuation=None):
    from PIL import Image
    check(q.build(base)==trial,'Different Ellen overlay')
    src,dst=r.sha(base),r.sha(trial)
    info=q.event(base)
    count=routing(root,base,trial,info,reference)
    old,new=original,root/'palace'
    check((old/'sha256.txt').read_text().strip()==src and (new/'sha256.txt').read_text().strip()==dst,
          'Wrong power-on images')
    for filename in old.iterdir():
        if filename.suffix in ('.tsv','.bin','.png','.json','.z'):
            check(filename.read_bytes()==(new/filename.name).read_bytes(),'Changed power-on route '+filename.name)
    report=dict(control=src,trial=dst,markers=len(info['marks']),routing=count,cpu=cpu.verify(root/'cpu',base,trial),
                cases={})
    for mode in ('walk','slow',*EDITS):
        a,b=((continuation or root)/k/mode for k in ('control','trial'))
        left,before=read(a,src,mode,False,info)
        right,after=read(b,dst,mode,True,info)
        check(all(v==right[n]for n,v in left.items()if n<77014),'Changed pub approach')
        if mode=='slow':
            check(all(x[:0x30c]+x[0x30d:]==y[:0x30c]+y[0x30d:] and y[0x30c]-x[0x30c] in (0,2)
                      for x,y in zip(before,after)),'Different delayed outcome')
        else:
            check(before==after and left.keys()==right.keys()and
                  all(v[1:5]==right[n][1:5] and v[7]==right[n][7]and v[10:12]==right[n][10:12]and v[13]==right[n][13]
                      for n,v in left.items()),'Different state, movement or RNG')
        if mode=='walk':
            check([v[:-1]for n,v in left.items()if n<76480]==
                  [z.split()for z in (old/'field.tsv').read_text().splitlines()if int(z.split()[0])>=ENTRY]and
                  (a/'turn.bin').read_bytes()==(b/'turn.bin').read_bytes(),'Changed power-on continuation')
            check(left[76747][2]=='05A'and left[79652][2]=='04B'and left[79829][3:5]==['168','312']and
                  (a/'w79820.bin').read_bytes()==(b/'w79820.bin').read_bytes(),'Wrong exit')
            for shot in ('palace','street','pub','table','leave','door','outside'):
                check((a/(shot+'.png')).read_bytes()==(b/(shot+'.png')).read_bytes(),'Different '+shot)
        with Image.open(a/'together.png')as jp,Image.open(b/'together.png')as en:
            changes=[(i,x,y)for i,(x,y)in enumerate(zip(jp.convert('RGB').getdata(),en.convert('RGB').getdata()))if x!=y]
        check(len(changes)==(62 if mode=='slow'else 58)and
              all(36<=i//256<63 and (56<=i%256<64 or 170<=i%256<182)for i,_,_ in changes)and
              (mode=='slow'or all(y[0]-x[0]==y[1]-x[1]==8 and y[2]-x[2]in (0,8)for _,x,y in changes)),
              'Unexpected post-join visual change')
        report['cases'][mode]=dict(frames=[len(left),len(right)],pictures=len(shots(mode,False))+len(shots(mode,True)),
                                    windows=ink(b,mode),palette=len(changes))
    return report


if __name__=='__main__':
    worker(*sys.argv[1:])


def gallery(root,report,*,continuation=None):
    visits=continuation or root
    from .fennel_preview import STYLE,pic
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Loanne · A way north</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / LOANNE / PRIVATE EMULATOR STUDY</small>
<h1>A way north</h1>
<p>Khalid walks from the palace to the pub. Sarah leaves as he approaches Ellen. The two talk about what everyone will do next. Ellen joins him at the end of the conversation.</p>
<nav><a href="#talk">All eight records</a><a href="#name">Edited names</a><a href="#end">The outcome</a><a href="results.json">Checks</a></nav>
<p>The route uses a checkpoint recorded during the power-on replay. All movement and dialogue on the default route use the controller. Select any image to view its original pixels.</p>
<section>''']
    for shot,label in [('street','Head west to the pub'),('table','Talk to Ellen')]:
        page.append(pic(root,visits/'trial/walk'/(shot+'.png'),label))
    page.append('''</section><h2 id="talk">Over the table</h2>
<p>Ellen uses the upper window and Khalid the lower one. Only the active window clears at a pause. The two additional Steam pauses occur in the second and third records. Both replays use the same final press.</p>''')
    original=0
    translated=0
    for line,rows in q.PAGES.items():
        speaker='Ellen'if line in (49875,49890,49920,49943)else'Khalid'
        page.append(f'<h2>{speaker} · {line}</h2>')
        for j in range(len(rows)):
            page.append('<section>')
            page.append(pic(root,visits/'control/walk'/f'page{original}.png',
                            'Japanese · same screen'if j and line in (49875,49885)else'Japanese'))
            page.append(pic(root,visits/'trial/walk'/f'page{translated}.png',f'Steam English · {j+1} of {len(rows)}'))
            if line not in (49875,49885) or j+1==len(rows):
                original+=1
            translated+=1
            page.append('</section>')
    check((original,translated)==(12,14),'Wrong pages')
    page.append('''<h2 id="name">The name on the last line</h2>
<p>The final row keeps the period next to every spelling. These additional tests substitute a keyboard name at the table. The default route above uses the original Khalid name.</p>''')
    names=('walk',*EDITS)
    for begin in range(0,len(names),2):
        page.append('<section>')
        for mode in names[begin:begin+2]:
            page.append(pic(root,visits/'trial'/mode/('page10.png'if mode=='walk'else'name.png'),
                            'Default Khalid'if mode=='walk'else'Edited · '+mode))
        page.append('</section>')
    page.append('''<h2 id="end">Leaving together</h2>
<p>On both recordings Ellen joins automatically. The pub’s fire and red shelf items differ slightly in brightness in the first pair. All pixels match outside, including the two pedestrians.</p>''')
    for shot in ('together','outside'):
        page.append('<section>')
        for key,caption in [('control','Japanese'),('trial','English')]:
            page.append(pic(root,visits/key/'walk'/(shot+'.png'),caption))
        page.append('</section>')
    page.append('<code>'+report['trial']+'</code></main></html>')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
