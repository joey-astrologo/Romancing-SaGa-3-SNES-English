"""Independent CPU sweeps of the two bank-53 continuations for Ellen's reply."""
from pathlib import Path
import os
import subprocess
from tempfile import TemporaryDirectory
from . import chervil_scene as c
from .remaster import check

r,h=c.r,c.h
# The parent dispatch has already checked the enclosing bank and stack depth.
# Run the exact replaced instructions and stop at their native continuations.
PROBE="""
local ram=emu.memType.snesWorkRam
local out=assert(io.open(os.getenv('RS_OUT')..'/cpu.tsv','w'))
local data=assert(io.open(os.getenv('RS_OUT')..'/cases.tsv','r'))
local function hook(p,f)
    emu.addMemoryCallback(f,emu.callbackType.exec,p,p,emu.cpuType.snes,emu.memType.snesMemory)
end
local function pair(p,x)
    emu.write(p,x%256,ram)
    emu.write(p+1,x//256,ram)
end
local start
local index=0
hook(0xc01c20,function()
    local row=data:read('*l')
    if not row then data:close() out:close() emu.stop(0) return end
    local args={}
    for x in row:gmatch('%d+') do table.insert(args,tonumber(x)) end
    local which,event,limit,pc,length,first,last=table.unpack(args)
    pair(0xd51b,event)
    pair(0xd51d,pc)
    pair(0xd51f,0x53)
    pair(0xd520,limit)
    pair(0x78,0xd56e)
    pair(0x7a,0x7e)
    pair(0x7b,0xd56d+length)
    pair(0xd56d,first)
    pair(0xd56d+length-2,last)
    pair(0x76,0x101)
    pair(0x80,which)
    index=index+1
end)
local function begin()
    start=emu.getState().masterClock
end
hook(0x67cb20,begin)
hook(0x5d60c0,begin)
for _,addr in ipairs({0x54212a,0xfa5cac,0xef87c0,0xc6a287}) do
    hook(addr,function()
        local s=emu.getState()
        out:write(string.format('%d %06X %d %d %d %d %d %d\\n',index,addr,s.masterClock-start,
            s['cpu.a'],s['cpu.x'],s['cpu.y'],s['cpu.sp'],s['cpu.ps']))
    end)
end
"""


def cases(base,trial):
    rows=[]
    for kind in range(2):
        for n in range(3072):
            if n==0x481:
                continue
            _,bank,hi=c.a.event_direct.SLOT.unpack_from(base,c.c.show.slot(n))
            rows.append((kind,n,hi if bank else 0xffff,0xffff,4,0,0))
    def u16(pos):
        return int.from_bytes(trial[pos:pos+2],'little')
    def named(n,limit,tag):
        return 0,n,limit,u16(tag),u16(tag+4)-0xd56d,u16(tag+6),u16(tag+8)
    for n,hi,start,count in ((0x40d,0xc9b2,0x67cbb0,5),(0x412,0xd396,0x67e100,6)):
        for i in range(count):
            rows.append(named(n,hi,start+10*i))
    rows.extend([(1,0x84b,u16(0x5d6100),u16(0x5d6102),4,0,0),
                 (1,0x4db,u16(0x5d7b10),u16(0x5d7b12),4,0,0),
                 (1,0x844,u16(0x674500),u16(0x674510),4,0,0)])
    fixed=len(rows)
    names=[named(0x481,u16(0x6aaa30),0x6aab00+i*10)for i in range(6)]
    period=(1,0x481,u16(0x6aaa30),u16(0x6aaa32),4,0,0)
    rows.extend(names+[period])
    for target in names+[period]:
        for i in range(1,4 if target[0] else 7):
            if i==5 and target[4]==2:
                continue  # Sarah’s two guard words occupy the same two bytes.
            miss=list(target)
            miss[i]+=1
            rows.append(tuple(miss))
    return rows,fixed


def text(rows):
    return ''.join(' '.join(map(str,row))+'\n' for row in rows)


def capture(folder,image,rows):
    folder=folder.resolve()
    folder.mkdir(parents=True)
    (folder/'cases.tsv').write_text(text(rows))
    cart=bytearray(image)
    for reset in (0xff00,0x40ff00):
        cart[reset:reset+4]=h('5c001cc0')
    init=h('78 18 fb a97e 48 ab c230 a2ff1f 9a 4c201c')
    cart[0x1c00:0x1c00+len(init)]=init
    loop=h('c230 a25500 a05500 a580 d004 5c20cb67 5cc0605d')
    cart[0x1c20:0x1c20+len(loop)]=loop
    for pos in (0x54212a,0x3a5cac,0x2f87c0,0x06a287):
        cart[pos:pos+4]=h('5c201cc0')
    with TemporaryDirectory(dir=folder)as tmp:
        p=Path(tmp)
        (p/'test.sfc').write_bytes(cart)
        (p/'probe.lua').write_text(PROBE)
        with (folder/'log').open('w')as log:
            subprocess.run([r.MESEN,'--testrunner','--timeout=50',p/'test.sfc',p/'probe.lua'],cwd=tmp,
                           env=dict(os.environ,HOME=tmp,RS_OUT=str(folder)),stdout=log,stderr=subprocess.STDOUT,
                           timeout=80,check=True)
        check((p/'test.sfc').read_bytes()==cart,'Changed CPU fixture')
    (folder/'sha256.txt').write_text(r.sha(image))


def record(root,base,trial):
    rows,_=cases(base,trial)
    for side,image in [('control',base),('trial',trial)]:
        capture(root/side,image,rows)


def verify(root,base,trial):
    rows,fixed=cases(base,trial)
    def load(key,image):
        folder=root/key
        check((folder/'sha256.txt').read_text()==r.sha(image)and
              (folder/'cases.tsv').read_text()==text(rows),'Different dispatcher input')
        files=[line.split()for line in (folder/'cpu.tsv').read_text().splitlines()]
        check(len(files)==len(rows) and all(len(x)==8 and int(x[0])==i+1 and x[6]=='8191'
              for i,x in enumerate(files)),'Missing samples or changed stack')
        return files
    left,right=load('control',base),load('trial',trial)
    check(left[:fixed]==right[:fixed] and fixed==6156,'Changed older registers, flags, return or master clocks')
    check([v[1] for v in left[:fixed]]==['54212A']*3071+['EF87C0']*3071+['FA5CAC']*11+['C6A287']*3,
          'Missing older target')
    check([v[1]for v in right[fixed:fixed+7]]==['FA5CAC']*6+['C6A287']and
          right[fixed+6][3]=='16','New name or period missed')
    for i in range(fixed,len(rows)):
        entry='EF87C0'if rows[i][0]else'54212A'
        check(left[i][1]==entry,'Incorrect control fallthrough')
        if i>=fixed+7:
            check(left[i][:2]+left[i][3:]==right[i][:2]+right[i][3:],'Bad rejection state')
    return dict(identical=fixed,new=7,rejected=len(rows)-fixed-7)
