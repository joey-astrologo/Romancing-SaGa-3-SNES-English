"""Replay the three palace exits and eight A9 variants of Gon's rescue."""
from . import anemone as a, anemone_palace as gate, anemone_run as u, latin
from .pidona_workshop_check import kc
from .remaster import check

r=a.r
BASE=a.petunia.SHA
F=a.FINAL
HEROES=('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')


def ink(path,tick,items):
    from PIL import Image
    points={(x+i,y+16*n+j) for x,y,rows in items for n,row in enumerate(rows)
            for i,j in latin.compose(row,a.f.batch.FONT)[0]}
    with Image.open(path/f't{tick}.png')as im:
        got={(i%256,i//256)for i,pix in enumerate(im.convert('RGB').getdata())if pix==(255,255,255)}
        check(im.size==(256,224)and points==got,'Unexpected lettering '+str(path)+' '+str(tick))


def cold(key):
    if key=='walk':
        root=u.PAIR
        _,tape,shots=u.s.inputs('walk',True)
    else:
        root=gate.ROOT
        tape=gate.approach()+b'\xff'*31
        shots=[137415,139395,139929,140029,140329,140482,140667,gate.ENTRY]
    old,new=root/key/'base',F/key/'trial'
    for folder,sha in ((old,BASE),(new,a.SHA)):
        check((folder/'sha256.txt').read_text()==sha and folder.with_suffix('.keys').read_bytes()==tape,
              'Mixed approach')
    for name in ['field.tsv','core.json',*[f't{x}.png'for x in shots+[len(tape)]]]:
        check((old/name).read_bytes()==(new/name).read_bytes(),'Changed approach '+name)
    check((new/'field.tsv').read_bytes().count(b'\n')==len(tape),'Short approach')
    return len(tape)


def compare(rows,*,event=False):
    for x,y in zip(*rows):
        check(x[0]==y[0]and x[2:5]+x[7:8]+x[9:13]==y[2:5]+y[7:8]+y[9:13],'Game state changed at '+x[0])
        if event and x[1]!=y[1]:
            check(y[1]=='57D'and x[1]in ('B7B','BA9','BAA'),'Wrong Japanese helper')
        else:
            check(x[1]==y[1],'Unexpected event')
    return {int(t[5],16)for t in rows[1]}


def exit_test(step,info):
    key='exit'+str(step)
    rows=[]
    for side,root,digest in [('base',gate.ROOT,BASE),('trial',F,a.SHA)]:
        path=F/key/side
        tape,shots=gate.inputs(step,side)
        lines=kc.read(path,digest,tape,shots,gate.ENTRY)
        start=bytearray((root/'palace'/side/f'w{gate.ENTRY}.bin').read_bytes())
        check(start[0xf4c5]==0x44,'Wrong initial stage')
        start[0xf4c5]=0x40+step
        check(lines[0][13]==r.sha(start)and lines[150][1]==('57E'if step==6 else'57C'),'Wrong exit')
        back={4:141015,6:141196,7:141699}[step]
        check([int(t[0])for t in lines if t[7]=='1']==list(range(140912,back)),'Wrong control return')
        check(lines[-1][2:5]==(['011','256','736']if step==6 else ['010','120','288'])
              and (path/f'w{len(tape)-1}.bin').read_bytes()[0xf4c5]=={4:0x44,6:0x46,7:0x48}[step],
              'Wrong return position or flag')
        rows.append(lines)
    pcs=compare(rows)
    old,new=F/key/'base',F/key/'trial'
    changed=[f.name for f in old.glob('t*.png')if f.read_bytes()!=(new/f.name).read_bytes()]
    check(changed==([]if step==4 else['t141170.png']),'Unexpected exit pictures')
    if step==7:
        for tick,page in zip((141170,141350,141530),a.THANKS):
            ink(new,tick,[(48,55,page)])
    elif step==6:
        ink(new,141170,[(64,135,a.WARNING)])
    check(pcs.intersection(info['marks'])==(set(info['marks'])if step!=4 else set()),'Wrong exit blocks')
    return len(rows[0])


def role_test(i,info):
    role='role'+str(i)
    start,tape,shots=u.inputs()
    old,new=u.PAIR/role/'base',F/role/'trial'
    rows=[]
    for folder,sha,home in [(old,BASE,u.PAIR),(new,a.SHA,F)]:
        lines=kc.read(folder,sha,tape,shots,start)
        first=bytearray((home/'walk'/folder.name/f'w{start}.bin').read_bytes())
        for addr,(before,after)in u.s.flags('mitch').items():
            check(first[addr]==before,'Unexpected bedroom flag')
            first[addr]=after
        check(lines[0][13]==r.sha(first),'Incorrect bedroom entry')
        ram=bytearray((folder/'w140218.bin').read_bytes())
        check((ram[0xda92:0xda94],ram[0xf4c5],ram[0xf4be])==(a.h('057d'),0x46,i),'Wrong role')
        ram[0xda93],ram[0xf4c5],ram[0xf4be]=0x57,0x49,1
        check(bytes(ram)==(home/'mitch'/folder.name/'w140218.bin').read_bytes(),'Changed actor fixture')
        check(lines[140223-start][1]=='57D'and lines[140969-start][7]=='1'and
              all(t[7]=='0'for t in lines[140970-start:])and
              (folder/f'w{len(tape)-1}.bin').read_bytes()[0xf4c5]==0x47,'Rescue did not finish')
        rows.append(lines)
    pcs=compare(rows,event=True)
    expected=(set(info['marks'])-set(sum(info['paths'].values(),[])))|set(info['paths'][i])
    check(pcs.intersection(info['marks'])==expected and set(info['pauses'])<=pcs,'Partial role')
    check({k for k in [*shots,len(tape)]if (old/f't{k}.png').read_bytes()!=(new/f't{k}.png').read_bytes()}
          =={140380,140560,140740,140920},'Changed other screens')
    first=(16,31,a.LINES[52726])
    reply=(16,135,a.LINES[52731])
    sob=[(16,31,a.LINES[52739]),(32,31,a.LINES[52741][:1]),(16,47,a.LINES[52741][1:])]
    for tick,items in [(140380,[first]),(140560,[first,reply]),(140740,[*sob,reply]),
                       (140920,[*sob,(16,135,a.ANSWERS[i])])]:
        ink(new,tick,items)
    return len(rows[0])


def verify():
    b=a.petunia.read()
    info=a.event(b)
    cold_frames=sum(cold(k)for k in ('walk','palace'))
    start,tape,shots=u.s.inputs('mitch',True)
    left,right=u.PAIR/'mitch/base',F/'mitch/trial'
    for path,sha in [(left,BASE),(right,a.SHA)]:
        kc.read(path,sha,tape,shots,start)
    for name in ['field.tsv',*[f't{t}.png'for t in shots+[len(tape)]]]:
        check((left/name).read_bytes()==(right/name).read_bytes(),'Changed ordinary bedroom actor')
    roles=sum(role_test(i,info)for i in range(8))
    gates=sum(exit_test(k,a.wrong_way(b)if k==6 else a.gate(b))for k in (4,6,7))
    return dict(walk=cold_frames,mitch=len(tape)-start,rescue=roles,exits=gates,roles=8,panels=36,marks=len(a.layer(b)['marks']))
