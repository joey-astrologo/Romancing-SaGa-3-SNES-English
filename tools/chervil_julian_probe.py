"""Compare local 65816 continuations for the pub names and keyboard period."""
from unittest.mock import patch
from . import chervil_julian as q,chervil_scene_probe as cpu
from .remaster import check

r=q.r
DEPTH_TWO=cpu.PROBE.replace('pair(0x76,0x101)','''pair(0x76,0x201)
    pair(0xd522,pc)
    pair(0xd524,0x53)
    pair(0xd525,limit)
    if length==6 then pair(0xd56f,0x4121) end
    if length==5 then emu.write(0xd56f,0xaf,ram) end''')


def fixture(image,depth):
    if depth==1:
        return image
    if depth==0:
        # Enter at the ferry's other entry point and stop before 4F6.
        out=bytearray(image)
        out[0x67cb20:0x67cb24]=q.h('5c00c05d')
        out[0x5dd000:0x5dd004]=q.h('5c2a2154')
        return bytes(out)
    # Enter at the verified depth-two guard and stop on its actual return.
    out=bytearray(image)
    out[0x67cb20:0x67cb24]=q.h('5cc6805d')
    out[0x3a5b90:0x3a5b94]=q.h('5c2a2154')
    return bytes(out)


def cases(base,trial,depth):
    def u16(addr):
        return int.from_bytes(trial[addr:addr+2],'little')
    def name(n,limit,pc):
        return (0,n,limit,u16(pc),u16(pc+4)-0xd56d,u16(pc+6),u16(pc+8))
    if depth==1:
        prior,count=cpu.cases(base,base)
        rows=prior[:count+7]
        rows.sort(key=lambda z:not z[0]and z[1]!=0x481 and not z[1]&0xfb6e)
        targets=[name(0x491,u16(0x6a2702),i)for i in (0x6a2724,0x6a272e)]
        targets.append((1,0x491,u16(0x6a2702),u16(0x6a2704),4,0,0))
    else:
        rows=[(0,i,65535,65535,4,0,0)for i in range(3072)if i!=0x491]
        rows.extend(name(0x4dd,u16(0x5dcc00),i)for i in (0x5dcc10,0x5dcc1a,0x5dcc24))
        for i in range(0x5dc100,0x5dc154,14):
            size=u16(i+4)-0xd56d
            rows.append((0,0x4c2,u16(i+2),u16(i),size,u16(i+6),u16(i+8 if size==3 else i+10)))
        targets=[name(0x491,u16(0x6a2700),i)for i in (0x6a2710,0x6a271a)]
    if depth==0:
        rows=rows[:1]+rows[-6:]
        targets=[]
    fixed=len(rows)
    rows.extend(targets)
    for target in targets:
        for i in range(1,4 if target[0]else 7):
            miss=list(target)
            miss[i]+=1
            rows.append(tuple(miss))
    return rows,fixed,len(targets)


def record(root,base,trial):
    for depth in (0,1,2):
        rows,_,_=cases(base,trial,depth)
        with patch.object(cpu,'PROBE',cpu.PROBE if depth==1 else DEPTH_TWO if depth==2 else DEPTH_TWO.replace('0x201','0x101')):
            for tag,image in [('control',base),('trial',trial)]:
                cpu.capture(root/f'{tag}{depth}',fixture(image,depth),rows)


def verify(root,base,trial):
    report={}
    for depth in (0,1,2):
        rows,n,m=cases(base,trial,depth)
        out=[]
        for tag,image in [('control',base),('trial',trial)]:
            folder=root/f'{tag}{depth}'
            check((folder/'sha256.txt').read_text()==r.sha(fixture(image,depth))and
                  (folder/'cases.tsv').read_text()==cpu.text(rows),'Wrong CPU cartridge or cases')
            data=[s.split()for s in (folder/'cpu.tsv').read_text().splitlines()]
            check(len(data)==len(rows)and all(len(v)==8 and v[0]==str(i+1)and v[6]=='8191'for i,v in enumerate(data)),
                  'Missing CPU row or changed stack')
            out.append(data)
        left,right=out
        changed=[i for i in range(n)if left[i]!=right[i]]
        # The immediate BIT prefilter also selects a handful of unused IDs.
        # Their fallback must preserve registers and return address.
        expected=[i for i,(kind,id_,*_)in enumerate(rows[:n])if depth==1 and not kind and id_!=0x481 and not id_&0xfb6e]
        check(changed==expected,'Changed CPU clocks or registers '+str(changed[:20]))
        for i,(a,b)in enumerate(zip(left,right)):
            if n<=i<n+m:
                check(a[1]==('EF87C0'if rows[i][0]else'54212A') and
                      b[1]==('C6A287'if rows[i][0]else'FA5CAC'),'Missing new renderer')
            else:
                check(a[:2]+a[3:]==b[:2]+b[3:],'Bad return at '+str(i))
        check([v[1]for v in left[:n]].count('FA5CAC')=={0:6,1:17,2:9}[depth],'Changed existing calls')
        report[depth]=dict(exact=n-len(changed),other=[rows[i][1]for i in changed],new=m,rejections=len(rows)-n-m)
    return report
