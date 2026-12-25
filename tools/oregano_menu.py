"""Private Marjoram layer for the six ordinary army orders in Khalid's campaign."""
from contextlib import closing
import ctypes
import json
import os
from pathlib import Path
import sqlite3
from struct import pack, iter_unpack
import subprocess
import sys
from unittest.mock import patch
import zlib

from . import army_next as route, batch, latin, marjoram, yew_caldawing as driver
from .remaster import check

r=route.r
ROOT=r.WORK/'oregano-menu'
SHA='0276aff0911957372c3340e7d1fbc8290aae72616a9347b5d844368b36c1cee0'
# SFC slot, Steam army_orders ID, Japanese, English, complete SFC bytes
LABELS=(
    (12,2,'前進攻撃','Forward Attack','5050f8217f21a0219d505050'),
    (6,14,'全軍後退','All Withdraw','505021a120cc20d821ad5050'),
    (2,15,'全軍防御','All Guard','505021a120cc21a221aa5050'),
    (4,3,'全軍突撃','All Charge','505021a120cc2139219d5050'),
    (5,13,'全軍退却','All Retreat','505021a120cc21ad21e05050'),
    (44,8,'指揮官突撃','Command Charge','50216021c621f52139219d50'),
)
HOOK=0x30f71
NATIVE=0x68a800
SELECT=0x68b000
CODE=0x68b600
MASKS=0x68b700
END=0x68bc00
SOURCE=0x3d52c0
SHOTS={'goblins':3,'defense':2,'charge':3}


def glyph(i):
    return (i//8)*256+(i%8)*16


def lettering(text):
    ink,width=latin.compose(text,batch.FONT)
    left=(96-width)//2-1
    result={(x+left,y)for x,y in ink}
    check(all(1<=x<=94 and 1<=y<=14 for x,y in result),'Oversize command '+text)
    return result


def references(base):
    check(len(base)==0x800000 and
          r.sha(base[0x30f25:0x312c3])=='548a01a4e0f511fd533af80bfb5e5d95f818859431487a6184b547a0eb508f67',
          'Expected native C3 glyph renderer')
    rom=r.rom_bytes()
    check(base[NATIVE:END]==base[NATIVE-0x400000:END-0x400000]==rom[NATIVE-0x400000:END-0x400000],
          'Occupied command mirror')
    # The two A800 and B000 lookalikes in the CPU banks are instruction boundaries
    # in C3/C4. Check the bytes at each site against the stock image.
    for p in (0x40507,0x43d77,0x36bf7,0x45228):
        check(base[p-5:p+6]==rom[p-5:p+6],'Changed neighboring instructions')
    for p,count in ((NATIVE,4),(SELECT,3),(CODE,0),(MASKS,0)):
        check(base.count(p.to_bytes(3,'little'))==count,
              'New address reference')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for slot,i,ja,en,raw in LABELS:
            check(db.execute("SELECT ja,en FROM strings WHERE category='army_orders' AND id=?",(i,)).fetchall()
                  ==[(ja,en)],'Changed Steam order')
            pc=SOURCE+slot*12
            check(base[pc:pc+12]==bytes.fromhex(raw)==rom[pc:pc+12],'Changed SFC order')


def graphics():
    select=bytearray(CODE-SELECT)
    masks=bytearray(END-MASKS)
    for i,(slot,_,_,name,raw) in enumerate(LABELS):
        row=bytes.fromhex(raw)
        p=0
        for block in range(6):
            # $03D6 already points past the glyph when the renderer runs.
            p+=1+(row[p]<0x24)
            k=(SOURCE+slot*12+p-0x3d5200)*2
            check(not any(select[k:k+2]),'Repeated reader position')
            select[k:k+2]=pack('<H',(MASKS&65535)+glyph(6*i+block))
        for x,y in lettering(name):
            y-=1
            offset=glyph(i*6+x//16)+8*(x//8%2)+128*(y//8)+y%8
            masks[offset]|=128>>(x%8)
    return bytes(select),bytes(masks)


def dispatch():
    # Original eight byte-wide STZs per iteration become four word STZs at
    # the same addresses. Keep X=0 on entry, same increments and X=16 on exit.
    entry=bytes.fromhex('c220 741e 742e 743e 744e e8e8 e01000 90f1 5c00b668')
    # Use Y from the original 10-bit font index when a position has no entry.
    # A, X and Y are 16-bit here. Bank $68 is slow, unlike FastROM $EC.
    fallback=bytes.fromhex('ad8500 0a aa bf00a868')
    def path(bank,n,padding):
        return (bytes.fromhex('a8 840c a9 00')+bytes([bank])+bytes.fromhex('8508 6407 a2')
                +pack('<H',n)+bytes.fromhex('ca d0fd '+padding+' 5cad0fc3'))
    hit=path(0x68,10,'890000 890000')
    near=fallback+path(0xec,7,'8000 8000 8000 890000')
    native=fallback+path(0xec,13,'ea')
    # Read the bank and high byte first. Only FD:5200..54FF can index the
    # post-glyph table. ASL of $5200 yields $A400, plus $680C00 is $68B000.
    select=bytes.fromhex('afd60300 0a aa bf000c68 f0')+bytes([len(hit)])
    check(len(select+hit+near)<128,'Oversize command branch')
    gate=bytes.fromhex('afd70300 38 e952fd c90300 b0')+bytes([len(select+hit+near)])
    return entry,gate+select+hit+near+native


def edits(base):
    references(base)
    select,masks=graphics()
    entry,code=dispatch()
    return [(HOOK,entry),(NATIVE,pack('<1024H',*(glyph(i)for i in range(1024)))),
            (SELECT,select),(CODE,code),(MASKS,masks)]


def apply(base):
    return marjoram.yew.join(base,base,edits(base))


BANDS=(0x100be,0x102de)
BAND=192
ROUTE=route.CORE


def worker(digest):
    run=ROUTE.run
    def sample(*args,**kwargs):
        state,press=ROUTE.opening_state,ROUTE.button
        ram=None
        def remember(p):
            nonlocal ram
            ram=p
            return state(p)
        def button(t,hero):
            f=t-1
            if 30137<=f<=37235 or route.FIRST-1<=f<route.LAST:
                raw=bytearray(ctypes.string_at(ram,0x20000))
                lines=bytearray()
                for pos in BANDS:
                    lines.extend(raw[pos:pos+BAND])
                    raw[pos:pos+BAND]=bytes(BAND)
                samples.extend(pack('<I',f)+bytes.fromhex(r.sha(raw))+lines)
            return press(t,hero)
        samples=bytearray()
        with patch.object(ROUTE,'opening_state',remember),patch.object(ROUTE,'button',button):
            run(*args,**kwargs)
        Path('tiles.z').write_bytes(zlib.compress(samples))
    with patch.object(ROUTE,'run',sample):
        driver.worker(digest,'pulse')


def capture(path,image):
    path=path.resolve()
    path.mkdir(parents=True)
    digest=r.sha(image)
    (path/'test.sfc').write_bytes(image)
    with (path/'log').open('w')as log:
        subprocess.run([sys.executable,'-B','-m','tools.oregano_menu',digest],cwd=path,
            stdout=log,stderr=subprocess.STDOUT,check=True,timeout=300,
            env=dict(os.environ,HOME=str(path),RS3_CORES=str(r.CORES),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
    (path/'sha256.txt').write_text(digest)


def replay(root,base,image):
    check(apply(base)==image,'Expected army command layer')
    for key,cart in [('control',base),('trial',image)]:
        capture(root/key,cart)


def original(image,raw):
    data=bytes.fromhex(raw)
    ink=set()
    p=0
    for j in range(6):
        n=1+(data[p]<0x24)
        code=int.from_bytes(data[p:p+n],'big')
        slot=(code&1023) if n==2 else code-0x50
        start=0x2c0000+glyph(slot)
        for y in range(14):
            for k in range(16):
                if image[start+(y//8)*128+y%8+(k//8)*8]&(128>>(k%8)):
                    ink.add((j*16+k,y+1))
        p+=n
    return ink


def strip(ink):
    # Model OR with a right shift, then OR with the result shifted left
    # twice. The intermediate edge falls off each 16-pixel boundary.
    shadow={(x+dx,y+dy)for x,y in ink for dx in (-2,-1,0,1)
            if 0<=x%16+dx<16 and (x%16<15 or dx!=-1)for dy in (-1,0,1)}
    data=bytearray(384)
    for plane,points in enumerate((ink,shadow)):
        for x,y in points:
            data[192*(y//8)+16*(x//8)+2*(y%8)+plane]|=128>>(x%8)
    return bytes(data)

# Exact first and last differences in the six-slot graphic strip, inclusive.
WINDOWS=((32562,34014),(42852,45211),(45212,45801))
PALETTES={'goblins':(255,141,139),'defense':(255,89,90),'charge':(255,8,8)}


def samples(path):
    raw=zlib.decompress((path/'tiles.z').read_bytes())
    return list(iter_unpack('<I32s384s',raw))


def compare_tiles(base,left,right):
    wanted=[(strip(original(base,raw)),strip(lettering(name)))for _,_,_,name,raw in LABELS]
    frames=[*range(30137,37236),*range(route.FIRST-1,route.LAST)]
    check(len(left)==len(right)==len(frames)==19700,'Incomplete campaign')
    changed={}
    for start,end in WINDOWS:
        for frame in range(start,end+1):
            changed[frame]=wanted[min(frame-start,5)]
    for t,(f,a,x),(g,b,y)in zip(frames,left,right):
        check(f==g==t and a==b,'Changed non-graphic combat data at '+str(t))
        if t in changed:
            check((x,y)==changed[t],'Incorrect order graphic at '+str(t))
        else:
            check(x==y,'Unexpected graphics change at '+str(t))
    return changed.keys()


def picture(old,new,key,base):
    from PIL import Image,ImageChops
    a,b=[Image.open(path/(key+'.png')).convert('RGB')for path in (old,new)]
    check(a.size==b.size==(256,224),'Wrong army capture')
    # Include every pixel of the count, cursor, border and surrounding battle.
    patch=(64,23,160,119)
    diff=ImageChops.difference(a,b)
    diff.paste((0,0,0),patch)
    check(diff.getbbox() is None,'Changed background or count in '+key)
    for i,(_,_,_,name,raw)in enumerate(LABELS):
        color=PALETTES[key] if i==SHOTS[key] else (255,255,255)
        rect=(64,23+16*i,160,39+16*i)
        for im,expected in ((a,original(base,raw)),(b,lettering(name))):
            bits={(p%96,p//96)for p,c in enumerate(im.crop(rect).getdata())if c==color}
            check(bits==expected,'Wrong visible '+name+' on '+key)


def verify(root,base,image):
    check(apply(base)==image,'Wrong army overlay')
    old,new=root/'control',root/'trial'
    for path,cart in ((old,base),(new,image)):
        check((path/'test.sfc').read_bytes()==cart and (path/'sha256.txt').read_text()==r.sha(cart),
              'Wrong recorded image')
    captures=json.loads((old/'core.json').read_text())
    names=set(captures['captures'].values())
    check(len(names)==20 and captures['frames']==51630 and
          captures['state']['51630']['event']=='B49','Incomplete return to Loanne')
    for key in ('trace.tsv','core.json'):
        check((old/key).read_bytes()==(new/key).read_bytes(),'Changed campaign '+key)
    check(len((old/'trace.tsv').read_text().splitlines())==49130,'Truncated field samples')
    if r.sha(base)==marjoram.SHA:
        check(r.sha(image)==SHA,'Changed standalone candidate')
        for key in ['trace.tsv','core.json','battle.tsv',*(name+'.png'for name in names)]:
            check((old/key).read_bytes()==(marjoram.FINAL/'routes/trial'/key).read_bytes(),
                  'Changed Marjoram reference '+key)
    changed=compare_tiles(base,samples(old),samples(new))
    vs=[(p/'battle.tsv').read_text().splitlines()for p in (old,new)]
    check(len(vs[0])==len(vs[1])==19700 and
          [int(a.split()[0])for a,b in zip(*vs) if a!=b]==list(changed),
          'Unexpected full-RAM differences')
    for key in names:
        if key in SHOTS:
            picture(old,new,key,base)
        else:
            check((old/(key+'.png')).read_bytes()==(new/(key+'.png')).read_bytes(),
                  'Changed '+key)
    return dict(control=r.sha(base),trial=r.sha(image),trace=49130,battle=19700,strip_changes=len(changed),
                menus=len(SHOTS),matched_other_pictures=len(names)-len(SHOTS),
                labels={name:batch.width(name)for _,_,_,name,_ in LABELS})


def spells(root,image):
    from types import SimpleNamespace
    from . import marjoram_checks, dill_spells
    build=SimpleNamespace(FINAL=root,SHA=r.sha(image),read=lambda:image)
    # Fennel has a different, recorded beam phase than the earlier Thyme.
    # Compare directly to Marjoram, then run its complete Fennel checker.
    old,new=marjoram.FINAL/'spells',root/'spells'
    data=dill_spells.lights(new)
    check(len(data)==80 and data==dill_spells.lights(old),'Changed Marjoram spell timings')
    for k,_ in dill_spells.matrix.jobs():
        dill_spells.matrix.w.captured(old/k,marjoram.SHA)
        dill_spells.matrix.w.captured(new/k,build.SHA)
        def fields(p):
            return {f.name for f in p.iterdir()if f.suffix in ('.bin','.srm','.tsv')}
        files=fields(old/k)
        check('initial.srm'in files and files==fields(new/k),'Incomplete spell data')
        dill_spells.matrix.w._match(old/k,new/k,sorted(files))
    return marjoram_checks.spells(build=build)['spells']


def gallery(root,base,image):
    info=verify(root,base,image)
    (root/'results.json').write_text(json.dumps(info,indent=2)+'\n')
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Khalid’s army commands</title><style>
body{margin:2rem auto;padding:0 1rem 3rem;max-width:1100px;background:#111b22;color:#f2efe7;
font:17px/1.5 system-ui}h1,h2{color:#f0cc83;margin-bottom:.4rem}section{display:flex;gap:1rem}
figure{margin:0;flex:1}figcaption{margin:.4rem 0}img{width:100%;image-rendering:pixelated}
table{border-collapse:collapse;width:100%}td,th{padding:.4rem;text-align:left;border-bottom:1px solid #47555c}
a{color:#90e0d9}code{overflow-wrap:anywhere}@media(max-width:640px){section{display:block}}
</style><h1>Khalid’s army commands</h1><p>Three moments in one controller run from power on.
Each pair uses the same frame. The white counts at the right and the selected row’s flashing color stay in place.</p>''']
    for key,title in [('goblins','Goblin battle · All Charge · 32,699'),
                      ('defense','Godwin battle · All Guard · 43,000'),
                      ('charge','Godwin battle · All Charge · 45,335')]:
        html.append(f'<h2>{title}</h2><section>')
        for side,label in [('control','Before · Japanese commands'),('trial','After · Steam English')]:
            path=f'{side}/{key}.png'
            html.append(f'<figure><figcaption>{label}</figcaption><a href="{path}"><img src="{path}" alt="{title} — {label}"></a></figure>')
        html.append('</section>')
    html.append('<h2>Six rows in the original 96 pixels</h2><table><tr><th>SFC slot</th><th>Steam ID</th><th>Japanese</th><th>English</th><th>Bold width</th></tr>')
    for idx,num,ja,en,_ in LABELS:
        html.append(f'<tr><td>{idx}</td><td>{num}</td><td>{ja}</td><td>{en}</td><td>{batch.width(en)} px</td></tr>')
    html.append(f'''</table><p>Across 19,700 battle frames both graphic strips match the expected tiles.
Only the six command names change. All other memory matches. All 49,130 campaign samples and
the 17 other screenshots agree, including the return to Loanne.</p>
<p>These screens show three selections. Other orders, formations and tactics lack coverage here.
<a href="results.json">Verification results</a></p><p>Trial <code>{info["trial"]}</code></p></html>''')
    (root/'index.html').write_text(''.join(html))
    return info


if __name__=='__main__':
    worker(sys.argv[1])
