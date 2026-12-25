"""English companion records for the high-resolution field menus."""
import json
import re
import sqlite3
from contextlib import closing
from . import hemlock_alias_digits as compact, font
from .remaster import check

h=compact.names
r=h.r
ROOT=r.WORK/'anise-menu'
SOURCE=r.WORK/'clove/snow/test.sfc'
PARENT='5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b'
START=0x4b8000
SLOTS=tuple(range(8,33))
FULL=(8,9,17,24,7,41,37,32)
CASES=(7,*SLOTS,*range(33,42))


def base():
    image=SOURCE.read_bytes()
    check(r.sha(image)==PARENT,'Wrong Clove parent')
    return image


def seeds():
    saves=h.batteries()
    return {s:saves[f'roll{s-33}' if 33<=s<=40 else 'roll4']for s in CASES}


def capture(root,image,side,slots=FULL):
    saves=seeds()
    for n in slots:
        h.capture(root/f'slot-{n}'/side,image,saves[n],driver='anise_menu.lua')


def sources(image):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("""SELECT slot,offset,raw,decoded,archive_ja,archive_en,unity_ja,unity_en
                         FROM slots WHERE category='characters' AND slot BETWEEN 8 AND 32
                         ORDER BY slot""").fetchall()
    check(tuple(row[0]for row in rows)==SLOTS,'Incomplete cast')
    labels={}
    for slot,addr,raw,ja,aja,aen,uja,uen in rows:
        check(addr==0x3d1480+8*slot and raw==image[addr:addr+8] and ja==uja
              and ((slot==32 and aja is None) or (aja and aja.replace('　','＿')==ja)) and uen,'Changed Japanese name')
        check(aen==uen or (slot,aen,uen) in [(9,'Young Boy','Young boy'),(32,None,'Tyrese')],
              'Changed English name')
        labels[slot]=uen
    return labels


def tiles(text):
    data=bytearray(512)
    data[:384:2]=h.shop_prompts.cell_data(text,6,0)
    return bytes(data)


def edits(image,*,clean=False):
    stock=r.rom_bytes()
    for address,end,digest in [
            (0x5d9000,0x5d905a,'05f976ab78a8ca6d7bbd039351aa63f68b117455af0c5b8d7399d07f531bfbb2'),
            (0x5e7000,0x5e7200,'92927ada6e02cb2a4b18ff3e249f67e02af6e56229ff33efd5ffb198a961052e'),
            (0x52a30,0x52a9a,'72937dbcb6d688658031cf43f0823010d4c5d8b735451be2fd2ca08a842f6f90'),
            (0x3d14c0,0x3d1588,'35db424dfbd1faeabee287795c4369c48dcdef91110d91bc7ce7f14468e0ecaa')]:
        check(r.sha(image[address:end])==digest,'Changed menu reader or records')
    check(image[START:START+0x3400]==image[0x0b8000:0x0bb400]==stock[0x0b8000:0x0bb400],
          'Occupied menu mirror')
    hits=[m.start() for m in re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf].[\x80-\xb3]\x4b)',image,re.S)]
    check(hits==[0x1d986b,0x25e5cf,0x3a065c,0x3e39a9,0x65e5cf,0x7a065c,0x7e39a9] and
          all(image[p:p+4]==stock[p%0x400000:p%0x400000+4]for p in hits),'Changed reference into mirror')
    code=h.name_entry.assemble('anise_menu')
    check(len(code)<=512,'Name code overflow')
    labels=sources(image)
    masks=b''.join(tiles(labels[n])for n in SLOTS)
    check(len(masks)==12800,'Incomplete menu masks')
    gate=bytes.fromhex('5c00804b')
    if clean:
        check(image[0x5d901a:0x5d901c]==bytes.fromhex('b037')
              and image[0x5d905a:0x5d905e]==image[0x1d905a:0x1d905e]==stock[0x1d905a:0x1d905e]
              and not re.search(rb'[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf][\x5a-\x5d]\x90\x5d',image),
              'Changed local trampoline')
        # Redirect only the BCS after the FD source, length and slot checks.
        # Leave the old Japanese fallback in place for saved lead names.
        hooks=[(0x5d901b,b'\x3e'),(0x5d905a,gate)]
    else:
        hooks=[(0x5d9053,gate)]
    return hooks+[(0x5e709b,b'\x08'),(START,code),(START+512,masks)]


def apply(image,*,clean=False):
    return h.yew.join(image,image,edits(image,clean=clean))


SHA='15779718f9ed8d538cbe987f6b787fa23fc597ec60641a62807a98c83dac16d8'
DRAW=(810,1111,1112,1652,2193,3197)


def sweep(root,image,side):
    h.capture(root/'sweep'/side,image,seeds()[37],driver='anise_menu.lua')


def replay(root,control,image):
    check(image==apply(control) or image==apply(control,clean=True),'Different menu overlay')
    for side,data in [('control',control),('trial',image)]:
        capture(root,data,side,FULL)
        sweep(root,data,side)


def native(cart,n):
    raw=cart[0x3d1480+8*n:0x3d1488+8*n]
    result=bytearray(512)
    k=0
    for i in range(8):
        code=raw[k] if k<8 else 0x50
        k+=1
        if 0x20<=code<=0x23:
            code=code*256+raw[k]
            k+=1
        p=font.source(code)
        result[64*i:64*(i+1):2]=cart[p:p+16]+cart[p+128:p+144]
    return bytes(result)


def pixel(left,right,frame,y,old,new):
    from PIL import Image,ImageChops
    for d in (0,1,-1,2,-2,3,-3):
        a,b=[Image.open(path/f'{frame+d}.png').convert('RGB') for path in (left,right)]
        diff=ImageChops.difference(a,b)
        if y and old is not None:
            check(a.size==b.size==(512,448),'Menu resolution')
            def black(src,x,y,w,height):
                return {(i,j)for i in range(w)for j in range(height)if src.getpixel((x+i,y+j))==(8,8,8)}
            for actual,packet in [(a,old),(b,new)]:
                check(black(actual,112,y,128,32)==h.ink(packet),f'Name ink at {right}/{frame}')
            for u,v in h.ink(old)^h.ink(new):
                diff.putpixel((112+u,y+v),(0,0,0))
            if y==110:
                # Check each original digit with the pitch reduced from sixteen to ten.
                def digits(src,x,width):
                    return black(src,x,144,width,14)
                check(digits(a,192,16)==digits(b,176,16),'Changed LP')
                for x1,x2 in [(144,128),(208,192)]:
                    previous=digits(a,x1,32)
                    check(previous and {(i-4-6*(i//16),j)for i,j in previous}==digits(b,x2,48),
                          'Changed HP/LP')
                diff.paste(0,(128,144,240,158))
        if diff.getbbox() is None:
            return d
    raise ValueError(f'Unexpected pixels at {right}/{frame}')


def traces(root,digests,seed,start,end):
    paired=[]
    for side,digest in zip(('control','trial'),digests):
        folder=root/side
        check((folder/'sha256.txt').read_text()==digest,'Different cartridge')
        check((folder/'initial.srm').read_bytes()==seed==(folder/'final.srm').read_bytes(),'Save changed')
        events={}
        raw=r.read_trace(folder)
        stop=raw.index((end,'done',str(end)))
        # Mesen can drain a queued callback after emu.stop(). Keep evidence
        # through the explicit completion marker. Pin the one observed tail.
        tail=raw[stop+1:]
        if tail:
            check(end==3360 and tail==[(3360,'beam','128 225 878'),(3360,'beam','15 242 854'),
                  (3361,'state','0706 0911 0123 0148 0148 05 00 CC 08 02 20')],
                  'Unexpected callbacks after stop')
        events['post_stop']=tail
        for f,k,v in raw[:stop+1]:
            events.setdefault(k,[]).append((f,v))
        check(events['sram']==[(0,'8192')] and events['done']==[(end,str(end))]
              and [f for f,_ in events['state']]==list(range(start,end+1)),'Missing state')
        paired.append(events)
    left,right=paired
    check(left['state']==right['state'],'Input, state or RNG change')
    def timing(data):
        return [(f,v.rsplit(' ',1)[0]) for f,v in data['beam']]
    check(timing(left)==timing(right),'Display frame or scanline change')
    check('mask' not in left,'Mirror was in use')
    offsets=[int(v.split()[-1])-int(u.split()[-1])for (_,u),(_,v)in zip(left['beam'],right['beam'])]
    return paired,dict(states=len(left['state']),beam=len(offsets),clocks=[min(offsets),max(offsets)],
                       post_stop=[len(q['post_stop'])for q in paired])


def snapshot(root,n,frame,base,old,new,*,sweep=False):
    a,b=(root/key for key in ('control','trial'))
    party=(a/f'{frame}.party').read_bytes()
    check(party==(b/f'{frame}.party').read_bytes() and len(party)==1280,'Party changed')
    if frame>=720:
        check(party[0x319]==2 and party[0x80:0x82]==bytes([n,18])
              and party[150:153]==bytes([65,0,10]),'Unexpected companion')
    v=bytearray((a/f'{frame}.vram').read_bytes())
    if n in SLOTS:
        active=(frame-780)%210==105 if sweep else 840<=frame<=2760 or frame==3240
        secondary=not sweep and 1140<=frame<=2760
        for addr,enabled in ((0x1060,active),(0x49a0,secondary)):
            if enabled:
                check(v[addr:addr+512]==old,'Name source')
                v[addr:addr+512]=new
        if frame>=720:
            v=compact.remap(v,(840 if active else 3300) if sweep else frame,base,65,10)
    check(len(v)==65536 and v==(b/f'{frame}.vram').read_bytes(),f'{n} {frame} VRAM')


def full(root,n,base,digests,seed,labels):
    folder=root/f'slot-{n}'
    left,right=(folder/k for k in ('control','trial'))
    traceset,data=traces(folder,digests,seed,680,3360)
    old,new=(native(base,n),tiles(labels[n]))if n in SLOTS else (None,None)
    ptr=0xfd1480+n*8
    check(data['beam']==4952,'Incomplete display trace')
    for i,(path,events,expected) in enumerate(zip((left,right),traceset,(old,new))):
        draws=events['draw']
        check(events['id']==[(700,str(n))] and [f for f,v in draws if int(v.split()[2],16)==ptr
              and v.startswith(('C5DA2A','C5DABD'))]==list(DRAW),'Different draw')
        native_calls=n==41 or (not i and n in SLOTS)
        check([f for f,v in draws if v.startswith('C5DE2D')and int(v.split()[2],16)==ptr]
              ==(list(DRAW)if native_calls else []),'Different fallback')
        check(events.get('mask',[])==([(810,f'{START+512+(n-8)*512:06X} 4B8044')]
              if i and n in SLOTS else []),'Different mask reference')
        for tick in DRAW:
            stem='c5da2a'if tick in (810,3197)else 'c5dabd'
            filename=f'{tick}-{stem}-{ptr:06x}.bin'
            check((path/filename).read_bytes()==(expected or (left/filename).read_bytes()),'Name packet changed')
    for frame in (810,3197):
        name=f'{frame}-c5da2a-7ef300.bin'
        check((left/name).read_bytes()==(right/name).read_bytes(),'Lead name changed')
    snapshots=(300,*range(720,3361,60))
    for frame in snapshots:
        snapshot(folder,n,frame,base,old,new)
    shots={f:f+pixel(left,right,f,y,old,new)for f,y in h.SHOTS.items()}
    return dict(**data,frames=len(snapshots),images=shots)


def inspect_sweep(root,base,digests,seed,labels):
    folder=root/'sweep'
    left,right=(folder/k for k in ('control','trial'))
    traceset,data=traces(folder,digests,seed,780,8122)
    def enter(n):
        return 810+(n-7)*210
    order=[(enter(n),f'{n} {0xfd1480+n*8:06X}')for n in CASES]
    check(traceset[0]['name']==traceset[1]['name']==order and data['beam']==12304,'Incomplete cycle')
    check(traceset[1]['mask']==[(enter(n),str(n))for n in SLOTS],'Unexpected mask range')
    captures={}
    for n in CASES:
        old,new=(native(base,n),tiles(labels[n]))if n in SLOTS else (None,None)
        original=(left/f'{n}.bin').read_bytes()
        candidate=(right/f'{n}.bin').read_bytes()
        check(len(original)==len(candidate)==512 and
              ((old,new)==(original,candidate)if old else original==candidate),'Unexpected packet')
        frame=enter(n)+75
        for sample in [frame,frame+97]:
            snapshot(folder,n,sample,base,old,new,sweep=True)
        shot=frame+pixel(left,right,frame,110,old,new)
        captures[n]=dict(frame=shot,name=labels.get(n),width=h.shop_prompts.batch.width(labels[n]) if old else None)
    return dict(**data,frames=len(CASES)*2,slots=captures)


def verify(root,control,image):
    check(image==apply(control) or image==apply(control,clean=True),'Wrong menu trial')
    labels=sources(control)
    digests=(r.sha(control),r.sha(image))
    saved=seeds()
    return dict(control=digests[0],trial=digests[1],sweep=inspect_sweep(root,control,digests,saved[37],labels),
                detailed={n:full(root,n,control,digests,saved[n],labels) for n in FULL})


def gallery(root,control,image,*,heroes=False):
    results=verify_joined(root,control,image)if heroes else verify(root,control,image)
    evidence=results['sweep']['slots']
    pieces=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Anise · Party names</title><style>
body{max-width:1056px;margin:auto;background:#142332;color:#eef6ff;padding:2%;font:17px/1.5 system-ui}
h1,h2{color:#ffdc8c}p{max-width:85ch}a{color:#92e4dc}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:16px}
figure{margin:0}img{image-rendering:pixelated;width:100%}summary{cursor:pointer}nav a{display:inline-block;margin-right:1em}
</style><main><h1>Party names and compact HP and LP</h1>
<p>These Mesen captures start from a real two-member save in Myules. The test changes the companion's name ID in memory, keeping Tatyana’s sprite and stats for every demonstration. It does not recruit these characters or change the save.</p>
<p>The trial displays 25 more names using the original localized font. The widest, Bai Meiniang, uses 67 of 96 pixels. All cases keep the same HP and LP with a ten-pixel digit step. Slot 9 follows Steam Unity’s “Young boy”. The archive capitalizes both words.</p>
<p><a href="results.json">Timing, widths and verification results</a></p><nav>''']
    sequence=(24,9,17,*[n for n in SLOTS if n not in (24,9,17)])
    pieces.extend(f'<a href="#id{n}">{n} {evidence[n]["name"]}</a>' for n in sequence)
    pieces.append('</nav>')
    def pair(folder,frame):
        pieces.append('<section>')
        for side,label in [('control','Clove' if results['control']==PARENT else 'Before companion names'),('trial','English trial')]:
            path=f'{folder}/{side}/{frame}.png'
            pieces.append(f'<figure><figcaption>{label}</figcaption><a href="{path}">'
                          f'<img alt="{label}, frame {frame}" loading="lazy" src="{path}"></a></figure>')
        pieces.append('</section>')
    for n in sequence:
        data=evidence[n]
        pieces.append(f'<h2 id="id{n}">{n} · {data["name"]} · {data["width"]} px</h2>')
        pair('sweep',data['frame'])
        if n in FULL:
            pieces.append('<details><summary>Status, Equipment, Skills and Spells</summary>')
            for frame in (1080,1200,1680,2280):
                pair(f'slot-{n}',results['detailed'][n]['images'][frame])
            pieces.append('</details>')
    pieces.append('<h2>Unaffected names</h2><p>These controls check a protagonist, all eight dessert aliases and the next record after the aliases. They keep their previous rendering.</p>')
    for n in (7,*range(33,42)):
        pieces.append(f'<details><summary>Slot {n}</summary>')
        pair('sweep',evidence[n]['frame'])
        pieces.append('</details>')
    if heroes:
        pieces.append('<h2>Ordinary save restarts</h2><p>Direct Snes9x loads of the Clove save files. The same inputs open Equipment and return to the field. No changes are made to the player or party.</p>')
        for key,name in [('default','Katarina'),('custom','ABC'),('legacy','あいう')]:
            pieces.append(f'<h3>{name}</h3><section>')
            for side,title in [('control','Before companion names'),('trial','With companion names')]:
                src=f'ordinary/heroes/{key}/{side}/party.png'
                pieces.append(f'<figure><figcaption>{title}</figcaption><a href="{src}"><img src="{src}" alt="{name}"></a></figure>')
            pieces.append('</section>')
    pieces.append('</main></html>')
    (root/'index.html').write_text('\n'.join(pieces))
    (root/'results.json').write_text(json.dumps(results,indent=2)+'\n')
    return results


def record_pairs(root,control,image):
    from concurrent.futures import ThreadPoolExecutor
    check(image==apply(control) or image==apply(control,clean=True),'Different roster image')
    def one(side,cart):
        sweep(root,cart,side)
        capture(root,cart,side,FULL)
    with ThreadPoolExecutor(2) as pool:
        tasks=[pool.submit(one,side,rom)for side,rom in [('control',control),('trial',image)]]
        for task in tasks:
            task.result()


HEROES={
    'default':('saves/snes9x-save-elm','846602819fd53aeed25429ba11804aac72a2e1905a74fc822032b7763cf06179','8791a99650505050'),
    'custom':('names/save','3847c902a781f48f0ec1f70f34a22e6f232085acd8c21be76a579152f8156a01','e6e7e85050505050'),
    'legacy':('legacy/save','aaa4e6db49f79d9c7bc0a2952cfd42e99ef265c2ba456e2eb3540fb0b55085ae','5152535050505050')
}
HERO_SHOTS={295:'load',940:'party',1050:'selected',1160:'equipment',
            1290:'slots',1640:'field'}


def hero_seed(key):
    folder,digest,_=HEROES[key]
    file=SOURCE.parent/'safety'/folder/'final.srm'
    check(r.sha(file.read_bytes())==digest,'Changed Clove save')
    return file


def hero_worker(digest,key,full=None):
    import ctypes
    from pathlib import Path
    from unittest.mock import patch
    from . import core_boot as core
    check(r.sha(Path('test.sfc').read_bytes())==digest,'Incorrect menu image')
    driver=r.CORES/'snes9x_libretro.dylib'
    lib=ctypes.CDLL(str(driver))
    lib.retro_get_memory_data.restype=ctypes.c_void_p
    keys={330:core.A,780:core.SELECT,990:core.A,1080:core.A,1200:core.A,1320:0,1410:0,1500:0,1560:0}
    seed=hero_seed(key).read_bytes()
    import zlib
    compressor=zlib.compressobj(1) if full else None
    with Path('state.tsv').open('w')as stream:
        def button(frame,route):
            if frame>680:
                ram=ctypes.string_at(lib.retro_get_memory_data(2),0x20000)
                if compressor:
                    with Path('memory.z').open('ab')as dump:
                        dump.write(compressor.compress(ram))
                if frame==681 or frame-1 in HERO_SHOTS:
                    Path(f'{frame-1}.bin').write_bytes(ram)
                fields=[ram[0xf000:0x10000],ram[0x6d6:0x6d8]+ram[0x914:0x916]+ram[0xd9aa:0xd9ae],
                        ram[0x2b28:0x4500],ram]
                stream.write(str(frame-1)+'\t'+'\t'.join(r.sha(buf)for buf in fields)+'\n')
            if 120<=frame<300 and frame%30<4:
                return core.START
            return next((v for i,v in keys.items()if i<=frame<i+4),None)
        with patch.object(core,'button',button),patch.dict(core.NATURAL,{'load':HERO_SHOTS}):
            core.run(driver,Path.cwd()/'test.sfc',seed,'load')
    if compressor:
        with Path('memory.z').open('ab')as dump:
            dump.write(compressor.flush())
    check(Path('final.srm').read_bytes()==seed,'Changed save')
    Path('battery.bin').write_bytes(seed)


def hero_record(root,control,image):
    check(image==apply(control) or image==apply(control,clean=True),'Different roster image')
    for key in HEROES:
        for side,cart in [('control',control),('trial',image)]:
            h.myules_saves.t.g.h._capture(root/'heroes'/key/side,cart,r.sha(cart),key,module='tools.anise_menu')


FIRST='490cefeebbb75d6a1d31bb6379014919e1edf7d1455dcc08c21c198eae4066f2'
CLEAN='d1104c962a63f461bef0598c8a0b4dd0806dca080640fcc3dfa5d63bc9734822'
NO_ROSTER='0cc305a2d59802d56299f4805b0475d5cf4b61330e53e99458b1bb0ed2fb94aa'


def legacy_differences(root,digests,states):
    """Identify every changed byte from the first pair of Anise recordings."""
    import zlib
    check(digests==(NO_ROSTER,FIRST),'Unexpected difference on another cartridge')
    buffers=[]
    for side,digest,reference,expected in zip(('control','trial'),digests,states,
            ('cceab4ca1641d3888ed889c88df9f3b4f6c676683e35e3a9166fa4ded10dd23e',
             '00619aa5cf19455ee7e571623085baf12b553e954f6b544182f433878eca7b43')):
        folder=root/'memory'/side
        check((folder/'sha256.txt').read_text()==digest and
              r.sha((folder/'state.tsv').read_bytes())==expected and
              [line.split()for line in (folder/'state.tsv').read_text().splitlines()]==reference,
              'Legacy evidence changed')
        raw=zlib.decompress((folder/'memory.z').read_bytes())
        check(len(raw)==960*131072,'RAM history length')
        buffers.append(raw)
    extra={}
    count=0
    for i in range(960):
        frames=[buf[i*131072:(i+1)*131072]for buf in buffers]
        check(all(r.sha(frame)==state[i][4]for frame,state in zip(frames,states)),'RAM sample mismatch')
        a,b=frames
        if a!=b:
            count+=1
            if a[:0x1f56]!=b[:0x1f56] or a[0x1f7b:]!=b[0x1f7b:]:
                extra[680+i]=[(j,x,y)for j,(x,y)in enumerate(zip(a,b))if x!=y and not 0x1f56<=j<=0x1f7a]
    check(count==379 and extra=={801:[(0x120a,3,7)],802:[(0x1208,67,66)],803:[(0x1208,142,141)],
                                810:[(0x638,110,109)]},'Different temporary RAM activity')
    return dict(different=count,stack=[0x1f56,0x1f7a],extra=extra)


def verify_heroes(root,control,image):
    result={}
    digests=(r.sha(control),r.sha(image))
    for key in HEROES:
        paths=[root/'heroes'/key/side for side in ('control','trial')]
        rows=[]
        for folder,digest in zip(paths,digests):
            check((folder/'sha256.txt').read_text()==digest and
                  (folder/'battery.bin').read_bytes()==hero_seed(key).read_bytes(),'Hero image or battery changed')
            meta=json.loads((folder/'core.json').read_text())
            check(meta['core']=='Snes9x' and meta['frames']==1640 and meta['route']=='load'
                  and meta['captures']=={str(k):v for k,v in HERO_SHOTS.items()},'Wrong restore case')
            row=[s.split()for s in (folder/'state.tsv').read_text().splitlines()]
            check(len(row)==960 and all(len(v)==5 and int(v[0])==680+j for j,v in enumerate(row)),
                  'Missing hero trace')
            for tick in (680,940,1050,1160,1290):
                ram=(folder/f'{tick}.bin').read_bytes()
                check(len(ram)==131072 and r.sha(ram)==row[tick-680][4] and ram[0xf000]==7
                      and ram[0xf319]==1 and ram[0xf300:0xf308].hex()==HEROES[key][2],
                      'Wrong restored hero')
            rows.append(row)
        for filename in ('core.json',*(label+'.png'for label in HERO_SHOTS.values())):
            check((paths[0]/filename).read_bytes()==(paths[1]/filename).read_bytes(),'Changed '+filename)
        check(all(a[:4]==b[:4] for a,b in zip(*rows)),'Changed party, RNG, or menu graphics')
        measure=dict(different=0)
        if rows[0]!=rows[1]:
            check(key=='legacy','Unexpected hero RAM change')
            measure=legacy_differences(root,digests,rows)
        result[key]=dict(**measure,screens=len(HERO_SHOTS),states=960)
    return result


def verify_joined(root,control,image):
    result=verify(root,control,image)
    result['heroes']=verify_heroes(root/'ordinary',control,image)
    return result


def record_joined(root,control,image):
    record_pairs(root,control,image)
    hero_record(root/'ordinary',control,image)
    if r.sha(image)==FIRST:
        for side,cart in [('control',control),('trial',image)]:
            h.myules_saves.t.g.h._capture(root/'ordinary/memory'/side,cart,r.sha(cart),'legacy','ram',
                                          module='tools.anise_menu')
    return gallery(root,control,image,heroes=True)


def compare_hooks(first,clean,control,image,variant):
    """Match actual cartridge reads, menu calls, timing, VRAM and party bytes."""
    check((r.sha(control),r.sha(image),r.sha(variant))==(NO_ROSTER,FIRST,CLEAN)
          and apply(control)==image and apply(control,clean=True)==variant,'Different hook pair')
    result={}
    for case in ['sweep',*(f'slot-{n}' for n in FULL)]:
        a,b=(folder/case/'trial'for folder in (first,clean))
        check((a/'sha256.txt').read_text()==FIRST and (b/'sha256.txt').read_text()==CLEAN,'Wrong pair')
        files=['trace.tsv','final.srm']
        for pattern in ('*.party','*.vram','*.bin'):
            files.extend(path.name for path in a.glob(pattern))
        check(all((a/name).read_bytes()==(b/name).read_bytes()for name in files),'Changed trace in '+case)
        frames=[885+210*i for i in range(len(CASES))]if case=='sweep' else h.SHOTS
        offsets={f:f+pixel(a,b,f,None,None,None)for f in frames}
        result[case]=dict(files=len(files),frames=offsets)
    return result


if __name__=='__main__':
    import sys
    hero_worker(*sys.argv[1:])
