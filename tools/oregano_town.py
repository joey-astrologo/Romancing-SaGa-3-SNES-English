"""Prove the post-arrest branches against the prior door cartridge."""
import json
from . import oregano as o,dill_checks as counts
from .remaster import check

root,old=o.FINAL,o.parent.FINAL
SCRATCH=(bytes.fromhex('422a84b57e380080622ac4b57e38'),bytes(14))
ENDS={('c21f0220','021f421f'),('021f421f','421e821e'),('821fc21f','c21e021f'),('c21e021f','021e421e')}


def snapshot(left,right):
    check(len(left)==len(right) and len(left)in (823407,131072),'Unexpected town state size')
    base=0x124c7-0x1930 if len(left)==823407 else 0
    data=bytearray(right)
    for address,n in ((0x161,14),(0xd502,4)):
        region=slice(base+address,base+address+n)
        a,b=left[region],right[region]
        if a!=b:
            check((a,b)==SCRATCH if address==0x161 else (a.hex(),b.hex())in ENDS,'Unexpected dialogue remainder')
            data[region]=a
    check(left==data,'Unexplained town state change')


def jail(left,right):
    before,after=map(json.loads,(left,right))
    entry=before['state']['11000']
    check(entry==dict(event='40D',pc='4271B3',end='71B3',active=0,hero=7,name='8791A996AE000000'),
          'Wrong arrest control')
    # This is the inactive interpreter buffer. The party and player name
    # in the save area are checked independently on every field frame.
    entry.update(pc='53C9B2',end='C9B2',name='CFD984B0AE000000')
    check(before==after,'Changed jail or palace state')


def passage():
    path='clue/edit/cold/field.tsv'
    before,after=[(folder/path).read_bytes().splitlines()for folder in (old,root)]
    external=(o.palace.walk.ROOT/'trial/trace.tsv').read_bytes().splitlines()
    check(len(before)==len(after)==34700 and before[:9275]==after[:9275],'Different approach to the palace')
    keys=o.palace.scene.town()
    for tick in range(9275,11815):
        a,b=before[tick].split(),after[tick].split()
        check(len(a)==len(b)==15 and a[:4]==b[:4]and a[7]==b[7] and a[10:12]==b[10:12] and a[13]==b[13]
              and (10039<=tick<=10051 or a[4]==b[4]),'Different location, player or party')
        check(b[14]==(str(keys[tick]).encode() if tick in keys else a[14]),'Changed controller')
    check([v.split()[12]for v in after[9320:]]==[v.split()[-1]for v in external],'Changed Myules recording')
    return after[:11815]


def movement(left,right,prefix):
    a,b=left.splitlines(),right.splitlines()
    check(len(a)==len(b),'Short town replay')
    if prefix:
        check(b[:len(prefix)]==prefix,'Different confrontation')
    for u,v in zip(a[len(prefix):],b[len(prefix):]):
        if u==v:
            continue
        x,y=u.split(),v.split()
        check(len(x)==len(y)==15 and x[:12]+x[13:]==y[:12]+y[13:],'Changed town movement')
    return len(a)


def verify():
    return compare(o,o.parent,passage(),snapshot,jail)


def compare(build,previous,prefix,check_snapshot,check_jail,*,check_movement=None):
    root,old=build.FINAL,previous.FINAL
    def files(folder):
        return {p.relative_to(folder)for p in folder.rglob('*')
                if p.suffix in ('.tsv','.bin','.z','.png','.json') or p.name=='sha256.txt'}
    report={}
    for key,expected in counts.TOTALS.items():
        a,b=old/key,root/key
        paths=files(a)
        check(paths==files(b),'Different town recordings '+key)
        runs=frames=0
        for p in paths:
            left,right=(a/p).read_bytes(),(b/p).read_bytes()
            if p.name=='sha256.txt':
                check(left.decode().strip()==previous.SHA and right.decode().strip()==build.SHA,'Wrong town image')
            elif key=='palace'and p.as_posix()in ('selector/lookups.tsv','markers53/routes.bin'):
                continue  # Checked in both exhaustive directory sweeps.
            elif key=='palace' and p.as_posix()=='Katarina-trial/core.json':
                check_jail(left,right)
            elif p.name=='field.tsv':
                check(p.parent/'sha256.txt' in paths,'Missing field provenance')
                if key=='palace' and p.parent.name=='trial':
                    check(left==right,'Changed throne battle')
                runs+=1
                shared=prefix if str(p.parent)==counts.COLD.get(key) else ()
                frames+=check_movement(left,right,shared,key,p) if check_movement else movement(left,right,shared)
            elif p.suffix=='.bin' and left!=right:
                check_snapshot(left,right)
            else:
                check(left==right,'Changed town capture '+str(b/p))
        pictures=sum(p.suffix=='.png' for p in paths)
        check((runs,pictures,frames)==expected,'Incomplete '+key)
        report[key]=dict(runs=runs,frames=frames,pictures=pictures)
    return report
