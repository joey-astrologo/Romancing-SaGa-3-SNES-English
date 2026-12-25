"""Study the guest rooms in Castle Leonid."""
import ctypes
import json
from pathlib import Path
import re
import sqlite3
import struct
import sys
from contextlib import closing
from unittest.mock import patch
from . import basil, basil_sinon as prev, thyme_kitchen as kitchen, name_entry
from .remaster import check

t,r,a,g=prev.t,prev.r,prev.a,prev.g
ROOT=r.WORK/'thyme-castle'
ENTRY=75176
POINT=basil.FINAL/'route/s75176.bin'


def worker(digest,state,frames,keys,actor='-1',name='Luna'):
    actor=int(actor)
    restore=[]
    check(keys=='guest','Unexpected guest tape')
    raw=route(actor)
    if not state:
        raw=kitchen.tape()[:ENTRY]+raw
    lib=a.library()
    cart=Path('test.sfc').resolve()
    start=int(Path(state).stem[1:]) if state else 0
    check(r.sha(cart.read_bytes())==digest,'Unexpected cartridge')
    def press(frame,hero):
        tick=frame+start-1
        if frame==1 and state:
            saved=Path(state).read_bytes()
            check(lib.retro_unserialize(saved,len(saved)),'Bad map checkpoint')
        ptr=lib.retro_get_memory_data(2)
        if tick>=ENTRY:
            ram=ctypes.string_at(ptr,0x20000)
            if tick==76369 and actor>=0:
                check(ram[0xf485]==0xa0 and ram[0xf000:0xf280:0x80]==bytes([3,0,1,2,6]),'Wrong role before 4DB')
                def replace(where,blob):
                    restore.append((where,ram[where:where+len(blob)]))
                    ctypes.memmove(ptr+where,blob,len(blob))
                replace(0xf485,b'\xc0')
                party=[6,actor]+[k for k in (3,0,1,2) if k!=actor]
                for j,k in enumerate(party):
                    replace(0xf000+j*128,bytes([k]))
                replace(0xf300,bytes.fromhex('a497875050505050')if name=='Monika'else name_entry.encode(name.ljust(8)))
            if restore and ram[0xd51b:0xd51d]==bytes.fromhex('dd04'):
                for dest,data in restore:
                    ctypes.memmove(ptr+dest,data,len(data))
                restore.clear()
            if tick in (76369,76400,76506,76521,78247,79372):
                Path(f'w{tick}.bin').write_bytes(ram)
            def val(n,k=2):
                return int.from_bytes(ram[n:n+k],'little')
            if tick==ENTRY:
                Path('entry.bin').write_bytes(ram)
                if not state:
                    checkpoint=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(checkpoint,len(checkpoint)),'Guest save failed')
                    Path(f's{tick}.bin').write_bytes(checkpoint.raw)
            log.write(f'{tick} {val(0xd51b):03X} {val(0xd0a7):03X} {val(0xd9aa)} {val(0xd9ac)} '
                      f'{val(0x78,3):06X} {val(0x7b):04X} {val(0x76,1)} {val(0x77,1)} '
                      f'{val(0xd51d,3):06X} {val(0xd520):04X} {ram[0xd56d:0xd577].hex()} '
                      f'{val(0x914)} {val(0xf30a,4)} {r.sha(ram[0xf000:0xf500])} {r.sha(ram)} {raw[frame-1]}\n')
        return None if raw[frame-1]==255 else raw[frame-1]
    shots={f-start:f't{f}' for f in json.loads(frames)}
    with open('field.tsv','w')as log,patch.object(t.core,'button',press),patch.dict(t.core.NATURAL,{'field-thomas':shots}):
        t.core.run(r.CORES/'snes9x_libretro.dylib',cart,r.fills()['FF'],'field-thomas')


GUEST,REPLY=0x533190,0x5366d0
SCRIPTS={
    0x4da:(0x3b4d44,0x3b4dea,'70adbee7162aae5919041ba3fc3cecdf3f405f7d63960b9e6d8da79867f87efb'),
    0x4db:(0x3b4dea,0x3b4e46,'7cdd4d0a60ae2997ff0e40df0eb0ab3abe2c9ded5c5e1bbd363a3f99db7f7b9e'),
    0x4dc:(0x3b4e46,0x3b4e58,'d310602a8d433cfc30a872f40d03444cbcf945fabcbda823f39f602f88bab92d'),
}
AREAS={GUEST:(0x533340,'251fd9e1484cceb98a73c49b431ef8e6298a1fcfeb16ddce978cf606ea12030a'),
       REPLY:(0x536800,'c0cf73efa1ff7652dd203880a920ee301efaced6a4abad1f552279ab98fcff43'),
       0x5d7a60:(0x5d7be0,'ee38e16de39df3cd935ef3ccbe610e2b513e307ca1be25ff7584e78d4b50c9ef')}
LAYOUT={
    'guest':(('These must be my','quarters.'),('Good night, everyone.',)),
    'male':(("It looks like we'll","be in this room."),('Sleep well, Lady','Monika.')),
    'female':(("I guess we'll be","staying here."),('Goodnight, Lady','Monika.')),
}


def source():
    org=r.rom_bytes()
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute('select line,ja,en,ja_cells from messages where line in (45770,45839,45855,45893) order by line').fetchall()
        rev=a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')})
    check(r.sha(json.dumps([x[:3]for x in rows]).encode())=='7a051f23d8a2e3f5c2e4b7840f4fabfafc45c9310b63aaa843a865580c784f22',
          'Unexpected guest translation')
    parsed={}
    for line,ja,en,cells in rows:
        raw=b''.join(a.sfc.control(k)or rev[k] for k in a.sfc.symbols(json.loads(cells)))
        if line==45770:
            check(raw==org[0x3b4da3:0x3b4dc9],'Native 4DA mismatch')
        if line in (45839,45893):
            prefix=org[0x3b4e57:0x3b4e58] if line==45839 else org[0x3b4e49:0x3b4e4b]
            # The standalone Steam Japanese variants end 様。 before their wait.
            # The cartridge has 様 and a newline instead.
            check(raw==prefix+org[0x3b4e00:0x3b4e22]+bytes.fromhex('e72c'),'Native 4DB mismatch')
        parsed[line]=en.replace('[*NPCname $06]','Monika')
    for label,pages in LAYOUT.items():
        text='⏸'.join(' '.join(page)for page in pages)
        if label=='guest':
            check(parsed[45770].replace('\n','')==text+'⏸','Unexpected guest wording')
        else:
            en=parsed[45855].replace('\n','')
            check('[*'+label+']'+text+'[*end'+label+']'in en and en.endswith('⏸'),'Unexpected reply')
            sample=parsed[45893 if label=='male' else 45839]
            check(sample.replace('\n','')==text[:-1]+'⏸','Unexpected alternate')
    return parsed


def guard(base):
    org=r.rom_bytes()
    for ev,(lo,hi,digest)in SCRIPTS.items():
        slot=g.f.TABLE+5*ev
        check((lo,hi)==tuple(a.sfc.event_ranges(org))[ev][2:]and r.sha(base[lo:hi])==digest and
              base[slot:slot+5]==bytes(5),'Unexpected guest event')
    for start,(end,digest)in AREAS.items():
        check(r.sha(base[start:end])==digest and base[start:end]==org[start-0x400000:end-0x400000],
              f'Changed guest mirror {start:X}')
    for k in range(3072):
        start,bank,limit=a.event_direct.SLOT.unpack_from(base,g.f.TABLE+5*k)
        check(all((bank<<16|start)>=hi or (bank<<16|limit)<lo for lo,(hi,_)in AREAS.items()),'Event overlap')
    for data in (org,base):
        for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x5d]))',data,re.S):
            dest=int.from_bytes(m[1],'little')
            check(not any(k<=dest<hi for k,(hi,_)in AREAS.items()),f'Possible reference {m.start():X} to {dest:X}')


def event(base):
    source()
    guard(base)
    data,events,marks,edits,waits=bytearray(),{},[],[],{}
    def pc():
        return start+len(data)
    def text(row):
        check(a.batch.width(row)<=128,'Too wide')
        for block in prev.castle.encode(row):
            marks.append(pc())
            data.extend(block)
    def close(ev):
        events[ev]=(start,pc())
        end=AREAS[start][0]
        check(pc()<end,'Guest event overflow')
        mask=0x540000+(start&65535)//8
        bits=bytearray((end-start)//8)
        check(not any(base[mask:mask+len(bits)]),'Occupied guest markers')
        for pos in marks:
            if start<=pos<end:
                j,b=divmod(pos-start,8)
                bits[j]|=1<<b
        edits.extend([(start,bytes(data)+b'\0'),(mask,bits),(g.f.TABLE+5*ev,prev.castle.slot_data(start,pc()))])
    start=GUEST
    data.extend(base[0x3b4d44:0x3b4da3])
    for j,page in enumerate(LAYOUT['guest']):
        for i,row in enumerate(page):
            if i or j:
                data.append(0x24)
            text(row)
        if j:
            data.append(0x24)
        waits['guest',j]=pc()
        data.append(0x2c)
    data.extend(base[0x3b4dc9:0x3b4dea])
    close(0x4da)
    start,data=REPLY,bytearray(base[0x3b4dea:0x3b4dfe])
    # This 4DC test separates the two female companions from Julian and Thomas.
    # Inline the same test so the choice applies to the whole English greeting.
    check(base[0x3b4e46:0x3b4e58]==bytes.fromhex('33b00086ab33b03386ab33b0124e022e2eef'),'Changed pronoun test')
    data.extend(bytes.fromhex('33b0124e00'))
    switch=len(data)
    for tag in ('male','female'):
        first,second=LAYOUT[tag]
        text(first[0])
        data.append(0x24)
        text(first[1])
        waits[tag,0]=pc()
        data.extend(bytes.fromhex('2c24'))
        text(second[0])
        if tag=='male':
            data.extend(bytes.fromhex('4e00'))
            jump=len(data)
            data[switch-1]=jump-switch
    data[jump-1]=len(data)-jump
    data.extend(bytes.fromhex('244a06'))
    name=pc()
    data.append(0x24)
    waits['male',1]=waits['female',1]=pc()
    data.extend(base[0x3b4e23:0x3b4e46])
    close(0x4db)
    check(base[0x3d14b0:0x3d14b8]==bytes.fromhex('a497875050505050'),'Unexpected Monika')
    code=name_entry.assemble('thyme_castle')
    check(len(code)<=176,'Guest reader overflow')
    masks=a.name_window.default_masks('Monika.',a.batch.FONT,3)
    edits.extend([(0x5d7a60,code),(0x5d7b10,struct.pack('<HH',pc()&65535,name&65535)),(0x5d7b20,masks)])
    for addr,old,new in [(0x5d60b0,'5c2a2154','5c607a5d'),(0x5d60e1,'5cc087ef','5ce07a5d')]:
        check(base[addr:addr+4]==bytes.fromhex(old),'Unexpected kitchen hook')
        edits.append((addr,bytes.fromhex(new)))
    return dict(events=events,marks=marks,edits=edits,name=name,waits=waits)


def build(base):
    return prev.anise.join(base,base,event(base)['edits'])


APPROACH=((4,48),(7,180),(4,150),(7,250),(4,200),(6,90),(5,200))
RETURN=((5,56),(7,80),(4,128),(7,120),(5,220),(6,184),(5,130),(255,120),
        (5,16),(6,104),(4,128))
SHOTS=(75224,75404,75674,76094,76294,76473,76503,77223,77553,77705,77942,78064,78334,79372,79646,79980)
STOP=79980


def route(actor=-1):
    data=bytearray()
    for parts,wait in ((APPROACH,2040),(RETURN,360)):
        for key,count in parts:
            data.extend(bytes([key])*count)
        data.extend((b'\x08'*3+b'\xff'*27)*(wait//30))
    check(len(data)==STOP-ENTRY,'Invalid guest path')
    if actor==3:
        # Give the eight-letter name time to finish in both languages.
        k=76504-ENTRY
        data[k:k+7]=b'\xff'*4+b'\x08'*3
    return bytes(data)


def start(folder,image,*,cold=False,actor=-1,name='Luna',state=POINT):
    check(actor in (-1,0,1,2,3) and (not cold or actor==-1),'Invalid actor')
    shots=SHOTS if actor==-1 else (76294,76473,76503,77223,78334)
    g.h._capture(folder,image,r.sha(image),'' if cold else str(state),json.dumps(shots),
                 'guest',str(actor),name,module='tools.thyme_castle')


NAMES=('Monika','Luna','W','WWWWWWWW')


def replies(root,label,image):
    point=root/label/f's{ENTRY}.bin'
    check(point.is_file(),'Missing power-on checkpoint')
    for actor,name in enumerate(NAMES):
        start(root/f'{label}-{actor}',image,state=point.resolve(),
              actor=actor,name=name)


def record(root,base,trial):
    for label,image in (('base',base),('trial',trial)):
        start(root/label,image,cold=True)
        replies(root,label,image)


PARENT='d369c955c093de28c6b6bcb2a009e1e9f658ead7fde36ff46125a7b6520e80a8'
SHA='fb05dcb5a108ba66eeff5a89bc900ae3587e65a919a43b33e33f405eba3de39f'
ACTORS=('Julian','Sarah','Ellen','Thomas')


def images():
    base=kitchen.build(basil.read())
    trial=build(base)
    check((r.sha(base),r.sha(trial))==(PARENT,SHA),'Unexpected standalone guest images')
    return base,trial


def _path(folder,digest,actor):
    check((folder/'sha256.txt').read_text()==digest,'Wrong guest image')
    summary=json.loads((folder/'core.json').read_text())
    steps=route(actor)
    assisted=actor>=0
    stop=78334 if assisted else STOP
    check(summary['core']=='Snes9x' and summary['route']=='field-thomas' and
          summary['frames']==stop-(ENTRY if assisted else 0),'Wrong guest replay')
    rows={int(row[0]):row for row in (s.split()for s in (folder/'field.tsv').read_text().splitlines())}
    check(list(rows)==list(range(ENTRY,stop)) and all(len(row)==17 and row[16]==str(steps[tick-ENTRY])
          for tick,row in rows.items()),'Wrong guest input')
    expected=[(ENTRY,'220'),(75447,'225'),(76676 if actor==3 else 76672 if assisted else 76673,'221'),(78115,'225')]
    if not assisted:
        expected.append((79157,'220'))
    check([(t,v[2])for t,v in rows.items()if t==ENTRY or rows[t-1][2]!=v[2]]==expected,'Unexpected return route')
    for stamp,ev in [(76198,'4DA'),(76370,'4DB' if assisted else 'B4B'),
                     ((76524 if actor==3 else 76520)if assisted else 76521,'4DD')]:
        check(rows[stamp][1]==ev and (ev=='B4B' or rows[stamp-1][1]!=ev),'Wrong guest branch '+ev)
    if not assisted:
        check(rows[79520][1]=='4DF' and rows[79527][1]=='4E1' and rows[STOP-1][1:9]==
              ['4E1','220','248','288','5357F1','57F1','0','0'],'Missed cave hint')
    else:
        before=(folder/'w76369.bin').read_bytes()
        active=(folder/'w76400.bin').read_bytes()
        after=(folder/'w78247.bin').read_bytes()
        check(active[0xf485]==0xc0 and active[0xf000]==6 and active[0xf080]==actor and
              active[0xf4c2]>>4==actor,'Failed to trigger companion')
        check(all(after[m:n]==before[m:n] for m,n in [(0xf300,0xf308),(0xf485,0xf486)]+
              [(i,i+1)for i in range(0xf000,0xf280,128)]),'Fixture not restored')
    return rows


def _pair(root,info,actor,control,trial):
    assisted=actor>=0
    suffix=f'-{actor}'if assisted else ''
    before,after=root/('base'+suffix),root/('trial'+suffix)
    old,new=_path(before,control,actor),_path(after,trial,actor)
    check((before/'entry.bin').read_bytes()==(after/'entry.bin').read_bytes(),'Different arrival data')
    if assisted:
        for label,folder in (('base',before),('trial',after)):
            check((folder/'entry.bin').read_bytes()==(root/label/'entry.bin').read_bytes(),'Incorrect checkpoint')
    for t,x in old.items():
        y=new[t]
        check((x[2:5],x[7],x[12:15])==(y[2:5],y[7],y[12:15]),f'Guest state differs at {t}')
        if t<76198:
            check(x==y,'Changed entry to guest rooms')
        if x[1]!=y[1]:
            check(assisted and 76430<=t<76525 and (x[1],y[1])==('4DC','4DB'),'Different guest event')
        if t>=76525 and t<78246:
            check(x[5:9]==y[5:9],f'Changed night script at {t}')
    for shot in ((76294,77223,78334)if assisted else set(SHOTS)-{76473,76503}):
        check((before/f't{shot}.png').read_bytes()==(after/f't{shot}.png').read_bytes(),f'Changed scene at {shot}')
    key='guest'if not assisted else 'female'if actor in (1,2) else 'male'
    for j,tick in enumerate((76473,76503)):
        lines=LAYOUT[key][j]
        if assisted:
            lines=[s.replace('Monika',NAMES[actor])for s in lines]
        elif j:
            lines=('quarters.',*lines)
        prev.q.port.ink(after,tick,lines,64 if assisted else 88,111 if assisted else 135)
        check(new[tick][5]==f"{info['waits'][key,j]:06X}",'Wrong English pause')
    def interval(rows,pc):
        hits=[t for t,x in rows.items()if x[5]==f'{pc:06X}']
        check(hits and hits==list(range(hits[0],hits[-1]+1)),'Broken guest wait')
        return hits[0],hits[-1]+1
    jp=(0xfb4e14,0xfb4e23)if assisted else (0xfb4db5,0xfb4dc8)
    end=76510 if actor==3 else 76506
    first=(76444 if key=='male'else 76443)if assisted else 76453
    last=(76495,76495,76492,76500)[actor]if assisted else 76488
    for j in range(2):
        pa=interval(old,jp[j])
        pb=interval(new,info['waits'][key,j])
        check(pa[1]==pb[1]==(end if j else 76476) and pb[0]==(last if j else first),
              'Unsynchronized guest waits')
    if assisted:
        name=NAMES[actor]
        raw=bytes.fromhex('a49787')if name=='Monika'else name_entry.encode(name)
        entries=[x for stamp,x in new.items()if stamp<76520 and x[5]=='7ED56D']
        check(len(entries)==1 and entries[0][6:11]==[f'{0xd56d+len(raw):04X}','1','1',f"{info['name']:06X}",'67B7']
              and entries[0][11].startswith(raw.hex()),'Wrong live Monika')
    return key


def verify(root,base,trial):
    check(build(base)==trial,'Guest overlay mismatch')
    info=event(base)
    cases=[_pair(root,info,i,r.sha(base),r.sha(trial)) for i in range(-1,4)]
    check(cases==['guest','male','female','female','male'],'Missing guest output')
    return {'sha256':r.sha(trial),'marks':len(info['marks']),'controller':STOP,'assisted':4}


def gallery(root):
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Castle Leonid · Guest rooms</title><style>
body{font:17px/1.45 system-ui;margin:2rem auto;padding:0 2vw;max-width:1080px;color:#dfedff;background:#131923}
h1,h2,h3{color:#ffe3aa;line-height:1.2}p{max-width:78ch}
section{padding:1rem 0;border-top:1px solid #465366}
div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:1.1rem}
img{width:100%;max-width:512px;image-rendering:pixelated}figure{margin:0}figcaption{color:#afc6df}
a{color:#a1e8de}</style><main><h1>Castle Leonid · Guest rooms</h1>
<p>Snes9x from power-on. Thomas entered the name Luna. Both recordings take the right staircase,
find the guest rooms and return to Leonid after the night scene. Only the guest greetings change.</p>
<p><a href="#rooms">Thomas</a> · <a href="#actors">Monika and companions</a> · <a href="#return">The return</a></p>''']
    def figure(label,frame,title):
        file=f'{label}/t{frame}.png'
        check((root/file).is_file(),'Missing evidence '+file)
        return (f'<figure><a href="{file}"><img loading="lazy" src="{file}" alt="{title}"></a>'
                f'<figcaption>{title} · frame {frame:,}</figcaption></figure>')
    def scene(actor=-1):
        suffix=f'-{actor}'if actor>=0 else ''
        for frame in (76473,76503):
            page.append('<section><div>'+figure('base'+suffix,frame,'Original greeting')+
                        figure('trial'+suffix,frame,'Steam translation')+'</div></section>')
    page.append('<div>'+figure('trial',75404,'The right staircase')+figure('trial',76294,'Entering the guest rooms')+
                '</div><h2 id="rooms">Thomas · Controller only</h2>')
    scene()
    page.append('''<h2 id="actors">Monika · Assisted companion checks</h2>
<p>Each case starts with the same recorded Thomas approach. A temporary change to the story role,
party order and name selects a companion. The sprites keep the Thomas scene staging.
The game chooses the reply and reads the live name. The period follows Steam’s paired message.</p>''')
    for i,(actor,name)in enumerate(zip(ACTORS,NAMES)):
        page.append(f'<h3>{actor} addresses {name}</h3>')
        if i==3:
            page.append('<p>Both recordings allow four more frames before the last press for the longest name.</p>')
        scene(i)
    page.append('<h2 id="return">Back on the controller route</h2><p>These frames also match the control. '
                'The following bedroom scene still contains a mix of Japanese and English.</p><div>')
    for stamp,caption in [(77223,'In the guest room'),(78334,'Leaving the room'),
                          (79372,'Back in the hall'),(79980,'After the cave directions')]:
        page.append(figure('trial',stamp,caption))
    page.append('</div></main></html>')
    out=root/'index.html'
    out.write_text('\n'.join(page))
    return out


if __name__=='__main__':
    worker(*sys.argv[1:])
