"""Replay the kitchen from Sarah's keyboard and check short and wide names."""
import ctypes
import json
from pathlib import Path
import sys
import zlib
from unittest.mock import patch
from . import thyme as t, juniper_names as names, name_entry
from .remaster import check

b,k,r=t.b,t.k,t.r
core=names.core
EDITS=('Thomas','W','I','WW','WWWWWWWW')


def keys(sarah,english):
    if not sarah:
        return k.tape() if english else b.sinon.tape('english')
    # From reset reproduce the actual Sarah keyboard route. The stored
    # controller log starts at the first screenshot after name entry.
    control=b.FINAL/'keyboard/camp/sarah/Luna'
    raw=zlib.decompress((control/'states.z').read_bytes())
    schedule,at=names.keys('sarah','Luna',creation_delete=True)
    first=at-10
    data=bytearray([255])*first
    for i in range(1,first+1):
        if i<300:
            if i>=120 and i%30<4:
                data[i-1]=core.START
        else:
            data[i-1]=next((v for tick,v in schedule.items()if tick<=i<tick+4),255)
    data.extend(raw[1282::1283])
    check(first==1130 and len(data)==37000 and data[6479:6753]==b.sinon.tape('english')[6899:7173],
          'Unexpected Sarah replay')
    if english:
        data[6479:6753]=k.tape()[6899:7173]
    return data


def worker(digest,actor,checkpoint):
    sarah=actor=='Sarah'
    english=digest in (t.SHA,t.TUNED)
    check((english or digest==b.SHA) and r.sha(Path('test.sfc').read_bytes())==digest,'Unexpected replay ROM')
    start=0 if sarah else 6485
    offset=420 if sarah else 0
    buttons=keys(sarah,english)
    frames=(k.EN if english else k.JP)+(7220,)
    shots={i-offset-start:f't{i-offset}'for i in frames}
    lib=k.road.a.library()
    def press(frame,hero):
        tick=frame+start-1
        if start and frame==1:
            state=Path(checkpoint).read_bytes()
            check(lib.retro_unserialize(state,len(state)),'Bad kitchen checkpoint')
        ptr=lib.retro_get_memory_data(2)
        if start and tick==start:
            check(ctypes.string_at(ptr+0xf000,1)==b'\x03','Expected Thomas')
            raw=bytes.fromhex('95e5a08e50505050') if actor=='Thomas' else name_entry.encode(actor.ljust(8))
            ctypes.memmove(ptr+0xf300,raw,8)
        if tick+offset>=6494:
            def get(i,n=2):
                return int.from_bytes(ctypes.string_at(ptr+i,n),'little')
            print(tick,f'{get(0xd51b):03X}',f'{get(0x78,3):06X}',f'{get(0x7b):04X}',get(0x77,1),
                  f'{get(0xd51d,3):06X}',ctypes.string_at(ptr+0xd56d,8).hex(),get(0x914),buttons[tick],file=log)
        return None if buttons[tick]==255 else buttons[tick]
    with open('names.tsv','w')as log,patch.object(core,'button',press),patch.dict(core.NATURAL,{'field-thomas':shots}):
        core.run(r.CORES/'snes9x_libretro.dylib',Path('test.sfc').resolve(),r.fills()['FF'],'field-thomas')


def record(root=t.FINAL):
    image=t.read(root)
    def run(label,cart,actor):
        k.road.g.h._capture(root/'kitchen'/label,cart,r.sha(cart),actor,str(root/'route/s6485.bin'),
                            module='tools.thyme_names')
    run('Sarah-before',b.read(),'Sarah')
    run('Sarah',image,'Sarah')
    for name in EDITS:
        run(name,image,name)


if __name__=='__main__':
    worker(*sys.argv[1:])


def ink(folder,hero):
    from PIL import Image
    pages=[p for group in k.PAGES.values()for p in group]
    offset=420 if hero=='Tom' else 0
    pages[0]=(hero+',',*pages[0][1:])
    count=0
    for i,(number,top)in enumerate(zip(k.EN,(127,7,23,39,159,143,23,39,23))):
        with Image.open(folder/f't{number-offset}.png') as source:
            picture=source.convert('RGB')
        def expect(text,y,wide):
            nonlocal count
            points,width=k.a.name_window.latin.compose(text,k.a.batch.FONT)
            limit=208 if wide else 128
            actual={(x,j)for x in range(limit)for j in range(16)
                    if picture.getpixel((16+x,y+j))==(255,255,255)}
            check(width<=limit and points==actual,f'Kitchen lettering {number} {hero} {text} {len(actual^points)}')
            count+=1
        for j,line in enumerate(pages[i]):
            expect(line,top+16*j,i in (1,2,3))
        if i in (1,2,3):
            for j,line in enumerate(pages[0]):
                expect(line,127+j*16,False)
        if i in (4,5):
            for j,line in enumerate(pages[2][-2:]+pages[3]):
                expect(line,7+j*16,True)
        if i in (6,7):
            for j,line in enumerate(pages[4]+pages[5]):
                expect(line,127+j*16,False)
    return count


def verify(root=t.FINAL):
    info=k.event(b.read())
    result={'Luna':ink(root/'route','Luna')}
    for name in ('Sarah',*EDITS):
        folder=root/'kitchen'/name
        check((folder/'sha256.txt').read_text()==t.digest(root),'Wrong kitchen candidate')
        data=[line.split()for line in (folder/'names.tsv').read_text().splitlines()]
        offset=420 if name=='Sarah'else 0
        schedule=keys(name=='Sarah',True)
        check(len(data)==726 and all(int(row[0])==i-offset and int(row[-1])==schedule[i-offset]
              for i,row in enumerate(data,6494)),'Unexpected kitchen button schedule')
        for frame,pc in zip(k.EN,info['pauses']):
            check(data[frame-6494][1:5]==['84B',f'{pc:06X}','86ED','0'],'Missing pause '+name)
        check(data[7176-6494][1:4]==['84C','530000','161F'],'Missing exit')
        calls=[row for row in data if row[2]=='7ED56D']
        raw='95e5a08e' if name=='Thomas'else name_entry.encode(name).hex()
        expected=([]if offset else [raw])+['a6a982ae']
        check(len(calls)==len(expected) and all(row[4]=='1' and row[6].startswith(code)
              and int(row[3],16)==0xd56d+len(code)//2 for row,code in zip(calls,expected)),'Wrong 84B names')
        result[name]=ink(folder,'Tom'if offset else name)
    return result


def compare(before,after,filename):
    """Compare every sampled party byte and the full input tape on a keyboard run."""
    data=[(d/filename).read_bytes()for d in (before,after)]
    sarah='sarah' in after.parts
    check(sarah or 'thomas' in after.parts,'Expected a kitchen keyboard route')
    offset=420 if sarah else 0
    if filename=='states.z':
        left,right=map(zlib.decompress,data)
        start=int((after/'trace.tsv').read_text().split()[0])
        check(len(left)==len(right)==(37000-start)*1283,'Short camp trace')
        expected=bytearray(left)
        tape=k.tape()
        old=b.sinon.tape('english')
        for tick in range(6899,7173):
            i=(tick-offset-start)*1283+1282
            check(left[i]==old[tick],'Unexpected prior advance')
            expected[i]=tape[tick]
        check(expected==right,'Unexpected event flags, party, RNG or input')
        return
    check(filename in ('trace.tsv','dialogue.tsv'),'Wrong keyboard comparison')
    broad=filename=='trace.tsv'
    col=5 if broad else 2
    old,new=[d.splitlines()for d in data]
    check(len(old)==len(new)>30000,'Incomplete kitchen visit')
    stops=k.event(b.read())['pauses']
    observed={}
    for x,y in zip(old,new):
        if x==y and b' 84B 'not in x:
            continue
        u,v=x.split(),y.split()
        stamp=int(v[0])+offset
        check(u[1]==v[1]==b'84B' and 6493<=stamp<7176 and u[:col]==v[:col] and
              (u[7:10]==v[7:10]if broad else u[5:]==v[5:]),'Changed route outside the kitchen')
        cursor=int(v[col],16)
        check(k.START<=cursor<0x5386ed or 0x7ed56d<=cursor<=0x7ed575,'Unexpected event cursor')
        if stamp in k.EN:
            observed[stamp]=cursor
    check(observed==dict(zip(k.EN,stops)),'Incomplete kitchen speech')


def gallery(root=t.FINAL):
    """All nine new pauses and their Japanese counterparts in script order."""
    check(sum(verify(root).values())==287,'Kitchen masks incomplete')
    lines=['''<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width, initial-scale=1">
<title>Sinon · Cooking with Thomas</title>
<style>
body{background:#101825;color:#efeada;font:17px/1.55 system-ui;max-width:1110px;margin:auto;padding:3vw}
h1,h2,a,strong{color:#ffd893}h1{font:clamp(2rem,6vw,4rem) Georgia;margin:.2em 0}
h2{margin-top:2rem}p{max-width:75ch}section{display:grid;grid-template-columns:1fr 1fr;gap:1.2em}
small,figcaption{color:#96ded7}figure{margin:0}figcaption{margin-bottom:.4em}
img{image-rendering:pixelated;width:100%;height:auto;display:block}
@media(max-width:700px){section{grid-template-columns:1fr}}
</style><small>THYME &nbsp; / &nbsp; SINON &nbsp; / &nbsp; 84B</small>
<h1>Cooking with Thomas</h1>
<p>Steam gives Thomas two extra pauses. All nine English pages below come from a single controller replay. Check both windows as the lines scroll. Selecting any capture opens it at native size.</p>
<p><a href="../../../story-map/thyme/index.html">Story tracker</a> · <a href="../castle/index.html">Castle Leonid</a></p>''']
    def group(title,items):
        lines.append(f'<h2>{title}</h2><section>')
        for caption,name in items:
            check((root/'kitchen'/name).is_file(),name)
            lines.append(f'<figure><figcaption>{caption}</figcaption><a href="{name}"><img alt="{caption}" src="{name}" width="256" height="224"></a></figure>')
        lines.append('</section>')
    group('Sarah’s route',[('Before · the nickname','Sarah-before/t6478.png'),('Thyme · Tom','Sarah/t6479.png')])
    group('Thomas’s route',[('Before · edited name','../../../thyme-kitchen/control/t6898.png'),
                             ('Thyme · edited name','../route/t6899.png')])
    for title,indices,new in [('A family tradition',(1,),(1,2)),('Grandfather’s lesson',(2,),(3,)),
                              ('Sarah’s reply',(3,4),(4,5)),('The truth about Grandfather',(5,),(6,7)),
                              ('Thinking of Julian',(6,),(8,))]:
        body=[]
        for i,idx in enumerate(new):
            if i<len(indices):
                j=indices[i]
                body.append((f'Before · {j+1} of 7',f'../../../thyme-kitchen/control/t{k.JP[j]}.png'))
            body.append((f'Thyme · {idx+1} of 9',f'../route/t{k.EN[idx]}.png'))
        group(title,body)
    lines.append('<p>The next five cases reuse Thomas’s checkpoint with a different name. Each row is checked pixel by pixel against the approved Bold font, including the comma after the name.</p>')
    group('Name checks',[(('Default'if name=='Thomas'else name),f'{name}/t6899.png') for name in EDITS])
    lines.append('</html>')
    (root/'kitchen/index.html').write_text('\n'.join(lines))
