"""Compare the Myules walk with the original Fennel controllers and palette buffer."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import marjoram as m, fennel_input, core_boot as core, myules_pub as pub
from .remaster import check

r=m.r
PREV=m.f.FINAL
ROOT=m.ROOT/'aligned'
COLD='clue/edit/cold'
START=11000
A=bytes.fromhex('1d8080011e8001001f800000')
B=bytes.fromhex('28800d00298034012d80d742')


def restored(raw,at):
    for offset in (0,2):
        if raw[at+offset:at+len(B)]==B[offset:]:
            return raw[:at+offset]+A[offset:]+raw[at+len(B):],offset
    return raw,len(A)


def worker(digest):
    check(digest==m.SHA,'Unexpected cartridge')
    ref=PREV/COLD
    data=[line.split() for line in (ref/'field.tsv').read_text().splitlines()]
    keys=fennel_input.town(m.read())
    lib=pub.a.library()
    def press(frame,_):
        i=frame-1
        if i>=START:
            raw=ctypes.string_at(lib.retro_get_memory_data(2),131072)
            expected,offset=restored(raw,0x1930)
            end=int.from_bytes(raw[0x12:0x14],'little')
            print(i,end,offset,r.sha(raw),r.sha(expected),data[i][12]==r.sha(expected),file=log)
        return keys.get(i,None if data[i][14]=='None' else int(data[i][14]))
    frames={int(k):v for k,v in json.loads((ref/'core.json').read_text())['captures'].items()}
    with open('palette.tsv','w')as log,patch.object(core,'button',press),patch.object(core,'natural_shots',return_value=frames):
        core.run(r.CORES/'snes9x_libretro.dylib',Path.cwd()/'test.sfc',r.fills()['FF'],'field-katarina')


def record():
    pub.h._capture(ROOT/'palette',m.read(),m.SHA,module='tools.marjoram_town')


if __name__=='__main__':
    worker(*sys.argv[1:])


def palette():
    folder=ROOT/'palette'
    check((folder/'sha256.txt').read_text().strip()==m.SHA,'Different Myules cartridge')
    old,new=[(p/COLD/'field.tsv').read_text().splitlines() for p in (PREV,m.FINAL)]
    samples=(folder/'palette.tsv').read_text().splitlines()
    check(len(old)==len(new)==34700 and len(samples)==34700-START,'Incomplete palette walk')
    counts={0:0,2:0}
    for i,row in enumerate(samples,START):
        t,end,offset,now,before,same=row.split()
        check(int(t)==i and int(end)<=0x1930 and same=='True'and now==new[i].split()[12]
              and before==old[i].split()[12],'Active palette or other memory changed')
        counts[int(offset)]+=1
    check(counts=={0:17176,2:6524}and len(list(folder.glob('*.png')))==12
          and all(p.read_bytes()==(m.FINAL/COLD/p.name).read_bytes()for p in folder.glob('*.png')),
          'Changed palette replay')
    return len(samples)


def movement(left,right,cold):
    a,b=left.splitlines(),right.splitlines()
    check(len(a)==len(b),'Different field length')
    if cold:
        check(r.sha(right.split(b'9009 401 ')[0])=='acd10b0079490e84866e8b020088c5437062249f3f94e635525ad4f65971c98a',
              'Different cold opening')
        keys=fennel_input.town(m.read())
    for i,(x,y)in enumerate(zip(a,b)):
        if x==y:
            continue
        u,v=x.split(),y.split()
        check(len(u)==len(v)==15,'Short field trace')
        if cold and 8243<=i<9009:
            check(u[1]==v[1]==b'400'and u[:5]+u[7:8]+u[9:12]+u[13:14]==v[:5]+v[7:8]+v[9:12]+v[13:14]
                  and v[14]==(str(keys[i]).encode()if i in keys else u[14]),'Different door walk')
        else:
            check(u[:12]+u[13:]==v[:12]+v[13:],'Different town route at '+v[0].decode())
    return len(a)


def town():
    from . import dill_checks as old
    def files(folder):
        return {p.relative_to(folder)for p in folder.rglob('*')
                if p.suffix in ('.tsv','.bin','.z','.png','.json') or p.name=='sha256.txt'}
    report={}
    for key,expected in old.TOTALS.items():
        a,b=[p/key for p in (PREV,m.FINAL)]
        paths=files(a)
        check(paths==files(b),'Different town recordings '+key)
        runs=frames=0
        for p in paths:
            left,right=(a/p).read_bytes(),(b/p).read_bytes()
            if p.name=='sha256.txt':
                check(left.decode().strip()==m.f.SHA and right.decode().strip()==m.SHA,'Wrong town image')
            elif key=='palace'and p.as_posix()in ('selector/lookups.tsv','markers53/routes.bin'):
                continue  # Both tables receive full checks in marjoram_checks.probes.
            elif p.name=='field.tsv':
                check(p.parent/'sha256.txt' in paths,'Missing field provenance')
                if key=='palace' and p.parent.name=='trial':
                    check(left==right,'Changed throne battle')
                runs+=1
                frames+=movement(left,right,key in old.COLD and str(p.parent)==old.COLD[key])
            elif p.suffix=='.bin' and left!=right:
                check(len(left)==len(right)and len(left)in (823407,131072),'Unknown snapshot type')
                offset=0x124c7 if len(left)==823407 else 0x1930
                check(restored(right,offset)[0]==left,'Unexpected data outside palette tail '+str(p))
            else:
                check(left==right,'Different town evidence '+str(b/p))
        pictures=sum(p.suffix=='.png' for p in paths)
        check((runs,pictures,frames)==expected,'Incomplete '+key)
        report[key]=dict(runs=runs,frames=frames,pictures=pictures)
    return report
