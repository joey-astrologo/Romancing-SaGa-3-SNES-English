"""Time the extra spoken titles and their rejected cases at the native call."""
from concurrent.futures import ThreadPoolExecutor
from . import orchid as q, battle_shortcuts as k
from .remaster import check

CASES=('snake','slash','moon','speed','alarm',*(name+suffix for name in ('snake','slash')
                                              for suffix in ('actor','origin','width','bank')))


def record(root=q.FINAL/'clocks',cases=CASES,**kwargs):
    base=q.parent()
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for side,cart in [('control',base),('trial',q.build(base,**kwargs))]:
            d=root/side
            d.mkdir(parents=True)
            (d/'start.mss').write_bytes((k.center.CONTROL/'start.mss').read_bytes())
            for name in cases:
                jobs.append(pool.submit(k.spell_menu.capture,d/name,cart,script='orchid.lua',last=11900))
        for job in jobs:
            job.result()


def verify(root=q.FINAL/'clocks'):
    ticks=(0,0,0,0,0,670,742,848,364,688,754,832,330)
    result={}
    for case,expected in zip(CASES,ticks):
        dirs=[root/tag/case for tag in ('control','trial')]
        for d,digest in zip(dirs,(q.PARENT,q.SHA)):
            check((d/'sha256.txt').read_text().strip()==digest and
                  (d.parent/'start.mss').read_bytes()==(k.center.CONTROL/'start.mss').read_bytes(),'Wrong clock fixture')
        a,b=[[line.split()for line in (d/'speech.tsv').read_text().splitlines()]for d in dirs]
        old,new=[(d/'after.bin').read_bytes()for d in dirs]
        check(len(old)==len(new)==12288 and (dirs[0]/'before.bin').read_bytes()==(dirs[1]/'before.bin').read_bytes()
              and a[:2]==b[:2] and [v[1]for v in a[:2]]==['C2CC1A','5EF900'],'Different speech start')
        delta=int(b[-1][10])-int(a[-1][10])
        check(delta==expected and a[-1][:10]+a[-1][12:]==b[-1][:10]+b[-1][12:],'Wrong speech return')
        if case in ('snake','slash'):
            i=int(case=='slash')
            row=q.ROWS[i]
            check(a[0][2:6]==['FD%04X'%row[0],'%04X'%row[2],'%04X'%row[3],'%04X'%row[1]] and
                  [v[1]for v in a[2:]]==['D9E546','C2CC1E','C2CC37','C2CC3B'] and
                  [v[1]for v in b[2:]]==['5EDEA0','5EF9C0',('5EDF10','5EDF80')[i],'C2CC37','C2CC3B'] and
                  a[-2:]==b[-2:],'Missed native return')
            want=bytearray(old)
            n=row[-3]
            for j in (0,1):
                pos=row[-2]-32768+512*j
                want[pos:pos+n]=q.tiles(i)[j*n:j*n+n]
            check(want==new and old!=new,'Wrong title buffer')
        elif expected:
            check(old==new and b[2][1]=='5EDEA0' and a[2][1]=='D9E546' and
                  [v[1]for v in a[2:]]==[v[1]for v in b[3:]] and
                  b[-1][1]==('D9E546' if case.endswith('bank') else 'C2CC3B'),'Unexpected fallback')
        else:
            check(old==new and a==b,'Changed earlier speech case')
        result[case]=delta
    return result
