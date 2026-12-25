"""Paired controller recordings and isolated gate conditions for Parsley."""
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
from . import parsley_dialogue as d, oregano_escape_town as town
from .remaster import check

r,party=d.r,d.party
ROOT=d.ROOT/'local'
SHA='6b9f4364be87c5a7fe85e4754cfb9752a275320850550ec27f302d6b88019575'


def probe(folder,image,*,inn_limit=None,home=False):
    """Exercise the real 4F 5C chain, using a return loop only in this test image."""
    folder=folder.resolve()
    folder.mkdir(parents=True)
    fixture=bytearray(image)
    for reset in (0xff00,0x40ff00):
        fixture[reset:reset+4]=bytes.fromhex('5c001cc0')
    init=bytes.fromhex('78 18 FB A9 7E 48 AB C2 30 A2 FF 1F 9A A0 A5 5A 6477 6479 647B 9C1BD5 4C 20 1C')
    fixture[0x1c00:0x1c00+len(init)]=init
    fixture[0x1c20:0x1c29]=bytes.fromhex('e220 a2b800 5c002254')
    for p in (0x1c8c,0x542206,0x2095,0x1c7a,*(()if inn_limit is None else (0x2285,))):
        fixture[p:p+4]=bytes.fromhex('5c201cc0')
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        path=Path(tmp)/'probe.sfc'
        path.write_bytes(fixture)
        with (folder/'log').open('w')as log:
            subprocess.run([r.MESEN,'--testrunner','--timeout=45',path,r.TEST/'parsley_dialogue.lua'],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,timeout=65,check=True,
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder),RS_INN_LIMIT=str(inn_limit or 0),
                                    RS_HOME_TEST=str(int(home))))
        check(path.read_bytes()==fixture,'Changed probe')
    (folder/'sha256.txt').write_text(r.sha(image))


def verify_probe(folder,image,*,inn=False,home=False):
    check((folder/'sha256.txt').read_text()==r.sha(image),'Wrong transfer cartridge')
    expected=[]
    cases=[(0xfc,'radom'),(0xfc,'victory'),(0xfc,'stock'),(0xfb,'menu'),(0xfb,'duty')]
    if inn:
        cases.append((0xfc,'inn'))
    if home:
        cases.append((0xfb,'home'))
    for bank,hit in cases:
        expected.extend('sinon'if b==0x53 else hit if b==bank else 'stock'for b in range(256))
        expected.extend(['stock']*16)
    check((folder/'paths.txt').read_text().splitlines()==expected,'Different 4F 5C dispatch')
    return len(expected)


DUTY={'duty':(0x0c,0x20,0),'other':(0x0c,0x20,0x80),'julian':(0,0xc0,0),'monika':(0,0x20,0)}
DUTY.update({f'flag{n:X}':(0x0c,0x20,n*16) for n in range(1,16)if n!=8})
ENTRY=party.ENTRY


def speaks(mode):
    return mode=='duty'or(mode.startswith('flag')and DUTY[mode][2]<0x80)



def worker(digest,mode,state):
    lib=party.a.library()
    original=party.a.CORE.run
    checkpoint=Path(state).read_bytes()
    def observe(*args,**kwargs):
        button=party.a.CORE.button
        def sample(frame,hero):
            if frame==1:
                check(lib.retro_unserialize(checkpoint,len(checkpoint)),'Bad gate checkpoint')
            t=frame+ENTRY-1
            if t in (18868,18874):
                ram=lib.retro_get_memory_data(2)
                for pos,old,new in zip((0xf484,0xf482,0xf4e3),(0,0x20,0),DUTY[mode]):
                    if mode=='monika'and pos==0xf484:
                        continue
                    orig,replace=(old,new)if t==18868 else (new,old)
                    check(ctypes.string_at(ram+pos,1)[0]==orig,f'Different gate flag {pos:x}')
                    if old!=new:
                        ctypes.memmove(ram+pos,bytes([replace]),1)
                if mode=='monika':
                    old,new=(0x0c,0xcc)if t==18868 else (0xcc,0x0c)
                    check(ctypes.string_at(ram+0xf485,1)[0]==old,'Different Monika gate')
                    ctypes.memmove(ram+0xf485,bytes([new]),1)
            return button(frame+ENTRY,hero)
        with patch.object(party.a.CORE,'button',sample):
            original(*args,**kwargs)
    shots={18960-ENTRY:'duty',19045-ENTRY:'after'}if speaks(mode)else{18940-ENTRY:'exit'}
    def keys(frame,prior):
        return 8 if frame in (18850,19021)else None
    with patch.object(party.p,'keys',keys),patch.object(party.p,'KATARINA',shots),\
         patch.object(party.a.CORE,'run',observe):
        party.p.cold(digest)


def capture(folder,base,trial):
    for label,image in (('control',base),('trial',trial)):
        start=folder/('Katarina-'+label)
        party.capture(start,image)
        state=start/'entry.bin'
        for mode in party.FLAGS:
            party.capture(folder/(mode+'-'+label),image,mode,state)
        for mode in DUTY:
            party.h._capture(folder/(mode+'-'+label),image,r.sha(image),mode,str(state),
                             module='tools.parsley_dialogue_check')


if __name__=='__main__':
    worker(*sys.argv[1:])


def record(folder,base,trial,*,routes=True):
    check(d.build(base)==trial,'Unexpected gate overlay')
    folder.mkdir(parents=True,exist_ok=True)
    capture(folder,base,trial)
    probe(folder/'probe',trial)
    party.p.probes(folder,trial)
    if routes:
        town.pub.h._capture(folder/'walk',trial,r.sha(trial),'trial',module='tools.oregano_escape_town')
        d.parent.parent.record_on('route',folder,trial,r.sha(trial),'parsley')


def verify_routes(folder,trial):
    """Long, wholly unassisted replays including Thomas at tick 114863."""
    pairs=(('route',d.parent.FINAL/'route','field.tsv',137415),
           ('walk',d.parent.ROOT/'inn/trial','trace.tsv',34700))
    results={}
    for mode,control,trace,frames in pairs:
        new=folder/mode
        def files(path):
            return {p.name for p in path.iterdir()if p.suffix in ('.tsv','.json','.png','.bin')}
        check((control/'sha256.txt').read_text().strip()==d.parent.SHA and
              (new/'sha256.txt').read_text().strip()==r.sha(trial),'Wrong cold route')
        names=files(control)
        check(names==files(new) and trace in names and
              all((control/v).read_bytes()==(new/v).read_bytes()for v in names),'Changed '+mode)
        check(json.loads((new/'core.json').read_text())['frames']==frames,'Incomplete '+mode)
        rows=(new/trace).read_text().splitlines()
        if mode=='route':
            check(len(rows)==137415 and rows[114863].split()[1:7]==
                  ['43D','04B','312','560','FB1C40','1C72']and rows[114866].split()[5]=='FB1C4C',
                  'Wrong Thomas bypass')
        else:
            check(len(rows)==23578 and rows[19651-11122].split()[2:4]==['be08','0459533a59'],
                  'Missed Myules contact')
        results[mode]=dict(frames=frames,photos=sum(n.endswith('.png')for n in names))
    return results


def verify_map(folder,trial,marks):
    """Native starts are retained. The only new dispatches are our marked glyphs."""
    reference=d.parent.FINAL/'palace'
    for key in ('selector','markers53'):
        check((folder/key/'sha256.txt').read_text().strip()==r.sha(trial),'Wrong probe cartridge')
    slots=(folder/'selector/lookups.tsv').read_bytes()
    check(slots==(reference/'selector/lookups.tsv').read_bytes() and len(slots.splitlines())==3072,
          'Gate changed the event directory')
    data=bytearray((reference/'markers53/routes.bin').read_bytes())
    for pos in marks:
        index=pos-0x530000+1
        check(data[index]==48,'Overlapping marker probe')
        data[index]=49
    check(len(data)==229379 and (folder/'markers53/routes.bin').read_bytes()==data,'Changed dispatch')
    return len(data)


def read(path,digest,mode):
    if mode in party.FLAGS:
        return party.read(path,digest,mode)
    if mode=='Katarina':
        check((path/'sha256.txt').read_text().strip()==digest,'Wrong cold gate replay')
        return [v.split()for v in (path/'field.tsv').read_text().splitlines()]
    shots={18960:'duty',19045:'after'} if speaks(mode) else {18940:'exit'}
    core=json.loads((path/'core.json').read_text())
    check((path/'sha256.txt').read_text().strip()==digest and core['core']=='Snes9x' and
          core['route']=='field-katarina'and core['frames']==max(shots)-ENTRY and
          core['captures']=={str(n-ENTRY):v for n,v in shots.items()},'Different duty session')
    rows=[v.split()for v in (path/'field.tsv').read_text().splitlines()]
    check(len(rows)==core['frames'] and all(len(x)==15 and int(x[0])==t and
          x[14]==('8'if t in (18849,19020)else 'None')for t,x in enumerate(rows,ENTRY)),
          'Different duty controls')
    return rows


def duty_ink(path):
    from . import latin
    from PIL import Image
    with Image.open(path/'duty.png')as im:
        check(im.size==(256,224),'Wrong gate size')
        actual={(i%256,i//256)for i,v in enumerate(im.convert('RGB').getdata())if v==(255,255,255)}
    expected={(48+x,135+16*j+y)for j,line in enumerate(d.CHARGE)
              for x,y in latin.compose(line,party.a.batch.FONT)[0]}
    check(actual==expected and len(actual)==1024,'Wrong gate lettering')
    return len(actual)


def verify(folder,base,trial,*,routes=True):
    check(d.build(base)==trial,'Wrong Loanne build')
    info=d.speakers(base)
    results={'sha256':r.sha(trial),'transfer':verify_probe(folder/'probe',trial),
             'dispatch':verify_map(folder,trial,info['marks']),'marks':len(info['marks'])}
    if routes:
        results['routes']=verify_routes(folder,trial)
    cases={}
    for mode in ('Katarina',*party.FLAGS,*DUTY):
        old,new=(folder/(mode+'-'+side)for side in ('control','trial'))
        left,right=read(old,r.sha(base),mode),read(new,r.sha(trial),mode)
        check(len(left)==len(right)and all(u[:5]==v[:5]and u[7:12]==v[7:12]and u[13:]==v[13:]
              for u,v in zip(left,right)),f'Changed gate input, scene, position, party or RNG on {mode}')
        def at(t):
            return right[t-int(right[0][0])]
        def hold(series,pos,start,stop):
            check([int(x[0])for x in series if x[7]=='1'and int(x[5],16)==pos]==list(range(start,stop+1)),
                  f'Changed wait on {mode}')
        def reaches(start,stop):
            expected=[p for p in info['marks']if start<=p<stop]
            check([int(x[5],16)for x in right if int(x[5],16)in info['marks']]==expected,
                  f'Unreached script block on {mode}')
        pictures={p.name for p in old.glob('*.png')}
        check(pictures=={p.name for p in new.glob('*.png')},'Different gate pictures')
        changed={n for n in pictures if (old/n).read_bytes()!=(new/n).read_bytes()}
        result=dict(samples=len(right),photos=len(pictures))
        if mode in party.FLAGS and mode!='absent':
            check(left[:18785-ENTRY]==right[:18785-ENTRY] and
                  at(18784)[5:9]==['FB3407','3460','1','2']and at(18785)[5]=='536466',
                  'Early companion transfer')
            for data,stop,menu in ((left,0xfb3427,0xfb3440),
                                   (right,info['stops']['talk'],info['stops']['menu'])):
                hold(data,stop,18814,18900)
                hold(data,stop+1,18901,18944)
                hold(data,menu,18966,19090)
            reaches(*d.SCRIPT[0x494])
            if mode=='second':
                check(all(x[1]!='495'for x in right)and at(19113)[1]=='43D','Wrong return to map')
            else:
                check([at(t)[1]for t in (19096,19102,19105)]==['495','B35','B3A'],'Wrong entry choice')
            check(changed=={'talk.png','options.png','down.png','selected.png'},'Changed menu exit')
            result['ink']=party.menu_pixels(new,mode)
        elif speaks(mode):
            check(left[:18876-ENTRY]==right[:18876-ENTRY]and
                  at(18875)[5:9]==['FB1C57','1C72','1','0'] and at(18876)[5]=='536D22',
                  'Early Mikhail transfer')
            hold(left,0xfb1c72,18901,19025)
            hold(right,info['stops']['duty'],18901,19025)
            reaches(*d.SCRIPT[0x43d])
            check(at(19026)[7]=='0' and changed=={'duty.png'},'Different dismissal')
            result['ink']=duty_ink(new)
        else:
            check(left==right and not changed,'Changed bypass '+mode)
            if mode=='Katarina':
                check(len(right)==18940 and len(pictures)==17 and
                      (old/'entry.bin').read_bytes()==(new/'entry.bin').read_bytes()and
                      [at(t)[1]for t in (18611,18778,18869)]==['494','496','43D']and
                      at(18872)[5]=='FB1C4C','Wrong cold bypass')
            elif mode=='absent':
                check(at(18777)[7]=='0','Absent companion shown')
            elif mode in ('monika','julian'):
                check(at(18870)[1]==('43E'if mode=='monika'else '43F'),'Other protagonist branch')
            else:
                check(at(18874)[5]=='FB1C54','Expected alternate F2 branch')
        cases[mode]=result
    results['cases']=cases
    return results


def gallery(folder=ROOT):
    from .fennel_preview import STYLE,pic
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Decisions at the gate</title><style>{STYLE}</style><main>
<small>LOANNE / PRIVATE STUDY · 494 + 43D</small><h1>Decisions at the gate</h1>
<p>The ordinary route visits both events without displaying the new text.
The examples below use temporary role flags on a checkpoint from Katarina’s
controller replay. Her sprite remains on screen in each example, including
Mikhail’s line. These are Snes9x captures of the Japanese and English scripts.</p>
<nav><a href="#menu">Companion choice</a><a href="#duty">Mikhail</a>
<a href="#ordinary">Controller replay</a></nav>''']
    def pair(mode,key,title):
        html.append('<h3>'+title+'</h3><section>')
        for side,version in (('control','Original'),('trial','Trial')):
            caption=('Controller'if mode=='Katarina'else'Assisted')+' · '+version
            html.append(pic(folder,folder/(mode+'-'+side)/(key+'.png'),caption))
        html.append('</section>')
    html.append('''<h2 id="menu">Leaving Katarina behind</h2>
<p>Steam spells out Katarina’s name in the choice. Both languages use two options.
The first choice leads inside, while the second returns to the map.</p>''')
    pair('first','talk','Steam 50728 · The warning')
    pair('first','options','Steam 50735 and 50737 · First option selected')
    pair('second','down','After pressing Down')
    pair('reverse','selected','After pressing Up again')
    html.append('''<h2 id="duty">Mikhail’s duty</h2><p>The original role check selects this
line for Mikhail when F2 is below eight. The English uses the original lower
window. Both versions wait for the same input to dismiss it.</p>''')
    pair('duty','duty','Steam 52210 · Outside Loanne')
    pair('duty','after','After pressing A')
    html.append('''<h2 id="ordinary">Katarina as protagonist</h2>
<p>These two runs start at power-on with no memory changes. She sees her own
previously translated refusal and returns to the map.</p>''')
    pair('Katarina','read','Event 496')
    pair('Katarina','exit','The map')
    html.append('</main></html>')
    (folder/'index.html').write_text(''.join(html))
