"""Controller and text checks for Mikhail's storm warning and the next-day report."""
import ctypes
from itertools import groupby
import json
from pathlib import Path
import re
import struct
import sys
from unittest.mock import patch

from . import dill_layout as layout, name_entry, sage_openings as source, story_map, thyme_castle as c
from .remaster import check

r,s,a=source.r,source.s,c.a
ROOT=r.WORK/'dill-mikhail'


def suppress(tick,mode):
    if mode in (2,3):
        return (1948 if mode==2 else 2278)<=tick<3119
    return mode==1 and any(t<=tick<t+120 for t in SLOW)


def worker(digest,points,edit,slow):
    lib=a.library()
    cart=Path('test.sfc').resolve()
    check(r.sha(cart.read_bytes())==digest,'Incorrect storm image')
    frames={f:f't{f}' for f in json.loads(points)}
    button=story_map.camp_elm.field.press
    def control(n,hero):
        tick=n-1
        key=button(n,hero)
        if suppress(tick,int(slow)):
            key=None
        if tick>=950:
            ptr=lib.retro_get_memory_data(2)
            ram=ctypes.string_at(ptr,0x20000)
            if tick==1016 and edit:
                check(ram[0xf000]==5,'Expected Mikhail')
                ctypes.memmove(ptr+0xf300,c.name_entry.encode(edit.ljust(8)),8)
            def val(pc,size=2):
                return int.from_bytes(ram[pc:pc+size],'little')
            log.write(f'{tick} {val(0xd51b):03X} {val(0x78,3):06X} {ram[0xf000]} {val(0x7b):04X} '
                      f'{val(0xd0a7):03X} {val(0xd9aa)} {val(0xd9ac)} {ram[0x76]} {ram[0x77]} '
                      f'{val(0xd51d,3):06X} {val(0xd520):04X} {ram[0xd56d:0xd577].hex()} '
                      f'{val(0x914)} {val(0xf30a,4)} {r.sha(ram[0xf000:0xf500])} {r.sha(ram)} '
                      f'{key if key is not None else 255} {r.sha(ram[0xf000:0xf30a]+ram[0xf30e:0xf500])}\n')
        return key
    core=story_map.core
    with open('field.tsv','w')as log,patch.object(core,'button',control),patch.dict(core.NATURAL,{'mikhail':frames}),patch.object(core,'natural_shots',return_value=frames):
        core.run(r.CORES/'snes9x_libretro.dylib',cart,r.fills()['FF'],'mikhail')


def capture(root,image,frames,edit='',*,slow=False):
    c.g.h._capture(root,image,r.sha(image),json.dumps(frames),edit,str(int(slow)),module='tools.dill_mikhail')


START,END=0x539360,0x539a30
SLOTS={0x844:(0x3c118c,0x3c12e6),0x845:(0x3c12e6,0x3c1399)}
PAGES={
    58937:(('Mikhail,','the marquis of Loanne,','has embarked on a journey',
            'to eradicate a small band of monsters','that have begun to encroach on his',
            'domain. As they prepare to strike,','the unexpected happens.'),),
    58984:(('Quiet on all fronts,','Milord!'),),
    58990:(('I expected as much.','Lightning frightens those creatures','like the beasts they are.'),
           ('Relieve all non-essential personnel','of their duties.'),
           ('And make sure the guards get what','rest they can.')),
    59011:(('Yes, Milord!',),),
    59020:(('Yet I fear the only dark clouds',),('are not those in the sky above...',)),
    59033:(('The next day...',),),
    59048:(('Milord! Lady','Monika is here!'),),
    59057:(('Monika!?',),('Why? Let her pass.',)),
}
RAW={'Mikhail,':(0x4a,5,'a18785aa',0),'the marquis of Loanne,':(0x3b,8,'ac82e598',5),
     'Monika is here!':(0x4a,6,'a49787',0),'Monika!?':(0x4a,6,'a49787',0)}
AREAS={START:(END,'a053620b81b0284e724a3e5077ef90280a15a50f06700a6693fc27b48cdcb104'),
       0x674400:(0x674f00,'8f17f60f9f321ab1ff48eb0aa7c6875ac8c908e89e5336b0581c7c15f5a88bca')}


def guard(base):
    org=r.rom_bytes()
    for k,(lo,hi)in SLOTS.items():
        check(base[lo:hi]==org[lo:hi] and base[c.g.f.TABLE+5*k:c.g.f.TABLE+5*k+5]==bytes(5),
              'Changed original storm events')
    for lo,(hi,sha)in AREAS.items():
        check(r.sha(base[lo:hi])==sha and base[lo:hi]==org[lo-0x400000:hi-0x400000],'Occupied storm region')
    for k in range(3072):
        addr,bank,end=a.event_direct.SLOT.unpack_from(base,c.g.f.TABLE+5*k)
        check(all(bank<<16|addr>=hi or bank<<16|end<lo for lo,(hi,_)in AREAS.items()),'Storm overlap')
    for data in (org,base):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67]))',data,re.S):
            pc=int.from_bytes(m[1],'little')
            check(not any(lo<=pc<hi for lo,(hi,_)in AREAS.items()),'Possible storm reference')


def wording(sources,pages=PAGES):
    check(set(pages)=={key for key,row in sources.items()if row['event']in SLOTS},'Missing storm lines')
    for key,lines in pages.items():
        text=''.join(sources[key]['english']).replace('*NPCname $05','Mikhail')
        text=text.replace('*NPCname $06','Monika').replace('*place $08','Loanne')
        groups=[' '.join(part.replace('*newline',' ').split())for part in text.split('*pause')]
        # Keep the additional SFC reaction pause after “Monika!?”.
        joined=[' '.join(page)for page in lines]
        if key==59057:
            joined=[' '.join(joined)]
        if key not in (58937,59033):
            joined.append('')
        check(groups==joined,f'Wrong Steam text or pauses {key}')
        width={58984:144,59011:96,59033:144,59048:144,59057:144}.get(key,224)
        check(all(a.batch.width(text)<=width for page in lines for text in page),'Storm window overflow')


def event(base,*,both=False):
    guard(base)
    sources=source.source(base)
    wording(sources)
    edits,marks,events,waits,calls=[],[],{},[],{}
    data,table,faces=bytearray(),bytearray(),bytearray()
    if not both:
        table.extend(bytes(20))
    def pc():
        return START+len(data)
    def draw(block):
        marks.append(pc())
        data.extend(block)
    def row(text):
        check(a.batch.width(text)<=224,'Storm overflow')
        blocks=c.prev.castle.encode(text)
        if text not in RAW:
            for block in blocks:
                draw(block)
            return
        op,actor,h,first=RAW[text]
        raw=bytes.fromhex(h)
        for block in blocks[:first]:
            draw(block)
        data.extend((op,actor))
        calls[pc()]=text
        table.extend(struct.pack('<HHH2s2s',pc()&65535,0x4600+len(faces),0xd56d+len(raw),raw[:2],raw[-2:]))
        end=first+len(raw)
        masks=a.name_window.default_masks(text,a.batch.FONT,max(len(blocks),end))
        faces.extend(masks[64*first:64*end])
        for block in blocks[end:]:
            draw(block)
    second=None
    for ev,(lo,hi)in SLOTS.items():
        if ev==0x844 and not both:
            continue
        start=pc()
        pos=lo
        for key,pages in PAGES.items():
            original=sources[key]
            if original['event']!=ev:
                continue
            head=base[pos:original['start']]
            if key==58984:
                # Draw three rows while the scene is hidden. Use skipped data to
                # match the camera start, then hold the visible rows and scroll.
                fade=head.index(bytes.fromhex('2bb04f0d'))
                data.extend(bytes.fromhex('4e0150')*14)
                data.extend(head[:fade])
                data.extend(bytes.fromhex('2b79'))
                for line in second:
                    data.append(0x24)
                    row(line)
                head=head[fade:]
            if key==59020:
                check(head[-1]==0x29,'Unexpected thought bubble')
                head=head[:-1]+bytes.fromhex('4f1d29')
            data.extend(head)
            pos=original['end']
            if key==59033:
                data.extend(b'PP')
            for j,lines in enumerate(pages):
                for i,text in enumerate(lines):
                    if key==58937 and i==3:
                        second=lines[i:]
                        break
                    if i or j:
                        data.append(0x24)
                    row(text)
                if key not in (58937,59033):
                    padding=5 if key==59048 else 3 if key==59057 and not j else 0
                    data.extend(bytes.fromhex("4e0150")*padding)
                    waits.append(pc())
                    data.append(0x2c)
            if key==59020:
                data.extend(bytes.fromhex('4f1b'))
        data.extend(base[pos:hi])
        events[ev]=(start,pc())
        edits.append((c.g.f.TABLE+5*ev,c.prev.castle.slot_data(start,pc())))
        data.append(0)
    check(pc()<=END and len(table)==40 and len(faces)<=0x900,'Mikhail allocation overflow')
    limits=struct.pack('<HH',events.get(0x844,(0,0))[1]&65535,events[0x845][1]&65535)
    code=name_entry.assemble('dill_mikhail')
    check(len(code)<=256,'Reader too long')
    edits.extend([(START,bytes(data)),(0x674400,code),(0x674500,limits),(0x674510,table),(0x674600,faces)])
    for addr,before,after in [(0x5d7ab1,'5c2a2154','5c004467'),(0x5d7af5,'5cc087ef','5cc04467')]:
        check(base[addr:addr+4]==bytes.fromhex(before),'Unexpected storm hooks')
        edits.append((addr,bytes.fromhex(after)))
    return dict(edits=edits,events=events,waits=waits,names=calls,marks=marks)


def build(base,**options):
    info=event(base,**options)
    extras=layout.expand(base,info['marks'],info['events'][0x845][1])
    return s.t.b.q.a.join(base,base,info['edits']+extras)

GUARD='015a917e3bf06452af14071e06f82572f1dcf7b3f1d31b3c94ca344dfe625db8'
FULL='ec05d06d0424e025c05b494d778fb47cea453d649376ce8afd9e3ef9264fc3f2'
LABELS=(58937,58937,58984,58990,58990,58990,59011,59020,59020,59033,59048,59057,59057)
OLD=(1200,1380,1618,1648,1708,1738,1768,1948,1948,5340,5728,5758,5788)
NEW=(1200,1540,1918,1978,2008,2038,2068,2248,2278,5670,6058,6088,6118)
LATE=(*story_map.camp_elm.STOPS,11200)
BUTTONS=(*NEW[2:9],*NEW[10:])
SLOW=tuple(t+120*i for i,t in enumerate(BUTTONS))
SLOW_SHOTS=(*NEW[:2],*(t+120 for t in SLOW[:7]),NEW[9]+840,*(t+120 for t in SLOW[7:]),7600)
NAMES={'narrow':'I','wide':'WWWWWWWW','edit':'Luna'}
REFERENCE=ROOT/'reference'


def shots(full):
    delta=330 if full else 0
    return tuple(dict.fromkeys([*(NEW if full else OLD),*(t+delta for t in LATE)]))


LATE_TAP=(3118,3125,3152,3199)


def additional(root,image):
    capture(root/'long',image,LATE_TAP,slow=3)
    capture(root/'wide-end',image,(1200,1540,1920),edit=NAMES['wide'])


def record(root,image,*,full=True):
    capture(root/'walk',image,shots(full))
    if full:
        capture(root/'slow',image,SLOW_SHOTS,slow=True)
        for case,name in NAMES.items():
            capture(root/case,image,(1200,1540,1918),edit=name)
        additional(root,image)


def controls():
    base=s.read()
    record(REFERENCE/'native',base,full=False)
    record(REFERENCE/'report',build(base),full=False)
    capture(REFERENCE/'native'/'long',base,LATE_TAP,slow=2)

TRACE='830977d86e78e60144a5a799d0b4b6dfe96dc3113e0ba5992671eeaa3d33307f'
NATIVE_TRACE='db28f72258e35fe2d2991e1ff7320fa2047fe205c66cd6ab4836a275283171c6'
GUARD_TRACE='82e09cf3c1cf275a2c905179b8f1a7b36fecf22cd9edfe61f550c59e4da87931'
ORIGINS=((16,15),(16,15),(96,135),(16,15),(16,15),(16,15),(120,143),
         (16,15),(16,15),(88,71),(96,135),(16,31),(16,31))


def views():
    p=PAGES
    return [p[58937][0][:3],p[58937][0][3:],*p[58984],p[58990][0],
            p[58990][0][1:]+p[58990][1],p[58990][1]+p[58990][2],
            *p[59011],p[59020][0],sum(p[59020],()),*p[59033],*p[59048],
            p[59057][0],sum(p[59057],())]


def ink(folder,times,*,name='Mikhail',first=0):
    from PIL import Image
    count=0
    for page,stamp in enumerate(times,first):
        x,y=ORIGINS[page]
        with Image.open(folder/f't{stamp}.png')as im:
            im=im.convert('RGB')
        check(im.size==(256,224),'Wrong storm resolution')
        for n,text in enumerate(views()[page]):
            text=text.replace('Mikhail',name)
            expected,w=a.name_window.latin.compose(text,a.batch.FONT)
            actual={(i,j)for i in range(w) for j in range(16)
                    if im.getpixel((x+i,y+n*16+j))==(255,255,255)}
            check(actual==expected,f'Storm ink mismatch {stamp} / {text}')
            count+=1
            if text in ('the marquis of Loanne,','Monika is here!'):
                cut=a.batch.width('the marquis of' if page==0 else 'Monika')
                gap=min(i for i,j in actual if i>=cut)-max(i for i,j in actual if i<cut)-1
                check(gap==5,'Uneven storm name spacing')
    return count


def read(folder,digest,points,*,slow=False,pin=None):
    check((folder/'sha256.txt').read_text().strip()==digest,'Different Mikhail ROM')
    core=json.loads((folder/'core.json').read_text())
    check(core['core']=='Snes9x' and core['route']=='mikhail' and core['frames']==points[-1]
          and core['captures']=={str(t):f't{t}'for t in points},'Different storm frames')
    file=folder/'field.tsv'
    if pin:
        check(r.sha(file.read_bytes())==pin,'Changed storm reference')
    trace={}
    for tick,line in enumerate(file.read_text().splitlines(),950):
        row=line.split()
        key=story_map.camp_elm.field.press(tick+1,'mikhail')
        if suppress(tick,slow):
            key=None
        check(len(row)==19 and row[0]==str(tick) and row[3]=='5' and
              int(row[17])==(255 if key is None else key),'Wrong controller or timeline')
        if tick in points:
            state=core['state'][str(tick)]
            check((state['event'],state['pc'],state['end'])==(row[1],row[2],row[4]),
                  'Core and storm traces disagree')
        trace[tick]=row
    check(len(trace)==points[-1]-950,'Incomplete controller run')
    return trace


def live(trace,info,name=''):
    used=0
    for ret,text in info['names'].items():
        if name and text.startswith('Monika'):
            continue
        raw=bytes.fromhex(RAW[text][2])
        if name and text=='Mikhail,':
            raw=name_entry.encode(name)
        end=len(raw)
        entries=[t for t,row in trace.items()if row[2]=='7ED56D'and int(row[10],16)==ret]
        check(len(entries)==1,'Missing live storm call')
        t=entries[0]
        scene=next(k for k,(lo,hi)in info['events'].items()if lo<=ret<hi)
        for n in range(end+1):
            row=trace[t+n]
            check(row[1]==f'{scene:03X}'and int(row[2],16)==0x7ed56d+n and
                  int(row[4],16)==0xd56d+end and row[9]=='1'and int(row[10],16)==ret and
                  int(row[11],16)==info['events'][scene][1]&65535 and row[12].startswith(raw.hex()),
                  'Changed live name bytes or return frame')
        check(int(trace[t+end+1][2],16)==ret and trace[t+end+1][9]=='0','Storm did not return')
        used+=1
    return used


def protocol(trace,info,*,slow=False):
    pcs={int(row[2],16)for row in trace.values()}
    check(set(info['marks'])<=pcs,'Missing storm glyph blocks')
    holds=[]
    for pc in info['waits']:
        ticks=[t for t,row in trace.items()if int(row[2],16)==pc]
        check(len(ticks)>=4 and ticks==list(range(ticks[0],ticks[-1]+1)) and
              int(trace[ticks[-1]+1][2],16)==pc+1 and trace[ticks[-1]-1][17]=='8',
              'Skipped or automatic storm dialogue')
        holds.append((ticks[0],ticks[-1]))
    expected=[1920,1980,2010,2040,2070,2250,2280,6060,6090,6120]
    if slow:
        expected=[2040,2220,2370,2520,2670,2970,3150,7020,7170,7320]
    if len(info['events'])==1:
        expected=[5730,5760,5790]
    check([end for start,end in holds]==expected,'Changed storm advancement')
    return holds


def clock(row):
    h,m,sec,t=int(row[14]).to_bytes(4,'little')
    return ((h*60+m)*60+sec)*60+t


def path(trace):
    return [k for k,g in groupby(trace.values(),key=lambda x:(x[1],x[3],*x[5:10],x[13],x[18]))]


def continuation(before,after,delta):
    check(path(before)==path(after),'Changed route, flags, party, RNG or movement')
    offsets=[]
    for t in range(6060,11200):
        old,new=before[t],after[t+delta]
        check((old[1],*old[3:10],old[13],*old[17:])==(new[1],*new[3:10],new[13],*new[17:]),
              f'Changed camp on {t}')
        check(clock(new)-clock(old)==(329 if delta else 0),'Unexpected clock offset')
        if old[2]!=new[2]:
            offsets.append(t)
    expected=[*range(6078,6095),*range(6718,6724),*range(6727,6732)] if delta else []
    check(offsets==expected,'Different script cursor history')
    return len(offsets)

EXPECTED=(('844',950),('848',2300),('849',3672),('845',5441),('852',6390),
          ('858',8004),('85A',9527),('B39',10833),('B3A',10835),('B3B',10842))


def protocol_bytes(image,info):
    for at,data in info['edits']:
        check(image[at:at+len(data)]==data,'Different Mikhail program or reader')
    stop=info['events'][0x845][1]
    marks={p for p in range(START,stop)
           if image[layout.MASK+((p-layout.START)>>3)]&(1<<(p&7))}
    check(marks==set(info['marks'])and int.from_bytes(image[layout.LIMIT:layout.LIMIT+2],'little')>=stop&65535,
          'Wrong Mikhail markers')


def verify(root,image):
    base=s.read()
    report=event(base)
    info=event(base,both=True)
    digest=r.sha(image)
    protocol_bytes(image,info)
    first=REFERENCE/'native'/'walk'
    second=REFERENCE/'report'/'walk'
    before=read(first,s.SHA,shots(False),pin=NATIVE_TRACE)
    alone=read(second,GUARD,shots(False),pin=GUARD_TRACE)
    now=read(root/'walk',digest,shots(True),pin=TRACE if digest==FULL else None)
    slow=read(root/'slow',digest,SLOW_SHOTS,slow=True)
    check(tuple((k,int(next(g)[0]))for k,g in groupby(now.values(),key=lambda x:x[1]))==EXPECTED,
          'Mikhail schedule moved')
    check(next(t for t,x in slow.items()if x[1]=='852')==7590 and
          path(slow)==path({t:x for t,x in now.items()if t<6400}),'Slower reading changed route')
    check(all(before[t][1:2]+before[t][3:4]+before[t][5:9]+before[t][13:16]==
              row[1:2]+row[3:4]+row[5:9]+row[13:16]for t,row in alone.items()),
          'Report-only trial changed progression')
    check([t for t,x in alone.items()if before[t][9]!=x[9]]==
          [5681,5682,5683,5684,5687,5688,5689,5690],'Different Monika call duration')
    for t in LATE:
        file=f't{t}.png'
        check((first/file).read_bytes()==(second/file).read_bytes()==
              (root/'walk'/f't{t+330}.png').read_bytes(),'Changed late Mikhail image')
    continuation(before,alone,0)
    drift=continuation(before,now,330)
    for capture,pc,span in ((before,'FC124E',(1108,1461)),(now,'53946A',(1108,1351)),
                           (now,'539548',(1411,1764)),(now,'539782',(5575,5704))):
        check([t for t,row in capture.items()if row[2]==pc]==list(range(span[0],span[1]+1)),
              'Storm narration timing changed')
    controls=protocol(alone,report)
    normal=protocol(now,info)
    longer=protocol(slow,info,slow=True)
    count=ink(second,OLD[9:],first=9)
    count+=ink(root/'walk',NEW)+ink(root/'slow',SLOW_SHOTS[:13])
    calls=live(alone,report)+live(now,info)+live(slow,info)
    for case,name in [*NAMES.items(),('wide-end',NAMES['wide'])]:
        times=(1200,1540,1920 if case=='wide-end'else 1918)
        data=read(root/case,digest,times)
        calls+=live(data,info,name)
        count+=ink(root/case,times[:2] if case=='wide' else times,name=name)
    for where,sha,mode,pc in ((REFERENCE/'native',s.SHA,2,0xfc12e0),(root,digest,3,0x539753)):
        data=read(where/'long',sha,LATE_TAP,slow=mode)
        check(all(int(data[t][2],16)==pc for t in range(3118,3151))and
              int(data[3151][2],16)==pc+1,'Different response to late storm input')
    return dict(image=digest,records=len(PAGES),markers=len(info['marks']),paths=len(path(now)),
                first=controls,normal=normal,slow=longer,late_matches=len(LATE),cursor_diffs=drift,
                lines=count,calls=calls,final=now[11529][1],clock_ticks=clock(now[11529])-clock(before[11199]))


def gallery(root):
    from base64 import b64encode
    digest=(root/'walk'/'sha256.txt').read_text().strip()
    out=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Mikhail · The night before the visit</title>
<style>
body{margin:2rem auto;padding:0 1rem;max-width:1050px;color:#eee8d9;background:#101925;font:17px/1.55 system-ui}
h1,h2{font-family:Georgia,serif;color:#ffdb93;line-height:1.2;margin-bottom:.4em}
p{max-width:82ch}section{margin:1rem 0 2rem;display:grid;grid-template-columns:1fr 1fr;gap:14px}
figure{margin:0}img{width:100%;height:auto;image-rendering:pixelated}
figcaption,small{color:#a8cfe0}code{word-break:break-all}a{color:#ffdb93}
@media(max-width:700px){section{grid-template-columns:1fr}}
</style><h1>Mikhail and the storm</h1>
<p>Snes9x captures from power-on. The first column shows Sage's original Japanese event.
The second shows the same route with the Steam text. Both use the same controller input.
<a href="#names">Jump to edited names</a> · <a href="#camp">Check the return to camp</a></p>''',
         f'<small>English image · <code>{digest}</code></small>']
    def shot(folder,stamp,caption):
        img=b64encode((folder/f't{stamp}.png').read_bytes()).decode()
        out.append(f'<figure><figcaption>{caption} · frame {stamp}</figcaption>'
                   f'<img alt="{caption}, frame {stamp}" width=256 height=224 src="data:image/png;base64,{img}"></figure>')
    tips=('Automatic · 244 frames, about 4.1 seconds','Automatic · 354 frames, about 5.9 seconds',
          'First report','Mikhail answers','Orders for the troops','Orders for the guards',
          'The guard replies','A longer thought','The second half of the thought',
          'Automatic · 130 frames, about 2.2 seconds','Monika arrives','Mikhail reacts','Let her pass')
    before=REFERENCE/'native'/'walk'
    for i,(line,old,new,title) in enumerate(zip(LABELS,OLD,NEW,tips)):
        out.append(f'<h2>{title}</h2>')
        if i==0:
            out.append('<p>The Japanese introduction holds one screen for 354 frames. '
                       'English adds a 244-frame hold before scrolling the last four lines into view. '
                       'Both use the moving camp background.</p>')
        elif i==7:
            out.append('<p>Steam adds a second pause. The wider window keeps the speaker above Mikhail. '
                       'The two comparisons share one Japanese frame.</p>')
        elif i==9:
            out.append('<p>The day card keeps its leading spaces and original timer. The words start at x = 89.</p>')
        out.append('<section>')
        shot(before,old,'Sage · Japanese')
        shot(root/'walk',new,f'English · Steam {line}')
        out.append('</section>')
    out.append('''<h2 id=names>Live names</h2><p>The default route uses the original character name.
The three edited examples replace only the name bytes before the narration. All four keep the comma
and the five-pixel space before Loanne.</p><section>''')
    for key in ('walk','edit','narrow','wide'):
        shot(root/key,1200,('Controller · Mikhail' if key=='walk'else 'Assisted · '+NAMES[key]))
    out.append('''</section><h2 id=camp>Back at camp</h2>
<p>The English route reaches the next camp conversation 330 frames later.
All 21 later dialogue captures and the final scene match at that offset.</p>''')
    for stamp in (LATE[0],LATE[-1]):
        out.append('<section>')
        shot(before,stamp,'Sage · controller')
        shot(root/'walk',stamp+330,'English · controller')
        out.append('</section>')
    path=root/'index.html'
    path.write_text('\n'.join(out+['</html>']))
    return path


if __name__=='__main__':
    worker(*sys.argv[1:])
