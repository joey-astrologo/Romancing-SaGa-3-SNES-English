"""Isolated live strategy notice study, separate from the campaign cartridge."""
from pathlib import Path
from unittest.mock import patch
import ctypes
import json
import os
import subprocess
import sys

from . import oregano_menu_formation as f, rosemary, name_entry
from .remaster import check

m=f.menu
r=m.r
ROOT=m.ROOT/'victory'
RAW=bytes.fromhex('3c016a24f95269fc567624211d6065210121ba7c216e60ea25602f21a0219d69210121ba24387c24f920c321d466226b5c60ea372e')
SOURCE=0x3dc6c9
SCRIPT=0x69a500
TABLE=0x69a700
MASKS=0x69a900


def art():
    # Draw source positions, including the four native $3C characters.
    data=bytearray(1280)
    table=bytearray(512)
    script=bytearray(b'\x3c\x01')
    index=0
    def row(text,n,left):
        nonlocal index
        ink,width=m.latin.compose(text,m.batch.FONT)
        for x,y in ink:
            u=x+left
            check(0<=u<14*n,'Oversize row '+text)
            y-=1
            pos=m.glyph(index+u//14)+(u%14//8)*8+(y//8)*128+y%8
            data[pos]|=128>>(u%14%8)
        index+=n
    def slots(n,doubled):
        for i in range(n):
            script.extend(b'\x21\x01' if i<doubled else b'\x51')
            key=2*len(script)
            table[key:key+2]=m.pack('<H',0xa900+m.glyph(index+i))
    slots_offset=4
    index=slots_offset
    slots(4,4)
    index=0
    row('Khalid develops',8,1)
    script.append(0x24)
    slots(6,0)
    row('a new strategy',6,1)
    script.append(0x24)
    slots(6,0)
    row('from the battle!',6,1)
    script.extend(bytes.fromhex('25602f'))
    slots(6,4)
    row('Attack strategy',6,-1)
    script.extend(bytes.fromhex('243824'))
    slots(8,3)
    row('is added to the book!',8,0)
    table[2*len(script):2*len(script)+2]=b"\0\0"
    script.extend(bytes.fromhex('372e'))
    check(len(script)==len(RAW)and index==34,'Changed message extent')
    return bytes(script),bytes(table),bytes(data)


PARENT='49e1a595ab7c83012e7c5f80b26a546bbc149e0a49e70f588594f481fd276643'
SHA='629fdf22f090de3f5b2b0e68d0902e69ff4dd6cd125e336bffdc89617d189e6e'
POOL=(99,18,32,15,16,20,42,43,42,32,104,13,14)
ACTOR=bytes.fromhex('9ba9e5d950505050')
SOURCE_JA='$3c$01は$24戦いの中から$24新たな兵法を得た！$25$60$2f攻撃の兵法$24$38を$24戦術書に記した！$37$2e'
SOURCE_EN='$3c$01$24develops a new strategy$24from the battle!$25$60$2fAttack strategy$24$38 is$24added to the book!$37$2e'


def edits(base):
    check(r.sha(base)==PARENT,'This study requires the frozen Rosemary parent')
    with m.closing(m.sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        check(db.execute("SELECT ja,en FROM strings WHERE category='battle' AND id=43").fetchall()==
              [(SOURCE_JA,SOURCE_EN)],'Wrong battle 43 text')
    check(base[0x3dc056:0x3dc05a]==bytes.fromhex('c904fe04')and base[0x3d14a0:0x3d14a8]==ACTOR and
          base[0x2fd53c:0x2fd549]==bytes(POOL),'Changed actor or strategy pool')
    check(base[0x68d026:0x68d02f]==bytes.fromhex('ad85000aaabf00a868'),'Unexpected guard')
    check(base[SOURCE:SOURCE+len(RAW)]==RAW,'Unexpected message')
    check(base[0x30d25:0x30d30]==bytes.fromhex('5a20ca09a5ac48a90104ac')and
          base[0x30ccd:0x30cd8]==bytes.fromhex('04eba90685ec64db207706')and
          base[0x68bc9b:0x68bc9f]==bytes.fromhex('ad85000a'),'Unexpected message reader')
    check(base[0x69a100:0x69c000]==r.rom_bytes()[0x29a100:0x29c000],'Occupied mirror')
    check(all(p.to_bytes(3,'little')not in base for p in
              (0x69a100,0x69a200,0x69a300,SCRIPT,TABLE,MASKS,0x69ae00,0x690a00,0x69b700)),
          'Unexpected address reference')
    text,table,glyphs=art()
    ref=rosemary.orders.labels(base)
    order_table=bytearray(2048)
    order_art=bytearray(512)
    for i,slot in enumerate((32,42)):
        _,_,ja,label,hexdata=ref[slot]
        raw=bytes.fromhex(hexdata)
        ink,width=m.latin.compose(label,m.batch.FONT)
        for u,v in ink:
            x=u+(84-width)//2
            y=v-1
            idx=m.glyph(6*i+x//14)+8*(x%14//8)+128*(y//8)+y%8
            order_art[idx]|=128>>(x%14%8)
        pos=0
        for j in range(6):
            pos+=1+(raw[pos]<0x24)
            addr=2*(m.SOURCE+12*slot+pos-0x3d5200)
            order_table[addr:addr+2]=m.pack('<H',0xb700+m.glyph(i*6+j))
    code=name_entry.assemble('oregano_menu_victory')
    check(len(code)<0x300,'Oversize notice reader')
    return [
        (0x68d026,bytes.fromhex('5c00a269')),
        (0x68bc9b,bytes.fromhex('5c00a369')),
        (0x69a100,code),(SCRIPT,text),(TABLE,table),(MASKS,glyphs),(0x69ae00,bytes(order_table)),(0x69b700,bytes(order_art))]


def apply(base):
    return m.marjoram.yew.join(base,base,edits(base))

CHECKPOINTS=(35960,48760)
CASES=[('Luna',42),('WWWWWWWW',32)]+[('',n)for n in (99,18,15,16,20,43,104,13,14)]
CORE=m.ROUTE


def bridge():
    lib=ctypes.CDLL(str(r.CORES/'snes9x_libretro.dylib'))
    lib.retro_get_memory_data.restype=ctypes.c_void_p
    lib.retro_serialize_size.restype=ctypes.c_size_t
    for fun in (lib.retro_serialize,lib.retro_unserialize):
        fun.argtypes=(ctypes.c_void_p,ctypes.c_size_t)
        fun.restype=ctypes.c_bool
    return lib


def worker(digest):
    lib=bridge()
    original=m.route.inputs
    run=CORE.run
    def shots(*a,**kw):
        keys,pics=original(*a,**kw)
        pics.update(f.VICTORY)
        return keys,pics
    def capture(*a,**kw):
        press=CORE.button
        def button(t,hero):
            if t in CHECKPOINTS:
                state=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(state,len(state)),'Missing state')
                Path(str(t)+'.state').write_bytes(state.raw)
            if 30137<=t-1<=37235 or m.route.FIRST<=t<=m.route.LAST:
                ram=lib.retro_get_memory_data(2)
                block=ctypes.string_at(ram+0x300,256)
                actor=ctypes.string_at(ram+0xf300,8)
                domain=r.sha(ctypes.string_at(ram+0xf000,4096))
                out.write(f"{t-1} {block[0x4a]} {block[0x61:0x63].hex()} {block[0xd6:0xd9].hex()} "
                          f"{block[0xed]} {actor.hex()} {domain}\n")
            return press(t,hero)
        with patch.object(CORE,'button',button),Path('state.tsv').open('w')as out:
            run(*a,**kw)
    with patch.object(m.route,'inputs',shots),patch.object(CORE,'run',capture):
        m.driver.worker(digest,'pulse')


def fallback():
    lib=bridge()
    src=Path('../control/35960.state').read_bytes()
    shots={}
    for i in range(len(CASES)):
        if i<2:
            shots[80+230*i]=f'name-{i}'
        shots[222+230*i]=f'order-{i}'
    def button(t,hero):
        if t==1:
            return
        n,i=divmod(t-2,230)
        name,slot=CASES[n]
        ram=lib.retro_get_memory_data(2)
        if not i:
            check(lib.retro_unserialize(src,len(src)),'Cannot import checkpoint')
            if name:
                ctypes.memmove(ram+0xf300,name_entry.encode(name.ljust(8)),8)
        if i==31:
            ctypes.memmove(ram+0x34a,bytes([slot]),1)
        raw=ctypes.string_at(ram,131072)
        out.write(f"{n} {i} {raw[0x34a]} {raw[0xf300:0xf308].hex()} {raw[0x3d6:0x3d9].hex()} {r.sha(raw)}\n")
    with patch.dict(CORE.NATURAL,{'khalid':shots}),patch.object(CORE,'button',button), \
            patch.object(CORE,'natural_shots',return_value=shots),Path('fallback.tsv').open('w')as out:
        CORE.run(r.CORES/'snes9x_libretro.dylib',Path('test.sfc').resolve(),r.fills()['FF'],'khalid')


def record(folder,image):
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'test.sfc').write_bytes(image)
    for op in ('army','fallback'):
        with (folder/(op+'.log')).open('w')as out:
            subprocess.run([sys.executable,'-B','-m','tools.oregano_menu_victory',op,r.sha(image)],cwd=folder,
                stdout=out,stderr=subprocess.STDOUT,check=True,timeout=300,
                env=dict(os.environ,HOME=str(folder),RS3_CORES=str(r.CORES),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        (folder/'core.json').rename(folder/(op+'.json'))


def replay(root,base,image):
    check(apply(base)==image,'Expected strategy overlay')
    for name,cart in [('control',base),('trial',image)]:
        record(root/name,cart)


if __name__=='__main__':
    check(r.sha(Path('test.sfc').read_bytes())==sys.argv[2],'Wrong strategy test image')
    if sys.argv[1]=='army':
        worker(sys.argv[2])
    else:
        fallback()

PAGES={'one-a':None,'one-b':'Rear March','two-a':None,'two-b':'Swift March','victory':'Swift March'}


def picture(root,key):
    from PIL import Image,ImageChops
    a,b=[Image.open(root/side/(key+'.png')).convert('RGB')for side in ('control','trial')]
    label=PAGES[key]
    rows=(('Khalid develops',65),('a new strategy',65),('from the battle!',65))
    if label:
        width=m.latin.compose(label,m.batch.FONT)[1]
        rows=(('Attack strategy',63),(label,64+(84-width)//2),('is added to the book!',64))
    diff=ImageChops.difference(a,b)
    check(diff.getbbox() is not None,'Missing strategy picture')
    diff.paste((0,0,0),(64,23,190,71))
    check(a.size==b.size==(256,224)and not diff.getbbox(),'Changed strategy background')
    for j,(text,left)in enumerate(rows):
        ink=m.latin.compose(text,m.batch.FONT)[0]
        expected={(x+left,y)for x,y in ink}
        actual={(x,y)for x in range(56,200)for y in range(16)if b.getpixel((x,23+16*j+y))==(255,255,255)}
        check(actual==expected,'Wrong visible pixels in '+text)


def verify(root,base,image):
    check(image==apply(base)and r.sha(image)==SHA,'Wrong trial')
    old,new=root/'control',root/'trial'
    for folder,cart,pin in [(old,base,'60d60a20c636243eba5ff8a3d66e26b3650c829ccd20de3e12c1bcdfb641c256'),
                            (new,image,'f803375cbfd05a6add149e5279519995f19c1aeff7e694965c35661b69475f93')]:
        check((folder/'test.sfc').read_bytes()==cart and r.sha((folder/'battle.tsv').read_bytes())==pin,
              'Wrong battle image or full-WRAM regression')
    for name in ('army.json','trace.tsv','fallback.json','fallback.tsv'):
        check((old/name).read_bytes()==(new/name).read_bytes(),'Changed control '+name)
    check(r.sha((old/'trace.tsv').read_bytes())=='1c54245a038b1be924dd8804e81d151004c3ec1b3ec98ee549e74c938bd93603',
          'Wrong field samples')
    for run,count in [('army',24),('fallback',13)]:
        pictures=json.loads((old/(run+'.json')).read_text())['captures']
        check(len(pictures)==count,'Wrong campaign pictures')
        for key in pictures.values():
            if key in PAGES:
                picture(root,key)
            else:
                check((old/(key+'.png')).read_bytes()==(new/(key+'.png')).read_bytes(),'Changed '+key)
    states=[(p/'state.tsv').read_text().splitlines()for p in (old,new)]
    check(len(states[0])==len(states[1])==19700,'Incomplete battle observations')
    seen={}
    for t,a,b in zip([*range(30137,37236),*range(m.route.FIRST-1,m.route.LAST)],*states):
        left,right=a.split(),b.split()
        check(int(left[0])==t and left[:2]==right[:2]and left[4:]==right[4:],
              'Changed army state at '+str(t))
        if a!=b:
            check(35992<=t<36126 or 48797<=t<48931,'Changed post-award state')
            check(left[4:6]==['0',ACTOR.hex()]and left[1]==('42'if t<40000 else '32'),'Wrong award')
        if t in (36126,48931):
            seen[t]=right[3]
    check(seen=={36126:'fcc6fd',48931:'fcc6fd'},'Changed $37 return')
    assisted=(old/'fallback.tsv').read_text().splitlines()
    check(len(assisted)==2521 and r.sha((old/'fallback.tsv').read_bytes())==
          '13e85508423f2769d9e3a3916285c7237cf9df5702c00727f265fda6c883e773','Wrong alternate award samples')
    for i,(name,slot) in enumerate(CASES):
        actor=name_entry.encode(name.ljust(8))if name else ACTOR
        check(assisted[230*i+157].split()[:4]==[str(i),'157',str(slot),actor.hex()],'Wrong fallback fixture')
    return dict(field=49130,battle=19700,fallback=2521,pictures=5,sha=SHA)


def gallery(root):
    rows=['''<!doctype html><meta charset="utf-8"><title>Army strategy notice</title>
<style>body{background:#101925;color:#ebf3fa;font:17px/1.45 system-ui;max-width:1060px;margin:auto;padding:20px}
section{display:flex;gap:16px}figure{margin:0;width:50%}img{width:100%;image-rendering:pixelated}</style>
<h1>After the two army victories</h1><p>Private default-name study. Both runs use the same controller input from power-on.
The newly learned strategy comes from the game. Steam battle 43 is rewrapped over the original two pages.</p>''']
    for key,title in [('one-a','36,040 · Khalid'),('one-b','36,200 · Rear March'),
                      ('two-a','48,830 · Khalid'),('two-b','48,940 · Swift March'),
                      ('name-0','Assisted · Luna'),('name-1','Assisted · eight Ws')]:
        if key=='name-0':
            rows.append('<h2>Known limitation in both images</h2><p>These fixtures replace the name in working memory at the first pre-award checkpoint. The native renderer interprets keyboard codes as Japanese characters. This trial preserves those bytes and leaves that display unchanged.</p>')
        rows.append(f'<h3>{title}</h3><section>')
        for side,label in [('control','Rosemary'),('trial','Default-name study')]:
            rows.append(f'<figure>{label}<img alt="{title}" src="{side}/{key}.png"></figure>')
        rows.append('</section>')
    (root/'index.html').write_text(''.join(rows))
