"""Pidona reception on Thomas's trip from Sinon."""
import ctypes
import json
from pathlib import Path
import re
import struct
import sys
from unittest.mock import patch

from . import anise, name_entry, thomas_pidona as t, snow_leonid as castle
from .remaster import check

r,g,a=t.r,t.loanne_gate,t.loanne_gate.a
ROOT=r.WORK/'saffron-pidona'
PARENT='d1104c962a63f461bef0598c8a0b4dd0806dca080640fcc3dfa5d63bc9734822'
STATE=119350
SHOTS=(119410,121858,121888,122968,123058,123088,126467,131820,t.STOP)


def parent():
    cart=anise.menu.apply(anise.read('no-roster'),clean=True)
    check(r.sha(cart)==PARENT,'Anise control changed')
    return cart


def worker(digest,checkpoint,settings,edit=''):
    shots=json.loads(settings)
    lib=a.library()
    start=int(Path(checkpoint).stem[1:]) if checkpoint else 0
    keys=anise.road.readable(t.tape())
    street=edit=='street'
    if street:
        edit=''
    cart=Path('test.sfc').resolve()
    check(r.sha(cart.read_bytes())==digest,'Wrong replay image')
    def press(frame,hero):
        tick=frame+start-1
        if frame==1 and checkpoint:
            raw=Path(checkpoint).read_bytes()
            check(lib.retro_unserialize(raw,len(raw)),'Bad Pidona checkpoint')
        ptr=lib.retro_get_memory_data(2)
        if tick==122968 and edit=='alternate':
            check(ctypes.string_at(ptr+0xf319,1)==b'\x01','Unexpected initial party count')
            Path('before.bin').write_bytes(ctypes.string_at(ptr,0x20000))
            ctypes.memmove(ptr+0xf319,b'\x02',1)
        if tick==121750 and edit and edit!='alternate':
            check(ctypes.string_at(ptr+0xf000,1)==b'\x03','Wrong actor before assisted name probe')
            name=bytes.fromhex('95e5a08e50505050') if edit=='Thomas' else name_entry.encode(edit.ljust(8))
            ctypes.memmove(ptr+0xf300,name,8)
        if tick in (STATE,121750,122870,123400) and not checkpoint:
            raw=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(raw,len(raw)),'Pidona save failed')
            Path(f's{tick}.bin').write_bytes(raw.raw)
        if tick>=STATE:
            ram=ctypes.string_at(ptr,0x20000)
            if street and tick>=123097:
                movement.write(f'{tick} {r.sha(ram[0xd800:0xef00])}\n')
            def val(addr,size=2):
                return int.from_bytes(ram[addr:addr+size],'little')
            log.write(f'{tick} {val(0xd51b):03X} {val(0xd0a7):03X} {val(0xd9aa)} {val(0xd9ac)} '
                      f'{val(0x78,3):06X} {val(0x7b):04X} {val(0x76,1)} {val(0x77,1)} '
                      f'{val(0xd51d,3):06X} {val(0xd520):04X} {ram[0xd56d:0xd577].hex()} '
                      f'{val(0x914)} {val(0xf30a,4)} {r.sha(ram[0xf000:0xf500])} {r.sha(ram)} {keys[tick]}\n')
        return None if keys[tick]==255 else keys[tick]
    with open("field.tsv","w") as log, open("movement.tsv","w") as movement, patch.dict(t.core.NATURAL,{"field-thomas":{f-start:f"t{f}" for f in shots}}), \
            patch.object(t.core,"button",press):
        t.core.run(r.CORES/"snes9x_libretro.dylib",cart,r.fills()["FF"],"field-thomas")


def capture(path,image,checkpoint='',shots=SHOTS,edit=""):
    g.h._capture(path,image,r.sha(image),str(checkpoint),json.dumps(shots),edit,module="tools.saffron_pidona")


START,END,CODE=0x5325b0,0x532800,0x5d19b0
SLOT,BITS=g.f.TABLE+0x4c9*5,0x5404b6
AREAS={
    START:(END,'44babfd3f84f4ec9363ea8edd35dfb60b661c4e8f97bdf29edc34e655eb0d6ab'),
    CODE:(0x5d1ca0,'29c15f3e089c837433fcb026f063d2f5cb52d2fee3671467bbad50e959407233'),
    0x5d1cb0:(0x5d1d40,'5033ae8ef1a4a8b9a3591328caa9924a90b2b06c5aec9b306b873be9f8def333'),
}
PAGES={
    58118:(("Excuse me...", "Master Thomas,", "I presume?"),
           ("We've been","waiting for your arrival.","Come, come.")),
    58167:(("Thomas,","my boy. How good","of you to visit."),),
    58178:(("Welcome to Pidona!",),),
}
ENDS={58118:0x3b4778,58167:0x3b47df,58178:0x3b47fc}


def guard(base):
    org=r.rom_bytes()
    lo,hi,digest=t.SCRIPTS[0x4c9]
    check(base[lo:hi]==org[lo:hi] and r.sha(base[lo:hi])==digest and
          base[SLOT:SLOT+5]==bytes(5) and not any(base[BITS:BITS+(END-START)//8]),'Changed Pidona event')
    for start,(end,h) in AREAS.items():
        check(r.sha(base[start:end])==h and base[start:end]==org[start-0x400000:end-0x400000],
              f'Changed mirror {start:X}')
    for k in range(3072):
        left,bank,right=a.event_direct.SLOT.unpack_from(base,g.f.TABLE+5*k)
        if bank:
            entry=(bank<<16)|left
            limit=(bank<<16)|right
            check(all(entry>=hi or limit<lo for lo,(hi,_) in AREAS.items()),'Overlapping event allocation')
    for data in (org,base):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x5d]))',data,re.S):
            dest=int.from_bytes(m[1],'little')
            check(not any(k<=dest<hi for k,(hi,_) in AREAS.items()),f'Possible reference {m.start():X} to {dest:X}')


def event(base,*,timed=False):
    guard(base)
    source=t.source()
    data,marks,pauses,names=bytearray(),[],[],[]
    def pc():
        return START+len(data)
    def static(row,limit=None):
        for block in castle.encode(row)[:limit]:
            marks.append(pc())
            data.extend(block)
    def name():
        data.extend(bytes.fromhex('4a03'))
        return pc()
    lo,hi,_=t.SCRIPTS[0x4c9]
    for line,pages in PAGES.items():
        check([' '.join(row.split()) for row in source[line].replace('[*NPCname $03]','Thomas').rstrip().rstrip('⏸').split('⏸')]
              ==[' '.join(row) for row in pages],f'Changed Steam {line}')
        before=base[lo:t.MATCHES[line]]
        if line==58178 and timed:
            # Only a party of two or more uses the third line's newline.
            # Preserve the one-tick single-member transfer to 4CC.
            check(before.startswith(bytes.fromhex('24410019f345000104cc')),'Changed party count gate')
            before=bytes.fromhex('4e0150')+before[1:10]+b'\x24'+before[10:]
        data.extend(before)
        lo=ENDS[line]
        for pi,page in enumerate(pages):
            check(len(page)<=3,'Too many rows')
            for i,text in enumerate(page):
                if i or pi:
                    data.append(0x24)
                check(a.batch.width(text.replace('Thomas','WWWWWWWW'))<128,'Overfull row')
                if text=='Master Thomas,':
                    static('Master',2)
                    at=len(data)
                    data.extend(bytes.fromhex('4f5c030000'))
                    default=name()
                    data.extend(bytes.fromhex('4e00'))
                    first=len(data)
                    long=name()
                    data.extend(bytes.fromhex('4e00'))
                    second=len(data)
                    short,extra=name(),name()
                    data[at+3:at+5]=bytes([first-at-5,second-at-5])
                    data[first-1],data[second-1]=len(data)-first,len(data)-second
                    names.extend([default,long,short,extra])
                elif text=='Thomas,':
                    names.insert(1,name())
                else:
                    static(text)
            if line==58167 and timed:
                # Before the visible pause, match Snes9x's original CPU
                # phase to preserve pedestrian movement on the way to 531.
                data.extend(bytes.fromhex('4e0150')*2)
            pauses.append(pc())
            data.append(0x2c)
    data.extend(base[lo:hi])
    limit=pc()
    check(limit<END and len(names)==5 and len(pauses)==4,'Greeting overflow')
    bits=bytearray((END-START)//8)
    for k in marks:
        i,j=divmod(k-START,8)
        bits[i]|=1<<j
    check(a.batch.width('Master W')-a.batch.width('W')==41 and tuple(a.batch.FONT).index(',')==28
          and base[0x3d1498:0x3d14a0]==bytes.fromhex('95e5a08e50505050'),'Changed Master or Thomas')
    def masks(text,n):
        return a.name_window.default_masks(text,a.batch.FONT,n)
    code=name_entry.assemble('saffron_pidona')
    check(not any(code[240:0x340]) and len(code)<=0x380,'Pidona reader overflow')
    edits=[(SLOT,castle.slot_data(START,limit)),(START,bytes(data)+b'\0'),(BITS,bits),
           (CODE,code[:240]),(0x5d1aa0,masks('Master Thomas,',6)[128:]),(0x5d1ba0,masks('Thomas,',4)),
           (0x5d1cb0,masks('Master',3)[128:]),(0x5d1cf0,code[0x340:]),
           (0x5d1d30,struct.pack('<6H',*(k&65535 for k in (limit,*names))))]
    for pos,old,new in [(0x5ec044,'5c2a2154','5cb0195d'),(0x5ec11f,'5cc087ef','5c301a5d'),
                        (0x5423f0,'5c404753','5c701a5d')]:
        check(base[pos:pos+4]==bytes.fromhex(old),'Changed Pidona hook')
        edits.append((pos,bytes.fromhex(new)))
    return dict(events={0x4c9:(START,limit)},marks=marks,names=names,pauses=pauses,edits=edits)


def build(base,*,timed=False):
    check(r.sha(base)==PARENT,'Unexpected Pidona base')
    return anise.join(base,base,event(base,timed=timed)['edits'])


SHA='f4a117a1477557bba76555d962b526a67fde9ba24aaafc0a6f2d576e828ec061'


TIMED='41036016a87eba957139b271e86b9936590bf752cef154e28d6557fe82ef72f5'


def joined(image,*,timed=False):
    """After Saffron's 4D9/4E2 link, keep both fixed Leonid regions untouched."""
    guard(image)
    info=event(parent(),timed=timed)
    edits=info['edits'][:-3]
    # The earlier welcome guards retain their precedence. The default-name
    # miss now resumes the victory check, whose own code is unchanged.
    code=dict(edits)[CODE]
    old,victory=bytes.fromhex('5c2a2154'),bytes.fromhex('5c00425e')
    check(code.count(old)==1,'Changed Pidona fallback')
    edits=[(k,data.replace(old,victory) if k==CODE else data)for k,data in edits]
    for (hook,target),pc,prior,first in zip(info['edits'][-3:],(0x5d1067,0x5d10d5,0x5d33c3),
            (victory,bytes.fromhex('5cc087ef'),bytes.fromhex('5c404753')),
            ('5c40105d','5cc0105d','5c80335d')):
        check(image[hook:hook+4]==bytes.fromhex(first) and image[pc:pc+4]==prior,
              f'Changed Saffron chain at {pc:X}')
        edits.append((pc,target))
    result=anise.join(image,image,edits)
    check(all(image[i:j]==result[i:j] for i,j in ((0x5335c0,0x533700),(0x5e4200,0x5e4700),
                                                  (0x5d1ca0,0x5d1cb0))),'Protected allocation')
    return result


def verify_probes(root=ROOT,*,timed=False):
    from . import throne_promise as probe
    base=parent()
    info=event(base,timed=timed)
    image=build(base,timed=timed)
    expected=sorted(probe.x.markers(base)+info['marks'])
    with patch.object(probe,'compile_event',return_value=dict(events=info['events'],bits=expected)):
        return probe.verify_probes(root/('timed'if timed else 'english'),base,image)


NAMES=('I','W','WW','WWWWWWWW','Thomas')
ALT=(122968,122998,123028,123058,123118,123229,123470)
TAPE='8ca058535558885414cd9f1ba48d76a9f9ef0a70f6daabb4091a8de22267a977'


def record(root=ROOT):
    """Record in a new directory. Only the two party probes and name probes write WRAM."""
    from . import throne_promise as probe
    base=parent()
    timed=build(base,timed=True)
    raw=root/'control/s119350.bin'
    for key,image in [('control',base),('timed',timed),('english',build(base))]:
        capture(root/key,image)
        capture(root/('street-'+key),image,raw,SHOTS,'street')
    probe.probes(root/'timed',timed)
    for name in NAMES:
        capture(root/('timed-'+name),timed,raw,SHOTS[:4]+(123006,),name)
    capture(root/'alt-base',base,raw,ALT,'alternate')
    capture(root/'timed-alternate',timed,raw,ALT,'alternate')


def rows(path,digest,stop=t.STOP):
    check((path/'sha256.txt').read_text().strip()==digest,'Wrong replay '+path.name)
    trace=[line.split()for line in (path/'field.tsv').read_text().splitlines()]
    keys=anise.road.readable(t.tape())
    check(r.sha(keys)==TAPE and len(trace)==stop-STATE and all(len(v)==17 and int(v[0])==i and
          int(v[16])==keys[i] for i,v in enumerate(trace,STATE)),'Changed schedule '+path.name)
    return trace


def ink(path,frame,lines,x,y):
    from PIL import Image
    with Image.open(path/f't{frame}.png') as im:
        im=im.convert('RGB')
    for j,text in enumerate(lines):
        expected,w=a.name_window.latin.compose(text,a.batch.FONT)
        points={(i,k)for i in range(132)for k in range(16)if im.getpixel((x+i,y+j*16+k))==(255,255,255)}
        check(w<=128 and expected==points,f'Wrong text at {path.name}/{frame} line {j}')
        if text.startswith('Master '):
            gap=min(i for i,k in points if i>=40)-max(i for i,k in points if i<40)-1
            check(gap==5,'Wrong gap to live Thomas')


def greetings(path,trace,name):
    for stamp,lines,x,y in [(121858,PAGES[58118][0],56,15),(121888,PAGES[58118][1],56,15),
                              (122968,PAGES[58167][0],64,39)]:
        ink(path,stamp,[s.replace('Thomas',name)for s in lines],x,y)
    raw=bytes.fromhex('95e5a08e') if name=='Thomas' else name_entry.encode(name)
    calls=[v for i,v in enumerate(trace)if int(v[0])<123000 and v[5]=='7ED56D'and trace[i-1][5]!=v[5]]
    first=['53263E']if name=='Thomas'else (['532646','532648']if len(name)<=2 else ['532642'])
    check([v[9]for v in calls]==first+['532709'] and all(v[1]=='B4B' and v[8]=='1' and v[10]=='2783'
          and int(v[6],16)==0xd56d+len(raw) and bytes.fromhex(v[11]).startswith(raw)for v in calls),
          'Unexpected live name source')
    check(next(v[0]for v in trace if v[1]=='4CC')=='122974','Missed the family greeting')


def verify(root=ROOT):
    check(r.sha(build(parent(),timed=True))==TIMED,'Changed timed cartridge')
    left,right=root/'control',root/'timed'
    before,after=rows(left,PARENT),rows(right,TIMED)
    check(all(a[:5]==b[:5] and a[7]==b[7] and a[12:15]==b[12:15] for a,b in zip(before,after)),
          'Event, map, position, depth, RNG, clock or party drift')
    check(after[-1][1:9]==['531','000','216','168','534FE2','4FE2','0','0'] and
          all(a==b for a,b in zip(before[:42],after[:42])) and all(
          a[5:9]==b[5:9]for a,b in zip(before[122974-STATE:],after[122974-STATE:])),
          'Unexpected event timing')
    for stamp in (119410,123058,123088,126467,131820,t.STOP):
        frame=f't{stamp}.png'
        check((left/frame).read_bytes()==(right/frame).read_bytes(),f'Unrelated pixels changed {stamp}')
    for trace,expected in [(before,{'FB4762':(121833,121860),'FB4777':(121882,121890),'FB47DE':(122940,122970)}),
                           (after,{'53265A':(121842,121860),'5326AB':(121887,121890),'532745':(122948,122970)})]:
        for pc,(lo,hi) in expected.items():
            check([int(v[0]) for v in trace if v[5]==pc]==list(range(lo,hi+1)),'Unexpected wait '+pc)
    check(not any(v[5]=='53277A'for v in after),'Solo party got group greeting')
    greetings(right,after,'Luna')
    for name in NAMES:
        folder=root/('timed-'+name)
        greetings(folder,rows(folder,TIMED,123006),name)
    for key,digest,pc in [('alt-base',PARENT,'FB47FB'),('timed-alternate',TIMED,'53277A')]:
        folder=root/key
        alt=rows(folder,digest,ALT[-1])
        check((folder/'before.bin').read_bytes()[0xf319]==1 and
              [int(v[0]) for v in alt if v[5]==pc]==list(range(122986,123001)) and
              next(v[0]for v in alt if v[1]=='4CC')=='123004','Group greeting route changed')
    ink(root/'timed-alternate',122998,(*PAGES[58167][0][1:],*PAGES[58178][0]),64,39)
    return dict(frames=t.STOP,samples=len(after),gaps=1+len(NAMES),solo=122974,alternate=123004)


def verify_movement(root=ROOT):
    """Replays from the same pre-event state include the NPC area on every subsequent tick."""
    logs=[]
    for key,digest in [('control',PARENT),('timed',TIMED),('english',SHA)]:
        folder=root/('street-'+key)
        replay=rows(folder,digest)
        cold=rows(root/key,digest)
        check(all(u[:15]==v[:15] for u,v in zip(cold,replay)),f'Resume disagrees with power-on {key}')
        log=(folder/'movement.tsv').read_text().splitlines()
        check(len(log)==t.STOP-123097 and all(v.startswith(str(i)+' ') for i,v in enumerate(log,123097)),
              'Incomplete pedestrian trace')
        logs.append(log)
    original,corrected,early=logs
    check(original==corrected,'Pedestrian movement changed')
    check(next((i for i,(x,y)in enumerate(zip(original,early),123097)if x!=y),None)==131137,
          'Early timing control no longer reproduces')
    return len(original)


def gallery(root=ROOT):
    sections=[]
    def pair(label,frame,first='control',second='timed',labels=('Anise','English')):
        figures=''.join(f'<figure><img alt="{side} at frame {frame}" src="{key}/t{frame}.png">'
                        f'<figcaption>{side} · frame {frame:,}</figcaption></figure>'
                        for key,side in zip((first,second),labels))
        sections.append(f'<section><h2>{label}</h2><div>{figures}</div></section>')
    pair('58118 · At the dock',121858)
    pair('58118 · The invitation',121888)
    pair('58167 · At the house',122968)
    pair('58223 · The next conversation',123058)
    pair('The Pidona entrance',131820)
    pair('The street after the visit',137415)
    pair('58178 · Party count set to two',122998,'alt-base','timed-alternate',
         ('Anise · assisted','English · assisted'))
    sections.append('<h2>Assisted name tests</h2><p>The dock and house read the same hero name. '
                    'Each name starts five blank pixels after Master.</p>')
    for name in NAMES:
        label='Thomas · original Japanese bytes' if name=='Thomas' else name
        figures=''.join(f'<figure><img alt="{name} at {v}" src="timed-{name}/t{v}.png">'
                        f'<figcaption>Frame {v:,}</figcaption></figure>'for v in (121858,122968))
        sections.append(f'<section><h3>{label}</h3><div>{figures}</div></section>')
    page='''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Thomas arrives</title>
<style>
body{background:#121721;color:#dee9f7;margin:2rem auto;padding:0 2vw;max-width:1080px;font:17px/1.5 system-ui}
h1,h2,h3{line-height:1.25;color:#ffe2a0}section{padding:1rem 0;border-top:1px solid #465064}
p{max-width:74ch}div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr));gap:16px}
figure{margin:0}img{width:100%;max-width:512px;image-rendering:pixelated}figcaption{color:#b9cde4}
</style><main><h1>Thomas arrives in Pidona</h1>
<p>The first six pairs follow the same controller inputs from power-on. Thomas entered the name Luna.
The dock, the family home and the later street use Snes9x captures. Each image scales in the browser.</p>
<p>The group greeting is a separate test with the party count changed for that branch.
No second member was recruited on the controller route.</p>'''
    page+=''.join(sections)+'</main></html>'
    path=root/'index.html'
    path.write_text(page)
    return path


if __name__=='__main__':
    worker(*sys.argv[1:])
