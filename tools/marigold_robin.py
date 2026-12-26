"""Trial on Marigold with the original fast mask available for strict timing."""
from concurrent.futures import ThreadPoolExecutor
from . import marigold as m, verbena_robin as previous, verbena_speed_run as s, narcissus_run as n
from .remaster import check

r,h=previous.r,previous.h
ROOT=r.WORK/'marigold-robin'
AREA=((0x5ede70,0x5ede8f,'65cc8dbf00639e7be5e07747a5a72da6dabf89756024ca272b9ab7ecfdcab3d9'),
      (0x5ede91,0x5ede95,'df3f619804a92fdb4057192dc43dd748ea778adc52bc498ce80524c014b81119'))
THREE='e0bc80320f114bada8afd88d0abf489bd9840db6594a69a2330fa0e9224cf0b2'
EXTRA=('cross','crosser','palace','other','split','tomahawk','blunt','brusque','old')


def guard(image):
    previous.guard(image)
    original=r.rom_bytes()
    for a,b,digest in AREA:
        lo,hi=a-0x400000,b-0x400000
        check(r.sha(image[a:b])==digest and image[a:b]==image[lo:hi]==original[lo:hi],'Changed mirror')
        for addr in range(a,b):
            check(addr.to_bytes(3,'little')not in image,'Existing reference')
        for pos in range(0x410000,0x413c00,5):
            first=int.from_bytes(image[pos:pos+3],'little')
            last=first+int.from_bytes(image[pos+3:pos+5],'little')
            check(first>=b or last<=a,'Event collision')
    check(r.sha(image[0x19e546:0x19e580])=='6ff31aaf68b12cad6e04d3fe614a15889576034fae683962d9c83aaf84ec4e67',
          'Changed 287E reader')


def edits(image,*,three=False):
    guard(image)
    # 5E:DE7B sees A16 = source word. Cross Slash must re-enter the original
    # compare. Otherwise skip that failed compare and redundant REP #$20 on
    # other maps. D9:E57A restores the saved accumulator and flags.
    edits=[(0x5ede70,h('209ef9 5c90b26d')),(0x5edea9,h('d1')),
           (0x5ede7b,h('c97e28 f07f af1bd57e c93c0b d008 a5aa 5c10b26d')),
           (0x5ede91,h('5c7ae5d9'))]
    for pc,data in previous.chunks(tuple(x-160 for x in previous.WAITS)):
        if pc in (0x5ede80,0x5edea9):
            continue
        if not three and pc in (0x5ef906,0x6db340,0x6db680):
            continue
        if pc==0x6db210:
            check(data.count(h('5c84de5e'))==1,'Changed speech continuation')
            data=data.replace(h('5c84de5e'),h('5c70de5e'))
            if not three:
                # #2B94 cannot enter this gate under mask D411. Also
                # disable its match explicitly, before the width dispatch.
                check(data[5:10]==h('c9942b f005'),'Unexpected optional test')
                data=data[:5]+h('c9942b f047')+data[10:]
        edits.append((pc,data))
    return sorted(edits)


def apply(image,*,three=False):
    return previous.o.yew.join(image,image,edits(image,three=three))


def extra(folder,cart):
    folder.mkdir(parents=True)
    clock=previous.probe.prior.k
    (folder/'start.mss').write_bytes((clock.center.CONTROL/'start.mss').read_bytes())
    for key in EXTRA:
        clock.spell_menu.capture(folder/key,cart,script='marigold_robin.lua',last=11900)


def palace(root,cart):
    for key in n.CASES:
        n.capture(root/key,cart,key,45)


def record(root,base,trial,*,three=False):
    check(trial==apply(base,three=three),'Different Robin cart')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    def side(tag,cart):
        folder=root/tag
        data,shots=s.q.run.k.inputs('cold',True)
        s.q.run.k.c.capture(folder/'cold',cart,data,shots,ram=sorted(set(shots)|set(s.SAMPLES)),
                            checkpoints=[s.q.run.FIRST,*s.TICKS])
        state=folder/'cold'/f's{s.q.run.FIRST}.bin'
        for key in s.CASES:
            s.q.run.capture(folder/key,cart,s.tape(key),state,ram=s.q.IDLE if key=='idle'else previous.SAMPLES.get(key,()))
        for key,ticks in previous.SAMPLES.items():
            s.q.run.k.c.capture(folder/'cpu'/key,cart,s.tape(key),state=state,checkpoints=ticks)
        previous.probe.capture(folder/'draws',cart)
        extra(folder/'extra',cart)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,cart)for tag,cart in [('control',base),('trial',trial)]]
        jobs.append(pool.submit(palace,root/'palace',trial))
        for job in jobs:
            job.result()

SHA='2f53a43b36e99005453f87ef704384deaed089427068e0c1923745b5d4d08987'
FINAL=ROOT/'strict'
