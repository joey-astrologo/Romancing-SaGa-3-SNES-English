"""Cold controller walk and a byte-level comparison of the palette queue."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from itertools import groupby
from . import fennel as f, fennel_input, core_boot as core, myules_pub as pub, dill_checks as old
from .remaster import check

root,r,d=f.FINAL,f.r,f.d
START=9401
STALE=bytes.fromhex('0e 00 29 80 55 01 2d 80 f8 46')
COLD='clue/edit/cold'


def worker(digest):
    check(digest==f.SHA,'Wrong field trial')
    ref=d.FINAL/COLD
    rows=[line.split() for line in (ref/'field.tsv').read_text().splitlines()]
    keys=fennel_input.town(f.read())
    lib=pub.a.library()
    def press(frame,_):
        t=frame-1
        if t>=START:
            raw=ctypes.string_at(lib.retro_get_memory_data(2),131072)
            end=int.from_bytes(raw[0x12:0x14],'little')
            check(end<=0x1930 and raw[0x193c:0x1948]==bytes(12),'Palette tail in use')
            restored=raw[:0x193e]+STALE+raw[0x1948:]
            print(t,end,r.sha(raw),r.sha(restored),file=log)
        return keys.get(t,None if rows[t][14]=='None' else int(rows[t][14]))
    frames={int(k):v for k,v in json.loads((ref/'core.json').read_text())['captures'].items()}
    with open('palette.tsv','w')as log,patch.object(core,'button',press),patch.object(core,'natural_shots',return_value=frames):
        core.run(r.CORES/'snes9x_libretro.dylib',Path.cwd()/'test.sfc',r.fills()['FF'],'field-katarina')


def record():
    pub.h._capture(root/'palette',f.read(),f.SHA,module='tools.fennel_town')


def palette():
    folder=root/'palette'
    check((folder/'sha256.txt').read_text().strip()==f.SHA,'Incorrect palette cartridge')
    a,b=[(p/COLD/'field.tsv').read_text().splitlines()for p in(d.FINAL,root)]
    log=(folder/'palette.tsv').read_text().splitlines()
    check(len(a)==len(b)==34700 and len(log)==34700-START,'Truncated palette trace')
    for t,line in enumerate(log,START):
        k,end,new,old_hash=line.split()
        check(int(k)==t and int(end)<=0x1930 and new==b[t].split()[12] and old_hash==a[t].split()[12],
              f'Unexpected RAM at {t}')
    check(len(list(folder.glob('*.png')))==12 and all(p.read_bytes()==(root/COLD/p.name).read_bytes()
          for p in folder.glob('*.png')),'Unexpected cold pictures')
    return len(log)


if __name__=='__main__':
    worker(*sys.argv[1:])


def movement(a,b,first):
    x,y=[data.splitlines(keepends=True) for data in (a,b)]
    check(len(x)==len(y),'Incomplete town replay')
    if first:
        check([r.sha(b''.join(v[:START]))for v in (x,y)]==[
            'ca5d04a58d617c18002d4bddb5e22cd265425b2aa171f447d4a13ad76303e299',
            '684fb47925286c27e4f5bf78ae6a96c7dce974b84b18836ebab63bf7f8b53b2c'],'Incorrect cold prefix')
        def steps(rows):
            return [k for k,_ in groupby(line.split()[3:5]for line in rows[:START])]
        check(steps(x)==steps(y),'Different route')
        keys=fennel_input.town(f.read())
    for i,(u,v)in enumerate(zip(x,y)):
        if u==v:
            continue
        left,right=u.split(),v.split()
        check(len(left)==len(right)==15,'Short field log')
        if first and 4103<=i<7659:
            check(left[:3]+left[7:8]+left[10:12]+left[13:14]==right[:3]+right[7:8]+right[10:12]+right[13:14]
                  and left[1]==b'842' and right[14]==(str(keys[i]).encode()if i in keys else left[14]),
                  'Changed gameplay or unexpected input in event 842')
        else:
            check(left[:12]+left[13:]==right[:12]+right[13:],'Town route diverged at '+left[0].decode())
    return len(x)


def town():
    def files(folder):
        return {p.relative_to(folder)for p in folder.rglob('*')
                if p.suffix in ('.tsv','.bin','.z','.png','.json') or p.name=='sha256.txt'}
    report={}
    for key,expected in old.TOTALS.items():
        a,b=[p/key for p in (d.FINAL,root)]
        paths=files(a)
        check(paths==files(b),'Different recordings '+key)
        runs=frames=0
        for p in paths:
            left,right=(a/p).read_bytes(),(b/p).read_bytes()
            if p.name=='sha256.txt':
                check(left.decode().strip()==d.SHA and right.decode().strip()==f.SHA,'Incorrect town cartridge')
            elif key=='palace' and p.parts[0]=='trial':
                # Check both ends of the two independent battle overlays.
                check(left==(root/'rows/control'/p.name).read_bytes() and
                      right==(root/'mastery/trial/khalid'/p.name).read_bytes(),'Unrelated palace changes')
                if p.name=='field.tsv':
                    runs+=1
                    frames+=len(right.splitlines())
            elif key=='palace' and p.as_posix()in ('selector/lookups.tsv','markers53/routes.bin'):
                continue # Both dispatchers receive the complete directory and marker tests.
            elif p.name=='field.tsv':
                check(p.parent/'sha256.txt' in paths,'Missing field provenance')
                runs+=1
                frames+=movement(left,right,key in old.COLD and str(p.parent)==old.COLD[key])
            elif p.suffix=='.bin' and left!=right:
                check(len(left)==len(right) and len(left) in (823407,131072),'Unknown snapshot type')
                offset=0x124d5 if len(left)==823407 else 0x193e
                check(left[offset:offset+10]==STALE and right==left[:offset]+bytes(10)+left[offset+10:],
                      'Unexpected data beyond palette queue '+str(p))
            else:
                check(left==right,'Unexpected change in '+key+'/'+str(p))
        pictures=sum(p.suffix=='.png'for p in paths)
        check((runs,pictures,frames)==expected,'Incomplete '+key)
        report[key]=dict(runs=runs,pictures=pictures,frames=frames)
    return report
