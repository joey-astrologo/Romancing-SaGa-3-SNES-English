"""Preserve the original palace table miss on the ordered Longsword trial."""
import re
from . import campanula_order as order, campanula_check as old, yew
from .remaster import check

u,r,h=old.u,old.r,bytes.fromhex
ROOT=u.ROOT/'palace/finish'
SHA='9700233931bf5c1306b71ccd26656d2307a2e3a8936dcbf108169b03847f7064'
SPARE=((0xed6350,0xed6367),(0xed6b28,0xed6b41),(0xed6b60,0xed6bea),(0x6a9b60,0x6a9b6d))
ORIGINAL=h('c92a2cf00ec96028f005ea5c46e1ff5c3b906a5c14816d')


def available(image):
    stock=r.rom_bytes()
    for first,end in SPARE:
        lo=first%4194304
        hi=end%4194304
        check(image[lo:hi]==stock[lo:hi],'Changed stock '+hex(first))
        if first>>16==0xed:
            check(image[lo:hi]==b'\xff'*(hi-lo),'Native data '+hex(first))
        elif len(image)>4194304:
            check(image[first:end]==stock[lo:hi],'Changed battle mirror')
    for match in re.finditer(rb'(?=(..[\xed\x6a]))',image,re.S):
        check(not any(a<=int.from_bytes(match[1],'little')<b for a,b in SPARE),
              'Existing pointer into palace extension')
    if len(image)>4194304:
        for slot,bank,end in old.m.d.a.f.event_direct.SLOT.iter_unpack(image[0x410000:0x413c00]):
            check(not any((bank<<16|slot)<b and (bank<<16)+(end or 65536)>a for a,b in SPARE),
                  'Active script in palace space')


def revision(cart):
    available(cart)
    check(r.sha(cart[0x6885fd:0x6886bb])=='389b2893613094f2921c130f8b7b6340b36621d7f82e44b4fc902f80b18aa0ac'
          and r.sha(cart[0x2a0ee0:0x2a0f80])=='26d5f4a5dde7bbbcdbae3e31f6b925612ff93a776907497524ed23690bc6e10a'
          and r.sha(cart[0x6a9b80:0x6a9baf])=='33d62dd6889104088187846befbaff3a09f9a8b1f9c3237a968842c4f53d469a'
          and cart[0x6880e8:0x6880ea]==b'\0\0','Changed palace lookup')
    # Only the previous lookup miss jumps here. Keep every instruction on
    # the same ROM speed, including the original P, A and X saves.
    width=bytearray(cart[0x2a0ee0:0x2a0f66])
    check(width[9:11]==h('d07b') and width[128:130]==h('d015'),'Width branches')
    width[10]=(0x6b28-0x6b6b)&255
    # The former jump at EA:0F77 is too far backward for this short branch.
    width[129]=4
    width+=cart[0x2a0f77:0x2a0f7b]
    branch=bytearray(cart[0x2a0f66:0x2a0f7f])
    check(branch[13:17]==h('5c03e5d9'),'Changed normal-width continuation')
    branch[14:17]=h('5063ed')
    # On B, event byte $4A takes a full check. A matching palace request
    # keeps the prior Japanese row. Other high bytes remain eligible.
    spans=[(0x2d6350,ORIGINAL),(0x2d6b28,bytes(branch)),(0x2d6b60,bytes(width)),
           (0x68862f,h('5c606bed')),(0x6a9b60,h('d047 af1bd57e c94a0b f03e 8037')),
           (0x6a9b9f,h('c94a00 b0bc'))]
    check([(p%4194304,len(raw))for p,raw in spans if p not in (0x68862f,0x6a9b9f)]
          ==[(a%4194304,b-a)for a,b in SPARE],'Unexpected palace extension size')
    return spans


def apply(base):
    check(base[0x19e503:0x19e51a]==ORIGINAL,'Changed original continuation')
    trial=order.apply(base)
    return yew.join(trial,trial,revision(trial))


def cases(restore):
    return dict(u.cases(restore),late=(0x2874,0x154c,0xa04,5,10,0xb4a,0xfd),
                hidden=(0x2874,0x154c,0x804,5,10,0x1b4a,0xfd),
                widesword=(0x2874,0x154c,0xa04,7,10,0xb4a,0xfd),
                earlierbow=(0x2cd4,0x154c,0x604,7,10,0xb4a,0xfd),
                artlow=(0x286a,0x154c,0x804,5,10,0xb4a,0xfd),
                palaceblade=(0x308,0x154c,0x404,7,8,0xb4a,0xfd))


def assisted(root,base,trial,workers=2):
    for mode in ('initial','restore'):
        for tag,img in zip(u.SIDES,(base,trial)):
            u.m.capture(root/'probes'/mode/tag,img,cases(mode=='restore'),workers,mode=='restore')


def draws(root,images,mode):
    from . import daphne_check as d
    restore=mode=='restore'
    opts=cases(restore)
    sides=[root/'probes'/mode/side for side in u.SIDES]
    d.requests(sides,''.join(key+''.join(f' {v:X}'for v in row)+'\n'for key,row in opts.items()))
    active={'slice':0,'sliceotheractor':0,'slicesnow':0,'slicesquare':0,'hidden':0,
            'art':1,'artotheractor':1,'artsnow':1}
    clocks={}
    for key,(src,actor,origin,width,length,event,bank) in opts.items():
        paths=[path/key for path in sides]
        for path,digest in zip(paths,images):
            d.linked(path,digest)
        check((paths[0]/'before.bin').read_bytes()==(paths[1]/'before.bin').read_bytes(),'Changed input strip')
        prefix='5E696'if restore else'C238'
        left,right=[[(line.split())for line in (p/'draw.tsv').read_text().splitlines()
                     if line.split()[1].startswith(prefix)]for p in paths]
        check(len(left)==len(right)==(2 if restore or bank==0x7f else 3) and left[0]==right[0]and
              left[0][1:8]==['5E6963'if restore else'C2380F',f'{bank:02X}{src:04X}',f'{origin:04X}',
                             f'{width:04X}',f'{actor:04X}',f'{(origin-1028)//512:02X}',f'{length:02X}'],
              'Changed draw input '+key)
        deltas=[]
        for a,b in zip(left[1:],right[1:]):
            check(a[:12]+a[14:]==b[:12]+b[14:],'Register or frame mismatch '+key)
            deltas.append([int(b[i])-int(a[i])for i in (12,13)])
        if any(t!=[0,0]for t in deltas):
            clocks[key]=deltas
        if not restore and key in ('late','slicepalace','widesword','earlierbow','artlow','palaceblade'):
            check((paths[0]/'draw.tsv').read_bytes()==(paths[1]/'draw.tsv').read_bytes(),
                  'Changed palace clocks or stack '+key)
        expected=bytearray((paths[0]/'after.bin').read_bytes())
        if key in active:
            _,ptr,n,_,name,_,_=old.m.SKILLS[active[key]]
            check((src,origin,width)==(ptr,0x404+512*n,5),'Unexpected translation '+key)
            mask=old.m.cc.strips(name,176)
            for j in (0,1):
                at=48+n*1024+j*512
                expected[at:at+176]=mask[j*176:j*176+176]
        check(len(expected)==5120 and (paths[1]/'after.bin').read_bytes()==expected,'Wrong staging '+key)
    return dict(requests=len(opts),translated=len(active),clock_shifts=clocks)


TIMING={'initial':'02256a1d12501c5d34645bc7c4dce53748aa12889345b589194dbb32585c1fc5',
        'restore':'38feb785f5a765dd912f63e8b25f92ac0dff52daff1c87ae8f8da15fd6b98cdf'}


def verify(root,base,trial,tape=None,shots=None,*,previous=True,export=False):
    import json
    check(apply(base)==trial,'Different battle layer')
    if tape is None:
        tape,shots=u.parent.f.cold_inputs()
    images=(r.sha(base),r.sha(trial))
    proof={mode:draws(root,images,mode)for mode in TIMING}
    for mode,item in proof.items():
        check(r.sha(json.dumps(item,sort_keys=True).encode())==TIMING[mode],'Unexpected clocks '+mode)
    cold=old.power(root,images,tape,shots,previous)
    details={key:old.clip(root,key,images,tape,cold,export)for key in (*map(str,u.CUTS),*u.BRANCHES)}
    return dict(control=images[0],trial=images[1],journey=len(tape),changed_ram=sum(n for _,n in u.WINDOWS),
                earlier_frames=len(u.PREVIOUS)*65001 if previous else 0,draws=proof,ordinary_lists=len(u.WINDOWS),
                video=sum(v[0]for v in details.values()),changed_video=sum(v[1]for v in details.values()),
                details=details)


def render(root,report):
    text=old.render(root,report)
    return text.replace('</main>','<p>Khalid’s fourth row in the palace keeps its prior label. The six '
                        'assisted palace draws preserve the original entry, internal draw and exit clocks. '
                        'The B-button checks cover both the palace event and a separate event with the '
                        'same low byte.</p></main>')


def publish(root,base,trial,tape=None,shots=None,*,previous=True):
    import json
    report=verify(root,base,trial,tape,shots,previous=previous,export=True)
    (root/'index.html').write_text(render(root,report))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report


def palace_routes(root,trial,references,extended):
    """Validate the ten existing palace controls and the longer third position."""
    from . import oleander_routes as o
    digest=r.sha(trial)
    counts={}
    for key in ('route','fight','khalid','jasmine/khalid','jasmine/katarina',
                *('narcissus/'+k for k in o.n.CASES)):
        a,b=references/key,root/key
        check((b/'sha256.txt').read_text().strip()==digest and
              o.c.c.d.digest(a)==o.c.c.d.digest(b),'Different palace data '+key)
        if a.with_suffix('.keys').exists():
            check(a.with_suffix('.keys').read_bytes()==b.with_suffix('.keys').read_bytes(),'Changed palace input')
        counts[key]=len((b/'field.tsv').read_bytes().splitlines())
    long=root/'long'
    check((long/'sha256.txt').read_text().strip()==digest and
          long.with_suffix('.keys').read_bytes()==extended.with_suffix('.keys').read_bytes()==o.n.tape('third',120),
          'Changed third actor path')
    for key in ('field.tsv','boss.tsv','screens.z','t27617.png','w27616.bin'):
        check((extended/key).read_bytes()==(long/key).read_bytes(),'Changed long third '+key)
    counts['long']=len((long/'field.tsv').read_bytes().splitlines())
    check(counts['long']==5827,'Short palace run')
    return counts
