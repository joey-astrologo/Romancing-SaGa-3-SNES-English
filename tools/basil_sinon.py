"""Thomas's farewell in Sinon before the trip to Pidona."""
import ctypes
import json
from pathlib import Path
import re
import struct
import sys
from unittest.mock import patch

from . import anise, name_entry, thomas_pidona as t, snow_leonid as castle
from . import saffron_trial as q
from .remaster import check

r,g,a=t.r,t.loanne_gate,t.loanne_gate.a
ROOT=r.WORK/'basil-sinon'
PARENT=q.DIGESTS['A']
STATE=112300
JP=(112528,112588,112648,112678,112738,112798,112858,112948,113008,113068,113158,113338,113368)
FIELD=(114405,115609,117435,119410,121858,121888,122968,123058,123088,126467,131820,t.STOP)
SHOTS=JP+FIELD


def parent():
    return q.read(q.TIMED/'A','A')


EN=(112528,112558,112618,112678,112738,112798,112858,112948,113008,113068,113158,113323,113347,113368)


def tape(mode):
    before=anise.road.readable(t.tape())
    if mode=='original':
        return before
    check(mode in ('english','joint'),'Bad replay mode')
    data=bytearray(before)
    if mode=='english':
        data[113339:113342]=bytes([255])*3
    for key in (113323,113347):
        data[key:key+3]=bytes([t.core.A])*3
    return bytes(data)


def worker(digest,checkpoint,settings,edit='',mode='original'):
    shots=json.loads(settings)
    lib=a.library()
    start=int(Path(checkpoint).stem[1:]) if checkpoint else 0
    keys=tape(mode)
    cart=Path('test.sfc').resolve()
    check(r.sha(cart.read_bytes())==digest,'Wrong replay image')
    def press(frame,hero):
        tick=frame+start-1
        if frame==1 and checkpoint:
            raw=Path(checkpoint).read_bytes()
            check(lib.retro_unserialize(raw,len(raw)),'Bad Sinon checkpoint')
        ptr=lib.retro_get_memory_data(2)
        if tick==STATE and edit:
            check(ctypes.string_at(ptr+0xf000,1)==b'\x03','Wrong actor before assisted name probe')
            name=bytes.fromhex('95e5a08e50505050') if edit=='Thomas' else name_entry.encode(edit.ljust(8))
            ctypes.memmove(ptr+0xf300,name,8)
        if tick in (STATE,113430,114405,119350,123400):
            raw=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(raw,len(raw)),'Sinon save failed')
            Path(f's{tick}.bin').write_bytes(raw.raw)
        if tick>=STATE:
            ram=ctypes.string_at(ptr,0x20000)
            if tick>=114405:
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


def capture(path,image,checkpoint='',shots=SHOTS,edit="",mode="original"):
    g.h._capture(path,image,r.sha(image),str(checkpoint),json.dumps(shots),edit,mode,module="tools.basil_sinon")



START,END=0x53b360,0x53bc60
SLOT=g.f.TABLE+0xb5e*5
AREAS={
 START:(END,'6f69e00cda475120d35eceead483c664e32df1a03c66ca8e7042af931479311f'),
 0x5d3000:(0x5d3330,'733b429e9be560d9aebb2ada6c46c8d541e91b3f0a249a69643d8f4b5b1b09d2'),
 0x5d1d40:(0x5d2100,'f6591c23968972a4f099fa2f6ec01aa87c4e1536fffd61915d19e200a47ad3d6'),
 0x5d2230:(0x5d2460,'311372d4d79ec864749fc72eff157789b227bfceb46ff4d695704e4864b70fa7'),
 0x5d2470:(0x5d2900,'cb79f5133637632b1b7abeba415f399934aac37ec4da6b65a05cfd6a950353ee'),
 0x5d3800:(0x5d3880,'e9280ea955ba15d9cf5a3385fdc7b4d1bcd586fba394ee4cc3831c89bc69b5d0'),
}
PAGES={
 72290:(("You've done well, Thomas.",),
        ("But there is still much to learn.",),
        ("Pidona has been a central hub of","the world since before the Archlord,","and it is there you must now go."),
        ("Keep your eyes and ears open,","and absorb everything you can.")),
 72317:(("I understand,","Grandfather."),),
 72324:(("And I'm afraid there's also a favor","I must ask of you."),
        ("Our family has long had","a strong relationship with","the House of Claudius in Pidona."),
        ("However, Clemens, head of the","family, was bested in battle by","Ludwig, and his family name","is in shambles."),
        ("I recall he had a daughter, and","I need you to determine what","has happened to her.")),
 72358:(("I understand. I will do","whatever I can."),),
 72365:(("Ludwig is currently the most","influential person in Messina","and governs Pidona. Keep your wits","about you and be careful."),),
 72385:(("You can sail to Pidona","from Myules."),
        ("Remember to send me","the occasional letter,"),
        ("and let me know how","you are faring.")),
}
TOKENS={
 'Thomas':('[*member $00]','3900','95e5a08e'),
 'Pidona':('[*place $00]','3b00','e0d996'),
 'Myules':('[*place $09]','3b09','a1b5aa8e'),
 'Ludwig':('[*NPCname $80]','4a80','aae5d9e4b0b79c'),
 'Clemens':('[*NPCname $81]','4a81','89aba3ae8e'),
}
ENDS={72290:0x3cd1bd,72317:0x3cd1c9,72324:0x3cd25f,72358:0x3cd274,72365:0x3cd29c,72385:0x3cd2d7}

def guard(base):
    org=r.rom_bytes()
    lo,hi,digest=t.SCRIPTS[0xb5e]
    check(base[lo:hi]==org[lo:hi] and r.sha(base[lo:hi])==digest and base[SLOT:SLOT+5]==bytes(5),'Changed Sinon event')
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


def event(base,*,pads=None):
    guard(base)
    if pads is None:
        pads={0:bytes.fromhex('4e0150')*10,7:bytes.fromhex('4e0150')*7}
    source_names()
    source=t.source()
    data,table,marks,names,actors,pauses,faces=bytearray(),bytearray(),[],[],[],[],[]
    # Group the masks by tile count so none spans a hole in the mirror.
    blocks={'Thomas':[0x5d2230],'Myules':[0x5d2330],'Clemens':[0x5d1f00],
            'Ludwig':[0x5d1d40,0x5d2470],'Pidona':[0x5d2040,0x5d2630,0x5d26f0,0x5d27b0]}
    def pc():
        return START+len(data)
    def static(chunk):
        marks.append(pc())
        data.extend(chunk)
    def row(text):
        cells=castle.encode(text)
        keys=[name for name in TOKENS if name in text]
        if not keys:
            for v in cells:
                static(v)
            return
        check(len(keys)==1,'Two names on a row')
        name=keys[0]
        _,op,encoded=TOKENS[name]
        raw,token=bytes.fromhex(encoded),bytes.fromhex(op)
        addr=(0x3d1dc0+10*token[1] if token[0]==0x3b else 0x3d1480+8*(3 if token[0]==0x39 else token[1]))
        check(base[addr:addr+len(raw)+1]==raw+b'P','Changed '+name)
        prefix=text.partition(name)[0]
        x=a.batch.width(prefix+'W')-a.batch.width('W')
        n=len(raw)
        first=min(x//16,len(cells)-n)
        check(first>=0 and x+a.batch.width(name)<=16*(first+n),'Cannot fit '+text)
        mask=a.name_window.default_masks(text,a.batch.FONT,len(cells))[64*first:64*(first+n)]
        loc=blocks[name].pop(0)
        faces.append((loc,mask))
        for v in cells[:first]:
            static(v)
        if name=='Thomas':
            check(first==5 and x==94 and text.endswith('Thomas.'),'Unexpected live name position')
            faces.append((0x5d3800,a.name_window.default_masks(prefix.rstrip(),a.batch.FONT,6)[-64:]))
            branch=len(data)
            data.extend(bytes.fromhex('4f5c030000'))
        data.extend(token)
        names.append((name,pc()))
        table.extend(struct.pack('<HHH2s2s',pc()&65535,loc&65535,0xd56d+n,raw[:2],raw[-2:]))
        if name=='Thomas':
            for i in (0,1):
                data.extend(bytes.fromhex('4e00'))
                jump=len(data)
                data[branch+3+i]=jump-branch-5
                if not i:
                    long=jump
                for _ in range(i+1):
                    data.extend(token)
                    actors.append(pc())
            data[long-1]=len(data)-long
            data[jump-1]=len(data)-jump
        for v in cells[first+n:]:
            static(v)
    lo,hi,_=t.SCRIPTS[0xb5e]
    for line,pages in PAGES.items():
        exact=source[line]
        for name,(tag,_,_) in TOKENS.items():
            exact=exact.replace(tag,name)
        check([' '.join(t.split()) for t in exact.rstrip('⏸').split('⏸')]==[' '.join(page)for page in pages],
              f'Changed Steam text {line}')
        entry=base[lo:t.MATCHES[line]]
        data.extend(entry)
        lo=ENDS[line]
        narrow=line in (72317,72358,72385)
        for i,page in enumerate(pages):
            check(len(page)<=(3 if narrow else 4),'Page overflow')
            for j,text in enumerate(page):
                check(a.batch.width(text.replace('Thomas','WWWWWWWW'))<=(128 if narrow else 208),'Row overflow')
                if i or j:
                    data.append(0x24)
                row(text)
            data.extend(pads.get(len(pauses),b''))
            pauses.append(pc())
            data.append(0x2c)
    data.extend(base[lo:hi])
    limit=pc()
    check(limit<END and len(table)==90 and len(actors)==3 and len(pauses)==14 and not any(blocks.values()),
          'B5E overflow or missing name')
    mask=bytearray((END-START)//8)
    for loc in marks:
        i,k=divmod(loc-START,8)
        mask[i]|=1<<k
    code=name_entry.assemble('basil_sinon')
    check(len(code)<=384 and base[0x5d1008:0x5d100a]==bytes.fromhex('b01f') and
          base[0x5d1030:0x5d1034]==bytes(4),'Unexpected marker dispatch')
    edits=[(SLOT,castle.slot_data(START,limit)),(START,bytes(data)+b'\0'),(0x5d3210,bytes(mask)),
           (0x5d1009,b'\x26'),(0x5d1030,bytes.fromhex('5c00305d')),
           (0x5d3000,code),(0x5d3180,struct.pack('<4H',*(v&65535 for v in (limit,*actors)))),
           (0x5d3190,bytes(table)),*faces]
    for at,old,new in [(0x5d1a63,'5cc087ef','5cc0305d'),(0x5d1a97,'5c404753','5c00315d'),
                       (0x5d1a1c,'5c2a2154','5c40305d')]:
        if at==0x5d1a1c and base[0x5d1a22:0x5d1a26]==bytes.fromhex('5c00545d'):
            check(base.count(bytes.fromhex(old),0x5d5400,0x5d54d0)==1,'Unknown cave hook')
            at=base.index(bytes.fromhex(old),0x5d5400,0x5d54d0)
        check(base[at:at+4]==bytes.fromhex(old),f'Changed fallback {at:X}')
        edits.append((at,bytes.fromhex(new)))
    return dict(events={0xb5e:(START,limit)},names=names,actors=actors,marks=marks,pauses=pauses,edits=edits)


def build(base,*,pads=None):
    check(r.sha(base)==PARENT,'Wrong Saffron A source')
    return anise.join(base,base,event(base,pads=pads)['edits'])


def joined(image,*,pads=None):
    return anise.join(image,image,event(image,pads=pads)['edits'])


def verify_probes(root,base,image,*,additional=()):
    """Pass the usual pre-4D8 parent and all extra event records, including B5E."""
    from . import throne_promise as probe
    low=probe.x.markers
    def with_b5e(cart):
        marks=low(cart)
        start,bank,end=a.event_direct.SLOT.unpack_from(cart,SLOT)
        if bank:
            check((bank<<16)|start==START and start<end<(END&65535),'Unexpected B5E selector')
            fresh=[START+8*i+j for i,v in enumerate(cart[0x5d3210:0x5d3330])for j in range(8)if v&(1<<j)]
            check(all(pc<(0x530000|end) for pc in fresh),'Marker after B5E')
            return marks+fresh
        return marks
    # Castle's verifier adds 4D9 after our markers. Sort after the merge.
    old=probe.verify_probes
    def ordered(folder,b,c):
        current=probe.x.markers
        with patch.object(probe.x,'markers',lambda x: sorted(current(x))):
            return old(folder,b,c)
    with patch.object(probe.x,'markers',with_b5e),patch.object(probe,'verify_probes',ordered):
        return castle.verify_probes(root,base,image,additional=additional)


SHA='4c10a3ab372208e007d77f1197c138be1495805a7436db27fa24f3998b5ca428'
EDITS=('Thomas','W','WW','I','WWWWWWWW')
TIMES={
    'original':'8ca058535558885414cd9f1ba48d76a9f9ef0a70f6daabb4091a8de22267a977',
    'english':'a38a66711e4d19fb40d14230cf73e5cee6ed3b4932e4793b12e237f0b1cbc003',
    'joint':'404ca2a5412394109fd3ef2a0821d6a82bfacfb62dd6a9072fc49bb13ae75b52',
}


def source_names():
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        for kind,key,text in [('characters',4,'Thomas'),('places',1,'Pidona'),('places',10,'Myules')]:
            row=db.execute('SELECT en FROM strings WHERE category=? AND id=?',(kind,key)).fetchone()
            check(row==(text,),'Changed Steam name '+text)
        # The same incident in the remaster's Thomas narrative names both men.
        source=db.execute("SELECT ja,en FROM strings WHERE category='narrative' AND id=100171").fetchone()
        check(source and r.sha(''.join(source).encode())=='9fe598ab96bb802bb74919d1fe6653d416d7d1c5aeed4e22028d000d27c8cb54'
              and 'Ludwig' in source[1] and 'Clemens' in source[1],'Changed family name source')


def record(root=ROOT):
    from . import throne_promise as probe
    base=parent()
    image=build(base)
    capture(root/'control',base)
    capture(root/'candidate',image,'',EN+FIELD,'','english')
    raw=root/'control/s112300.bin'
    for key in EDITS:
        capture(root/('name-'+key),image,raw,EN+(114405,),key,'english')
    capture(root/'original-trial',image,raw,EN[:-3]+(113338,113368,113398,114405,115609))
    capture(root/'joint-jp',base,raw,JP+(114406,),'','joint')
    capture(root/'joint-en',image,raw,EN+(114406,),'','joint')
    probe.probes(root/'candidate',image)


def verify_standalone_probes(root=ROOT):
    base=q.s.road.parent()
    image=build(parent())
    extras=q.s.events(base)+[q.s.victory.compile_event(q.a.read(),paired=True),
                            q.port.event(q.port.parent(),timed=True),event(parent())]
    return verify_probes(root/'candidate',base,image,additional=extras)


def ink(folder,hero='Luna'):
    from PIL import Image
    pages=[p for group in PAGES.values()for p in group]
    tops=(103,119,119,135,95,103,119,103,119,95,103,95,111,111)
    check(len(pages)==len(tops)==len(EN),'Bad page count')
    total=0
    for n,(frame,page,top)in enumerate(zip(EN,pages,tops)):
        with Image.open(folder/f't{frame}.png')as pic:
            im=pic.convert('RGB')
        x=80 if n in (4,9)else 16
        for j,text in enumerate(page):
            text=text.replace('Thomas',hero)
            pixels=132 if n in (4,9,11,12,13)else 214
            points,width=a.name_window.latin.compose(text,a.batch.FONT)
            actual={(i,k)for i in range(pixels)for k in range(16)
                    if im.getpixel((x+i,top+j*16+k))==(255,255,255)}
            check(actual==points and width<=pixels,f'Changed page {frame} row {j} for {hero}')
            if n==0:
                gap=min(i for i,k in actual if i>=93)-max(i for i,k in actual if i<93)-1
                check(gap==5,'Changed gap before hero name')
            total+=1
    return total


def rows(folder,digest,mode,stop=t.STOP):
    check((folder/'sha256.txt').read_text().strip()==digest,'Wrong cartridge '+folder.name)
    data=[l.split() for l in (folder/'field.tsv').read_text().splitlines()]
    keys=tape(mode)
    check(r.sha(keys)==TIMES[mode] and len(data)==stop-STATE and all(len(row)==17 and int(row[0])==i and
          int(row[-1])==keys[i] for i,row in enumerate(data,STATE)),'Wrong controller schedule '+folder.name)
    return data


def live(info,trace,hero):
    calls=[]
    for name,addr in info['names']:
        if name=='Thomas' and hero!='Thomas':
            actor=info['actors']
            for code in (actor[1:] if len(hero)<=2 else actor[:1]):
                calls.append((code,name_entry.encode(hero)))
        else:
            calls.append((addr,bytes.fromhex(TOKENS[name][2])))
    names=[v for v,u in zip(trace[1:1150],trace[:1149]) if v[5]=='7ED56D' and u[5]!=v[5]]
    check(len(names)==len(calls),'Missing live name')
    for row,(pc,raw)in zip(names,calls):
        check(row[1]=='B5E' and row[8]=='1' and row[9]==f'{pc:06X}' and row[10]=='B8E5'
              and int(row[6],16)==0xd56d+len(raw) and bytes.fromhex(row[11]).startswith(raw),
              'Changed name source at '+row[0])
    check(all(trace[stamp-STATE][5]==f'{addr:06X}' for stamp,addr in zip(EN,info['pauses'])),
          'Page missing on '+hero)


def save_check(folder):
    for tick,balance in [(STATE,2120),(113430,3120),(114405,3120),(119350,3120),(123400,3120)]:
        state=(folder/f's{tick}.bin').read_bytes()
        ram=state.split(b'RAM:131072:')[1][:0x20000]
        check(len(ram)==0x20000 and ram[0xf319]==1 and ram[0xf000]==3 and
              ram[0xf300:0xf308]==name_entry.encode('Luna    ') and
              int.from_bytes(ram[0xf31a:0xf31c],'little')==balance,'Bad party or gold')


def progress(control,trial):
    check(len(control)==len(trial)and all(x[:5]==y[:5] and x[7]==y[7] and x[12:15]==y[12:15]
          for x,y in zip(control,trial)),'Event, map, position, depth, clock, RNG or party drift')
    check(control[113377-STATE][5:8]==['FCD2E3','D2EB','1'] and
          trial[113377-STATE][5:8]==['53B8DD','B8E5','1'] and
          trial[113379-STATE][5:8]==['53B8E5','B8E5','0'],'Wrong grant or transfer time')


def verify(root=ROOT):
    base=parent()
    check(r.sha(build(base))==SHA,'Changed standalone image')
    info=event(base)
    left,right=root/'control',root/'candidate'
    control=rows(left,PARENT,'original')
    trial=rows(right,SHA,'english')
    for folder in (left,right):
        save_check(folder)
    progress(control,trial)
    check(trial[-1][1:8]==['531','000','216','168','534FE2','4FE2','0'] and
          all(x[5:9]==y[5:9] for x,y in zip(control[114863-STATE:],trial[114863-STATE:])),
          'Failed to reach the later events')
    live(info,trial,'Luna')
    lines=ink(right)
    for key in EDITS:
        folder=root/('name-'+key)
        trace=rows(folder,SHA,'english',114405)
        live(info,trace,key)
        check(ink(folder,key)==lines and trace[113379-STATE][7]=='0','Changed edited route')
    for stamp in FIELD[:-1]:
        frame=f't{stamp}.png'
        check((left/frame).read_bytes()==(right/frame).read_bytes(),f'Unexpected pixels at {stamp}')
    progress(rows(root/'joint-jp',PARENT,'joint',114406),rows(root/'joint-en',SHA,'joint',114406))
    old=rows(root/'original-trial',SHA,'original',115609)
    check(old[113379-STATE][7]=='1' and old[113409-STATE][5:8]==['53B8E5','B8E5','0'],
          'Wrong extra Steam pause on old inputs')
    movements=[(folder/'movement.tsv').read_text().splitlines() for folder in (left,right)]
    check(all(len(m)==t.STOP-114405 for m in movements),'Incomplete actor log')
    drift=[i for i,(l,m) in enumerate(zip(*movements),114405)if l!=m]
    check(len(drift)==6326 and drift[0]==131089,'Changed pedestrian motion in the isolated test')
    return dict(ticks=len(trial),pauses=len(EN),rows=lines,edits=len(EDITS),npc_changes=len(drift))


def gallery(root=ROOT):
    """Write local original-size screenshots with page and input annotations."""
    from html import escape
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thomas leaves Sinon</title><style>
body{font:17px/1.5 system-ui;margin:2rem auto;padding:0 2vw;max-width:1080px;color:#dfedff;background:#131923}
h1,h2,h3{color:#ffe3aa;line-height:1.2}p{max-width:77ch}
section{padding:1rem 0;border-top:1px solid #465366}
div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:1.1rem}
img{width:100%;max-width:512px;image-rendering:pixelated}figure{margin:0}figcaption{color:#afc6df}
a{color:#a1e8de}</style><main><h1>Thomas leaves Sinon</h1>
<p>Two Snes9x recordings follow Thomas from power-on. His player name is Luna.
Each pair shows the same part of the conversation. The Steam letter request has
one more pause, so its two English pages share a Japanese reference frame.</p>
<p><a href="#travel">After the farewell</a> · <a href="#names">Name checks</a></p>''']
    def compare(title,captures,description=''):
        figures=[]
        for folder,stamp,label in captures:
            file=f'{folder}/t{stamp}.png'
            check((root/file).is_file(),'Missing image '+file)
            figures.append(f'<figure><img loading="lazy" src="{file}" alt="{escape(label)} · {stamp}">'
                           f'<figcaption>{escape(label)} · frame {stamp:,}</figcaption></figure>')
        page.append(f'<section><h3>{escape(title)}</h3><div>{"".join(figures)}</div>')
        if description:
            page.append(f'<p>{escape(description)}</p>')
        page.append('</section>')
    pages=[(line,k,text)for line,paragraph in PAGES.items() for k,text in enumerate(paragraph,1)]
    for (line,k,lines),jp,en in zip(pages,JP+(JP[-1],),EN):
        compare(f'{line} · Page {k}',[('control',jp,'Saffron A'),('candidate',en,'English')],
                ' '.join(lines).replace('Thomas','Luna'))
    page.append('''<h2 id="travel">After the farewell</h2>
<p>Both parties receive 1,000 aurums on the same tick and reach the same door.
The last pair shows a difference in pedestrian positions in the standalone trial.
The hero’s position, money and party match.</p>''')
    for title,stamp in [('Through Myules',115609),('At the ferry',117435),
                        ('At the Pidona dock',121858),('Near the inn',131820),('On the street',137415)]:
        compare(title,[('control',stamp,'Saffron A'),('candidate',stamp,'English')])
    page.append('''<h2 id="names">Assisted name checks</h2><p>Each replay resumes before the
conversation and substitutes the hero’s name. Every version has five blank
pixels between the comma and the name.</p>''')
    compare('Thomas and the typed name Luna', [('name-Thomas',EN[0],'Original Thomas bytes'),
                                               ('candidate',EN[0],'Luna · controller')])
    for x,y in [('I','W'),('WW','WWWWWWWW')]:
        compare('Keyboard names',[('name-'+key,EN[0],key)for key in (x,y)])
    path=root/'index.html'
    path.write_text(''.join(page)+'</main></html>')
    return path


if __name__=='__main__':
    worker(*sys.argv[1:])
