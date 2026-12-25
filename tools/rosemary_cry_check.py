"""Temporary Show of Wonders gates, followed by ordinary controller choices."""
import ctypes
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from unittest.mock import patch
from . import rosemary_cry as c, myules_inn as inn
from .remaster import check

pub,r=inn.pub,c.r
ROOT=c.ROOT/'reading'
CHECKPOINT=c.z.FINAL/'inn/cold/entry.bin'


def worker(digest,mode,checkpoint):
    lib=pub.a.library()
    hero,choice,version=mode.split('-')
    male=hero=='male'
    extended=not male and version!='original'
    extra=150 if extended else 0
    shots={20030:'price',20840:'cry',20980:'voice',21130+extra:'question',21280+extra:'options',
           21430+extra:'after',21800+extra:'exit'}
    if extended and version!='slow':
        shots[21130]='show'
    def buttons(t,_,old):
        ram=lib.retro_get_memory_data(2)
        if t==20505:
            check(ctypes.string_at(ram+0x78,3)==bytes.fromhex('9e55fc')and
                  ctypes.string_at(ram+0xf4b7,2)==bytes(2),'Different story gate')
            ctypes.memmove(ram+0xf4b7,b'\x01\x10',2)
        if male and t in (20509,21290):
            check(ctypes.string_at(ram+0xf4be,1)==bytes([6 if t==20509 else 0]),'Changed actor')
            ctypes.memmove(ram+0xf4be,bytes([0 if t==20509 else 6]),1)
        if t in (20504,21300+extra,21800+extra):
            Path(str(t)+'.bin').write_bytes(ctypes.string_at(ram,131072))
        if choice=='stay' and 21245+extra<=t<21248+extra:
            return pub.a.CORE.DOWN
        if version=='slow' and 21000<=t<21003:
            return None
        if 20850<=t<=21302+extra and t%150<3:
            return pub.a.CORE.A
        return next((key for start,end,key in inn.STEPS if start<=t<end),None)
    with patch.object(pub,'ENTRY',inn.ENTRY),patch.object(pub,'buttons',buttons),patch.object(pub,'shots',return_value=shots):
        pub.worker(digest,mode,checkpoint)


def capture(root,cart,hero,choice,version):
    mode='-'.join((hero,choice,version))
    pub.h._capture(root/mode,cart,r.sha(cart),mode,str(CHECKPOINT.resolve()),module='tools.rosemary_cry_check')


MODES=('cold','0','1','male','leave','cancel')
VERSIONS=('narrow','wide')
ENTRY_SHA='2adbefef143794594f842ea7398811dd253cebc4aadba5725afcdaeae5a5b826'


def ordinary(root,image,version):
    folder=root/(version+'-ordinary')
    for mode in MODES:
        args=[] if mode=='cold' else [str((folder/'cold/entry.bin').resolve())]
        pub.h._capture(folder/mode,image,r.sha(image),mode,*args,module='tools.myules_inn')


def record(root=ROOT,*,base=None,versions=VERSIONS):
    check(r.sha(CHECKPOINT.read_bytes())==ENTRY_SHA,'Different inn checkpoint')
    if base is None:
        base=c.pub.build(c.z.read())
    check(versions and set(versions)<=set(VERSIONS),'Unknown layout')
    images={v:c.build(base,v=='wide') for v in versions}
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(ordinary,root,img,v) for v,img in images.items()]
        jobs.extend(pool.submit(probes,root,base,v) for v in images)
        jobs.extend(pool.submit(capture,root,img,hero,choice,s)for s,img in dict(original=base,**images).items()
                    for hero in ('female','male')for choice in ('go','stay'))
        jobs.extend(pool.submit(capture,root,base,'female',choice,'slow')for choice in ('go','stay'))
        for job in jobs:
            job.result()


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    content=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Night at the inn</title>
<style>{STYLE}</style><main><small>MYULES / SHOW OF WONDERS / ASSISTED EMULATOR TRIALS</small>
<h1>Night at the inn</h1><p>The scene starts when a guest hears crying in the next room. We temporarily set two story flags at a checkpoint before the inn checks them. The male path uses a temporary protagonist ID. All screenshots are from the game.</p>
<aside><b>A</b> uses the original three-line window. The question clears before the choices appear. <b>B</b> uses the wider native window. The question stays visible above the choices. Both keep all five Steam entries, including the extra pause in the female version.</aside>
<nav><a href="#decision">Compare the choices</a><a href="#original">Japanese reference</a></nav>''']
    def section(title,hero,shot,choice='go'):
        content.append('<h2>'+title+'</h2><section>')
        for version,label in [('narrow','A · Original window'),('wide','B · Wide window')]:
            content.append(pic(root,root/f'{hero}-{choice}-{version}'/(shot+'.png'),label))
        content.append('</section>')
    content.append('<div id="decision">')
    section('The question','female','question')
    section('The two choices','female','options')
    section('Choosing to stay','female','options','stay')
    content.append('</div>')
    section('Katarina hears the cry','female','cry')
    section('The extra Steam line','female','voice')
    section('Remembering the show','female','show')
    section('Male reply','male','voice')
    section('Male choices','male','options')
    content.append('<h2 id="original">Original Japanese</h2><section>')
    for key in ('cry','options'):
        content.append(pic(root,root/'female-go-original'/(key+'.png'),'Japanese · '+key))
    content.append('</section></main></html>')
    (root/'index.html').write_text(''.join(content))


def ink(folder,hero,choice,wide):
    from PIL import Image
    from . import latin
    male=hero=='male'
    question=('Maybe I should' if male else 'Perhaps I should','look into it.')
    if wide:
        question=(' '.join(question),)
    screens={'cry':('Is someone crying?'if male else "What's that crying?",),
             'question':question,'options':(question if wide else ())+("Let's go!",'Not my problem.')}
    if male:
        screens['voice']=('I heard the same voice','in the Show of Wonders.')
    else:
        screens['voice']=('Such a doleful sound...',)
        screens['show']=(('It reminds me of that voice','from the Show of Wonders.')if wide else
                         ('It reminds me of','that voice from the','Show of Wonders.'))
    for name,lines in screens.items():
        active=(len(lines)-2+(choice=='stay'))if name=='options'else -1
        want={(16+x,71+16*i+y):i==active for i,line in enumerate(lines)
              for x,y in latin.compose(line,c.a.batch.FONT)[0]}
        with Image.open(folder/(name+'.png'))as img:
            check(img.size==(256,224),'Different field resolution')
            actual={(k%256,k//256):g!=255 for k,(red,g,b)in enumerate(img.convert('RGB').getdata())
                    if red==255 and abs(g-b)<=2 and (g==b==255 or g<180)}
        check(actual==want,'Changed inn lettering '+str(folder/name))
    return len(screens)


def probes(root,base,version):
    from . import parsley_dialogue_check as gate
    wide=version=='wide'
    img=c.build(base,wide)
    info=c.event(base,wide)
    gate.probe(root/(version+'-probe'),img,inn_limit=info['end']&65535)
    pub.p.probes(root/(version+'-map'),img)


def verify_ordinary(folder,digest,original):
    count=0
    for mode in MODES:
        old,new=original/mode,folder/mode
        check((new/'sha256.txt').read_text().strip()==digest,'Wrong ordinary inn cartridge')
        def files(d):
            return {f.name for f in d.iterdir() if f.suffix in ('.bin','.tsv','.json','.png')}
        names=files(old)
        check(files(new)==names and {'core.json','field.tsv'}<=names,'Missing inn captures')
        for name in names:
            check((new/name).read_bytes()==(old/name).read_bytes(),'Changed ordinary visit '+mode+'/'+name)
        count+=len(names)
    check(count==65,'Incomplete ordinary visits')
    return count


def verify(root=ROOT,*,base=None,reference=None,versions=VERSIONS,ordinary_ref=c.z.FINAL/'inn'):
    check(versions and set(versions)<=set(VERSIONS),'Unknown layout')
    check(r.sha(CHECKPOINT.read_bytes())==ENTRY_SHA,'Different inn checkpoint')
    from . import parsley_dialogue_check as gate, parsley_pub_check as counter
    if base is None:
        base=c.pub.build(c.z.read())
    if reference is None:
        reference=r.WORK/'tarragon/pub'
    check(all((reference/sub/'sha256.txt').read_text().strip()==r.sha(base)for sub in ('markers53','selector')),
          'Different starting ROM')
    results={}
    for version in versions:
        wide=version=='wide'
        trial=c.build(base,wide)
        info=c.event(base,wide)
        transfer=gate.verify_probe(root/(version+'-probe'),trial,inn=True)
        routing=counter.routing(root/(version+'-map'),r.sha(trial),dict(info,events={}),reference)
        seen=set()
        pictures=0
        for hero in ('male','female'):
            for choice in ('go','stay'):
                key=hero+'-'+choice+'-'
                control=root/(key+'original')
                old=control if hero=='male'else root/(key+'slow')
                new=root/(key+version)
                stop=21800 if hero=='male'else 21950
                for d,cart in ((control,base),(old,base),(new,trial)):
                    check((d/'sha256.txt').read_text().strip()==r.sha(cart),'Wrong inn cartridge')
                a,b=[(path/'field.tsv').read_bytes().splitlines()for path in (old,new)]
                check(len(a)==len(b)==stop-inn.ENTRY and a[:787]==b[:787],'Different path to Show of Wonders')
                # The two native suffix subroutines leave the last callee ID in
                # RAM. English selects the complete sentence in the caller.
                def speakers(rows):
                    return list(dict.fromkeys(row.split()[1] for row in rows[787:]))
                check(speakers(a)==[b'8F9',b'BC1',b'BB6'] and speakers(b)==[b'8F9'],
                      'Unexpected speaker call')
                if hero=='female':
                    quick=(control/'field.tsv').read_bytes().splitlines()
                    cut=20999-inn.ENTRY
                    check(len(quick)==len(a)-150 and quick[:cut]==a[:cut] and
                          [x.split()[14] for x in quick[cut:]]==[x.split()[14] for x in a[cut+150:]],
                          'Different control inputs beyond reading delay')
                    normal=(control/'21800.bin').read_bytes()
                    delayed=(old/'21950.bin').read_bytes()
                    check(len(normal)==len(delayed)==131072 and
                          [i for i in range(0xf000,0xf500) if normal[i]!=delayed[i]]==[0xf30c,0xf30d],
                          'Additional reading time changed party data beyond the clock')
                for t,(left,right)in enumerate(zip(a,b),inn.ENTRY):
                    x,y=left.split(),right.split()
                    check(len(x)==len(y)==15 and int(y[0])==t and x[0]==y[0]and x[2:5]==y[2:5] and
                          x[7]==y[7] and x[9:12]==y[9:12] and x[13]==y[13],'Changed inn party, RNG or motion')
                    if hero=='female'and 20999<=t<21002:
                        check((x[14],y[14])==(b'None',b'8'),'Wrong additional pause')
                    else:
                        check(x[14]==y[14],'Changed button')
                    pos=int(y[5],16)
                    if pos in info['marks']:
                        seen.add(pos)
                check(b[-1].split()[2:5]==([b'1FA',b'224',b'472']if choice=='go'else[b'062',b'216',b'296'])
                      and b[-1].split()[7]==b'0','Wrong inn outcome')
                for t in (20504,stop-500,stop):
                    x,y=[(d/(str(t)+'.bin')).read_bytes()for d in (old,new)]
                    check(len(x)==len(y)==131072 and x[0xf000:0xf500]==y[0xf000:0xf500]and
                          x[0x914:0x916]==y[0x914:0x916],'Changed progression or RNG')
                check(y[0xf4be]==6 and y[0xf4b7:0xf4b9]==(b'\x01\xf0'if choice=='go'else b'\0\0'),
                      'Wrong quest flags')
                for name in ('price.png','after.png','exit.png'):
                    check(len({(d/name).read_bytes()for d in (control,old,new)})==1,'Different '+name)
                pictures+=ink(new,hero,choice,wide)
        check(seen==set(info['marks']),'Unseen inn marks')
        ordinary_files=verify_ordinary(root/(version+'-ordinary'),r.sha(trial),ordinary_ref)
        results[version]=dict(sha256=r.sha(trial),transfer=transfer,routing=routing,marks=len(seen),
                              pictures=pictures,ordinary_files=ordinary_files)
    return results


if __name__=='__main__':
    if len(sys.argv)>1:
        worker(*sys.argv[1:])
    else:
        record()
        print(verify())
        gallery()
