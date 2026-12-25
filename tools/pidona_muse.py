"""Complete the locked-door exchange in Pidona using the live party leader's name."""
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
from unittest.mock import patch
from . import pidona_door as door, party_names as names
from .remaster import check

n,q,r=door.n,door.q,door.r
ROOT=door.ROOT.parent/'muse'
SOURCE=n.ROOT/'test.sfc'
START=0x534cc0
MASK=0x540998
SLOT=0x4119f5
HANDLER=0x5ec000
FONT=q.a.batch.FONT
DEFAULTS=names.NAMES
TYPED=('Luna','WWWWWWWW','I','W','Wi','Katarina','Sarah','Thomas')
AREAS=((START,START+832),(MASK,MASK+104),(SLOT,SLOT+5),(HANDLER,HANDLER+0xb00),
       (0x53471c,0x534720),(0x5de675,0x5de679))


def compile_event(base):
    raw=door.source()
    original=r.rom_bytes()
    check(r.sha(base)==n.SHA and base[START:START+832]==original[START-0x400000:START-0x400000+832]
          and r.sha(base[START:START+832])=='ccea66bb785634d3a4d8161b582917ef4fe2ee13624dd67783e00d7ac774f71d'
          and not any(base[MASK:MASK+104]),'Occupied door script or mask')
    refs=rb'[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f].(?:[\x4c-\x4f]\x53|[\xc0-\xca]\x5e)'
    check(not re.search(refs,base,re.S) and not re.search(refs,original,re.S),'Referenced door space')
    script=bytearray()
    marks=[]
    pauses=[]
    def pc():
        return START+len(script)
    def block(code):
        marks.append(pc())
        script.extend(code)
    def say(lines):
        count=0
        for i,text in enumerate(lines):
            # A full row advances the cursor on its own.
            if i and count<14:
                script.append(0x24)
            count=(q.a.batch.width(text)+15)//16
            for cell in q.a.cartridge.encode_blocks(text,count,FONT,limit=14):
                block(cell)
        return count
    def pause(newline=False):
        frames=(10,16,2,6,0,1,11)[len(pauses)]
        # Preserve the pilot's ten skips in the narrow first window.
        waits=frames//5 if pauses else 0
        script.extend(bytes.fromhex('2b01')*waits+bytes.fromhex('4e0150')*(frames-5*waits))
        pauses.append(pc())
        script.append(0x2c)
        if newline:
            script.append(0x24)
    before=original[0x3b67a5:0x3b68d1]
    def controls(part):
        nonlocal before
        head,sep,before=before.partition(raw[part])
        check(sep==raw[part],'Wrong source order')
        script.extend(head)
    controls(0)
    say(door.GATE)
    pause()
    controls(1)
    say(door.QUESTION)
    pause(True)
    say(door.THREAT)
    pause()
    controls(2)
    say(door.REPLY)
    pause()
    controls(3)
    say([door.APOLOGY])
    script.extend(bytes.fromhex('243900'))
    resume=pc()
    # Only Sarah uses the last fragment in place of the skip.
    fragment=list(q.a.cartridge.encode_blocks('Sarah.',3,FONT))[-1]
    script.extend((0x4e,len(fragment)))
    block(fragment)
    pause(True)
    say(door.DUTY)
    pause(True)
    say(door.HIDE)
    pause()
    check(before==bytes.fromhex('36b7041001'),'Wrong Pidona exit')
    script.extend(before)
    limit=pc()
    script.append(0)
    check(len(script)<=832,'Door script overflow')
    bits=q.p.x.markers(base)
    check(len(bits)==2765 and set(marks).isdisjoint(bits),'Door marker overlap')
    return dict(script=bytes(script),marks=marks,bits=sorted(bits+marks),events={0x531:(START,limit)},
                resume=resume,pauses=pauses)


def reader(base,info):
    check(r.sha(base[HANDLER:HANDLER+4096])=='6f12260489f1b19380ae47b2e13f64b6d6b32f2d428239ee3312ac63ead126eb'
          and base[HANDLER:HANDLER+4096]==r.rom_bytes()[0x1ec000:0x1ed000]
          and base[0x5de675:0x5de679]==bytes.fromhex('5c2a2154')
          and base[0x53471c:0x534720]==bytes.fromhex('5cc087ef'),'Wrong name reader')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        (d/'link').write_text('[objects]\ncode.o\n')
        subprocess.run(['wla-65816','-D',f'DoorName={info["resume"]&65535}',
                        '-D',f'DoorLimit={info["events"][0x531][1]&65535}',
                        '-o','code.o',r.ROOT/'asm/pidona_door.asm'],cwd=tmp,check=True)
        subprocess.run(['wlalink','-b','link','code.bin'],cwd=tmp,check=True)
        code=(d/'code.bin').read_bytes()
    table=bytearray()
    masks=bytearray()
    for i,name in enumerate(DEFAULTS):
        data=base[0x3d1480+8*i:0x3d1488+8*i].rstrip(b'\x50')
        blocks=len(data)
        need=(q.a.batch.width(name+'.')+15)//16
        check(2<=blocks<=4 and need<=blocks+int(name=='Sarah'),'Wrong name cells')
        table.extend(struct.pack('<H2s2sH',0xd56d+blocks,data[:2],data[-2:],0xc300+len(masks)))
        masks.extend(q.a.name_window.default_masks(name+'.',FONT,max(blocks,need))[:64*blocks])
    check(len(code)<=512 and len(table)==64 and len(masks)<=2048,'Door reader overflow')
    return [(HANDLER,code),(HANDLER+512,table),(HANDLER+768,masks),
            (0x5de675,bytes.fromhex('5c00c05e')),(0x53471c,bytes.fromhex('5c00c15e'))]


def build(base):
    info=compile_event(base)
    mask=bytearray(104)
    for pc in info['marks']:
        i,b=divmod(pc-START,8)
        mask[i]|=1<<b
    slot=q.a.event_direct.SLOT.pack(START&65535,0x53,info['events'][0x531][1]&65535)
    return n.s.redwood.yew.join(base,base,[(START,info['script']),(MASK,mask),(SLOT,slot),*reader(base,info)])


def worker(digest,mode,checkpoint):
    import ctypes
    lib=q.a.library()
    raw=Path(checkpoint).read_bytes()
    real=lib.retro_unserialize
    def load(*args):
        ok=real(*args)
        check(ok and bytes(args[0])==raw,'Wrong room entry')
        addr=lib.retro_get_memory_data(2)+0xf300
        check(ctypes.string_at(addr,8)==bytes.fromhex('8791a99650505050'),'Unexpected initial actor')
        if mode!='natural':
            kind,name=mode.split('-')
            if kind=='default':
                i=DEFAULTS.index(name)
                data=r.rom_bytes()[0x3d1480+8*i:0x3d1488+8*i]
            else:
                check(kind=='typed' and name in TYPED,'Unsupported edited name')
                data=names.name_entry.encode(name.ljust(8))
            ctypes.memmove(addr,data,8)
        return ok
    with patch.object(lib,'retro_unserialize',load),patch.object(q.a,'library',return_value=lib):
        door.worker(digest,door.ROUTE,checkpoint)


def capture(d,image,mode='natural'):
    q.g.h._capture(d,image,r.sha(image),mode,str(door.ROOT/'entry/room.bin'),module='tools.pidona_muse')


if __name__=='__main__':
    worker(*sys.argv[1:])


SHA='cc44f2b665e842b083d0ee312ea1d2f988bc1cd65ba68ffad76c13417cb1a900'
MODES=('natural',*('default-'+i for i in DEFAULTS),*('typed-'+i for i in TYPED))


def verify_scene(before,after,mode,info,parent=n.SHA,candidate=SHA):
    from . import grant_check,latin
    def trace(path,sha):
        rows=[line.split() for line in (path/'field.tsv').read_text().splitlines()]
        check((path/'sha256.txt').read_text().strip()==sha and len(rows)==2520 and
              all(int(v[0])==i and int(v[7])==int(288<=i<2114) for i,v in enumerate(rows)) and
              rows[-1][1:5]==['531','000','216','168'],'Wrong room trace')
        for tick in range(60,2521,60):
            mem=(path/f'w{tick}.bin').read_bytes()
            check(r.sha(mem)==rows[tick-1][12] and mem[0xf4c5]==(67 if tick<=1920 else 68) and
                  int.from_bytes(mem[0xf31a:0xf31c],'little')==1600,'Quest progress or funds changed')
        return rows
    left,right=trace(before,parent),trace(after,candidate)
    def state(v):
        return v[:5]+v[7:8]+v[10:12]+v[13:]
    check(all(state(a)==state(b) for a,b in zip(left,right)),'Changed player state or inputs')
    waits=[]
    for t,pc in zip(door.ADVANCE,info['pauses']):
        old=[int(v[0]) for v in left if v[5]==left[t][5]]
        new=[int(v[0]) for v in right if v[5]==f'{pc:06X}']
        check(len(old)>150 and old==new==list(range(old[0],t+1)),'Changed door pause')
        waits.append(old[0])
    name='Katarina' if mode=='natural' else mode.split('-')[1]
    if mode.startswith('typed-'):
        raw=names.name_entry.encode(name.ljust(8))
    else:
        start=0x3d1480+8*DEFAULTS.index(name)
        raw=r.rom_bytes()[start:start+8]
    check(all(v[13]==raw.hex() for v in right[1:]),'Wrong party name')
    scenes=((48,87,door.GATE),(16,87,door.QUESTION),(16,87,door.QUESTION+door.THREAT),
            (16,87,door.REPLY),(16,39,(door.APOLOGY,name+'.')),
            (16,39,(name+'.',*door.DUTY)),(16,39,door.DUTY[1:]+door.HIDE))
    for t,(x,y,lines) in zip(door.PICTURES,scenes):
        wanted={(x+i,y+j+16*k) for k,line in enumerate(lines) for i,j in latin.compose(line,FONT)[0]}
        actual={(i%256,i//256) for i,v in enumerate(grant_check.foreground(after/f't{t}.png')) if v}
        check(actual==wanted,f'Wrong lettering at {mode} frame {t}')
    for t in (460,2280,2520):
        check((before/f't{t}.png').read_bytes()==(after/f't{t}.png').read_bytes(),'Changed entry or exit')
    return waits


def verify(root=ROOT/'aligned'):
    door.verify()
    base=n.read()
    image=build(base)
    check(r.sha(image)==SHA and (root/'test.sfc').read_bytes()==image,'Wrong door image')
    info=compile_event(base)
    with patch.object(q.p,'compile_event',return_value=info):
        routing=q.p.verify_probes(root,base,image)
    waits={mode:verify_scene(ROOT/'paired/base'/mode,root/mode,mode,info) for mode in MODES}
    return dict(sha256=SHA,routing=routing,waits=waits,frames=len(waits)*2520,release=2114)


def gallery(root=ROOT/'aligned'):
    v=verify(root)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · Lady Muse</title><style>
body{background:#142934;color:#fff3d7;font:17px/1.5 system-ui;max-width:1080px;margin:auto;padding:4%}
h1,h2{font:normal 2em Georgia}figure{margin:0}a,small,figcaption{color:#97ddcc}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,360px),1fr));gap:1em}
img{width:100%;image-rendering:pixelated}p{max-width:74ch}</style>
<main><small>PRIVATE STUDY / PIDONA / 531</small><h1>Behind the locked door</h1>
<p>Two more Steam records complete this exchange. The trial keeps all seven pauses and returns control on frame 2,114 with 1,600 aurums. We used the assisted upstairs checkpoint on Katarina’s route. The other tests replace just the eight name bytes.</p>
<p><a href="results.json">17 paired tests</a> · <a href="../../search/index.html">How to reach the door</a></p>''']
    def pair(title,photos):
        page.append(f'<h2>{title}</h2><section>')
        for label,path in photos:
            check((root/path).is_file(),'Missing door picture')
            page.append(f'<figure><figcaption>{label}</figcaption><img loading="lazy" src="{path}" alt="{label}"></figure>')
        page.append('</section>')
    for t,title in zip(door.PICTURES,('The door','The question','The threat','Messina','The apology','House Claudius','Old Town','Back outside')):
        pair(title,[('Nutmeg',f'../paired/base/natural/t{t}.png'),('Trial',f'natural/t{t}.png')])
    for name in ('Sarah','Thomas','Katarina'):
        pair(name,[('Default',f'default-{name}/t1490.png'),('Typed',f'typed-{name}/t1490.png')])
    pair('Width checks',[(s,f'typed-{s}/t1490.png') for s in ('I','WWWWWWWW')])
    (root/'results.json').write_text(json.dumps(v,indent=2)+'\n')
    (root/'index.html').write_text(''.join(page)+'</main></html>')
    return v
