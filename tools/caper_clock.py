"""Mesen controls for row substitution and the preceding panel measurement."""
from concurrent.futures import ThreadPoolExecutor
import shutil
from . import caper_commands as c, caraway_clock as old
from .remaster import check

ROOT=c.ROOT/'mesen'
DRAWS=tuple(c.ROWS)+old.CASES+('early','firstart','firstmoon','axe','offset','length')
WIDTHS=('native','short','blade','parry','shot','sword')


def record(root=ROOT):
    base=c.image()
    record_pair(root,base,c.build(base))


def record_pair(root,base,trial,*,extra=()):
    with ThreadPoolExecutor(4)as pool:
        jobs=[]
        for side,cart in [('control',base),('trial',trial)]:
            path=root/side
            path.mkdir(parents=True)
            shutil.copyfile(old.k.center.CONTROL/'start.mss',path/'start.mss')
            (path/'sha256.txt').write_text(c.r.sha(cart))
            for name in DRAWS+extra+WIDTHS:
                script='caper_width.lua' if name in WIDTHS else 'caraway_commands.lua'
                jobs.append(pool.submit(old.k.spell_menu.capture,path/name,cart,script=script,last=10600))
        for job in jobs:
            job.result()


def draws(folder):
    rows=[x.split()for x in (folder/'draw.tsv').read_text().splitlines()]
    steps=[x for x in rows if x[1].startswith('C238')]
    check([x[1]for x in steps]==['C2380F','C23813','C23817']and
          all(len(x)==15 for x in rows)and sum(x[1]=='FEAADA'for x in rows)==1,'Incomplete draw')
    return steps


def verify(root=ROOT):
    return verify_pair(root,c.q.SHA,c.SHA,c.ROWS,('short','blade'),('smallslice','smallweave'))


def verify_pair(root,parent,trial,translated,widened=(),early=(),*,extra=(),aliases=None):
    for side,digest in [('control',parent),('trial',trial)]:
        path=root/side
        check((path/'sha256.txt').read_text()==digest and
              (path/'start.mss').read_bytes()==(old.k.center.CONTROL/'start.mss').read_bytes(),
              'Mismatched command fixture')
        for name in DRAWS+extra+WIDTHS:
            check((path/name/'sha256.txt').read_text().strip()==digest,'Mismatched command image')
    result={}
    for name in DRAWS+extra:
        a,b=[root/s/name for s in ('control','trial')]
        before,after=draws(a),draws(b)
        check(before[0]==after[0] and (a/'before.bin').read_bytes()==(b/'before.bin').read_bytes(),
              'Changed draw inputs '+name)
        delta=-1 if name in early else 0
        for x,y in zip(before[1:],after[1:]):
            check(x[1:12]+x[14:]==y[1:12]+y[14:] and int(y[0])-int(x[0])==delta,'Changed return '+name)
        expected=bytearray((a/'after.bin').read_bytes())
        actual=(b/'after.bin').read_bytes()
        check(len(expected)==len(actual)==5120,'Incomplete tile strips')
        entry=(aliases or {}).get(name,name)
        if entry in translated:
            _,ptr,row,cells,_=c.ROWS[entry]
            check(before[0][2:5]==[f'FD{ptr:04X}',f'{0x404+512*row:04X}',f'{cells:04X}']and
                  int(before[0][6],16)==row,'Incorrect row geometry')
            _,_,title,_,n=c.LABELS[ptr]
            tile=c.q.strips(title,n)
            for i in range(2):
                start=48+1024*row+512*i
                expected[start:start+n]=tile[i*n:i*n+n]
        check(expected==actual,'Incorrect command tiles '+name)
        clocks=[int(y[12])-int(x[12])for x,y in zip(before,after)]
        if name in old.HITS or name in ('stock','wide','axe'):
            check(not any(clocks),'Changed previous command timing '+name)
        result[name]=clocks
    widths={}
    for name in WIDTHS:
        a,b=[[x.split()for x in (root/side/name/'width.tsv').read_text().splitlines()]
             for side in ('control','trial')]
        check(a[0]==b[0] and a[0][1]=='C2384B' and a[-1][1]==b[-1][1]=='C2384F','Different width inputs')
        x,y=a[-1],b[-1]
        check(x[:5]+x[6:9]==y[:5]+y[6:9],'Changed width registers')
        changed=name in widened
        check((x[5],y[5])==('0403','0405') if changed else x[5]==y[5],'Unexpected width '+name)
        widths[name]=[int(v[5],16)&255 for v in (x,y)]
    return dict(draws=result,widths=widths)


if __name__=='__main__':
    record()
    print(verify())
