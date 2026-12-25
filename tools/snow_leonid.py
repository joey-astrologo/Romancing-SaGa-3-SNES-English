"""Castle Leonid on the Thomas controller route."""
import ctypes
import json
from pathlib import Path
import re
import sys
from unittest.mock import patch

from . import thomas_pidona as t, pidona_muse as door
from .remaster import check

g,r=t.loanne_gate,t.r
a=g.a
ROOT=r.WORK/'snow-leonid'
PARENT,SOURCE=t.IMAGES['snow']
GATE,GATE_MASK=0x532a80,0x540550
VISIT,MASK=0x539c00,0x5d1100
AREAS={
    GATE:(0x532b00,'c639770475cb47698b2229d2302ff6cdfbc037d0ead39975d02ccd33add1361e'),
    VISIT:(0x53a800,'9ab0aeda8c6d0b74fc8d233cd6a611cd60bc0d5f4c58a4084576202b17080ff0'),
    0x5d1000:(0x5d17c0,'75e77ca49363731dafe489a2c60d34c4f135766234c59e9d02278254123c8aa8'),
    0x5d2980:(0x5d2e00,'ed932644eb3b8217587e4f2888dae42c45445df7840c5b41c4270e5ce66db023'),
    0x5d3380:(0x5d3800,'b8f5d6ecf92bb87e80b5864e8173f41583194f4223ba2e96cbeda3b15f533695'),
}


def guard(base,event,ranges):
    org=r.rom_bytes()
    lo,hi,digest=t.SCRIPTS[event]
    slot=g.f.TABLE+5*event
    check(base[lo:hi]==org[lo:hi] and r.sha(base[lo:hi])==digest and
          base[slot:slot+5]==bytes(5),'Changed Leonid event')
    banks=bytes(set(k>>16 for k in ranges))
    refs=rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..['+banks+rb']))'
    for start in ranges:
        end,h=AREAS[start]
        check(r.sha(base[start:end])==h and base[start:end]==org[start-0x400000:end-0x400000],
              f'Changed mirror {start:X}')
    for k in range(3072):
        left,bank,right=a.event_direct.SLOT.unpack_from(base,g.f.TABLE+5*k)
        if bank:
            entry=(bank<<16)|left
            limit=(bank<<16)|right
            check(all(entry>=AREAS[area][0] or limit<area for area in ranges),'Overlapping event allocation')
    for data in (org,base):
        for m in re.finditer(refs,data,re.S):
            dest=int.from_bytes(m[1],'little')
            check(not any(k<=dest<AREAS[k][0] for k in ranges),f'Possible reference {m.start():X} to {dest:X}')
    return slot


def encode(text):
    return list(a.cartridge.encode_blocks(text,(a.batch.width(text)+15)//16,a.batch.FONT,limit=14))


def bitmap(start,marks):
    bits=bytearray((AREAS[start][0]-start)//8)
    for pc in marks:
        check(start<=pc<AREAS[start][0],'Marker outside castle event')
        i,b=divmod(pc-start,8)
        bits[i]|=1<<b
    return bytes(bits)


def slot_data(start,end):
    return a.event_direct.SLOT.pack(start&65535,start>>16,end&65535)


def gate(base,layout="A"):
    """Build 4D8 alone. A and C are timed, B is for visual review."""
    check(r.sha(base)==PARENT,'Wrong Snow image')
    slot=guard(base,0x4d8,[GATE])
    check(base[GATE_MASK:GATE_MASK+16]==bytes(16),'Gate mask in use')
    raw=t.source()[45561]
    check(raw=='\nShould we go in...?⏸','Changed castle greeting')
    check(layout in ("A","B","C"),"Unknown gate alignment")
    data=bytearray(base[0x3b4ac1:0x3b4ae7+int(layout!="B")])
    # Exchange part of the entry hold for the same number of skip ticks.
    # Both keep the original pause, then rejoin the native CPU phase at the door.
    delay={"A":3,"B":0,"C":5}[layout]
    data=data.replace(bytes.fromhex("2b10"),bytes([0x2b,16-delay])+bytes.fromhex("4e0150")*(2*delay))
    marks=[]
    for block in encode(("  " if layout=="C" else "")+raw[1:-1]):
        marks.append(GATE+len(data))
        data.extend(block)
    if layout=="B":
        data.extend(bytes.fromhex('4e0150'))
    data.extend(base[0x3b4af1:0x3b4afd])
    check(len(marks)==7 and len(data)<128,'Gate overflow')
    return door.n.s.redwood.yew.join(base,base,[(GATE,data+b'\0'),(GATE_MASK,bitmap(GATE,marks)),
                                               (slot,slot_data(GATE,GATE+len(data)))])


def worker(digest,checkpoint,settings,edit=""):
    shots=json.loads(settings)
    lib=a.library()
    start=72870 if checkpoint else 0
    keys=t.tape()
    if edit in ('reading','historical'):
        keys=reading_tape(edit=='historical')
        edit=''
    cart=Path('test.sfc').resolve()
    check(r.sha(cart.read_bytes())==digest,'Wrong replay image')
    def press(frame,hero):
        tick=frame+start-1
        if frame==1 and checkpoint:
            raw=Path(checkpoint).read_bytes()
            check(lib.retro_unserialize(raw,len(raw)),'Bad gate checkpoint')
        ptr=lib.retro_get_memory_data(2)
        if tick==73853 and edit:
            from . import name_entry
            check(ctypes.string_at(ptr+0xf000,1)==b'\x03','Wrong actor before assisted name probe')
            name=b'\xa4\x97\x87'+b'P'*5 if edit=='Monika' else name_entry.encode(edit.ljust(8))
            ctypes.memmove(ptr+0xf000,b'\x06',1)
            ctypes.memmove(ptr+0xf300,name,8)
        if tick in (73853,74795,75176,75668,75669,77830,78030,79000,84830,109295):
            Path(f'w{tick}.bin').write_bytes(ctypes.string_at(ptr,0x20000))
        if tick==72870 and not checkpoint:
            raw=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(raw,len(raw)),'Gate save failed')
            Path('entry.bin').write_bytes(raw.raw)
        if tick>=72870:
            ram=ctypes.string_at(ptr,0x20000)
            def val(addr,size=2):
                return int.from_bytes(ram[addr:addr+size],'little')
            log.write(f'{tick} {val(0xd51b):03X} {val(0xd0a7):03X} {val(0xd9aa)} {val(0xd9ac)} '
                      f'{val(0x78,3):06X} {val(0x7b):04X} {val(0x76,1)} {val(0x77,1)} '
                      f'{val(0xd51d,3):06X} {val(0xd520):04X} {ram[0xd56d:0xd577].hex()} '
                      f'{val(0x914)} {val(0xf30a,4)} {r.sha(ram[0xf000:0xf500])} {r.sha(ram)} {keys[tick]}\n')
        return None if keys[tick]==255 else keys[tick]
    with open("field.tsv","w") as log, patch.dict(t.core.NATURAL,{"field-thomas":{f-start:f"t{f}" for f in shots}}), \
            patch.object(t.core,"button",press):
        t.core.run(r.CORES/"snes9x_libretro.dylib",cart,r.fills()["FF"],"field-thomas")


def capture(path,image,checkpoint='',shots=(73140,73755,74125,75176),edit=""):
    g.h._capture(path,image,r.sha(image),str(checkpoint),json.dumps(shots),edit,module="tools.snow_leonid")


ENDS={45591:0x3b4b82,45617:0x3b4bc4,45640:0x3b4c08,45655:0x3b4c11,
      45658:0x3b4c55,45670:0x3b4d17,45708:0x3b4d20}
WORDS={
    45591:(('Velcome, Lady Monika.',),
           ('You are even more beautiful','than the rumors say. If I may be',
            'so bold, even your great-grandmother','Hilda would be jealous.'),
           ("Forgive me, I've yet to introduce","myself. I don't often receive",
            'guests, you see. I am the master','of this castle, Count Leonid.')),
    45617:(('It is our pleasure, Count.', 'I am Monika,', 'sister to the marquis of Loanne.'),
           ('How did you know','we would be coming?')),
    45640:(('Podorui offers little to entertain an',"experienced imagination, I'm afraid."),
           ('So I fill my time with what rumors','trickle in on loose lips and light winds.')),
    45655:((),),
    45658:(('So you are aware of the dire','situation my brother now faces...'),
           ('Do you think you could send aid','to him in some fashion?')),
    45670:(('Yes, I am aware of his predicament.', 'However, Mikhail needs not my help.'),
           ('You may rest easy while you are here,','Lady Monika.', 'Clear your head of these troubles.'),
           ('But do mind where your feet take',"you, as some of the castle's",
            'defenses and other residents can','be a bit...temperamental.'),
           ('Allow me to show you to your rooms.',)),
    45708:((),),
}
TOKENS={
    'Monika':('[*NPCname $06]','4a06','a49787'),
    'Leonid':('[*NPCname $08]','4a08','ab8697e5d9'),
    'Count':('[*NPCname $FE]','4afe','23182166'),
    'Loanne':('[*place $08]','3b08','ac82e598'),
    'Podorui':('[*place $0b]','3b0b','e3d9e5aa83'),
    'Mikhail':('[*NPCname $05]','4a05','a18785aa'),
}


def compile_visit(base,*,native=False):
    import struct
    source=t.source()
    data,marks,table,masks,names,edits,waits=bytearray(),[],bytearray(),[],[],[],[]
    keyboard,prefixes=bytearray(),bytearray()
    def pc():
        return VISIT+len(data)
    def static(text):
        for block in encode(text):
            marks.append(pc())
            data.extend(block)
    def named(text,name):
        _,code,encoded=TOKENS[name]
        token,raw=bytes.fromhex(code),bytes.fromhex(encoded)
        at=(0x3d1480+8*token[1] if token[0]==0x4a else 0x3d1dc0+10*token[1])
        check(base[at:at+len(raw)]==raw,'Changed name '+name)
        blocks=encode(text)
        n=2 if name=='Count' else len(raw)
        prefix=text.partition(name)[0]
        start=min((a.batch.width(prefix+'W')-a.batch.width('W'))//16,len(blocks)-n)
        check(start>=0,'Name wider than row')
        mask=a.name_window.default_masks(text,a.batch.FONT,len(blocks))[64*start:64*(start+n)]
        where=(0x5d1300 if not masks else masks[-1][0]+len(masks[-1][1]))
        if where<0x5d2980 and where+len(mask)>0x5d17c0:
            where=0x5d2980
        check(where+len(mask)<=0x5d2e00,'Too many name masks')
        masks.append((where,mask))
        for i,block in enumerate(blocks):
            if i==start:
                names.append((name,pc()))
                data.extend(token)
                table.extend(struct.pack('<HHH2s2s',pc()&65535,where&65535,0xd56d+len(raw),raw[:2],raw[-2:]))
            if i<start or i>=start+n:
                marks.append(pc())
                data.extend(block)
    pos=0x3b4afd
    for line,pages in WORDS.items():
        data.extend(base[pos:t.MATCHES[line]])
        pos=ENDS[line]
        exact=source[line]
        for name,(symbol,_,_) in TOKENS.items():
            exact=exact.replace(symbol,name)
        check([' '.join(v.split()) for v in exact.rstrip('⏸').split('⏸')]==[' '.join(p) for p in pages],
              f'Changed Steam text {line}')
        for pi,page in enumerate(pages):
            for i,text in enumerate(page):
                check(a.batch.width(text)<=208 and len(page)<=4,'Overfull castle page')
                if i or pi:
                    data.append(0x24)
                if 'Monika' in text:
                    # Existing 4F 5C chooses the live keyboard variant.
                    at=len(data)
                    data.extend(bytes.fromhex('4f5c060000'))
                    named(text,'Monika')
                    data.extend(bytes.fromhex('4e00'))
                    alt=len(data)
                    prefix,_,punct=text.partition('Monika')
                    count,delta=divmod(a.batch.width(prefix+'W')-a.batch.width('W'),16)
                    mask=0x3500+len(prefixes)
                    prefixes.extend(a.name_window.default_masks(prefix.rstrip(),a.batch.FONT,count+1)[-64:])
                    check(punct in '.,' and a.batch.width(prefix+'WWWWWWWW'+punct)<208,
                          'Bad keyboard name')
                    def live(shift,face):
                        data.extend(bytes.fromhex('4a06'))
                        edits.append(pc())
                        keyboard.extend(struct.pack('<HhHH',pc()&65535,shift,face,tuple(a.batch.FONT).index(punct)))
                    for short in (0,1):
                        data[at+3+short]=len(data)-at-5
                        for block in encode(prefix.rstrip())[:count]:
                            marks.append(pc())
                            data.extend(block)
                        live(delta,mask)
                        if short:
                            live(delta-16,0)
                        else:
                            data.extend(bytes.fromhex('4e00'))
                            jump=len(data)
                    data[alt-1]=len(data)-alt
                    data[jump-1]=len(data)-jump
                elif any(k in text for k in TOKENS):
                    named(text,next(k for k in TOKENS if k in text))
                else:
                    static(text)
            if line in (45640,45670) and pi+1==len(pages):
                continue
            if line==45708:
                data.extend(bytes.fromhex("4e01502b03"+"4e0150"*4))
            if native and line==45591 and pi==2:
                # Native 3C asks for the next button itself. Make the
                # handoff a single confirmation, with the same short hold.
                waits.append((line,pi,pc()+5))
                data.extend(bytes.fromhex('2b01'))
            else:
                waits.append((line,pi,pc()))
                data.append(0x2c)
        check(sum(k==line for k,_,_ in waits)==exact.count('⏸'),'Changed Steam pauses')
    data.extend(base[pos:0x3b4d44])
    lead=bytes.fromhex('480003017b011720')
    # Keep the two animation cues on their native ticks on the reference tape.
    first=next(p for line,_,p in waits if line==45655)-VISIT
    last=next(p for line,_,p in waits if line==45708)-VISIT
    check(data[first-8:first]==data[last-25:last-17]==lead,'Changed stage cues')
    cut=next(p for line,_,p in waits if line==45640)
    at=[m for m in marks if m>cut][6]
    data[at-VISIT:first]=lead+data[at-VISIT:first-8]
    marks=[p+8 if at<=p<VISIT+first-8 else p for p in marks]
    data[last-25:last]=data[last-17:last]+lead
    # Only the older 17-press fixture splits this hold to recover snow timing.
    exit_hold=bytes.fromhex('2b20480004511f')
    check(data.count(exit_hold)==1,'Wrong chamber exit hold')
    if not native:
        data=data.replace(exit_hold,bytes.fromhex('2b1f4e01504e0150')+exit_hold[2:])
    limit=pc()
    data.append(0)
    check(pc()<=0x53a800 and len(table)==80 and len(edits)==9 and len(keyboard)==72,'Visit overflow')
    return dict(data=bytes(data),marks=marks,names=names,masks=masks,table=bytes(table),events={0x4d9:(VISIT,limit)},
                edits=edits,waits=waits,keyboard=bytes(keyboard),prefixes=bytes(prefixes),limit=limit)


def reader(info,extra=0):
    import tempfile
    import subprocess
    options=[]
    for k,addr in zip(('Limit','LastCell','Extra'),(info['limit'],info['marks'][-1],extra)):
        options.extend(['-D',f'{k}={addr&65535}'])
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        (folder/'link').write_text('[objects]\ncode.o\n')
        subprocess.run(['wla-65816',*options,'-o','code.o',r.ROOT/'asm/snow_leonid.asm'],cwd=tmp,check=True)
        subprocess.run(['wlalink','-b','link','code.bin'],cwd=tmp,check=True)
        code=(folder/'code.bin').read_bytes()
    check(len(code)<=0x2480 and not any(code[256:0x2380]),'Castle reader too long')
    return code


def build(base,layout='A',extra=0,*,native=False):
    """Build the earlier 17-press fixture by default. Use preferred() for play."""
    gated=gate(base,layout)
    slot=guard(gated,0x4d9,[VISIT,0x5d1000,0x5d2980,0x5d3380])
    check(r.sha(gated[0x542000:0x542100])=='122e8a3119626c2ae4c22b1915fdcf5095b2b186258f8da0e4e3b8cb83524972'
          and gated[0x5423f0:0x5423f4]==bytes.fromhex('5c404753')
          and gated[0x5ec044:0x5ec048]==bytes.fromhex('5c2a2154')
          and gated[0x5ec11f:0x5ec123]==bytes.fromhex('5cc087ef'),'Changed high bank or name hooks')
    info=compile_visit(base,native=native)
    code=reader(info,extra)
    return door.n.s.redwood.yew.join(gated,gated,[
        (slot,slot_data(VISIT,info['limit'])),(VISIT,info['data']),(MASK,bitmap(VISIT,info['marks'])),
        (0x542021,b'\x3e'),(0x542060,bytes.fromhex('5c00105d')),
        (0x5ec044,bytes.fromhex('5c40105d')),(0x5ec11f,bytes.fromhex('5cc0105d')),
        (0x5423f0,bytes.fromhex('5c80335d')),(0x5d3380,code[0x2380:]),
        (0x5d3480,info['keyboard']),(0x5d3500,info['prefixes']),(0x5d1000,code[:256]),(0x5d1280,info['table']),*info['masks']])


def preferred(base,layout='A'):
    """Use the native 3C confirmation at the first change of speaker."""
    check(layout in ('A','C'),'Unverified welcome layout')
    return build(base,layout,native=True)


GATES={
    'A':'ebd13fde352f21a5f55f3a08b436b21fdb445b46215954b8a3542ecdae6d6c20',
    'B':'19c8840dcd994113dbe6be5ef7c12182b68d3973baa15bef4040f4cceb26547c',
    'C':'1491dc79a4843c9fbc851c0bd4dfb579e9c6299ff40dacbb72353fce1bbb4ae3',
}
MARGINS={'snow':(25,43),'A':(26,41),'B':(10,57),'C':(34,33)}
GATE_SHOTS=(73140,73755,74125,75176,75669,84000,84987,87641,100301,109295,126601,132138,136036,t.STOP)


def gate_info(image):
    lo,bank,end=a.event_direct.SLOT.unpack_from(image,g.f.TABLE+5*0x4d8)
    check((bank<<16)|lo==GATE and end in (0x2ae5,0x2ad5,0x2af3),'Unexpected gate slot')
    bits=image[GATE_MASK:GATE_MASK+16]
    marks=[GATE+i for i in range(128) if bits[i//8]&(1<<(i%8))]
    check(len(marks)==7 and all(0x50<=image[pc]<0x60 for pc in marks),'Bad gate markers')
    limit=0x530000|end
    check(image[limit-12:limit+1]==bytes.fromhex('2c2a4f25480003803201172000'),'Bad gate exit')
    return dict(marks=marks,events={0x4d8:(GATE,limit)},pauses=[limit-12])


def margins(path):
    from PIL import Image
    with Image.open(path) as image:
        im=image.convert('RGB')
    check(im.size==(256,224) and all(im.getpixel((x,157))==(255,255,180) for x in (54,217)),
          'Gate window moved')
    columns=[x for x in range(59,213) if any(im.getpixel((x,y))==(255,255,255) for y in range(151,166))]
    check(columns,'Missing gate ink')
    return min(columns)-55,216-max(columns)


def record_gate(layout,root=ROOT):
    check(layout in ('A','C'),'Only the indented and centered versions are timed')
    capture(root/('gate-'+layout),gate(SOURCE.read_bytes(),layout),shots=GATE_SHOTS)


def verify_gate(layout,root=ROOT):
    check(layout in ('A','C'),'Unsupported gate recording')
    image=gate(SOURCE.read_bytes(),layout)
    info=gate_info(image)
    path=root/('gate-'+layout)
    control=t.ROOT/'snow'
    check((path/'sha256.txt').read_text()==r.sha(image)==GATES[layout] and
          (control/'sha256.txt').read_text()==PARENT,'Wrong gate pair')
    check(r.sha((path/'entry.bin').read_bytes())==r.sha((root/'cold/entry.bin').read_bytes())==
          '6edf4e8cdd8e8b886dfd241c3bd75323853868f43e2266e0624473457f36ccbe','Changed castle approach')
    keys=t.tape()
    check(r.sha(keys)==t.TAPE,'Wrong Thomas tape')
    wait=info['pauses'][0]
    with (path/'field.tsv').open() as trial,(control/'field.tsv').open() as ref:
        for tick in range(t.STOP):
            before=next(ref).split()
            if tick<72870:
                continue
            row=next(trial).split()
            check(row[:5]==before[:5] and row[7:9]==before[7:9] and
                  row[0]==str(tick) and row[-1]==before[-1]==str(keys[tick]),
                  f'Gate field changed at {tick}')
            if 72896<=tick<73383:
                pc=int(row[5],16)
                check(GATE<=pc<=wait+12 and row[6]==f'{wait+12&65535:04X}' and
                      (pc==wait)==(73019<=tick<=73207) and (pc==wait)==(before[5]=='FB4AF1'),
                      f'Gate wait or pointer at {tick}')
            else:
                check(row[5:7]==before[5:7],f'Changed cursor at {tick}')
            if tick<72896 or tick>=74047:
                check(row[-2]==before[-2],f'Unexpected gate WRAM at {tick}')
        check(not trial.read() and not ref.read(),'Extra frames')
    for frame in GATE_SHOTS:
        file=f't{frame}.png'
        if frame==73140:
            check(margins(path/file)==MARGINS[layout] and margins(control/file)==MARGINS['snow'],
                  'Gate spacing mismatch')
        else:
            check((path/file).read_bytes()==(control/file).read_bytes(),f'Changed shot at {frame}')
    return dict(layout=layout,wait=(73019,73207),margins=MARGINS[layout],matched=t.STOP-74047)


def gate_gallery(root=ROOT):
    """Put the two checked replays beside the flush-left layout diagnostic."""
    html=['''<!doctype html><meta charset=utf-8><title>Castle Leonid entrance</title>
<style>body{background:#1d1e24;color:#ecedf8;font:18px system-ui;margin:2em auto;width:min(95%,1080px)}
section{display:flex;gap:1.5em;flex-wrap:wrap}figure{margin:0;flex:1 1 400px}
img{width:100%;max-width:512px;image-rendering:pixelated}h2{font-size:20px}</style>
<h1>Castle Leonid entrance</h1>
<p>All three English layouts keep the blank top line and Steam’s question.
The SFC leaves one character space on the left. Each image shows tick 73140 in Snes9x.</p>
<p>Margins count clear pixels from the white text to the yellow borders on each side.</p><section>''']
    for key,label,path in [('A','A · Original 16 px indent','gate-A'),('B','B · Flush left','B'),
                           ('C','C · Centered','gate-C'),('snow','Japanese reference','cold')]:
        left,right=margins(root/path/'t73140.png')
        check((left,right)==MARGINS[key],'Changed castle preview')
        html.append(f'<figure><h2>{label} · {left} left, {right} right</h2>'
                    f'<img src="{path}/t73140.png" alt="{label}"></figure>')
    html.append('''</section><p>Thomas and the party reach the castle from power-on in A, C and the Japanese reference.
B uses a saved approach for a layout comparison. Only A and C were checked through Pidona.</p>''')
    path=root/'gate.html'
    path.write_text('\n'.join(html),encoding='utf-8')
    return path


VISITS={
    'A':'9d9331ef51c14cc83dd91348e71b48e38b339e5cc856197045ec410ca6aadc5a',
    'C':'77df520d12f9c964696ced7d0fab0fc5ea53c1ab9694936d0c11c1d8c814fd95',
}
VISIT_PAGES=(73920,73980,74040,74130,74160,74250,74310,74400,74430,74520,74580,74640,74700)
VISIT_STARTS=(73917,73969,74037,74111,74148,74223,74280,74368,74422,74493,74560,74636,74673)
JAPANESE=(73980,74016,74100,74130,74220,74280,74370,74430,74490,74550,74580,74640,74700)
VISIT_SHOTS=(72870,73140,73755,73879,*VISIT_PAGES,*[k for k in t.SHOTS if k>=75176])
EDITS=('Monika','I','Wi','WWW','Luna','WWWWWWWW')


def edit_frames(name):
    delay=30 if name in ('Wi','WW','WWWWW','WWWWWW','WWWWWWW','WWWWWWWW') else 0
    return tuple(k+delay for k in (73920,74130,74580))


def edited_path(root,name):
    return root/('names-'+name+('-full' if name=='Wi' else ''))


def record_visit(root=ROOT):
    base=SOURCE.read_bytes()
    image=build(base)
    capture(root/'visit-A',image,shots=VISIT_SHOTS)
    raw=root/'cold/entry.bin'
    capture(root/'native',base,raw,(73140,*JAPANESE,75176,75669))
    for name in EDITS:
        capture(edited_path(root,name),image,raw,(73140,*edit_frames(name),75176,75669),name)


def check_row(path,text,top):
    from PIL import Image
    expected,width=a.name_window.latin.compose(text,a.batch.FONT)
    with Image.open(path) as im:
        im=im.convert('RGB')
    # Exclude the native advance arrow at the far right of the fourth row.
    actual={(x,y) for x in range(216) for y in range(16)
            if im.getpixel((16+x,top+y))==(255,255,255)}
    check(width<=208 and expected==actual,f'Castle ink changed at {path.name}, y={top}')


def verify_text(path,frames=VISIT_PAGES):
    # On pause the window retains up to four rows, including preceding text.
    groups=(row for pages in WORDS.values() for row in pages if row)
    starts=(55,55,55,55,87,55,87,55,87,55,71,55,103)
    count=0
    for frame,top,lines in zip(frames,starts,groups):
        for n,text in enumerate(lines):
            check_row(path/f't{frame}.png',text,top+16*n)
            count+=1
    return count


def verify_names(path,info,edit=None):
    from .name_entry import encode as typed
    expected=[]
    for j,(name,addr) in enumerate(info['names']):
        if name=='Monika' and edit and edit!='Monika':
            i={0:0,3:3,7:6}[j]
            indexes=(i+1,i+2) if len(edit)<=2 else (i,)
            expected.extend((info['edits'][k],typed(edit)) for k in indexes)
        else:
            expected.append((addr+2,bytes.fromhex(TOKENS[name][2])))
    seen=0
    with (path/'field.tsv').open() as file:
        for s in file:
            row=s.split()
            if int(row[0])>75176:
                break
            if row[5]!='7ED56D':
                continue
            addr,raw=expected[seen]
            check(row[1]=='B4B' and row[8]=='1' and int(row[9],16)==addr and
                  int(row[10],16)==info['limit']&65535 and int(row[6],16)==0xd56d+len(raw) and
                  bytes.fromhex(row[11]).startswith(raw),'Changed castle name')
            seen+=1
    check(seen==len(expected),'Missing live name')
    if edit:
        for tick,text,top in zip(edit_frames(edit),('Velcome, Lady Monika.','I am Monika,','Lady Monika.'),(55,71,87)):
            check_row(path/f't{tick}.png',text.replace('Monika',edit),top)
    return seen


def verify_visit(root=ROOT,*,native=False):
    path=root/('single-A' if native else 'visit-A')
    base=SOURCE.read_bytes()
    info=compile_visit(base,native=native)
    digest=(PREFERRED if native else VISITS)['A']
    check(r.sha(build(base,native=native))==digest==(path/'sha256.txt').read_text(),'Wrong visit')
    check((path/'entry.bin').read_bytes()==(root/'cold/entry.bin').read_bytes(),'Changed approach')
    verify_gate('A',root)
    check((root/'native/sha256.txt').read_text()==PARENT,'Wrong Japanese reference')
    waits={f'{addr:06X}':[]for _,_,addr in info['waits']}
    ticks=0
    with (root/'gate-A/field.tsv').open() as control,(path/'field.tsv').open() as trial:
        for tick in range(72870,t.STOP):
            before=next(control).split()
            row=next(trial).split()
            check(row[:5]==before[:5] and row[7]==before[7] and row[12:15]==before[12:15]
                  and row[-1]==before[-1],f'Changed field, clock, RNG or party at {tick}')
            if tick<73383 or tick>=75260:
                check(row[5:9]==before[5:9],f'Changed field cursor at {tick}')
            if row[5] in waits:
                waits[row[5]].append(tick)
            ticks+=1
        check(not trial.read(),'Extra visit frames')
    expected=[list(range(x,y+1))for x,y in zip(VISIT_STARTS,VISIT_PAGES)]
    if native:
        expected[2]=list(range(74044,74075))
    check(list(waits.values())==expected,
          'Changed welcome timing')
    for tick in t.SHOTS:
        if tick>=75176:
            shot=f't{tick}.png'
            check((path/shot).read_bytes()==(t.ROOT/'snow'/shot).read_bytes(),f'Changed later frame {tick}')
    for tick in (84830,109295):
        raw=f'w{tick}.bin'
        first,second=[(p/raw).read_bytes() for p in (path,t.ROOT/'snow')]
        check(len(first)==len(second)==131072 and
              [i for i,(x,y) in enumerate(zip(first,second)) if x!=y]==
              [*range(0x170,0x177),0xd5b2,0xd5b4,0xd5c6,0xd5c8,0xd5ca,0xd5cc],
              'Unexpected post-castle WRAM difference')
    names=verify_names(path,info)
    cases=EXTENDED if native else EDITS
    for name in cases:
        folder=root/('assist-'+name) if native else edited_path(root,name)
        check((folder/'sha256.txt').read_text()==digest,'Wrong edited trial')
        verify_names(folder,info,name)
    return dict(ticks=ticks,waits=len(waits),rows=verify_text(path),names=names,assisted=len(cases))


def verify_probes(root,base,image,*,additional=()):
    """Verify all original selector rows and both halves of the 53 dispatch."""
    from . import throne_promise as probe
    control=probe.x.markers
    entry=gate_info(image)
    limit=a.event_direct.SLOT.unpack_from(image,g.f.TABLE+5*0x4d9)[2]
    visit=compile_visit(base,native=(limit==0xa2c1))
    check(image[VISIT:visit['limit']+1]==visit['data'],'Changed visit')
    starts=control(base)
    events={}
    marks=set(starts)
    for record in (entry,visit,*additional):
        check(not set(events).intersection(record['events']),'Duplicated event')
        events.update(record['events'])
        check(marks.isdisjoint(record['marks']),'Shared marker')
        marks.update(record['marks'])
    def combined(cart):
        high=[VISIT+8*i+k for i,byte in enumerate(cart[MASK:MASK+384]) for k in range(8) if byte&(1<<k)]
        return control(cart)+high
    with patch.object(probe,'compile_event',return_value=dict(events=events,bits=sorted(marks))), \
         patch.object(probe.x,'markers',combined):
        return probe.verify_probes(root,base,image)


def gallery(root=ROOT):
    groups=(
        ('45561 · At the gate',(73140,),(73140,)),
        ('45591 · The welcome',(73980,74016),VISIT_PAGES[:3]),
        ('45617 · Monika introduces herself',(74100,74130),VISIT_PAGES[3:5]),
        ('45640 / 45655 · How the rumors traveled',(74220,74280),VISIT_PAGES[5:7]),
        ('45658 · A request for help',(74370,),VISIT_PAGES[7:9]),
        ('45670 / 45708 · Reassurance and a warning',(74430,74490,74550,74580,74640,74700),VISIT_PAGES[9:]),
        ('Back in the hall',(75176,),(75176,)),
    )
    html=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Castle Leonid · Thomas’s visit</title>
<style>body{margin:2rem auto;width:min(95%,1080px);background:#16191e;color:#eff3fa;font:17px/1.45 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr));gap:2rem}
figure{margin:0 0 1.4rem}img{width:100%;max-width:512px;display:block;image-rendering:pixelated}
figcaption,p{color:#d0d8e3}h2{border-top:1px solid #536073;padding-top:1.5rem}
a{color:#a1dfff}h3{margin-top:0}strong{color:#fff}</style>
<h1>Thomas visits Castle Leonid</h1>
<p>The party reaches the gate from Podorui and meets Count Leonid.
English follows the Steam lines, including the greeting “Velcome.” Compare the
<a href="gate.html">three entrance layouts</a>.</p>
<p>These are Snes9x frames. The English playthrough starts from power-on.
The Japanese reference replays the same buttons from the saved approach.
The columns follow each speech in order. Scrolls and pauses fall in different places. On the slower replay the original and the English both require 16 presses and return control at frame 76,776.</p>''']
    def shot(path,tick):
        src=path/f't{tick}.png'
        check(src.is_file(),'Missing '+str(src))
        return (f'<figure><img alt="Snes9x frame {tick}" src="{src.relative_to(root)}">'
                f'<figcaption>Frame {tick:,}</figcaption></figure>')
    for title,before,after in groups:
        html.append(f'<h2>{title}</h2><section>')
        for label,folder,frames in [('Japanese','native',before),('English','single-A',after)]:
            html.append(f'<div><h3>{label}</h3>')
            html.extend(shot(root/folder,tick) for tick in frames)
            html.append('</div>')
        html.append('</section>')
    html.append('''<h2>Assisted name checks</h2>
<p>The following captures substitute Monika as the player in the hall.
They check the live lookup, spacing and punctuation. These are separate from the Thomas playthrough.</p>
<section>''')
    for name in EXTENDED:
        html.append(f'<div><h3>{name}</h3>')
        html.extend(shot(root/('assist-'+name),k) for k in edit_frames(name))
        html.append('</div>')
    html.append('</section></html>')
    path=root/'index.html'
    path.write_text('\n'.join(html),encoding='utf-8')
    return path


READ_FRAMES=tuple(range(73980,73980+16*180,180))


def reading_tape(historical=False):
    keys=bytearray(t.tape())
    keys[73853:]=bytes([255])*(len(keys)-73853)
    for tick in READ_FRAMES+((76860,) if historical else ()):
        keys[tick-1:tick+2]=bytes([t.core.A])*3
    return bytes(keys)



PREFERRED={
    'A':'946d4ba7987b6c1171ea552282d491e4b1a6fac7a86c570cf9cc412dbc5029a4',
    'C':'ccba626ef25f5857a64989f28918e5e965ba4fe7e71118a79628a5d7008605b3',
}
EXTENDED=(*EDITS,'WW','WWWWW','WWWWWW','WWWWWWW')
SLOW_SHOTS=tuple(READ_FRAMES[i] for i in (0,1,2,3,4,6,7,9,10,12,13,14,15))


def record_preferred(root=ROOT):
    from . import throne_promise as probe
    base=SOURCE.read_bytes()
    image=preferred(base)
    capture(root/'single-A',image,shots=VISIT_SHOTS)
    raw=root/'cold/entry.bin'
    for k in EXTENDED:
        capture(root/('assist-'+k),image,raw,(73140,*edit_frames(k),75176,75669),k)
    for label,test in [('natural',image),('native',base),('historical',build(base))]:
        frames=SLOW_SHOTS if label=='natural' else ()
        capture(root/('slow-'+label),test,raw,(73140,*frames,77160),
                'historical' if label=='historical' else 'reading')
    probe.probes(root/'single-A',image)


def verify_reading(root=ROOT):
    # The four switches use 3C. Three immediately follow explicit 2C pauses.
    cases=(
        ('native',PARENT,'4B65 4B85 4BA7 4BC3 4BC7 4BDE 4C10 4C14 4C54 4C58 4C66 4C88 4CAB 4CC6 4CF6 4D1F'),
        ('historical',VISITS['A'],'9C7A 9D45 9E01 9E05 9E77 9EB5 9EB9 9F20 9FA6 9FAA A015 A072 A076 A0DD A178 A244 A29B'),
        ('natural',PREFERRED['A'],'9C7A 9D45 9E06 9E78 9EB6 9EBA 9F21 9FA7 9FAB A016 A073 A077 A0DE A179 A245 A29C'))
    result={}
    for label,digest,points in cases:
        path=root/('slow-'+label)
        check((path/'sha256.txt').read_text()==digest,'Wrong reading test')
        ticket=reading_tape(label=='historical')
        tape=[x.split()for x in (path/'field.tsv').read_text().splitlines()]
        check([int(v[-1])for v in tape]==list(ticket[72870:77160]),'Wrong reading taps')
        taps=[i for i in range(73900,77160) if ticket[i]==t.core.A and ticket[i-1]==255]
        bank='FB' if label=='native' else '53'
        check([tape[i-72870][5]for i in taps]==[bank+p for p in points.split()],'Changed handoff')
        end=next(int(x[0]) for x in tape if x[1]=='B49' and x[7]=='0')
        check(end==taps[-1]+97 and tape[-1][1:5]==['B49','220','248','376'],'Changed reading exit')
        result[label]=(len(taps),end)
    check(verify_text(root/'slow-natural',SLOW_SHOTS)==32,'Wrong slower drawing')
    return result


if __name__=='__main__':
    worker(*sys.argv[1:])
