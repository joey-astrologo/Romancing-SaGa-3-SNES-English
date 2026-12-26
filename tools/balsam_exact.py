"""Exact seven-cell misses for Thomas's bow and the other prior callers."""
from . import balsam_rail as b, balsam_run as u
from .remaster import check

r,h=b.r,b.h
ROOT=b.ROOT/'exact-bow'
AREAS=((0xed7048,120),*b.AREAS[1:])


def edits(base):
    # Reuse the proven layout and the two transfers. Dispatch now tests
    # the three older exact matches before it considers the Broadsword.
    spans=dict(b.aligned_edits(base))
    del spans[0x2d7180]
    b.free(base,areas=AREAS)
    seq=h('a5aa c90803 f01f c9ce28 d008 2480 2480 5c010fea '
          'c9722f f015 c9c802 f01a 2480 2480 5c00de5b '
          '2480 2480 5c220fea '
          '2480 2480 8000 5ca0655b 5c709b68')
    spans[0x2d7048]=bytes([0xd0,len(seq)])+seq+base[0x2a0f66:0x2a0f7f]
    spans[0x68c2a8]=h('5c4870ed')
    # The three comparisons add 96 clocks. Remove two loop iterations
    # and replace the four leading no-ops by one no-op and one branch.
    spans[0x689b80]=spans[0x689b80].replace(h('eaeaeaea a2cc05'),h('ea8000 a2ca05'))
    return sorted(spans.items())


def apply(base):
    return b.d.yew.join(base,base,edits(base))


SHA='a7b4ae887fbf22cd200735799a572a6caad0186dafa8435aad7e41171ebdab80'
PROOF=b.ROOT/'thomas'
THOMAS=PROOF/'fix/long'
SEVEN=PROOF/'seven'
EXTRA={key:(ptr,0x153d,origin,7,8,0xb44,0xfd)
       for key,ptr,origin in (('bow',0x498,0x404),('sword',0x2d0,0x404),('blade',0x308,0x404),
                              ('other',0x308,0x604),('wide',0x28ce,0x604),('magic',0x2f72,0x404),
                              ('broad',0x2c8,0x404))}


def record(root,base,trial):
    b.record(root,base,trial,build=apply)


def extra(root,base,trial,workers=2):
    check(apply(base)==trial,'Changed comparison pair')
    for tag,cart in zip(('base','fresh'),(base,trial)):
        u.c.m.capture(root/tag,cart,EXTRA,workers,False)


def assisted(root,base,trial,workers=2):
    b.assisted(root,base,trial,workers=workers,build=apply)
    extra(root/'seven',base,trial,workers)


def journey(path,trial):
    from . import cumin_walk as w
    tape=(b.parent.FINAL/'repair/long.keys').read_bytes()
    w.capture(path,trial,tape,[114405,121858,123432],ram=[123494,125650,137414])


def thomas(path,trial):
    reference=b.parent.FINAL/'repair/long'
    check((path/'sha256.txt').read_text().strip()==r.sha(trial)and
          (reference/'sha256.txt').read_text().strip()==b.parent.SHA,'Wrong Thomas control')
    check(path.with_suffix('.keys').read_bytes()==reference.with_suffix('.keys').read_bytes() and
          len(path.with_suffix('.keys').read_bytes())==137415,'Changed Thomas buttons')
    for name in ('field.tsv','core.json','t114405.png','t121858.png','t123432.png','t137415.png',
                 'w123494.bin','w125650.bin','w137414.bin'):
        check((path/name).read_bytes()==(reference/name).read_bytes(),'Different Thomas '+name)
    data=(path/'field.tsv').read_bytes().splitlines()
    check(len(data)==137415 and data[56296].split()[:3]==[b'56296',b'B44',b'2A3'],'Wrong Thomas route')
    return len(data)


def seven(root,images):
    from . import daphne_check as probe
    sides=[root/key for key in ('base','fresh')]
    probe.requests(sides,''.join(key+''.join(f' {v:X}'for v in row)+'\n'for key,row in EXTRA.items()))
    for key,(src,actor,origin,width,length,event,bank)in EXTRA.items():
        paths=[side/key for side in sides]
        for p,digest in zip(paths,images):
            probe.linked(p,digest)
        left,right=[(path/'draw.tsv').read_text().splitlines()for path in paths]
        check(left[0]==right[0]and left[0].split()[1:8]==['C2380F',f'{bank:02X}{src:04X}',f'{origin:04X}',
              f'{width:04X}',f'{actor:04X}',f'{(origin-1028)//512:02X}',f'{length:02X}'],'Wrong request '+key)
        pcs=['C2380F']+([]if key=='wide'else ['FEAADA'])+['C23813','C23817']
        check([line.split()[1]for line in left]==pcs,'Wrong draw checkpoints '+key)
        check((paths[0]/'before.bin').read_bytes()==(paths[1]/'before.bin').read_bytes(),'Changed preparation')
        result=bytearray((paths[0]/'after.bin').read_bytes())
        if key=='broad':
            mask=b.d.battle_cedar.panel('Broadsword')
            result[48:272],result[560:784]=mask[:224],mask[224:]
            check(len(right)==4,'Missing Broadsword draw')
            for i,ticks in enumerate((6,-2),2):
                a,z=left[i].split(),right[i].split()
                check(a[:12]+a[13:]==z[:12]+z[13:]and int(z[12])-int(a[12])==ticks,
                      'Wrong active return')
        else:
            check(left==right,'Changed seven-cell draw '+key)
        check(len(result)==5120 and (paths[1]/'after.bin').read_bytes()==result,'Wrong panel '+key)
    return dict(requests=len(EXTRA),translated=1,exact_prior=6)


def verify(root,base,trial,*,long,earlier=False,seven_root=None,export=False,build=apply):
    from . import balsam_check as c
    check(build(base)==trial and (root/'test.sfc').read_bytes()==trial,'Wrong exact overlay')
    images=[r.sha(base),r.sha(trial)]
    frames=thomas(long,trial)
    approach=c.walk(root,images)
    branches={key:c.clip(root,key,images,approach,export)for key in u.KEYS}
    probes={mode:c.draws(root,images,mode)for mode in ('initial','restore')}
    check(probes['initial']['clock_shifts']=={k:[6,-2]for k in c.ACTIVE}and
          probes['restore']['clock_shifts']==c.TIMING['restore'],'Unexpected clock changes')
    probes['seven']=seven(seven_root or root/'seven',images)
    return dict(control=images[0],trial=images[1],thomas=frames,approach=u.CUT-u.visit.u.START,
                branches=branches,video=sum(v['frames']for v in branches.values()),
                changed=sum(v['changed']for v in branches.values()),probes=probes,
                prior=c.palace(root,trial)if earlier else {})


def render(root,report):
    from . import balsam_check as c
    detail=f"""<h2>Thomas’s seven-cell bow panel</h2>
<p>All {report['thomas']:,} controller frames match Purslane, including the bow draw
that previously changed the outcome. All six assisted checks for the previous weapons
and other seven-cell titles retain identical timing at each probe.</p>"""
    return c.render(root,report).replace('<p><a href="results.json">',detail+'<p><a href="results.json">')


def publish(root,base,trial,*,long,earlier=False,seven_root=None):
    import json
    report=verify(root,base,trial,long=long,earlier=earlier,seven_root=seven_root,export=True)
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    (root/'index.html').write_text(render(root,report))
    return report


def diagnostic():
    """Reproduce the discarded a7b4ae88 candidate, including the CPU drift."""
    from . import balsam_check as c
    parent=b.parent.read()
    trial=apply(parent)
    check(r.sha(trial)==SHA and (ROOT/'test.sfc').read_bytes()==trial,'Changed diagnostic')
    images=[b.parent.SHA,SHA]
    result=dict(thomas=thomas(THOMAS,trial),seven=seven(SEVEN,images))
    for key,count in [('steady',571),('quick',207),('strike',318)]:
        paths=c.j.pair(ROOT,key)
        c.q.h.linked(paths,images,u.buttons(key))
        for side,path in zip(u.SIDES,paths):
            check((path/'screens.z').read_bytes()==(b.ALIGNED/side/key/'screens.z').read_bytes(),
                  'Changed diagnostic video')
        a,z=[(path/'field.tsv').read_bytes().splitlines()for path in paths]
        check(len(a)==len(z)==len(u.buttons(key))-u.START and
              all(x.split()[:13]+x.split()[14:]==y.split()[:13]+y.split()[14:]for x,y in zip(a,z))
              and sum(x!=y for x,y in zip(a,z))==count,'Changed diagnostic outcome')
        for t in (145775,145789,145800):
            old,new=[(p/f's{t}.bin').read_bytes()[:119]for p in paths]
            check(old[:47]+old[48:]==new[:47]+new[48:]and new[47]-old[47]==4,'Missing CPU counterexample')
        result[key]=count
    return result
