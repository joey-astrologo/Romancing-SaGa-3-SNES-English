"""Singular price on Pidona's special three-choice inn offer."""
import ctypes
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import pidona_rooms as rooms
from .remaster import check

r=rooms.r
route=rooms.route
a=rooms.p.a
ROOT=r.WORK/'snow-inn'
SOURCE=r.WORK/'clove/snow/test.sfc'
PARENT='5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b'
START,BITS=rooms.START,rooms.BITMAP


def base():
    image=SOURCE.read_bytes()
    check(r.sha(image)==PARENT,'Wrong Snow parent')
    return image


def compile_event(image,personal=False):
    rooms.source()
    check(image[0x5dd01f:0x5dd023]==bytes.fromhex('5c00e65d')
          and r.sha(image[START:START+393])=='de05ce590c782a6769d79e990aebf4e8ddc131dc377dbd4acb83176a75a89f6f'
          and r.sha(image[BITS:BITS+96])=='30f8efa48e6cdf54d4ef55244b52ea7fa630a94a425aebea47a4c856d5bab1cd'
          and r.sha(image[0x5de600:0x5dee00])=='b0d0937baadb9f1c39bce940f59d11f8fa261a9f3abdbe791f0bd0d785b60be6',
          'Changed inn script, marker list or reader')
    jap=r.rom_bytes()
    slots=rooms.p.g.f.TABLE
    check(image[slots+0x86c*5:slots+0x86d*5]==bytes.fromhex('0030530031')
          and image[slots+0x87e*5:slots+0x87f*5]==bytes.fromhex('0131538831'),
          'Changed inn routing')
    check(image[0x3c394b:0x3c3951]==bytes.fromhex('4d4013010881')
          and image[0x3c4209:0x3c4219]==bytes.fromhex('411019f34f3b10124011234f23131200')
          and all(image[i:j]==jap[i:j] for i,j in
                  [(0x2226,0x2252),(0x3663,0x3689),(0x2969,0x29a1),(0x3ad6,0x3bbe)]),
          'Changed native guest rate')
    for lo,hi in [(0x533189,0x533300),(0x5aec00,0x5aed40)]:
        check(image[lo:hi]==image[lo-0x400000:hi-0x400000]==jap[lo-0x400000:hi-0x400000],
              'Occupied space for inflection')
        check(not any(lo<=int.from_bytes(m[1],'little')<hi for m in
                      re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..'+bytes([lo>>16])+b'))',image,re.S)),
              'Direct reference to inn space')
    old=set(rooms.p.p.x.markers(image))
    prior={x for x in old if START<=x<START+768}
    check(len(prior)==55,'Changed old inn marks')
    marks=[]
    script=bytearray()
    labels={}
    def pc():
        return START+len(script)
    def copy(i,j):
        marks.extend(pc()+mark-START-i for mark in sorted(prior)if START+i<=mark<START+j)
        script.extend(image[START+i:START+j])
    def block(data):
        marks.append(pc())
        script.extend(data)
    def blocks(text):
        return list(a.cartridge.encode_blocks(text,(a.batch.width(text)+15)//16,a.batch.FONT,limit=8))
    copy(0,0x7a)
    names=['Singular','Plural']
    if personal:
        names[:0]=['Solo','SoloPlural']
        labels['SoloTail']=pc()&65535
        # One-guest display ends with the second cell of "you." in place
        # of the live numeral. The next three VM ticks join the normal wait.
        block(bytes.fromhex('5080'))
        block(bytes.fromhex('5080'))
        script.extend(b'\x4e\x00')
        branch=len(script)-1
    for key in names:
        labels[key]=pc()&65535
        currency='aurums' if key.endswith('Plural') else 'aurum'
        cells=blocks("It'll be 1 "+currency+" for")
        check(len(cells)==7,'Price wrapping changed')
        for data in cells[3:]:
            block(data)
        script.append(0x24)
        block(blocks('you.' if key.startswith('Solo') else 'the 1 of you.')[0])
        copy(0x91,0x95)
        labels[key+'Count']=pc()&65535
    copy(0x95,0xa2)
    if personal:
        script[branch]=len(script)-1-branch
    copy(0xa2,0x100)
    events={0x86c:(START,pc())}
    script.append(0)
    reply=pc()
    copy(0x101,0x188)
    events[0x87e]=(reply,pc())
    script.append(0)
    check(len(script)<=768 and len(set(marks))==len(marks),'Inn overflow')
    return dict(script=bytes(script),marks=marks,bits=sorted(old.difference(prior).union(marks)),
                labels=labels,events=events)


def assemble(info):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        (path/'link').write_text('[objects]\ninn.o\n')
        labels=dict(info['labels'])
        if 'Solo' in labels:
            labels['Personal']=1
        opts=[v for name,address in labels.items()for v in ('-D',f'{name}={address}')]
        subprocess.run(['wla-65816',*opts,'-o','inn.o',r.ROOT/'asm/snow_inn.asm'],cwd=path,check=True)
        subprocess.run(['wlalink','-b','link','inn.bin'],cwd=path,check=True)
        return (path/'inn.bin').read_bytes()


def edits(image,personal=False):
    info=compile_event(image,personal)
    mask=bytearray(96)
    for pc in info['marks']:
        i,bit=divmod(pc-START,8)
        mask[i]|=1<<bit
    slots=[(rooms.p.g.f.TABLE+5*k,a.event_direct.SLOT.pack(lo&65535,0x53,hi&65535))
           for k,(lo,hi) in info['events'].items()]
    code=assemble(info)
    check(len(code)<=256,'Inn reader too large')
    output=[(0x5aec00,code),(START,info['script']),(BITS,mask),*slots,
            (0x5de60c,(info['events'][0x86c][1]&65535).to_bytes(2,'little')),
            (0x5de61f,bytes.fromhex('5c00ec5a'))]
    if personal:
        output.append((0x5aed00,a.name_window.default_masks('you.',a.batch.FONT,2)[64:]))
    return sorted(output)


def apply(image,personal=False):
    return rooms.c.s.redwood.yew.join(image,image,edits(image,personal))

THOMAS=r.WORK/'thomas-pidona/clend'
ENTRY=165069
SHORT=166398
SHOTS={166510:'welcome',166810:'offer',166889:'choice',166999:'reply',167700:'end'}


def recorded():
    path=THOMAS/'field.tsv'
    check(r.sha(path.read_bytes())=='7e23b01c6d443ecbb3561e5e2ddc8cab9d851ab8819f3295bd5843f65971f948',
          'Changed Thomas route')
    return {int(x[0]):x for x in map(str.split,path.read_text().splitlines())}


def worker(digest,mode,state):
    lib=route.pub.a.library()
    inputs=recorded()
    start=ENTRY if mode=='solo' else SHORT
    def buttons(t,_,old):
        ram=lib.retro_get_memory_data(2)
        def read(p,n):
            return ctypes.string_at(ram+p,n)
        if t==SHORT+1 and mode=='solo':
            data=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(data,len(data)),'Missing checkpoint')
            Path('quote.bin').write_bytes(data.raw)
        if t==166402:
            check(read(0xef00,1)==bytes([1]) and read(0xef11,2)==bytes([35,1]),'Incorrect initial quote')
            if mode!='solo':
                n,k=map(int,mode.split('-'))
                ctypes.memmove(ram+0xef00,bytes([n]),1)
                ctypes.memmove(ram+0xef12,bytes([k]),1)
        if t-1 in (166401,166810,166889,167699):
            Path(f'w{t-1}.bin').write_bytes(read(0,0x20000))
        v=inputs[t-1][-1]
        return None if v=='None' else int(v)
    with patch.object(route.pub,'ENTRY',start),patch.object(route.pub,'shots',lambda _:SHOTS),\
         patch.object(route.pub,'buttons',buttons):
        route.pub.worker(digest,mode,state)


def capture(path,image,mode,checkpoint):
    route.pub.h._capture(path,image,r.sha(image),mode,str(checkpoint.resolve()),module='tools.snow_inn')


def solo(root,image):
    src=THOMAS/'entry165069.bin'
    check(r.sha(src.read_bytes())=='90c4cd3eb6c444f759c9ee42f0b0ed0c3142e61044c836fc0ffd280e92546ab7','Wrong checkpoint')
    capture(root/'solo',image,'solo',src)


def gallery(root=ROOT):
    rows=[]
    for path,label,text in [('control/solo','Original · Snow',"It'll be 1 aurums for the 1 of you."),
                            ('price/solo','A · Price only',"It'll be 1 aurum for the 1 of you."),
                            ('guest/solo','B · Price and guest',"It'll be 1 aurum for you."),
                            ('guest/11-1','Separate check · 11 aurums',"It'll be 11 aurums for you.")]:
        src=path+'/choice.png'
        check((root/src).is_file(),'Missing screenshot '+src)
        rows.append(f'<article><h2>{label}</h2><p>{text}</p><a href="{src}"><img src="{src}" alt="{text}"></a></article>')
    html="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Pidona · Inn wording</title><style>
body{max-width:1596px;margin:2em auto;padding:0 2%;background:#0a1322;color:#e9efff;font:17px/1.4 system-ui}
h1,h2{margin:.45em 0;color:#ffd888}h2{font-size:1.2em}p{margin:.25em 0 .8em}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(345px,100%),1fr));gap:1em}
article{max-width:512px}img{width:100%;display:block;image-rendering:pixelated}
aside{border-top:1px solid #627287;margin-top:2em;padding-top:.7em;max-width:820px}
</style><h1>Pidona · One guest at the inn</h1>
<p>Same Thomas visit and controller input in all three captures. The inn quotes one aurum. The cursor is on the quest’s free stay.</p>
<section>"""+''.join(rows[:3])+"""</section><aside><h2>Spacing check</h2>
<p>This separate test sets the quote to 11 for a single guest. The existing digit renderer advances 16 pixels per digit. The spacing is unchanged in A and B. This quote is unreachable here. Pidona charges one aurum per guest, so a party of one always sees 1.</p>"""+rows[3]+'</aside>'
    (root/'index.html').write_text(html)


DIGESTS={'control':PARENT,'price':'a14d7d6989ae55c6962fc2e62c135f40991a1492d6adbd0e8603e6449e653677',
         'guest':'6b2bee3dc91eb06a9381f23dad9d24c0972c1e94f1462b4647eed7b2ca4a7822'}
QUOTES=('11-1','10-1','21-1','1-2','2-2','6-4','2-1','0-1','101-1')
PIDONA=('ordinary','short','free','paid','leave','quote')


def replay(root=ROOT):
    control=base()
    for name,digest in DIGESTS.items():
        image=control if name=='control' else apply(control,name=='guest')
        check(r.sha(image)==digest,'Wrong inn image')
        out=root/name
        solo(out,image)
        for mode in QUOTES:
            capture(out/mode,image,mode,out/'solo/quote.bin')
        for mode in PIDONA:
            point=r.WORK/'nutmeg/trial/rooms/edit/cold/entry.bin'
            route.pub.h._capture(out/mode,image,digest,mode,str(point.resolve()),'edit',module='tools.pidona_inn')
        point=r.WORK/'clove/snow/inn/cold/entry.bin'
        route.pub.h._capture(out/'myules',image,digest,'1',str(point.resolve()),module='tools.myules_inn')
        if name!='control':
            rooms.p.p.probes(out,image)


def wording(name,mode):
    price,count=('1','1') if mode=='solo' else mode.split('-')
    cash='aurum' if name!='control' and price=='1' else 'aurums'
    tail='you.' if name=='guest' and count=='1' else f'the {count} of you.'
    return f"It'll be {price} {cash} for",tail


def expected(name,mode):
    from . import latin
    def ink(text):
        return latin.compose(text,a.batch.FONT)[0]
    def rows(lines,x=72,y=15,red=None):
        return {(x+u,y+i*16+v):i==red for i,line in enumerate(lines)for u,v in ink(line)}
    price,_=('1','1') if mode=='solo' else mode.split('-')
    main,tail=wording(name,mode)
    # The existing SFC renderer adds one extra cell per overflow digit.
    # Three digits fill the row, and the next newline scrolls it up.
    y=15 if len(price)==3 else 31
    top=rows([rooms.GREETING[-1]]) if y==31 else {}
    top.update({(72+x+16*(len(price)-1)*(x>=48),y+v):False
                for x,v in ink(main.replace(price,price[0]))})
    for i,digit in enumerate(price[1:],3):
        top.update({(72+16*i+x,y+v):False for x,v in ink('  '+digit+'  0')if x<16})
    top.update(rows([tail],72,47))
    return dict(welcome=rows(rooms.GREETING),reply=rows(['Okay.','Come this way.']),
                offer={**top,**rows(rooms.CHOICES,96,135,0)},choice={**top,**rows(rooms.CHOICES,96,135,1)})


def compare_ink(root,name,mode):
    from PIL import Image,ImageChops
    ink=expected(name,mode)
    original=expected('control',mode)
    for key in SHOTS.values():
        file=mode+'/'+key+'.png'
        shot=root/name/file
        if key in ink:
            check(rooms.p.fare_ink(shot)==ink[key],'Unexpected dialogue pixels '+file)
        if name=='control':
            continue
        before=root/'control'/file
        delta=original.get(key,{}).keys() ^ ink.get(key,{}).keys()
        if not delta:
            check(before.read_bytes()==shot.read_bytes(),'Changed scene '+file)
            continue
        diff=ImageChops.difference(Image.open(before).convert('RGB'),Image.open(shot).convert('RGB'))
        for x,y in delta:
            for i in (-1,0,1):
                for j in (-1,0,1):
                    diff.putpixel((x+i,y+j),(0,0,0))
        check(diff.getbbox() is None,'Unrelated difference in '+file)


def compare_frames(before,after,offset):
    check(len(before)==len(after),'Frame count changed')
    for old,new in zip(before,after):
        check(len(old)==len(new)==15 and old[:5]+old[7:12]+old[13:]==new[:5]+new[7:12]+new[13:],
              'Different input, state or timing at '+old[0])
        if old[5:7]==new[5:7]:
            continue
        x,y=int(old[5],16),int(new[5],16)
        if old[1]=='86C' and old[6]=='3100':
            check(START<=x<=START+256 and START<=y<=START+256+offset
                  and int(new[6],16)==0x3100+offset,'Wrong quote location')
        else:
            # 885 returns to the relocated 87E for one frame.
            check(old[1] in ('87E','885') and START+257<=x<=START+392 and y==x+offset
                  and old[6]=='3188' and int(new[6],16)==0x3188+offset,'Wrong invitation location')


def verify_case(root,name,mode,digest,offset,inputs):
    path=root/name/mode
    control=root/'control'/mode
    start=ENTRY if mode=='solo' else SHORT
    data=json.loads((path/'core.json').read_text())
    def rows(folder):
        return [x.split()for x in (folder/'field.tsv').read_text().splitlines()]
    current=rows(path)
    check((path/'sha256.txt').read_text().strip()==digest and data['core']=='Snes9x'
          and data['frames']==len(current)==167700-start
          and data['captures']=={str(n-start):k for n,k in SHOTS.items()}
          and all(v[0]==str(i) and v[-1]==inputs[i][-1] for i,v in enumerate(current,start)),
          'Incomplete quote replay')
    compare_frames(rows(control),current,offset)
    if mode=='solo':
        check(r.sha((path/'quote.bin').read_bytes())=='c55b4cbb9db27b3af1d12d9d55e12261b744a1300156c55c60554b4aead95624',
              'Changed approach')
        if name=='control':
            check(all(v==inputs[int(v[0])]for v in current)
                  and (path/'choice.png').read_bytes()==(THOMAS/'t166889.png').read_bytes(),
                  'Different Thomas route')
    price,count=('1','1')if mode=='solo' else mode.split('-')
    digits=[v[9][:2*(int(v[6],16)-0xd56d)]for v in current if v[5]=='7ED56D']
    check(digits==[''.join('230'+digit for digit in n) for n in (price,count)],'Lost live digit')
    check([v[1] for i,v in enumerate(current)if i and int(v[0])>=166401 and v[1]!=current[i-1][1]]
          ==['86C','87E','885','880'] and current[-1][2:5]==['305','104','168']
          and all(v[7]==str(int(int(v[0])<167625))for v in current[166401-start:]),'Different free stay')
    for frame in (166401,166810,166889,167699):
        file=f'w{frame}.bin'
        buf=(path/file).read_bytes()
        check(len(buf)==131072 and r.sha(buf)==current[frame-start][12]
              and buf[0xef30:0x10000]==(control/file).read_bytes()[0xef30:0x10000]
              and (buf[0xf000],buf[0xf319],buf[0xf483],buf[0xf4c5])==(3,1,12,0x42+int(frame==167699))
              and buf[0xf31a:0xf31c]==bytes.fromhex('500a'),'Party, money or quest changed')
        if frame in (166810,166889):
            check(buf[0xef00]==int(price) and buf[0xef11:0xef13]==bytes([35,int(count)]),'Wrong quote')
        elif frame==166401:
            check(buf[0xef00:0xef02]==bytes([int(price),0]) and buf[0xef10:0xef14]==bytes([25,35,int(count),1]),
                  'Unexpected native price or count')
    compare_ink(root,name,mode)
    return dict(frames=len(current),release=167625,quote=' '.join(wording(name,mode)),digits=digits)


def verify(root=ROOT):
    from . import inn_dialogue as inn
    parent=base()
    inputs=recorded()
    result=dict(special=rooms.source(),ordinary=inn.source(),images={})
    for name,digest in DIGESTS.items():
        side=root/name
        image=parent if name=='control' else apply(parent,name=='guest')
        check(r.sha(image)==digest,'Changed Snow trial')
        offset=0
        routing=None
        if name!='control':
            info=compile_event(parent,name=='guest')
            offset=info['events'][0x87e][0]-(START+257)
            with patch.object(rooms.p.p,'compile_event',return_value=info):
                routing=rooms.p.p.verify_probes(side,parent,image)
        runs={}
        for mode in ('solo',*QUOTES):
            runs[mode]=verify_case(root,name,mode,digest,offset,inputs)
        for mode in PIDONA:
            ref=root/'control'/mode
            path=side/mode
            baseline,_,case=rooms.movie(ref,PARENT,mode,True)
            check((path/'sha256.txt').read_text().strip()==digest,'Wrong Pidona image')
            movie=[v.split()for v in (path/'field.tsv').read_text().splitlines()]
            compare_frames(baseline,movie,offset)
            if mode=='ordinary':
                check(baseline==movie,'Ordinary inn changed')
            else:
                rooms.lettering(path,mode)
            for tick in (28771,29201,30360):
                file=f'w{tick}.bin'
                buf=(path/file).read_bytes()
                check(r.sha(buf)==movie[tick-route.ENTRY-1][12]
                      and buf[0xef30:0x10000]==(ref/file).read_bytes()[0xef30:0x10000],
                      'Wrong inn response')
            for key in route.shots(mode).values():
                check((path/(key+'.png')).read_bytes()==(ref/(key+'.png')).read_bytes(),
                      'Different two-guest pixels')
            runs[mode]=case
        path=side/'myules'
        field=inn.read(path,digest,'1')
        check((root/'control/myules/field.tsv').read_bytes()==(path/'field.tsv').read_bytes()
              and all(pic.read_bytes()==(path/pic.name).read_bytes()for pic in (root/'control/myules').glob('*.png')),
              'Ordinary Myules inn changed')
        runs['myules']=dict(frames=len(field),release=20679,ink=inn.lettering(path,'wide','1'))
        result['images'][name]=dict(sha=digest,routing=routing,frames=sum(v['frames']for v in runs.values()),runs=runs)
    return result


def report(root=ROOT):
    result=verify(root)
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    gallery(root)
    return result


if __name__=='__main__':
    worker(*sys.argv[1:])
