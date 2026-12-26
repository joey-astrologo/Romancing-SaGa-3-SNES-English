"""Robin's three calls while preserving the original D411 filter and prior exits."""
from concurrent.futures import ThreadPoolExecutor
import re
from . import marigold_robin as m, sundew as u, combat_next, verbena_robin as old
from .remaster import check

r,h=u.r,bytes.fromhex
ROOT=r.WORK/'sundew-robin'
PROBES=(*m.EXTRA,'doppel','doppelpos','doppelsize','doppelbank',
        'water','waterowner','waterpos','watersize','waterbank')
WINDOWS=((0x5ef8e0,0x5ef900,'f1f1f7ad3e4a340bc9732ade29a32147b9d69b0930bdb221c1618e8dc134ac67'),
         (0x5b53e0,0x5b5440,'3a9fea3564e476bc3cf446c7f6ba14cf9b83bb714e24bcb46811e98455c30b42'),
         (0x5b5440,0x5b55a0,'0668ad5f95416e25ffc766e5375acd2a64e2627089fc07ef86e810d3319e8517'),
         (0x5b55a0,0x5b5720,'085f6aaab21ee0e62dc89fd07287e9c23fe74e02c16bc55a35247f417fc2375c'))


def guard(image):
    m.guard(image)
    for start,end,digest in WINDOWS:
        check(r.sha(image[start:end])==digest,'Altered Water of Life or old speech gate')
    orig=r.rom_bytes()
    check(image[0x5ef8f0:0x5ef900]==image[0x1ef8f0:0x1ef900]==orig[0x1ef8f0:0x1ef900],'Unverified expansion')
    built=combat_next.art.name_entry.assemble('combat_next')
    check(image[0x5b53e0:0x5b5440]==built[0xe0:0x140] and not any(built[0x135:0x140]),'Not original code padding')
    spans=((0x5ef8f0,0x5ef900),(0x5b5431,0x5b543b))
    for ptr in (0x5ef8f0,0x5ef8fb,0x5b5431,0xea0fc5):
        check(ptr.to_bytes(3,'little')not in image,'Newly occupied speech destination')
    for ptr,pos in ((0xea0fc1,0x5b5432),(0xea0f90,0x5b53eb),(0x5b53e0,0x2a0f8c),(0x5ef900,0x2a0fc6)):
        data=ptr.to_bytes(3,'little')
        check(image.find(data)==image.rfind(data)==pos,'Additional native caller')
    for match in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x5e\x5b]))',image,re.S):
        pc=int.from_bytes(match[1],'little')
        check(not any(a<=pc<b for a,b in spans),'Potential existing long operand')
    for j in range(0x410000,0x413c00,5):
        lo=int.from_bytes(image[j:j+3],'little')
        hi=lo+int.from_bytes(image[j+3:j+5],'little')
        check(not any(lo<b and hi>a for a,b in spans),'Event overlap')


def edits(image):
    guard(image)
    # Early branch saves REP + LDA (46 master clocks) by keeping A=source.
    # A slow-bank CMP + taken BNE takes the same time. Only 2B94 goes
    # directly to the event guard, with two NOPs to balance other maps.
    changes=[(0x2a0f8a,b'\x3a'),(0x2a0fc1,h('5cfbf85e 5cf0f85e')),
             (0x5ef8f0,h('c9942b d00b eaea 5c80de5e c220 a9ce28'))]
    # Only 28CE reaches EA:0FC1 now. Water of Life and generic misses
    # use a local copy. REP clears Z so BEQ is always two cycles.
    changes.append((0x5b5431,h('c222 f000 a5aa 5c00f95e')))
    for addr,data in m.edits(image,three=True):
        if addr==0x5ef906:
            continue
        if addr==0x6db340:
            waits=list(old.WAITS)
            waits[1]+=108
            data=dict(old.chunks(waits))[addr]
        changes.append((addr,data))
    return sorted(changes)


def apply(image):
    return old.o.yew.join(image,image,edits(image))


def extra(folder,cart):
    folder.mkdir(parents=True)
    clock=old.probe.prior.k
    (folder/'start.mss').write_bytes((clock.center.CONTROL/'start.mss').read_bytes())
    for key in PROBES:
        clock.spell_menu.capture(folder/key,cart,script='sundew_robin.lua',last=11900)


SHA='65fbaebab383c8511da884187d8578673210cd545d431fe7a2a1801d591c56c9'
FINAL=ROOT/'aligned'


def record(root,base,trial):
    check(trial==apply(base),'Different Sundew overlay')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    def side(tag,cart):
        s=m.s
        folder=root/tag
        data,shots=s.q.run.k.inputs('cold',True)
        s.q.run.k.c.capture(folder/'cold',cart,data,shots,ram=sorted(set(shots)|set(s.SAMPLES)),
                            checkpoints=[s.q.run.FIRST,*s.TICKS])
        state=folder/'cold'/f's{s.q.run.FIRST}.bin'
        for key in s.CASES:
            s.q.run.capture(folder/key,cart,s.tape(key),state,ram=s.q.IDLE if key=='idle'else old.SAMPLES.get(key,()))
        for key,ticks in old.SAMPLES.items():
            s.q.run.k.c.capture(folder/'cpu'/key,cart,s.tape(key),state=state,checkpoints=ticks)
        old.probe.capture(folder/'draws',cart)
        extra(folder/'extra',cart)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,cart)for tag,cart in [('control',base),('trial',trial)]]
        jobs.append(pool.submit(m.palace,root/'palace',trial))
        for job in jobs:
            job.result()

# Sample around each former first mismatch, after the attack and on a
# later turn. The checkpoint comes from the shared controller route.
PHASES={'second':(66743,66744,66745,66746,66756,66830,67056,67640,67981),
        'before':(67652,67653,67654,67655,67666,67739,68009,68437,69161),
        'after':(68792,68793,68794,68795,68806,68879,69253,69577,70301)}


def positions(root,base,trial):
    j=m.n.j
    check(apply(base)==trial,'Different palace overlay')
    for name,ticks in PHASES.items():
        data=m.n.tape(name,45)
        args=dict(lo=j.START['khalid'],state=str(j.STATE/'khalid/cpu65344.bin'),
                  shots=[len(data)],ram=ticks,checkpoints=ticks,sha=r.sha(data))
        for tag,cart in [('control',base),('trial',trial)]:
            folder=root/tag/name
            path=folder.with_suffix('.keys')
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb')as handle:
                handle.write(data)
            j.p.t.walk.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),j.json.dumps(args),module='tools.jasmine_run')
