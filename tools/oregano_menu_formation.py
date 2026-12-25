"""Isolated army formation prompt layered on the six army menu commands."""
from pathlib import Path
from unittest.mock import patch
import ctypes
import json
import os
import subprocess
import sys
import zlib

from . import oregano_menu as menu
from .remaster import check

r=menu.r
ROOT=menu.ROOT/'formation'
SRC=0x3dc85d
BRANCH=0x68b659
CODE,TABLE,ART=0x68bc00,0x68bd00,0x68ca00
PROMPT='26025050f920c3217621ac7c2450552243c820ea5b52ea372e'
ROWS=(('Please select a',7),('combat formation!',8))
NAMES=((1,'縦列陣形','Column',0x3d5740,'5050237f21a3217621ac5050'),
       (7,'中央突破の陣','Echo Ctr',0x3d5788,'fc22a2213921076921765050'))
CHOICES=0x68ce00


def delay(ticks):
    from itertools import product
    # A slow-ROM LDX #n / DEX / BNE costs 18 + 36*n master clocks.
    ops={14:'ea',22:'8000',24:'890000'}
    for n in range(6):
        for seq in product(ops,repeat=n):
            count,extra=divmod(ticks-18-sum(seq),36)
            if count>0 and not extra:
                return bytes([0xa2,count,0,0xca,0xd0,0xfd])+bytes.fromhex(''.join(ops[v]for v in seq))
    raise ValueError(ticks)


def code():
    def done(bank,ticks):
        return (bytes.fromhex('a8 840c a9 00')+bytes([bank])+bytes.fromhex('8508 6407')+
                delay(ticks)+bytes.fromhex('5cad0fc3'))
    # A still holds bank and middle byte minus FD52. Only FDC8 needs this lookup.
    native=bytes.fromhex('ad8500 0a aa bf00a868')
    def branch(offset,wait):
        hit=done(0x68,324-wait)
        near=native+done(0xec,258-wait)
        select=bytes.fromhex('afd60300 29ff00 0a aa bf')+offset.to_bytes(3,'little')
        return select+bytes([0xf0,len(hit)])+hit+near
    prompt=branch(TABLE,0)
    rows=branch(CHOICES,46)
    other=native+done(0xec,422-46)
    check(max(len(prompt),len(rows))<128,'Out-of-range branch')
    return (bytes.fromhex('c97600 d0')+bytes([len(prompt)])+prompt+
            bytes.fromhex('c90500 d0')+bytes([len(rows)])+rows+other)


def lettering(text,blocks):
    ink,width=menu.latin.compose(text,menu.batch.FONT)
    left=((96 if blocks==6 else 112)-width)//2
    check(left>0 and left+width<=14*blocks,'Clipped formation text')
    return {(x+left,y)for x,y in ink}


def graphics():
    tables={0xc8:bytearray(512),0x57:bytearray(512)}
    art=bytearray(1024)
    i=0
    for text,blocks,source,raw in records():
        table=tables[(source>>8)&255]
        n=0
        for x,y in lettering(text,blocks):
            y-=1
            pos=menu.glyph(i+x//14)+(x%14//8)*8+(y//8)*128+y%8
            art[pos]|=128>>(x%14%8)
        for _ in range(blocks):
            n+=1+(raw[n]<0x24)
            offset=2*((source+n)&255)
            check(not any(table[offset:offset+2]),'Overlapping post-glyph offsets')
            table[offset:offset+2]=menu.pack('<H',(ART&65535)+menu.glyph(i))
            i+=1
    check(i==27,'Changed formation glyph count')
    return bytes(tables[0xc8]),bytes(art),bytes(tables[0x57])


def records():
    raw=bytes.fromhex(PROMPT)
    for (text,blocks),pos,chunk in zip(ROWS,(2,13),raw[2:-2].split(b'\x24')):
        yield text,blocks,SRC+pos,chunk
    for _,_,name,pc,data in NAMES:
        yield name,6,pc,bytes.fromhex(data)


def edits(base):
    check(base[BRANCH:BRANCH+30]==menu.dispatch()[1][-30:] and
          base[SRC:SRC+25]==bytes.fromhex(PROMPT),'Wrong formation source')
    with menu.closing(menu.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        check(db.execute("SELECT ja,en FROM strings WHERE category='battle' AND id=58").fetchall()==
              [('$26$02　　戦術陣形を$24　お選び下さい！$37$2e','$26$02Please select a combat$24formation!$37$2e')],
              'Changed formation source')
        for idx,ja,en,pc,raw in NAMES:
            check(db.execute("SELECT ja,en FROM strings WHERE category='army_formations' AND id=?",(idx,)).fetchall()
                  ==[(ja,en)] and base[pc:pc+12]==bytes.fromhex(raw),'Changed formation name')
    control=r.rom_bytes()
    for p,q in [(CODE,TABLE+512),(ART,CHOICES+512)]:
        check(base[p:q]==base[p-0x400000:q-0x400000]==control[p-0x400000:q-0x400000],
              'Occupied formation mirror')
    check(all(p.to_bytes(3,'little')not in base for p in (CODE,TABLE,ART,CHOICES)),'New formation reference')
    table,art,options=graphics()
    return [(BRANCH,bytes.fromhex('5c00bc68')),(CODE,code()),(TABLE,table),(ART,art),(CHOICES,options)]


def apply(base):
    return menu.marjoram.yew.join(base,base,edits(base))



HIT=0x68b619
GUARD=0x68d000


def guard_edits(base):
    # $38 names inside a strategy notice use 14-pixel advances despite
    # sharing the six 16-pixel cells of the tactical order list.
    check(base[HIT:HIT+4]==bytes.fromhex('a8840ca9') and
          base[BRANCH:BRANCH+4]in(bytes.fromhex('ad85000a'),bytes.fromhex('5c00bc68')),'Expected army command dispatcher')
    hit=bytes.fromhex('840c a90068 8508 6407')+delay(282)+bytes.fromhex('5cad0fc3')
    native=(bytes.fromhex('ad8500 0a aa bf00a868 a8 840c a900ec 8508 6407')+
            delay(202)+bytes.fromhex('5cad0fc3'))
    stub=bytes.fromhex('a8 afed0300 29ff00 c90100 d0')+bytes([len(hit)])+hit+native
    check(base[GUARD:GUARD+len(stub)]==base[0x28d000:0x28d000+len(stub)]==
          r.rom_bytes()[0x28d000:0x28d000+len(stub)] and
          base.count(bytes.fromhex('00d068'))==2,'Occupied display guard')
    return [(HIT,bytes.fromhex('5c00d068')),(GUARD,stub)]


def guard(base):
    return menu.marjoram.yew.join(base,base,guard_edits(base))

SHA='cb05f5aad3eadf7280dbd454ba925605e0e562f0efa33d5fe764b2a1b8c77b0f'
CORE=menu.ROUTE
EXTRA={31000:'first_prompt',31720:'first_formation',41875:'second_formation'}
BANDS=((0x409,85),(0x100be,320),(0x102de,320))


def worker(digest,diagnostic=False):
    run=CORE.run
    original=menu.route.inputs
    def shots(*args,**kwargs):
        keys,points=original(*args,**kwargs)
        points.update(EXTRA)
        if diagnostic:
            points.update(VICTORY)
        return keys,points
    def collect(*args,**kwargs):
        press,observe=CORE.button,CORE.opening_state
        ram=None
        data=bytearray()
        def remember(ptr):
            nonlocal ram
            ram=ptr
            return observe(ptr)
        def button(t,hero):
            frame=t-1
            if 30137<=frame<=37235 or menu.route.FIRST-1<=frame<menu.route.LAST:
                raw=bytearray(ctypes.string_at(ram,0x20000))
                visible=bytearray()
                for pos,n in BANDS:
                    visible.extend(raw[pos:pos+n])
                    raw[pos:pos+n]=bytes(n)
                data.extend(menu.pack('<II',frame,int.from_bytes(raw[0x3d6:0x3d9],'little')))
                data.extend(bytes.fromhex(r.sha(raw))+visible)
            return press(t,hero)
        with patch.object(CORE,'opening_state',remember),patch.object(CORE,'button',button):
            run(*args,**kwargs)
        Path('formation.z').write_bytes(zlib.compress(data))
    with patch.object(menu.route,'inputs',shots),patch.object(CORE,'run',collect):
        menu.driver.worker(digest,'pulse')


def capture(path,image,*,diagnostic=False):
    path=path.resolve()
    path.mkdir(parents=True)
    digest=r.sha(image)
    (path/'test.sfc').write_bytes(image)
    with (path/'log').open('w')as log:
        subprocess.run([sys.executable,'-B','-m','tools.oregano_menu_formation',digest,str(int(diagnostic))],cwd=path,
            stdout=log,stderr=subprocess.STDOUT,check=True,timeout=300,
            env=dict(os.environ,HOME=str(path),RS3_CORES=str(r.CORES),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
    (path/'sha256.txt').write_text(digest)


def replay(root,base,image):
    check(apply(base)==image,'Expected formation overlay')
    for key,cart in [('control',base),('trial',image)]:
        capture(root/key,cart)


def samples(folder):
    return list(menu.iter_unpack('<II32s85s320s320s',zlib.decompress((folder/'formation.z').read_bytes())))



VICTORY={36040:'one-a',36200:'one-b',48830:'two-a',48940:'two-b'}
ALTERNATES=((32,27,'速攻前進','Swift March','505021db21a0f8217f505050'),
            (42,4,'後列前進','Rear March','505020d821a3f8217f505050'))
ADDRESS=0x68d600


def diagnostic(base):
    """Recreate the unsafe mixed-width case in a private comparison only."""
    check(base[ADDRESS:ADDRESS+512]==r.rom_bytes()[ADDRESS-0x400000:ADDRESS-0x400000+512],
          'Occupied diagnostic bank')
    with patch.object(menu,'MASKS',ADDRESS),patch.object(menu,'END',ADDRESS+512),patch.object(menu,'LABELS',ALTERNATES):
        table,art=menu.graphics()
    old=base[menu.SELECT:menu.CODE]
    check(not any(u and v for u,v in zip(old,table)),'Occupied order')
    expanded=bytes(x|y for x,y in zip(old,table))
    return menu.marjoram.yew.join(base,base,[(menu.SELECT,expanded),(ADDRESS,art)])


def cases():
    from . import parsley
    start=menu.apply(parsley.read())
    expanded=diagnostic(start)
    control=apply(start)
    bad=apply(expanded)
    restored=guard(bad)
    check(restored==apply(guard(expanded)) and r.sha(restored)==
          '131a6526091f1c3d8122dee2d5912685dbbccf02609a18f880ee00eb21a29a7b','Bad guard composition')
    return dict(original=control,unprotected=bad,restored=restored)


def record_cases(root):
    for name,cart in cases().items():
        capture(root/name,cart,diagnostic=True)


PINS=('22031cafba86de9dccce612e1326bb741c52db46e0ef68e75b986d88a82d8d18',
      '09df4ef0a09682abbb2663b30c065afc029decad0aca3550f5328a37e36ce6b0')
CHANGED=((30543,31735),(31740,31745),(40782,41885),(41890,41895))
PROMPTS=('first_prompt','formation')
LISTS=('first_formation','second_formation')


def model(base):
    """Accumulate both ink planes independently from source, one glyph at a time."""
    masks={}
    for name,n,pc,raw in records():
        old=set()
        pos=0
        for j in range(n):
            size=1+(raw[pos]<0x24)
            code=int.from_bytes(raw[pos:pos+size],'big')
            loc=0x2c0000+menu.glyph(code&1023 if size>1 else code-0x50)
            old.update((14*j+x,y+1)for x in range(16)for y in range(14)
                       if base[loc+y//8*128+y%8+x//8*8]&(128>>(x%8)))
            pos+=size
            masks[0xc00000+pc+pos]=(old.copy(),{(x,y)for x,y in lettering(name,n)if x<14*(j+1)})
    # During the transition to the confirmation the last glyph remains resident.
    masks[0xfdd795]=masks[0xfd5792]
    return masks


def compare(base,old,new):
    expected=[*range(30137,37236),*range(menu.route.FIRST-1,menu.route.LAST)]
    check(len(old)==len(new)==len(expected)==19700,'Incomplete formation RAM captures')
    periods=[t for a,b in CHANGED for t in range(a,b+1)]
    changed=[]
    inks=model(base)
    seen=set()
    for t,left,right in zip(expected,old,new):
        check(left[:3]==right[:3] and left[0]==t,'Changed battle data at '+str(t))
        if left==right:
            continue
        changed.append((left,right))
        pc=left[1]
        check(pc in inks and left[3][0]==0xec and right[3][0]==0x68 and
              left[3][1:8]==right[3][1:8] and left[4][224:]==right[4][224:] and
              left[5][224:]==right[5][224:],'Unexpected glyph write at '+str(t))
        for row,mask in zip((left,right),inks[pc]):
            strips=row[4][:224],row[5][:224]
            if (pc,strips) in seen:
                continue
            seen.add((pc,strips))
            actual={(u,v)for v in range(16)for u in range(112)
                    if strips[v//8][u//8*16+2*(v%8)]&(128>>(u%8))}
            check(actual==mask,'Damaged graphic at '+str(t))
    check([x[0]for x,y in changed]==periods,'Changed menu timing')
    for side,pin in enumerate(PINS):
        data=b''.join(menu.pack('<II',s[0],s[1])+s[3]+s[4][:224]+s[5][:224]
                      for s in (row[side]for row in changed))
        check(r.sha(data)==pin,'Changed scratch, ink or outline')
    return periods


def visible(old,new,names,base):
    from PIL import Image,ImageChops
    masks=model(base)
    for key in names:
        a,b=[Image.open(folder/(key+'.png')).convert('RGB')for folder in (old,new)]
        check(a.size==b.size==(256,224),'Wrong formation size')
        prompt=key in PROMPTS
        right=176 if prompt else 148
        d=ImageChops.difference(a,b)
        d.paste((0,0,0),(64,23,right,55))
        check(d.getbbox() is None,'Moved formation border or background')
        addresses=(0xfdc869,0xfdc874)if prompt else (0xfd574a,0xfd5792)
        for j,pc in enumerate(addresses):
            color=(255,255,255)if prompt or j else ((255,97,98),(255,56,57))[LISTS.index(key)]
            for img,mask in zip((a,b),masks[pc]):
                pixels={(x,y)for x in range(right-64)for y in range(16)if
                        img.getpixel((x+64,y+23+16*j))==color}
                check(pixels==mask,'Incorrect lettering at '+key)


def verify(root,base,image):
    check(apply(base)==image,'Different formation overlay')
    a,b=root/'control',root/'trial'
    for path,data in ((a,base),(b,image)):
        check((path/'test.sfc').read_bytes()==data and (path/'sha256.txt').read_text()==r.sha(data),
              'Wrong recorded cartridge')
    captures=json.loads((a/'core.json').read_text())
    names=set(captures['captures'].values())
    check(len(names)==23 and captures['frames']==51630 and set(EXTRA.values())<=names and
          captures['state']['51630']['event']=='B49' and
          (a/'core.json').read_bytes()==(b/'core.json').read_bytes(),'Different recording route')
    check(len((a/'trace.tsv').read_text().splitlines())==49130 and
          (a/'trace.tsv').read_bytes()==(b/'trace.tsv').read_bytes(),'Changed campaign')
    periods=compare(base,samples(a),samples(b))
    x,y=[(d/'battle.tsv').read_bytes().splitlines()for d in (a,b)]
    check(len(x)==len(y)==19700 and [int(s.split()[0])for s,t in zip(x,y)if s!=t]==periods,
          'Wrong battle differences')
    for name in names-set(PROMPTS+LISTS):
        check((a/(name+'.png')).read_bytes()==(b/(name+'.png')).read_bytes(),'Different '+name)
    visible(a,b,PROMPTS+LISTS,base)
    return dict(control=r.sha(base),trial=r.sha(image),frames=49130,battle=19700,tiles=len(periods),
                menus=4,other=len(names)-4)


def check_cases(root):
    carts=cases()
    for key,image in carts.items():
        path=root/key
        check((path/'test.sfc').read_bytes()==image and
              (path/'sha256.txt').read_text()==r.sha(image),'Wrong diagnostic')
    old,bad,new=[root/k for k in carts]
    for file in ('trace.tsv','core.json','battle.tsv','formation.z'):
        check((old/file).read_bytes()==(new/file).read_bytes(),'Unsafe strategy fallback')
    check((bad/'trace.tsv').read_bytes()==(old/'trace.tsv').read_bytes(),'Changed diagnostic path')
    shots=json.loads((old/'core.json').read_text())['captures']
    check(len(shots)==27 and all(shots[str(k)]==v for k,v in VICTORY.items()),'Missing learned strategy')
    wrong=[]
    for name in shots.values():
        pics=[(p/(name+'.png')).read_bytes() for p in (old,bad,new)]
        check(pics[0]==pics[2],'Mixed Japanese strategy or lost English command')
        if pics[0]!=pics[1]:
            wrong.append(name)
    check(set(wrong)=={'one-b','two-b','victory'},'Missing spacing regression')
    return dict(guard=r.sha(carts['restored']),restored=sorted(wrong),identical=len(shots))


def gallery(root,base,image):
    data=verify(root,base,image)
    (root/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    html=['''<!doctype html><html lang="en"><meta charset="utf-8"><title>Choosing a formation</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
body{margin:2rem auto;max-width:1060px;background:#122029;color:#f6f1df;font:17px/1.5 system-ui;padding:0 1rem}
h1,h2{color:#ffdd8d}p{max-width:75ch}section{display:flex;gap:1rem}
figure{margin:0;flex:1}img{width:100%;image-rendering:pixelated}a{color:#99e5e0}
@media(max-width:680px){section{display:block}}</style><h1>Choosing an army formation</h1>
<p>Two live selections on Khalid’s route. Battle 58 keeps the exact Steam wording, split after “a”.
The two choices use Steam army_formations 1 and 7, including the abbreviation “Echo Ctr”.</p>''']
    for label,name in [('Goblin battle · prompt','first_prompt'),('Goblin battle · choices','first_formation'),
                       ('Godwin battle · prompt','formation'),('Godwin battle · choices','second_formation')]:
        html.append(f'<h2>{label}</h2><section>')
        for side,title in (('control','Before'),('trial','After')):
            path=f'{side}/{name}.png'
            html.append(f'<figure><figcaption>{title}</figcaption><a href="{path}"><img src="{path}" alt="{title} {label}"></a></figure>')
        html.append('</section>')
    html.append('''<p>Both runs reached Loanne with equal gameplay traces. The checks cover all
19,700 recorded battle frames and both highlighted Column selections. Other formations and active
selection of Echo Ctr require separate coverage. <a href="results.json">Results</a></p></html>''')
    (root/'index.html').write_text(''.join(html))
    return data


if __name__=='__main__':
    worker(sys.argv[1],bool(int(sys.argv[2])))
