"""Check the kitchen route, the palace compositor and the entire split lookup range."""
from . import lotan as a, lotus_check as meeting
from .remaster import check

r,t,l=a.r,a.t,a.l
ROOT=a.ROOT/'kitchen'
SHA='ca136c102675ccc0b4abff51680333937428a691a2546e93ef7b9fbfacd2e029'
CUMIN='716e828ff1bd0000fa46c5d859f549e9e6196da84ad1c96563f315a8afada665'


def sweeps(path,digest):
    control=t.read()
    early=t.yew.join(control,control,[(0x5d6020,a.h('5c1f5841'))])
    def rows(folder,sha,pin=None):
        raw=(folder/'clocks.tsv').read_bytes()
        check((folder/'sha256.txt').read_text()==sha and (not pin or r.sha(raw)==pin),'Different CPU trial')
        return raw.decode().splitlines()
    old=rows(a.REF/'historic',r.sha(early),'7a61e4c00c76f4e8545e2e9d6b9ec6612f03d978c8cf50dc18f05a62ac4cf3d2')
    now=rows(a.REF/'current',t.SHA,'f531d5f17a17cfa5647036cc0f0d3f6fbb971ad2353d403673dda2bd400ac61a')
    trial=rows(path,digest)
    check(len(old)==len(now)==len(trial)==57360,'Short probe')
    calls=set()
    restored=0
    for n,(before,present,result)in enumerate(zip(old,now,trial)):
        bank=0x53+2*(n//(4*0x1c02))
        at=0x7fff+n//4%0x1c02
        mode=(0,15,16,256)[n%4]
        prefix=f'{bank:02X} {at:04X} {mode} '
        check(result.startswith(prefix) and result.split()[:-1]==present.split()[:-1],'Changed reader exit')
        if result.split()[3]=='2':
            calls.add((bank,at,mode))
        primary=bank==0x53 and 0x8400<=at<0x8700 and mode<16
        if primary:
            check(before.split()[:-1]==result.split()[:-1],'Unexpected custom path')
            restored+=1
        delta=int(result.split()[-1])-int((before if primary else present).split()[-1])
        # The three unused tail bits now return through the empty bitmap.
        cost=0
        if mode<16 and 0x8700<=at<0x9c00:
            if at>=0x9bfd:
                cost=624 if bank==0x53 else 254
            elif bank==0x55:
                cost=16
        check(delta-cost in (-40,0,40),'Changed reader clock '+prefix+str(delta))
    check(calls=={(0x53,0x905f+i*4,m)for i in range(5)for m in (0,15)},'Wrong live-name dispatch')
    return dict(probes=len(trial),restored=restored,custom=len(calls))


def selector(lines):
    # The high reader is unreachable for 55 in this range. Keep the
    # restriction explicit for later allocations.
    check(len(lines)==3072,'Incomplete selectors')
    active=[]
    for row in lines:
        event,bank,lo,hi,_=row.split()
        if bank in ('53','55') and int(hi,16)>=0x8400 and int(lo,16)<0x9c00:
            check(int(hi,16)<=0x9bfd,'End overlaps padding')
            if bank=='55':
                check(int(hi,16)<0x8700,'Unexpected 55 caller')
            elif int(lo,16)<0x8700:
                active.append(event)
    check(active==['84B'],'Changed kitchen ownership')


def palace(root,sha):
    count=0
    for case in l.CASES:
        path=root/case
        prior=l.ROOT/'trial'/case
        tape,shots,samples,taps=l.schedule(case)
        name=case if case in l.CUSTOM else 'Katarina'
        rows,_=meeting.p.read(path,sha,tape,shots,samples,0 if case=='normal'else l.LO,
                   name=l.q.name_entry.encode(name.ljust(8))if case in l.CUSTOM else l.DEFAULT)
        old=[v.split()for v in (prior/'field.tsv').read_text().splitlines()]
        check(len(rows)==len(old)and all(x[:13]+x[14:]==y[:13]+y[14:] for x,y in zip(rows,old)),
              'Changed palace gameplay')
        meeting.timing(rows,taps,True,case)
        for j,n in enumerate([*shots,len(tape)]):
            f=path/f't{n}.png'
            check(f.read_bytes()==(prior/f.name).read_bytes(),'Changed palace text')
            if 1<=j<=9:
                meeting.ink(f,max(j-2,0),name)
            count+=1
    return count


def route(path,sha):
    tape=a.c.thomas()
    check(path.with_suffix('.keys').read_bytes()==tape and
          (path/'sha256.txt').read_text().strip()==sha,'Different replay')
    log=(path/'field.tsv').read_text().splitlines()
    check(len(log)==len(tape)==137415,'Incomplete Thomas recording')
    for n,row in enumerate(log):
        cols=row.split()
        check(len(cols)==15 and int(cols[0])==n and int(cols[-1])==tape[n],'Wrong controller frame')
    for n in (123494,125650,len(tape)-1):
        ram=(path/f'w{n}.bin').read_bytes()
        check(len(ram)==131072 and log[n].split()[12:14]==[r.sha(ram[0xf000:0xf500]),r.sha(ram)],
              'Mismatched RAM')
    return log


def thomas(root,sha):
    source=(r.WORK/'cumin/home/thomas/field.tsv').read_bytes()
    check(r.sha(source)==CUMIN,'Changed reference')
    current=route(root/'long',sha)
    count=0
    for x,y in zip(source.decode().splitlines(),current):
        if x!=y:
            check(x.split()[:13]+x.split()[14:]==y.split()[:13]+y.split()[14:],'Changed gameplay '+x[:30])
            count+=1
    check(current[123494].split()[1:5]==['4CC','2ED','80','168'] and
          current[125650].split()[1]=='532','Missed Pidona')
    return dict(frames=len(current),other_ram=count)


def verify(root=ROOT,cart=None,sha=SHA,marks=None):
    cart=a.build() if cart is None else cart
    check(r.sha(cart)==sha and cart==(root/'test.sfc').read_bytes(),'Different kitchen trial')
    for pc,value in a.edits(t.read()):
        check(cart[pc:pc+len(value)]==value,'Changed split')
    selector((t.FINAL/'safety/routing/selector/lookups.tsv').read_text().splitlines())
    if marks is None:
        marks=t.verify_markers(cart,t.fields())
    stats=sweeps(root/'clocks',sha)
    count=t.prev.qc.probes(root/'probe',sha,marks,kitchen=True)
    verdict=thomas(root,sha)
    base=route(a.ROOT/'redbud',t.SHA)
    new=(root/'long/field.tsv').read_text().splitlines()
    check(r.sha((a.ROOT/'redbud/field.tsv').read_bytes())==
          '8baff5f977e29afc9a53b68f1ec081bbf68181caef55564a0c4f769e04b344af','Changed Redbud control')
    check(next(i for i,(x,y) in enumerate(zip(base,new))if x!=y)==6870 and
          next(i for i,(x,y) in enumerate(zip(base,new))if x.split()[:13]!=y.split()[:13])==25655,
          'Changed start of drift')
    return dict(sha256=sha,reader=count,cpu=stats,thomas=verdict,palace=palace(root,sha))


def gallery(data,root=ROOT):
    from .fennel_preview import header,pic
    out=[header('Thomas returns to Pidona','REPLAY INVESTIGATION').replace('FENNEL','LOTAN'),
         '''<p>Both games started at power-on with the same 137,415 controller frames. A change to
         Katarina’s name display also slowed down the kitchen scene in Thomas’s opening. His clock
         first differed at frame 25,655. Left unattended, the same inputs eventually miss the route.
         This test measures playback. It does not establish that a player was stuck.</p>
         <p>The trial restores the earlier kitchen timing while keeping the newer name display for
         the palace. Select an image for its original size.</p>''']
    for tick in (114405,121858,123432,137415):
        out.append(f'<h2>Frame {tick:,}</h2><section>'+
                   pic(root,a.ROOT/'redbud'/f't{tick}.png','Before · Redbud')+
                   pic(root,root/'long'/f't{tick}.png','After · kitchen repair')+'</section>')
    out.append('''<h2>Katarina’s meeting</h2><p>Every one of the 84 palace pictures matches the earlier
    translation. Four custom names were supplied at the hallway checkpoint.</p><section>''')
    for case in ('normal','I','Luna','WWWWWWWW'):
        out.append(pic(root,root/case/'t18860.png','Default' if case=='normal' else case))
    out.append(f'''</section><h2>What matched</h2><p>All {data['thomas']['frames']:,} frames match Cumin’s
    recorded events, map, movement, clock, random cursor, saved party data and input. The full working RAM
    hash differs on {data['thomas']['other_ram']:,} frames. Cumin predates several other translations.
    The test covers {data['cpu']['probes']:,} CPU cases and {data['reader']:,} reader checks.</p>
    <p>The unused bank 55 return takes 16 extra master clocks in this range. Three empty positions
    at the end of the table take a longer path. No active text is allocated there.</p>
    <nav><a href="results.json">Checks</a><a href="../../redbud/index.html">Redbud</a></nav></main></html>''')
    return '\n'.join(out)


if __name__=='__main__':
    import json
    data=verify()
    (ROOT/'index.html').write_text(gallery(data))
    (ROOT/'results.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
