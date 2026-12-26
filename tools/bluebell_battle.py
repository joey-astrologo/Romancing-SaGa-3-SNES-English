"""Independent Yarmouth title timing revision. Never changes the first Bluebell."""
import json
import re
from . import jonquil_battle as v, jonquil_battle_check as j
from .remaster import check

r,h,s=v.r,v.h,v.s
ROOT=r.WORK/'bluebell-battle'
FINAL=ROOT/'proof'
CROCUS='a958d147e04797b989590f40c44afbe7778c8cd4468cced67a4311ee8a224133'
SPARE=(
    (0x2d6090,0x2d6200,'0b46df9d4ee1559c2042a1fed537b2ba7f8d546fea364a634398d707de81337a'),
    (0x5ecb80,0x5ecba1,'db96e58f9960255e8b4473a0d042eeddff3c6b8e04bba313caecffbcdbbeeb34'),
    (0x6da8b4,0x6da900,'1aab3580c14cb437322b96869ee0579166f78d8d3d6e20ee3c2fdace18630072'))
PRIOR=(
    (0x3a5e16,0x3a5e80,'d8330149110a56bf1c401ef4f750e99ae3507f5584343151da6582c2be80061f'),
    (0x3fe013,0x3fe088,'db990168a24983744a9a322fcc8b82b01f8d74817c3d749adcde99391295b0f1'),
    (0x5ea000,0x5ea081,'b75b1c09a6320f4ddc79f849bad9f3609bfa85ac82e01fd6ffd52b9dac6c4a1b'),
    (0x2cc6a,0x2cc7c,'a3664b0c41a1d52b2bd117785b23532fd39a355a1560dbaf96fca5c6c8a7332c'),
    (0x3eaada,0x3eaaf0,'c7b408ef51865754bd44c515d14be4974d83d96813de9a1b534f7d032e3a20b4'))


def guard(image):
    original=r.rom_bytes()
    for a,b,pin in (*SPARE,*PRIOR):
        check(r.sha(image[a:b])==pin,'Changed battle code or storage')
    for a,b,_ in SPARE:
        start=a%0x400000
        stop=start+b-a
        check(image[a:b]==image[start:stop]==original[start:stop],'Stale battle mirror')
    check(image[0x2d6090:0x2d6200]==b'\xff'*368 and
          image[0x2cc76:0x2cc7c]==h('86aa22205efa') and image[0x3eaada:0x3eaadf]==h('a6aadaa5ac'),
          'Missing X store or redundant native reload')
    spans=[(a|0xc00000,b|0xc00000)if a<0x400000 else(a,b)for a,b,_ in SPARE]
    for m in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x5e\xed\x6d]))',image,re.S):
        ptr=int.from_bytes(m[1],'little')
        check(not any(a<=ptr<b for a,b in spans),'Battle area referenced')
    for addr in (0xed6090,0xed6168,0x6da8b4,0x6e36a0,0x6d5405,0x6da815,0x5ecb80,0xfeaadc):
        check(addr.to_bytes(3,'little')not in image,'Earlier pointer into revised path')
    for pc in range(0x410000,0x413c00,5):
        start=int.from_bytes(image[pc:pc+3],'little')
        end=start+int.from_bytes(image[pc+3:pc+5],'little')
        check(not any(a<end and start<b for a,b in spans),'Overlapping event')


def edits(image):
    guard(image)
    wait=(v.WAIT[0]+314,v.WAIT[1]+338,*v.WAIT[2:])
    lead=tuple(k-d for k,d in zip(v.LEAD,(20,10,0,14,0)))
    data=dict(v.edits(image,wait,lead))
    for pc,old in ((0x3a5e6a,'c52d'),(0x5eea09,'2c'),(0x5eea36,'5c02356e'),(0x6d5404,'72')):
        check(data.pop(pc)==h(old),'Unexpected earlier layer')
    # A low byte is the bank from C2:CC72. The original PHP is still on
    # the stack. Clone Mirage Blade's relative branches, replacing PLP/PHP
    # and the repeated LDA $AC with 38 clocks of CMP/BRA before REP.
    low=h('e0b028 f01a e06128 9007 ea8000 5cd0625e e06028 f005 285cdaaafe 5c7d5eed')
    old=image[0x3fe014:0x3fe088]
    check(len(low)==31 and old[:8]==h('c23048da5a8ba5ac'),'Different Mirage Blade')
    data[0x2d6090]=low+h('c5ac8000')+old[:6]+old[8:]
    data[0x3a5e16]=h('5c9060ed')
    data[0x3a5e55]=h('e0e92c90bc')
    # Three nonmatching FastROM comparisons from 2CE9 through 3273.
    # Only Kick and Tumble take the new party reader.
    data[0x3a5e64]=h('e09c2df005 e0c42dd0d8 5ca0366e')
    data[0x6e36a0]=h('c23048 a5ac29ff00 c9fd00 d011 a57ec90501 d00a a59ec93d15 d003 4c0235 68285cdaaafe')
    # The old short BRA/JML/CPX/BNE/JML cost 132 clocks. The earlier
    # Warbat falls through to its prior width check in 94 clocks.
    data[0x5ecb1e]=h('61')
    data[0x5ecb80]=h('e0080b d004 5c05546d e0100b f003 4cc5b3 5c00366e')
    # Preserve every unrelated X. Two FastROM NOPs and the saved X
    # substitute for the initial LDX $AA. PHX and LDA $AC follow it.
    data[0x5ea07d]=h('5c6861ed')
    data[0x2d6168]=h('e0f632 f00c e00033 f00b eaea285cdcaafe 5c15a86d 285c80356e')
    data[0x6da84c]=h('4cb4a8')
    data[0x6da8b4]=v.q.s.c.q.wait(695*36-20-48)+h('cad0fd4c52a8')
    end=0
    for pc,chunk in sorted(data.items()):
        check(pc>=end and any(a<=pc and pc+len(chunk)<=b for a,b,_ in (*PRIOR,*SPARE,*v.PRIOR,*v.SPANS)),
              'Overlapping or unreserved reader')
        end=pc+len(chunk)
    return sorted(data.items())


def apply(image):
    return v.w.p.d.yew.join(image,image,edits(image))


def fixtures(upper):
    if upper:
        more=((0x2da6,0x153d),(0x28b0,0x153d),(0x28b0,0x1597),(0x2860,0x153d),(0x3260,0x1597),
              (0x2888,0x153d),(0x2cd4,0x153d),(0x02b0,0x153d),(0x3274,0x1597),(0x3792,0x1597),
              (0x2ce8,0x153d),(0x2cde,0x153d))
        return v.fixtures(True)+tuple((0,p,0xfd,a,0x105,0,0xb4a,10)for p,a in more)
    return v.fixtures(False)+tuple((3,p,0xfd,0x1597,0x120b,5,0xb44,8)for p in (0xf00,0xb00,0xba0,0x1190))


def record(root,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(base)==trial,'Unexpected overlay')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    data,shots=s.q.run.k.inputs('cold',True)

    def side(tag,cart):
        d=root/tag
        s.q.run.k.c.capture(d/'cold',cart,data,shots,ram=sorted(set(shots)|set(s.run.SAMPLES)),
                            checkpoints=[s.q.run.FIRST,*s.run.TICKS])
        state=d/'cold'/f's{s.q.run.FIRST}.bin'
        for name in s.run.CASES:
            s.q.run.capture(d/name,cart,s.run.tape(name),state,ram=s.q.IDLE if name=='idle'else v.TICKS.get(name,()))
        for name,ticks in v.TICKS.items():
            s.q.run.k.c.capture(d/'cpu'/name,cart,s.run.tape(name),state=state,checkpoints=ticks)
        v.w.probe.capture(d/'up',cart,fixtures(True))
        v.w.probe.q.capture(d/'low',cart,fixtures(False))

    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,cart)for tag,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


def palace(root,image):
    from . import oleander_routes as o
    root.mkdir(parents=True)
    o.c.c.d.run.victory(root,image)
    o.c.c.d.m.q.q.f.capture(root/'khalid',image)
    for hero in o.n.j.START:
        o.n.j.capture(root/'jasmine'/hero,image,hero,'restore')
    for key in o.n.CASES:
        o.n.capture(root/'narcissus'/key,image,key,45)


def earlier(root,image):
    from . import oleander_routes as o, crocus as c, crocus_sisters_run as sr
    check(r.sha(image)==CROCUS,'Unexpected isolated image')
    cases=('route','fight','khalid',*('jasmine/'+hero for hero in o.n.j.START),
           *('narcissus/'+key for key in o.n.CASES))
    results={}
    for case in (*cases,'walk/trial'):
        prior=sr.ROOT/case if case=='walk/trial'else c.FINAL/'routes'/case
        pin=sr.SHA if case=='walk/trial'else c.SHA
        path=root/case if case=='walk/trial'else root/'palace'/case
        check((prior/'sha256.txt').read_text().strip()==pin and
              (path/'sha256.txt').read_text().strip()==CROCUS and
              o.c.c.d.digest(prior)==o.c.c.d.digest(path),'Changed '+case)
        if prior.with_suffix('.keys').is_file():
            check(path.with_suffix('.keys').read_bytes()==prior.with_suffix('.keys').read_bytes(),'Tape mismatch')
        with (path/'field.tsv').open()as f:
            results[case]=sum(1 for line in f)
    return results


CLOCKS={
    'up':(6,2,0,0,408,336,774,566,656,344,272,784,536,632,714,346,418,512,602,750,416,442,530,626)+(0,)*24,
    'low':(0,16,0,390,308,0,522,584,314,248,170,462,518,390,348,0,522,590)+(0,)*7}
LINES={'up':{9,11,12,13,14,16,17,18,19,22,23},'low':{4,8,11,12,13,16,17}}


def assisted(root,base,trial):
    out={}
    for group in ('up','low'):
        upper=group=='up'
        inputs=fixtures(upper)
        logs=[]
        folders=[root/tag/group for tag in ('control','trial')]
        call,end=('C2CC78','C2CC7C')if upper else('C2C9E2','C2C9E6')
        for folder,cart in zip(folders,(base,trial)):
            check((folder/'start.mss').read_bytes()==(j.wave.q.k.center.CONTROL/'start.mss').read_bytes()
                  and (folder/'draw/sha256.txt').read_text().strip()==r.sha(cart)
                  and (folder/'cases.tsv').read_text()==''.join(' '.join(f'{i:X}'for i in row)+'\n'for row in inputs),
                  'Different assisted fixtures')
            logs.append(j.c.c.log(folder/'draw','draw.tsv'))
            check(len(logs[-1])==len(CLOCKS[group])*2==len(inputs)*2,'Missing transfer')
        tiles=j.masks()[group]
        for i,(_,ptr,bank,actor,origin,width,event,length)in enumerate(inputs):
            (a,x),(b,y)=[log[2*i:2*i+2]for log in logs]
            check(a==b and a[:2]==[str(i+1),call]and a[3:6]==[f'{ptr:04X}',f'{bank:02X}',f'{origin:04X}']
                  and a[7:9]==[f'{actor:04X}',f'{length:02X}']and a[17]==f'{event:04X}'
                  and (not width or int(a[6],16)==width),'Changed input arguments')
            check(x[1]==end and x[:14]+x[16:]==y[:14]+y[16:] and int(y[14])-int(x[14])==CLOCKS[group][i]
                  and int(y[15])-int(x[15])==int(i in LINES[group]),'Unexpected return')
            for pc in (call,end):
                old,new=[(p/'draw'/f'{i+1}-{pc}.bin').read_bytes()for p in folders]
                if pc==end and i<len(tiles):
                    buf=bytearray(old)
                    start,n=j.MASKS[group][i]
                    for half in (0,1):
                        off=start-0x8200+512*half
                        buf[off:off+n]=tiles[i][half*n:(half+1)*n]
                    if upper and i>=2:
                        buf[0x80:0xe0]=v.w.birch.TOP[-96:]
                        buf[0x680:0x6e0]=v.w.birch.BOTTOM[-96:]
                    old=buf
                check(len(old)==14336 and old==new,f'Wrong buffer {group} {i+1} {pc}')
        out[group]=dict(cases=len(inputs),active=len(tiles),clocks=list(CLOCKS[group]),line_shifts=sorted(LINES[group]))
    return out


PINS=(j.PINS[0],'df83c23281d82e4c041d5458b5040a5629235af433a11f2cfc95572b4065cc43')


def verify(root,base,trial,*,pins=PINS,export=False):
    check(apply(base)==trial,'Unexpected revised image')
    s.linked(root,base,trial,pins,cpu=v.TICKS)
    for name in ('cold','rush','robin','souffle','idle','feint'):
        check(j.c.d.digest(root/'control'/name)==j.c.d.digest(root/'trial'/name),'Changed '+name)
    return dict(control=r.sha(base),trial=r.sha(trial),probes=assisted(root,base,trial),cpu=j.phases(root),
                tapes={k:j.sequence(root,k,export)for k in v.TICKS})


def gallery(root):
    return j.gallery(root).replace('jonquil-battle.md','bluebell-battle.md').replace(
        'seven matches and fifty other requests.',
        'seven matches and 66 other requests. All 31 prior and unrelated calls returned at the same clock. '
        'Some rejected combinations using the selected sources returned up to one scanline later.')


def publish(root,base,trial,*,pins=PINS):
    result=verify(root,base,trial,pins=pins,export=True)
    (root/'index.html').write_text(gallery(root))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result


def negative(root=ROOT):
    """Original upper and lower regressions, retained as negative controls."""
    from . import bluebell as first
    old,new=(p/'routes/fight' for p in (first.c.FINAL,first.FINAL))
    a,z=[j.c.c.log(folder,'field.tsv')for folder in (old,new)]
    j.c.c.equal(a,z)
    ticks=[int(x[0])for x,y in zip(a,z)if x!=y]
    check(ticks==list(range(27211,27437))and
          (old/'screens.z').read_bytes()==(new/'screens.z').read_bytes(),'Unexpected palace regression')
    paths=[root/t/'sarah'for t in ('control','trial')]
    fixed=root/'v2/walk/trial'
    for path,pin in zip([*paths,fixed],(first.c.SHA,first.COMBAT,CROCUS)):
        check((path/'sha256.txt').read_text().strip()==pin and
              path.with_suffix('.keys').read_bytes()[:64500]==fixed.with_suffix('.keys').read_bytes()[:64500],
              'Disconnected Sarah observation')
    prior,broken=[j.c.c.log(p,'field.tsv')for p in paths]
    check(len(prior)==len(broken)==64500 and
          (fixed/'field.tsv').read_bytes().startswith((paths[0]/'field.tsv').read_bytes()),
          'Changed Sarah timing')
    starts=tuple(next(i for i,(x,y)in enumerate(zip(prior,broken))if x[k]!=y[k])for k in (13,10,12,9))
    x,y=[(p/'w59817.bin').read_bytes()for p in paths]
    check(starts==(59817,63830,63830,63900)and len(x)==len(y)==131072 and
          [i for i,(u,vv)in enumerate(zip(x,y))if u!=vv]==list(range(0x1f52,0x1f56)) and
          (paths[0]/'t59817.png').read_bytes()==(paths[1]/'t59817.png').read_bytes(),
          'Changed initial Sarah divergence')
    return dict(katarina=len(ticks),stack=starts[0],clock=starts[1],random_cursor=starts[-1])
