"""Compare natural versus zero-padded minutes without altering stored counters."""
if __name__=='__main__':
    import sys
    from pathlib import Path
    from . import core_boot as core
    original=core.button
    def controls(f,route):
        if f<700:
            return original(f,route)
        keys={720:core.SELECT,840:core.UP,930:core.A,1080:core.DOWN,1200:core.A,1320:core.A,1440:core.A}
        return keys.get(f-f%30) if f%30<4 else None
    core.button=controls
    core.LOAD_SHOTS={295:'load',680:'restored',810:'menu',1020:'slots',1170:'second',1290:'write',
                     1410:'back',1530:'both',1755:'end'}
    core.run(Path(sys.argv[1]),Path.cwd()/'test.sfc',Path('initial.srm').read_bytes(),'load')
    raise SystemExit(0)


from concurrent.futures import ThreadPoolExecutor
from . import laurel_time as time
from .remaster import check

r=time.r
ROOT=r.WORK/'laurel-clock'


def edits(image):
    check(r.sha(image)==time.SHA,'Expected the Laurel time trial')
    start=0x5df13c
    stop=0x5df1a0
    check(image[start:stop]==image[start-0x400000:stop-0x400000],'Occupied clock storage')
    # The units cell is already correct. Replace a blank tens cell with 0.
    # Keep the existing branch to Full at 5D:F085 when minutes >=10.
    old=bytes.fromhex('b9da3f99d63fb9dc3f99d83fa9002099da3f99dc3f')
    check(image[0x5df070:0x5df085]==old,'Unexpected natural minute map')
    tens=bytes.fromhex('a95022 99d63f a95222 99d83f 286b')
    # Stage a zero at VRAM tile 250 before the same nineteen clock cells.
    atlas=bytes.fromhex('8b a260f1 a02c37 a93f00 547e5d a2c0b6 a9bf04 547e5d ab '
                        'a90005 8d2a37 a98012 8d2837 60')
    return [(0x5df070,tens),(0x5df121,atlas),(0x5df160,time.levels.digits.tiles(image,0,8))]


def apply(image):
    out=bytearray(image)
    for pc,buf in edits(image):
        out[pc:pc+len(buf)]=buf
    return time.levels.digits.target.pine.join.banner.checksum(out)


def images():
    original=time.CART.read_bytes()
    a=time.apply(original)
    return original,a,apply(a)


SHA='79ab64b962ef7e691729b5e949f83c90e3940fcda63a9a8b604cf379d85faed7'


def japanese(root):
    import os
    import subprocess
    import sys
    import tempfile
    from pathlib import Path
    folder=root/'legacy'
    folder.mkdir(parents=True)
    source=r.rom_bytes()
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        p=Path(tmp)
        (p/'initial.srm').write_bytes(b'\xff'*8192)
        (p/'test.sfc').write_bytes(source)
        keys=['down',*['b']*4,*['a']*8]
        with (folder/'run.log').open('w') as log:
            subprocess.run([sys.executable,r.ROOT/'tools/maple_save.py',r.CORES/'snes9x_libretro.dylib',
                            'kana8',*keys],env=dict(os.environ,HOME=tmp),cwd=tmp,
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=240)
        for f in (p/'core.json',p/'final.srm',*p.glob('*.png')):
            f.replace(folder/f.name)
    (folder/'image.sha256').write_text(r.sha(source))


def core_route(root,core,tag,cart):
    folder=root/core/tag
    folder.mkdir(parents=True,exist_ok=True)
    launch=time.slot_check.launch
    launch(folder/'legacy',cart,core,(root/'legacy/final.srm').read_bytes())
    launch(folder/'write',cart,core)
    launch(folder/'read',cart,core,(folder/'write/final.srm').read_bytes())


def folders(root,recorded):
    return (recorded/'fixed',recorded/'wide/fixed'),(root/'B',root/'B/wide')


def gallery(root,recorded=time.ROOT):
    import os
    (a,aw),(b,bw)=folders(root,recorded)
    doc="""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Save and Load · minute display</title>
<style>body{font:16px/1.45 system-ui;background:#111c27;color:#edf0ef;max-width:1060px;margin:auto;padding:1em}
h1{margin:.25em 0}p{margin:.5em 0 1.3em;max-width:75ch;color:#cfdae3}
.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
h2,figcaption{font-weight:700;font-size:clamp(15px,2.1vw,22px);margin:0;color:#ffdc90}
figure{margin:0 0 12px}figcaption{margin-bottom:.3em}
img{display:block;aspect-ratio:8/7;width:100%;image-rendering:pixelated}
.crop{position:relative;width:100%;aspect-ratio:112/26;overflow:hidden}
.crop img{width:457.142857%;position:absolute;left:-312.5%}
hr{border:0;border-top:1px solid #415266;margin:1.5em 0}</style>
<h1>Save and Load clock</h1>
<p>Both options use the same ten-pixel digit spacing. B adds a zero when the minute count is below ten. Pick any crop to open the original emulator capture.</p>
<div class="pair"><h2>A · Single-digit minutes</h2><h2>B · Two-digit minutes</h2></div>
"""
    rows=(('0:2','0:02',a/'load/load.png',b/'load/load.png',82),
          ('10:0','10:00',aw/'9510.png',bw/'9510.png',130),
          ('99:59','99:59',aw/'9510.png',bw/'9510.png',82))
    def pair(x,y,p,q,top=None):
        parts=['<div class="pair">']
        for key,label,path in (('A',x,p),('B',y,q)):
            link=os.path.relpath(path,root)
            parts.append(f'<figure><figcaption>{key} · {label}</figcaption><a href="{link}">')
            img=f'<img src="{link}" alt="Choice {key}, {label}"'
            if top is None:
                parts.append(img+'>')
            else:
                parts.append(f'<div class="crop">{img} style="top:{-100*top/26:.6f}%"></div>')
            parts.append('</a></figure>')
        return ''.join(parts)+'</div>'
    for row in rows:
        doc+=pair(*row)
    doc+='<p>The first row comes from a real Snes9x save. The next two use temporary Mesen preview values. Both versions display the same 99:59.</p><hr>'
    for title,p,q in (('Load',a/'load/load.png',b/'load/load.png'),
                      ('Save',a/'slots/all.png',b/'slots/all.png'),
                      ('Save · assisted values',aw/'9510.png',bw/'9510.png')):
        doc+=pair(title,title,p,q)
    doc+='<hr><h2>Eight-character Japanese name</h2>'
    doc+='<p>The original Japanese game wrote the first file. Loading it and saving to the second file keeps the full name and the original HP and LP spacing on both options.</p>'
    doc+=pair('Legacy save','Legacy save',root/'snes9x/A/resave/both.png',root/'snes9x/B/resave/both.png')
    (root/'index.html').write_text(doc)


def legacy_menu(root,core,tag,cart):
    """Take the untouched Japanese first slot back into Save and write slot two."""
    import os
    import subprocess
    import sys
    import tempfile
    from pathlib import Path
    folder=root/core/tag/'resave'
    folder.mkdir(parents=True)
    seed=(root/'legacy/final.srm').read_bytes()
    (folder/'initial.srm').write_bytes(seed)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        p=Path(tmp)
        (p/'initial.srm').write_bytes(seed)
        (p/'test.sfc').write_bytes(cart)
        with (folder/'run.log').open('w') as log:
            subprocess.run([sys.executable,'-B','-m','tools.laurel_clock',r.CORES/(core+'_libretro.dylib')],
                           cwd=tmp,env=dict(os.environ,HOME=tmp,PYTHONPATH=str(r.ROOT)),
                           stdout=log,stderr=subprocess.STDOUT,check=True,timeout=160)
        for f in (p/'core.json',p/'final.srm',*p.glob('*.png')):
            f.replace(folder/f.name)
    (folder/'image.sha256').write_text(r.sha(cart))




TAGS=('Original','A','B')
LEGACY='ed150e0e9b06846972a12818e0f8ddb520bae4966ee99830e7d1550b4828d93c'
ROUTES={'legacy':5,'write':4,'read':5,'resave':9}


def replay(root):
    """Capture the alternative and legacy matrix. Reuse the earlier A recordings."""
    root.mkdir(parents=True)
    carts=images()
    def sessions():
        time.multiple(root/'B',carts[-1])
        japanese(root)
    def route(core):
        for tag,cart in zip(TAGS,carts):
            core_route(root,core,tag,cart)
            legacy_menu(root,core,tag,cart)
    with ThreadPoolExecutor(2) as pool:
        task=pool.submit(sessions)
        time.capture(root/'wide/B',carts[-1])
        task.result()
        (root/'wide/B').rename(root/'B/wide')
        for job in [pool.submit(route,core) for core in r.LIBRETRO]:
            job.result()


def _minute(image,value,padded):
    ink=time._clock(image,value,minute=not padded)
    if padded and value<10:
        ink|={(x+8,y) for x,y in time.levels.digits.digits.glyph(image,0)}
    return ink


def _read(image,path,values,padded):
    from PIL import Image
    shot=Image.open(path).convert('RGB')
    scale=shot.height//224
    for row,value in values.items():
        y=(39+48*row)*scale
        area=shot.crop((416,y,448,y+16*scale))
        expected={(i,j*scale+d) for i,j in _minute(image,value,padded) for d in range(scale)}
        actual={(i,j) for i in range(32) for j in range(16*scale) if area.getpixel((i,j))==time.INK}
        check(actual==expected,f'Wrong minutes on {path} row {row}')


def _captured(root,recorded,image):
    from PIL import Image,ImageChops
    for (main,wide),padded in zip(folders(root,recorded),(False,True)):
        for p in (main/'slots',main/'load',wide):
            check((p/'image.sha256').read_text().strip()==(SHA if padded else time.SHA),'Unexpected clock input')
        _read(image,main/'slots/all.png',{i:2 for i in range(4)},padded)
        _read(image,main/'load/load.png',{i:2 for i in (1,2,3)},padded)
        _read(image,wide/'9510.png',{0:0,1:59,2:0,3:9},padded)
    (a,aw),(b,bw)=folders(root,recorded)
    for route in ('slots','load'):
        for file in ('core.json','final.srm'):
            check((a/route/file).read_bytes()==(b/route/file).read_bytes(),'Changed Snes9x save or session')
        for old in (a/route).glob('*.png'):
            x,y=[Image.open(k).convert('RGB') for k in (old,b/route/old.name)]
            diff=ImageChops.difference(x,y)
            if old.stem in (*time.slot_check.COUNTS,'load') and old.stem!='saved':
                for top in (39,87,135,183):
                    diff.paste(0,(416,top,448,top+16))
            check(not diff.getbbox(),f'Unexpected change on {old.stem}')
    def trace(p):
        lines=(p/'trace.tsv').read_text().splitlines()
        check(lines[-1]=='10200\tdone\t10200','Incomplete clock trace')
        return [s for s in lines if '\tstate\t' in s],[s.split()[:3] for s in lines if '\tdraw\t' in s]
    states,calls=trace(aw)
    check((len(states),len(calls))==(2401,2713) and (states,calls)==trace(bw),'Changed clock or draw timing')
    def beam(p):
        return [(f,y,v) for f,y,h,v in (map(int,line.split()) for line in (p/'beam.tsv').read_text().splitlines())]
    before,after=beam(aw),beam(bw)
    check(len(before)==len(after)==4730 and [(x,y) for x,y in zip(before,after) if x!=y]==
          [((f,245,15),(f,246,15)) for f in (8075,8495,8975,9455)],'Changed blanking')
    frames=[f for f in range(7950,10201) if f%30==0 or 30<=f%120<=48]
    zero=time.levels.digits.tiles(image,0,8)
    for f in frames:
        x,y=[(src/f'{f}.party').read_bytes() for src in (aw,bw)]
        check(x==y and len(x)==1280,f'Changed party at {f}')
        u,v=[(src/f'{f}.vram').read_bytes() for src in (aw,bw)]
        check(len(u)==len(v)==65536,'Truncated video capture')
        model=bytearray(u)
        if v[0x2500:0x2540]!=u[0x2500:0x2540]:
            model[0x2500:0x2540]=zero
        for row in (5,17,23):
            for j in (0,2):
                p=0xb800+row*64+j*32+52
                if u[p:p+4]!=v[p:p+4]:
                    check(u[p+2:p+4]==bytes.fromhex('0020') and u[p:p+2] in
                          [(0x2278+j).to_bytes(2,'little'),(0x229c+j).to_bytes(2,'little')],
                          'Changed existing minute digit')
                    model[p:p+4]=(0x2250+j).to_bytes(2,'little')+u[p:p+2]
        check(v==model,f'Unexpected video difference at {f}')
    return dict(states=len(states),calls=len(calls),video=len(frames),blank=len(before))


def _legacy(seed,final):
    check(r.sha(seed)==LEGACY and len(final)==8192 and seed[1]==0 and final[1]==1,
          'Wrong Japanese save or selected slot')
    check(seed[:1]==final[:1] and seed[2:2732]==final[2:2732] and seed[5462:]==final[5462:],
          'Changed previous or empty slot')
    check(final[250:258]==final[2980:2988]==b'Q'*8,'Lost a Japanese character')


def matrix(root,core):
    from PIL import Image,ImageChops
    import json
    legacy=(root/'legacy/final.srm').read_bytes()
    check((root/'legacy/image.sha256').read_text()==r.HASHES['japanese'] and r.sha(legacy)==LEGACY,
          'Wrong legacy source')
    count=0
    for route,shots in ROUTES.items():
        src=root/core/'Original'/route
        refs=json.loads((src/'core.json').read_text())
        check(len(refs['captures'])==shots and refs['frames']==(9980 if route=='write' else 1755),
              'Wrong replay length')
        for tag,digest in zip(TAGS,(time.BASE,time.SHA,SHA)):
            path=root/core/tag/route
            check((path/'image.sha256').read_text()==digest,'Unexpected replay image')
            check(json.loads((path/'core.json').read_text())==refs,f'Changed replay on {core} {route}')
            seed=(path/'initial.srm').read_bytes()
            final=(path/'final.srm').read_bytes()
            check(len(seed)==len(final)==8192 and final==(src/'final.srm').read_bytes(),'Changed save data')
            if route=='resave':
                _legacy(seed,final)
            elif route=='write':
                check(seed==b'\xff'*8192 and seed!=final,'Missing save')
            else:
                check(seed==final==(legacy if route=='legacy' else (path.parent/'write/final.srm').read_bytes()),
                      'Wrong reload data')
            if tag=='Original':
                continue
            for shot in refs['captures'].values():
                x,y=[Image.open(d/(shot+'.png')).convert('RGB') for d in (src,path)]
                diff=ImageChops.difference(x,y)
                if shot in ('load','slots','saved','second','write','both','end'):
                    check(diff.getbbox() and x.size==y.size==(512,224),'Missing updated slot')
                    for top in (39,87,135):
                        diff.paste(0,(368,top,400,top+16))
                        diff.paste(0,(416,top,448,top+16))
                        if route in ('write','read'):
                            diff.paste(0,(112,top+16,224,top+24))
                check(not diff.getbbox(),f'Unexpected {core} {tag} {route} at {shot}, {diff.getbbox()}')
                count+=1
    return count


def verify(root,recorded=time.ROOT):
    _,a,b=images()
    check((r.sha(a),r.sha(b))==(time.SHA,SHA),'Wrong clock alternatives')
    return dict(mesen=_captured(root,recorded,b),cores={k:matrix(root,k) for k in r.LIBRETRO})
