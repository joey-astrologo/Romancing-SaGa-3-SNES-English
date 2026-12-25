"""Replay the overnight scene from Thomas's controller route and from alternate roles."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch

from . import thyme, thyme_castle as c
from .remaster import check

r=c.r
ROOT=r.WORK/'sage-guest'
CONTROL=ROOT/'control'
ENTRY=c.ENTRY
TAPS=(77224,77254,77554,77854,77914,77974,78034,78154,78214)
PAGES=(45937,45942,45965,45974,45990,46000,46000,46010,46020,46020)
# The second party member supplies the 4DB text. The first supplies the player name.
CASES={'walk':None,'slow':None,'monika':(6,0,'Monika'),'sarah':(6,1,'Luna'),
       'm-short':(6,2,'W'),'m-wide':(6,3,'WWWWWWWW'),
       'm-two':(6,0,'Li'),'m-three':(6,1,'Mia'),
       'j-short':(0,3,'W'),'j-wide':(0,3,'WWWWWWWW'),'m-narrow':(6,3,'I')}


def taps(case):
    return tuple(t+(i+1)*90 if case=='slow' else t for i,t in enumerate(TAPS))


def shots(case):
    dates=list(taps(case))
    dates.insert(3,dates[2]+144)
    return [d-1 for d in dates]


def shift(case):
    return taps(case)[-1]-78094


def frames(case):
    final=shift(case)
    return tuple([75404,76294,76473,76503]+shots(case)+[78334+final,79372+final,c.STOP+final])


def tape(case):
    delta=shift(case)
    original=c.route(3 if case=='m-wide' else -1)
    data=bytearray(original[:76552-ENTRY])
    data.extend(b'\xff'*(78334+delta-76552))
    for t in taps(case):
        data[t-ENTRY:t-ENTRY+3]=b'\x08'*3
    data.extend(original[78334-ENTRY:])
    check(len(data)==c.STOP+delta-ENTRY,'Unexpected guest tape length')
    return bytes(data)


def encode(name):
    return bytes.fromhex('a497875050505050') if name=='Monika' else c.name_entry.encode(name.ljust(8))


def worker(digest,case,state):
    who=CASES[case]
    raw=tape(case)
    start=ENTRY if state else 0
    if not state:
        check(case=='walk','Only the controller walk boots from reset')
        raw=c.kitchen.tape()[:ENTRY]+raw
    lib=c.a.library()
    cart=Path('test.sfc').resolve()
    check(r.sha(cart.read_bytes())==digest,'Wrong guest cartridge')
    restore=[]
    def button(n,route):
        tick=n+start-1
        if n==1 and state:
            original=Path(state).read_bytes()
            check(lib.retro_unserialize(original,len(original)),'Guest state load')
        if tick>=ENTRY:
            ptr=lib.retro_get_memory_data(2)
            ram=ctypes.string_at(ptr,0x20000)
            def read(pc,k=2):
                return int.from_bytes(ram[pc:pc+k],'little')
            if tick==ENTRY and not state:
                saved=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(saved,len(saved)),'Guest save')
                Path(f's{tick}.bin').write_bytes(saved.raw)
            if who and tick==76369:
                check(read(0x78,3)==0x5331e2 and ram[0xf485]==0xa0 and
                      ram[0xf000:0xf280:128]==b'\x03\x00\x01\x02\x06','Unexpected gate')
                def replace(addr,data):
                    restore.append((addr,ram[addr:addr+len(data)]))
                    ctypes.memmove(ptr+addr,data,len(data))
                actor,companion,name=who
                order=[actor,companion]+[i for i in (3,0,1,2,6) if i not in (actor,companion)]
                for i,k in enumerate(order):
                    replace(0xf000+i*128,bytes([k]))
                if actor==6:
                    replace(0xf485,b'\xc0')
                replace(0xf300,encode(name))
            if restore and read(0xd51b)==0x4dd and not ram[0x76]:
                for addr,original in restore:
                    ctypes.memmove(ptr+addr,original,len(original))
                restore.clear()
            if tick in (ENTRY,76369,76400,76960,78334+shift(case)):
                Path(f'w{tick}.bin').write_bytes(ram)
            log.write(f'{tick} {read(0xd51b):03X} {read(0xd0a7):03X} {read(0xd9aa)} {read(0xd9ac)} '
                      f'{read(0x78,3):06X} {read(0x7b):04X} {ram[0x76]} {ram[0x77]} '
                      f'{read(0xd51d,3):06X} {read(0xd520):04X} {read(0xd522,3):06X} {read(0xd525):04X} '
                      f'{ram[0xd56d:0xd577].hex()} {read(0x914)} {read(0xf30a,4)} '
                      f'{r.sha(ram[0xf000:0xf500])} {r.sha(ram)} {raw[n-1]}\n')
        return None if raw[n-1]==255 else raw[n-1]
    screens={f-start:f't{f}' for f in frames(case)}
    core=c.t.core
    with open('field.tsv','w')as log,patch.object(core,'button',button),patch.dict(core.NATURAL,{'field-thomas':screens}):
        core.run(r.CORES/'snes9x_libretro.dylib',cart,r.fills()['FF'],'field-thomas')


if __name__=='__main__':
    worker(*sys.argv[1:])


def capture(root,image,case,point=None):
    original='' if case=='walk' and point is None else str((point or root/'walk'/f's{ENTRY}.bin').resolve())
    c.g.h._capture(root/case,image,r.sha(image),case,original,module='tools.sage_guest')


def record(root,image):
    for case in CASES:
        capture(root,image,case)


OLD={'events':{0x4dd:(0x427796,0x427912)},
     'waits':[0x427811,0x42782c,0x427874,0x42788c,0x4278b0,0x4278be,0x4278d2,0x4278e0,0x4278ff,0x42790f],
     'names':[0x427888,0x4278ae,0x4278d9,0x4278f4]}
BEFORE=(('I have a bad feeling about','this.'),("I'm scared...",),("Who's there?",))
BOXES=((56,111),(96,111),(16,79),(16,151),(16,79),(16,87),(16,87),(80,111),(64,79),(64,79))
COLD='d4dc33063a18448cdd562eaf9359a05e892b2f9aea39da9b133485e83dd87b77'
WALK='79757b88e24fa56ff4fedc1040dac940b42f4e5792145835092a1528f8192acb'
PREVIOUS_WALK='3b95d35055f948ed59430895e04338cd57c10db14b69e97c3659fec80668b3c9'
EARLIER={
    '0df2ebda858e9aae2636b7aa18b4200da08a73e091590133c447ed83bfbb5e28',
    'e79bd6196c0dfc528bce938cd8ef7ec9b73a71e8e3af40a7f5dbd82b2246c62c',
    'b4da37d72c02ae6f1d7b7c0faa0833f6ad37a56e2db6e258e98da96ad900a111',
    'f1bfba9f5ea9ec6eea6c03ae2e5c6bf6dd38250c518d092564498a565f4a0f52'}


def names(case):
    who=CASES[case]
    monika=who[2]if who and who[0]==6 else 'Monika'
    julian=who[2]if who and who[0]==0 else 'Julian'
    return monika,julian


def role(folder,case):
    before=(folder/'w76369.bin').read_bytes()
    via=(folder/'w76400.bin').read_bytes()
    mid=(folder/'w76960.bin').read_bytes()
    final=(folder/f'w{78334+shift(case)}.bin').read_bytes()
    check(len(before)==len(via)==len(mid)==len(final)==131072,'Incomplete room snapshots')
    roster=slice(0xf000,0xf280,128)
    check(before[roster]==bytes([3,0,1,2,6]) and before[0xf485]==0xa0 and
          before[0xf300:0xf308]==encode('Luna'),'Wrong approach')
    for key in [0xf485,slice(0xf300,0xf308),roster]:
        check(final[key]==before[key],'Fixture not restored')
    actor,companion,name=CASES[case]or (3,0,'Luna')
    order=[actor,companion]+[i for i in (3,0,1,2,6)if i not in (actor,companion)]
    for data in (via,mid):
        check(data[roster]==bytes(order) and data[0xf485]==(0xc0 if actor==6 else 0xa0)and
              data[0xf300:0xf308]==encode(name),'Wrong actor, companion or live name')
    if actor==6:
        check(via[0xf4c2]>>4==companion,'Wrong 4DB companion')


def calls(rows,case,info,native):
    _,limit=info['events'][0x4dd]
    m,j=names(case)
    labels=[m,m,m,j]if native else [m,m,j]
    cursors=list(info['names'])
    check(len(cursors)==len(labels),'Wrong live reference count')
    if not native and m!='Monika':
        cursors[1:2]=info['actors'][:1] if len(m)>2 else info['actors'][1:]
        if len(m)<=2:
            labels.insert(1,m)
    live=[(t,x)for t,x in rows.items()if x[1]=='4DD' and x[5]=='7ED56D']
    check(len(live)==len(labels),'Missing name expansion')
    for (tick,row),pc,label in zip(live,cursors,labels):
        raw=(bytes.fromhex('a6a982ae')if label=='Julian'else encode(label).rstrip(b'\x50'))
        check(row[6:9]==[f'{0xd56d+len(raw):04X}','1','2'] and row[11:13]==[f'{pc:06X}',f'{limit&65535:04X}']
              and row[13].startswith(raw.hex()),f'Wrong depth-two name {label} at {tick}')
    return [t for t,_ in live]


def read(root,case,digest,info,*,native=False):
    folder=root/case
    role(folder,case)
    check((folder/'sha256.txt').read_text()==digest,'Unexpected guest cartridge')
    raw=tape(case)
    heading=json.loads((folder/'core.json').read_text())
    recorded=0 if case=='walk'else ENTRY
    check(heading['core']=='Snes9x' and heading['route']=='field-thomas' and
          heading['frames']==ENTRY+len(raw)-recorded and
          heading['captures']=={str(t-recorded):f't{t}' for t in frames(case)},'Incorrect capture schedule')
    snap=(folder/f'w{ENTRY}.bin').read_bytes()
    check(snap==(root/'walk'/f'w{ENTRY}.bin').read_bytes(),'Guest checkpoint mismatch')
    rows={}
    for row in (folder/'field.tsv').read_text().splitlines():
        data=row.split()
        tick=ENTRY+len(rows)
        check(len(data)==19 and data[0]==str(tick) and data[-1]==str(raw[tick-ENTRY]),'Unexpected guest trace')
        rows[tick]=data
    check(len(rows)==len(raw) and rows[ENTRY][17]==r.sha(snap),'Incomplete guest route')
    for tick in (76369,76400,76960,78334+shift(case)):
        check(rows[tick][17]==r.sha((folder/f'w{tick}.bin').read_bytes()),'Stale role snapshot')
    who=CASES[case]
    alternate=who and who[0]==6
    start,limit=info['events'][0x4dd]
    handoff=76524 if case=='m-wide' else 76520 if alternate else 76521
    ret=0x5367b7 if alternate else 0x533264
    check(rows[76370][1]==('4DB' if alternate else 'B4B') and rows[handoff-1][1]!='4DD' and
          rows[handoff][1]=='4DD' and rows[handoff][5:11]==[
              f'{start:06X}',f'{limit&65535:04X}','1','1',f'{ret:06X}',f'{ret&65535:04X}'],'Wrong 4DD entry')
    delta=shift(case)
    maps=[(t,row[2])for t,row in rows.items() if t==ENTRY or rows[t-1][2]!=row[2]]
    check(maps==[(ENTRY,'220'),(75447,'225'),(handoff+152,'221'),(78115+delta,'225'),
                 (79157+delta,'220')],'Wrong bedroom transitions')
    check(rows[79520+delta][1]=='4DF' and rows[79527+delta][1]=='4E1' and
          rows[c.STOP+delta-1][1:9]==['4E1','220','248','288','5357F1','57F1','0','0'],'Wrong return to Leonid')
    spans=[]
    check(len(info['waits'])==10,'Wrong number of waits')
    for index,(shot,pc)in enumerate(zip(shots(case),info['waits'])):
        active=[t for t,x in rows.items()if x[1]=='4DD' and x[5]==f'{pc:06X}']
        check(shot in active and active==list(range(active[0],active[-1]+1)),f'Missing bedroom page {index}')
        if index==3:
            check(len(active)==132 and all(rows[t][-1]=='255'for t in active),'Changed timed hold')
        else:
            check(active[-1]==shot+2 and rows[shot+3][5]==f'{pc+1:06X}',f'Wrong button response {index}')
        spans.append((active[0],active[-1]+1))
    return rows,dict(handoff=handoff,maps=maps,spans=spans,live=calls(rows,case,info,native))


def controls(root=CONTROL):
    check(r.sha(c.kitchen.tape()[:ENTRY]+tape('walk'))==COLD,'Changed approach inputs')
    return {case:read(root,case,thyme.TUNED,OLD,native=True)[1]for case in CASES}


def check_controls(root=CONTROL):
    import hashlib
    result=controls(root)
    h=hashlib.sha256()
    for case in CASES:
        for file in sorted((root/case).iterdir()):
            if file.suffix in ('.tsv','.png','.json','.bin')and file.name!=f's{ENTRY}.bin':
                h.update(file.read_bytes())
    check(h.hexdigest()=='647245e98e8914f93ce2cf65088c8db1270dc04175edabc497122f44994bbeae',
          'Changed original guest evidence')
    return result


def wording(case,pages):
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        source=dict(db.execute('SELECT line,en FROM messages WHERE line BETWEEN 45937 AND 46020'))
    m,j=names(case)
    result=[]
    for line in dict.fromkeys(PAGES):
        if line in PAGES[:3]:
            rows=(BEFORE[PAGES.index(line)],)
        else:
            rows=pages[line]
        text='⏸'.join(' '.join(lines)for lines in rows)
        if line!=45974:
            text+='⏸'
        expected=source[line].replace('[*NPCname $06]','Monika').replace('[*NPCname $00]','Julian')
        check(expected.replace('\n','')==text,f'Wrong Steam wording for {line}')
        result.extend(tuple(s.replace('Monika',m).replace('Julian',j) for s in page)for page in rows)
    check(len(result)==10,'Wrong bedroom page count')
    return result


def ink(folder,case,pages):
    from PIL import Image
    messages=wording(case,pages)
    gap=None
    for page,(stamp,(x,y),lines) in enumerate(zip(shots(case),BOXES,messages)):
        if page in (6,9):
            lines=(messages[page-1]+lines)[-3:]
        with Image.open(folder/f't{stamp}.png')as im:
            im=im.convert('RGB')
        check(im.size==(256,224),'Unexpected guest video mode')
        for row,text in enumerate(lines):
            expected,width=c.a.name_window.latin.compose(text,c.a.batch.FONT)
            actual={(i,j)for i in range(144) for j in range(16)
                    if im.getpixel((x+i,y+16*row+j))==(255,255,255)}
            if row==2 and width<=132:
                actual={(i,j)for i,j in actual if i<136}
            check(width<=144 and actual==expected,f'Ink mismatch on {case}/{stamp}, row {row}')
            if text.startswith('Lady '):
                check(gap is None,'Duplicate Lady line')
                gap=min(i for i,j in actual if i>=26)-max(i for i,j in actual if i<26)-1
    check(gap==5,'Uneven name spacing')
    return gap


def progress(root,case,digest,info,controls=CONTROL):
    before,original=read(controls,case,thyme.TUNED,OLD,native=True)
    after,recording=read(root,case,digest,info)
    check(original['maps']==recording['maps']and original['handoff']==recording['handoff'],'Different gate')
    for tick,a in before.items():
        b=after[tick]
        check(a[:5]==b[:5] and a[7]==b[7] and a[14:17]==b[14:17],
              f'Changed event, map, position, active flag, random cursor, clock or party on {case}/{tick}')
    for t in set(frames(case))-set(shots(case)[3:]):
        image=f't{t}.png'
        check((controls/case/image).read_bytes()==(root/case/image).read_bytes(),
              f'Unexpected scene difference {case}/{t}')
    return recording


def verify(root,image,info,*,controls=CONTROL):
    from . import sage_bedroom
    check_controls(controls)
    digest=r.sha(image)
    expected=PREVIOUS_WALK if digest in EARLIER else WALK
    check(r.sha((root/'walk/field.tsv').read_bytes())==expected,'Changed cold guest trace')
    start,stop=info['events'][0x4dd]
    slot=c.g.f.TABLE+5*0x4dd
    check(image[slot:slot+5]==c.prev.castle.slot_data(start,stop),'Incorrect 4DD directory entry')
    for j,pc in enumerate(info['waits']):
        check(image[pc-2:pc]==bytes.fromhex('2b40') if j==3 else image[pc]==0x2c,
              'Expected pauses and timed page')
    results={}
    for case in CASES:
        row=progress(root,case,digest,info,controls)
        row['gap']=ink(root/case,case,sage_bedroom.PAGES)
        results[case]=row
    return dict(sha256=digest,controller=c.STOP+shift('walk'),cases=results)


REJECTED='7dfe3a29067823542207e54f0bff3e5b1debf92d1a3e19d69f96589b0e2bb6ff'


def negative(root=ROOT/'solo'):
    """Check that the superseded, unpreserved letter-index register still fails the pixel test."""
    from PIL import Image
    from . import sage_bedroom
    bad={}
    for case,count in (('m-short',30),('m-two',33)):
        folder=root/case
        check((folder/'sha256.txt').read_text()==REJECTED,'Unrecognized negative control')
        expected=c.a.name_window.latin.compose('Lady '+names(case)[0]+',',c.a.batch.FONT)[0]
        with Image.open(folder/'t78033.png')as pic:
            rgb=pic.convert('RGB')
        actual={(i,j)for i in range(144) for j in range(16)if rgb.getpixel((80+i,111+j))==(255,255,255)}
        check(expected<actual and len(actual-expected)==count,'Incorrect negative pixels')
        try:
            ink(folder,case,sage_bedroom.PAGES)
        except ValueError as exc:
            check(str(exc)==f'Ink mismatch on {case}/78033, row 0','Different failure on old build')
        else:
            raise ValueError('Missed punctuation corruption')
        bad[case]=count
    return bad


def gallery(root,*,controls=CONTROL,defect=ROOT/'solo'):
    from html import escape
    from os.path import relpath
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Overnight at Castle Leonid</title>
<style>
body{font:17px/1.5 system-ui;color:#dfebec;background:#161c25;margin:2rem auto;padding:0 3vw;max-width:1080px}
h1,h2,h3{font-weight:650;line-height:1.2;color:#ffdead}p{max-width:79ch}
h2{margin-top:2rem;border-top:1px solid #49576a;padding-top:1rem}
a{color:#a9e8dc}figure{margin:0}figcaption{font-size:.95rem;color:#c5d5e1}
div{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr));gap:1rem;margin-bottom:1rem}
img{width:100%;max-width:512px;image-rendering:pixelated}
summary{cursor:pointer;font-weight:bold}details{margin:1.5rem 0}
</style><main><h1>Overnight at Castle Leonid</h1>
<p>The guest room encounter in Snes9x. Thomas entered the name Luna.
Both games ran from power-on with the same controller input. The first three
speeches already appeared in English. Monika’s introduction advances automatically.
The next six screens wait for a press.</p>
<p><a href="#arrival">Arrival</a> · <a href="#night">Seven new screens</a> ·
<a href="#names">Name checks</a> · <a href="#fix">Comma check</a></p>''']
    def figure(folder,case,frame,title):
        file=folder/case/f't{frame}.png'
        check(file.exists(),f'Missing picture {file.name}')
        src=escape(relpath(file,root))
        label=escape(title)+f' · frame {frame:,}'
        return (f'<figure><a href="{src}"><img src="{src}" loading="lazy" alt="{label}"></a>'
                f'<figcaption>{label}</figcaption></figure>')
    def pair(case,frame):
        page.append('<div>'+figure(controls,case,frame,'Thyme')+figure(root,case,frame,'Sage')+'</div>')
    page.append('<h2 id="arrival">Controller walk</h2><div>'+
                figure(root,'walk',75404,'Take the right staircase')+
                figure(root,'walk',76473,'Find the guest rooms')+'</div>')
    page.append('<details><summary>Three earlier English speeches</summary>')
    for tick in shots('walk')[:3]:
        pair('walk',tick)
    page.append('</details><h2 id="night">Bedroom conversation</h2>')
    for i,label in enumerate(['Monika introduces herself · timed','The question','An explanation',
                              'A request','Lady Monika','Standing guard','Reassurance'],3):
        page.append(f'<h3>{label} · Steam {PAGES[i]}</h3>')
        pair('walk',shots('walk')[i])
    page.append('<div>'+figure(root,'walk',78334+shift('walk'),'Leave the bedroom')+
                figure(root,'walk',c.STOP+shift('walk'),'Back with Leonid')+'</div>')
    page.append('<details><summary>Slower reading · 90 extra frames per press</summary><p>'
                'This pair resumes the game at the verified entrance checkpoint.</p>')
    for frame in shots('slow')[3:]:
        pair('slow',frame)
    page.append('</details><h2 id="names">Assisted name checks</h2><p>The following cases temporarily '
                'select an actor and name on the Thomas route. The companion also changes on Monika’s route. '
                'These are branch tests, separate from the controller walk above.</p>')
    for case,who in CASES.items():
        if who is None:
            continue
        actor,companion,name=who
        caption=('Monika' if actor==6 else 'Julian')+' · '+name
        if actor==6:
            caption+=' · '+c.ACTORS[companion]+' answers'
        page.append('<h3>'+escape(caption)+'</h3>')
        idx=(3,7)if actor==6 else (8,9)
        page.append('<div>'+''.join(figure(root,case,shots(case)[j],f'Steam {PAGES[j]}')for j in idx)+'</div>')
        page.append('<details><summary>Compare the matching Thyme screens</summary>')
        if actor==6:
            pair(case,76503)
        for j in idx:
            pair(case,shots(case)[j])
        page.append('</details>')
    if defect:
        negative(defect)
        page.append('<h2 id="fix">Short names and the comma</h2><p>The first test build drew stray white pixels '
                    'after the comma. The corrected reader preserves the letter index. Both sides are actual '
                    'assisted emulator captures.</p>')
        for case in ('m-short','m-two'):
            page.append('<div>'+figure(defect,case,78033,'Rejected test build')+
                        figure(root,case,78033,'Corrected reader')+'</div>')
    page.append('</main></html>')
    result=root/'index.html'
    result.write_text('\n'.join(page))
    return result


def _comparison(before,after):
    """Check all recorded data around the alternate depth-two punctuation return."""
    counts={}
    changed={}
    for case in CASES:
        old,new=before/case,after/case
        for t in frames(case):
            pic=f't{t}.png'
            check((old/pic).read_bytes()==(new/pic).read_bytes(),f'Retimed guest changed {case}/{pic}')
        x,y=[(p/'field.tsv').read_text().splitlines()for p in (old,new)]
        check(len(x)==len(y)==len(tape(case)),'Different comparison length')
        counts[case]=0
        for a,b in zip(x,y):
            if a!=b:
                u,v=a.split(),b.split()
                check(u[:17]+u[18:]==v[:17]+v[18:] and int(u[0])>=77570,'Changed guest timing')
                counts[case]+=1
        for stamp in (ENTRY,76369,76400,76960,78334+shift(case)):
            u,v=[(p/f'w{stamp}.bin').read_bytes()for p in (old,new)]
            check(len(u)==len(v)==131072,'Missing guest snapshot')
            if u!=v:
                changed[case,stamp]=[n for n,(a,b)in enumerate(zip(u,v))if a!=b]
    return counts,changed


def compare_retiming(before,after):
    counts,changed=_comparison(before,after)
    check({k for k,v in counts.items()if not v}=={'walk','slow','monika'},'Unexpected WRAM timing')
    check(changed=={('m-narrow',78454):list(range(0x1f77,0x1f7b)),
                    ('m-wide',78454):list(range(0x1f77,0x1f7b)),
                    ('sarah',78454):[0x1f78]},'Different post-scene stack samples')
    return counts


def compare_alignment(before,after):
    counts,changed=_comparison(before,after)
    check(all(stamp==78334+shift(case) and set(differences)<=set(range(0x1f77,0x1f7b))
              for (case,stamp),differences in changed.items()),'Unexpected stack or timing difference')
    return counts
