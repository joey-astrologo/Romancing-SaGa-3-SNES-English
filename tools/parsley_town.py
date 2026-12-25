"""Check the full city walk, inactive return addresses and post-rescue snapshots."""
import json
from . import parsley as p,oregano_town as previous
from .remaster import check

prior=p.parent
POINTER=(bytes.fromhex('280efb280e'),bytes.fromhex('96d35396d3'))
BUFFERS={('021f421f','821ec21e'),('c21e021f','421e821e'),('421e821e','c21d021e'),('021e421e','821dc21d')}


def snapshot(left,right):
    check(len(left)==len(right) and len(left) in (823407,131072),'Unknown town snapshot')
    base=0x124c7-0x1930 if len(left)==823407 else 0
    restored=bytearray(right)
    for offset,n in ((0xd502,4),(0xd51d,5)):
        span=slice(base+offset,base+offset+n)
        a,b=left[span],right[span]
        if a!=b:
            check((a,b)==POINTER if offset==0xd51d else (a.hex(),b.hex())in BUFFERS,'Changed text buffer')
            restored[span]=a
    check(left==restored,'Unexplained rescue snapshot')


def jail(left,right):
    a,b=map(json.loads,(left,right))
    entry=a['state']['18860']
    check(entry==dict(event='496',pc='530E28',end='0E28',active=0,hero=7,name='A08E87AB83D90000'),
          'Different city gate')
    entry.update(pc='53D396',end='D396')
    check(a==b,'Changed player or script')


def passage():
    path='clue/edit/cold/field.tsv'
    before,after=[(build.FINAL/path).read_bytes().splitlines()for build in (prior,p)]
    check(len(before)==len(after)==34700 and before[:11122]==after[:11122],'Different arrest')
    trace=(p.ROOT/'inn/trial/trace.tsv').read_bytes().splitlines()
    start=int(trace[0].split()[0])
    check(start<=11122 and [v.split()[12]for v in after[start:]]==[row.split()[-1]for row in trace],
          'Different rescue replay')
    retired=[]
    for tick in range(11122,18869):
        a,b=before[tick].split(),after[tick].split()
        check(len(a)==len(b)==15 and a[:5]==b[:5] and a[7]==b[7] and a[10:12]==b[10:12] and a[13]==b[13],
              'Changed party or player position')
        expected=b'8' if 12293<=tick<12297 else b'None' if 12299<=tick<12303 else a[14]
        check(b[14]==expected,'Different B59 controller taps')
        if tick>=14000 and a[5:10]!=b[5:10]:
            check(a[1]==b'496' and a[5:8]==[b'530E28',b'0E28',b'0']and b[5:8]==[b'53D396',b'D396',b'0']
                  and a[8:10]==b[8:10],'Different active script')
            retired.append(tick)
    check(retired==list(range(18859,18869)),'Changed city gate duration')
    return after[:18869]


def movement(left,right,prefix,key,path):
    # Two alternate gate inputs finish event 496 on an earlier or later tick.
    if key=='palace' and path.parent.name in ('18807-trial','18850-trial'):
        tap=int(path.parent.name[:5])
        data=right.splitlines(keepends=True)
        changed=[]
        for i,row in enumerate(data):
            cols=row.split()
            if cols[5:7]==[b'53D396',b'D396']:
                check(cols[1]==b'496' and cols[7]==b'0','Live gate pointer')
                changed.append(int(cols[0]))
                data[i]=row.replace(b'53D396 D396',b'530E28 0E28',1)
        check(changed==list(range(tap+9,tap+19)),'Wrong alternate gate timing')
        right=b''.join(data)
    return previous.movement(left,right,prefix)


def verify():
    return previous.compare(p,prior,passage(),snapshot,jail,check_movement=movement)
