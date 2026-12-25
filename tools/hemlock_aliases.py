"""Dessert alias coverage for the private third Myules conversation."""
import os,subprocess,tempfile
from pathlib import Path
from . import hemlock_third as cart, myules_saves, name_entry, shop_prompts, yew
from .remaster import check

r=cart.r
ROOT=r.WORK/'hemlock-aliases'
CART=cart.ROOT/'test.sfc'
SAVES=myules_saves.ROOT
NAMES=cart.third.ALIASES


def capture(folder,image,seed,*,driver="hemlock_aliases.lua"):
    folder.mkdir(parents=True)
    check(len(seed)==8192 and r.sha(r.POWER.read_bytes())==r.POWER_SHA,'Wrong power or battery')
    (folder/'initial.srm').write_bytes(seed)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/'menu.sfc'
        target.write_bytes(image)
        env={k:v for k,v in os.environ.items() if not k.startswith('RS_')}
        env.update(HOME=tmp,RS_OUT=str(folder),RS_POWER=str(r.POWER),
                   RS_BUSINESS=str(r.TEST/driver))
        with (folder/'run.log').open('w') as log:
            subprocess.run([r.MESEN,'--testrunner','--timeout=120',target,r.TEST/'opening.lua'],
                           cwd=tmp,stdout=log,stderr=subprocess.STDOUT,env=env,timeout=130,check=True)
        check(target.read_bytes()==image,'Changed test image')
    (folder/'sha256.txt').write_text(r.sha(image))


def tiles(name):
    data=bytearray(512)
    data[:256:2]=shop_prompts.cell_data(name,4,0)
    return bytes(data)


def edits(base):
    check(r.sha(base)==cart.SHA,'Expected third encounter on Hemlock')
    code=name_entry.assemble('hemlock_aliases')
    check(len(code)<=512 and base[0x5d9000:0x5da200]==base[0x1d9000:0x1da200]==
          r.rom_bytes()[0x1d9000:0x1da200],'Occupied menu mirror')
    check(base[0x52a89:0x52aa0]==bytes.fromhex('202dde7afa2860228032ef60')+bytes(11)
          and base[0x52e7f]==0x6b,'Changed menu fallback')
    masks=bytearray()
    for i,(addr,raw,name) in enumerate(cart.third.aliases()[:8]):
        check(addr==0x3d1588+i*8 and base[addr:addr+8]==raw and name==NAMES[i],'Unexpected alias')
        masks.extend(tiles(name))
    return [(0x52a89,bytes.fromhex('20952a')),(0x52a95,bytes.fromhex('2200905d60')),
            (0x5d9000,code),(0x5d9200,bytes(masks))]


def apply(base):
    image=yew.join(base,base,edits(base))
    check(r.sha(image)==SHA,'Unrecognized assembly')
    return image


SHA='fb20a240da801c1f0ec735084b19b52d9ce81e0339508c934aaf74334baa4873'
MODES=tuple(f'roll{i}' for i in range(8))+('low','high')


def batteries(root=SAVES):
    cold=(root/'first/battery.bin').read_bytes()
    check(len(cold)==8192 and r.sha(cold)=='ac5311c5f73ecb3e379065493ef18b7d2071b15ffd1bdd8102032ff63fe80533',
          'Changed Souffle save')
    out={}
    for n,mode in enumerate(MODES):
        data=(root/mode/'battery.bin').read_bytes() if n<8 else cold
        check(len(data)==8192 and data[45]==(33+n if n<8 else 37) and
              all(x==y or i in (2,3,45) for i,(x,y) in enumerate(zip(data,cold))),'Changed test save')
        out[mode]=data
    check(out['roll4']==cold,'Wrong natural roll')
    return out


def replay(root,base,image,*,modes=MODES):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(base)==image and r.sha(image)==SHA,'Unrelated alias trial')
    seeds=batteries()
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(capture,root/mode/side,rom,seeds[mode]) for mode in modes
              for side,rom in [('control',base),('trial',image)]]
        for job in jobs:
            job.result()


def japanese(cart,slot):
    """Eight single-byte stock glyphs in C5:DE2D upload order."""
    from . import font
    data=bytearray(512)
    addr=0x3d1480+8*slot
    for i,c in enumerate(cart[addr:addr+8]):
        check(c>=0x50,'Not a single-byte name')
        at=font.source(c)
        data[i*64:(i+1)*64:2]=cart[at:at+16]+cart[at+128:at+144]
    return bytes(data)


def ink(packet):
    return {(x,y) for x in range(128) for y in range(32)
            if packet[64*(x//16)+32*(y//16)+16*((x//8)%2)+2*((y//2)%8)] & (128>>(x%8))}


def slot_id(mode):
    return (32 if mode=='low' else 41) if mode in ('low','high') else 33+MODES.index(mode)


def traces(folder,sha,seed,slot,*,translated):
    check((folder/'sha256.txt').read_text()==sha,'Cartridge mismatch')
    check((folder/'initial.srm').read_bytes()==seed==(folder/'final.srm').read_bytes(),'Save change')
    rows=r.read_trace(folder)
    def events(key):
        return [(f,v) for f,k,v in rows if k==key]
    check(events('sram')==[(0,'8192')] and events('done')==[(3360,'3360')],'Incomplete run')
    state=events('state')
    check([f for f,v in state]==list(range(680,3361)),'Missing state')
    ptr=f'FD{0x1480+8*slot:04X}'
    frames=[810,1111,1112,1652,2193,3197]
    draw=events('draw')
    for pc,expected in [('C52A89',frames),('C5DE2D',[] if translated else frames)]:
        check([f for f,v in draw if v.startswith(pc) and v.split()[2]==ptr]==expected,'Alias dispatch')
    check(events('read')==([] if translated else [(810,ptr+' DE4D')]),'Unexpected Japanese lookup')
    for f in frames:
        stem='c5da2a' if f in (810,3197) else 'c5dabd'
        check((folder/f'{f}-{stem}-{ptr.lower()}.bin').read_bytes()==
              (tiles(NAMES[slot-33]) if translated else japanese(r.rom_bytes(),slot)),'Incorrect name upload')
    beam=events('beam')
    check(len(beam)==4952,'Missing display events')
    return (state,[(f,v.rsplit(' ',1)[0]) for f,v in beam],
            [(f,v.split()[:-2]) for f,v in draw if not v.startswith('C5DE2D')])


SHOTS={900:110,1080:110,1200:30,1620:110,1680:46,2160:110,2280:46,2880:None,3000:None,3240:110}


def pixels(left,right,frame,y0,source,expected):
    """Match a complete original screen at the same menu and sprite phase."""
    from PIL import Image
    def read(folder,n,packet):
        im=Image.open(folder/f'{n}.png').convert('RGB')
        if y0:
            check(im.size==(512,448),'Menu resolution')
            box=(112,y0,240,y0+32)
            crop=im.crop(box)
            black={(x,y) for x in range(128) for y in range(32) if crop.getpixel((x,y))==(8,8,8)}
            check(black==packet,f'{folder} name ink at {n}')
            for x,y in source^expected:
                im.putpixel((112+x,y0+y),(0,0,0))
        return im
    for d in (0,1,-1,2,-2,3,-3):
        if read(left,frame+d,source).tobytes()==read(right,frame+d,expected).tobytes():
            return d
    raise ValueError(f'{right} {frame} unexpected surrounding pixels')


def verify_case(root,mode,base,image,seed):
    a,b=(root/mode/s for s in ('control','trial'))
    slot=slot_id(mode)
    english=33<=slot<=40
    source=japanese(base,slot)
    expected=tiles(NAMES[slot-33]) if english else source
    control=traces(a,r.sha(base),seed,slot,translated=False)
    trial=traces(b,r.sha(image),seed,slot,translated=english)
    for old,new,key in zip(control,trial,('state','beam','dispatch')):
        check(old==new,f'{mode} {key}')
    for f in (810,3197):
        filename=f'{f}-c5da2a-7ef300.bin'
        check((a/filename).read_bytes()==(b/filename).read_bytes(),'Changed lead')
    for n in [300,*range(720,3361,60)]:
        party=(a/f'{n}.party').read_bytes()
        check(len(party)==1280 and party==(b/f'{n}.party').read_bytes(),'Party changed')
        if n>=720:
            check(party[0x319]==2 and party[0x80:0x82]==bytes([slot,18]),'Wrong companion')
        v=bytearray((a/f'{n}.vram').read_bytes())
        for addr,active in ((0x1060,840<=n<=2760 or n==3240),(0x49a0,1140<=n<=2760)):
            if active:
                check(v[addr:addr+512]==source,f'{mode} {n} stock name at {addr:x}')
                v[addr:addr+512]=expected
        check(len(v)==65536 and v==(b/f'{n}.vram').read_bytes(),f'{mode} {n} VRAM')
    offsets={n:pixels(a,b,n,y0,ink(source),ink(expected)) for n,y0 in SHOTS.items()}
    return dict(id=slot,name=NAMES[slot-33] if english else None,states=len(trial[0]),brightness=len(trial[1]),
                frames=46,images=offsets)


def verify(root,base,image):
    check(image==apply(base) and r.sha(image)==SHA,'Wrong alias cartridge')
    seeds=batteries()
    return {m:verify_case(root,m,base,image,seeds[m]) for m in MODES}
