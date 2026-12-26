"""Controller routes and isolated timing cases on Verbena."""
from concurrent.futures import ThreadPoolExecutor
from . import verbena_speed as v,pansy_run as q
from .remaster import check

ROOT=v.ROOT/'title'
CONTROL=v.verbena.FINAL/'battle/trial'
CASES=(*q.CASES,'feint','matador','pierce')
SAMPLES=(53109,53111,53113,53114,53115,53132,53150,53200,53479,53480,54166,54202,54208)
TICKS=(53111,53115,53116,53117,53132,53150,53200,53480,54166,54202,54208)


def tape(case):
    if case in q.CASES:
        return q.schedule(case)
    count=('feint','matador','pierce').index(case)+1
    route=q.schedule('rush')
    return route[:50472]+((b'\x05'*4+b'\xff'*24)*count+(b'\x08'*3+b'\xff'*9)*400)[:len(route)-50472]


def inputs():
    rows=[v.ROW]
    for j,value in [(3,0x154c),(3,0x153d),(4,0x107),(5,11),(6,0x1b3c),(7,8)]:
        row=list(v.ROW)
        row[j]=value
        rows.append(tuple(row))
    rows.extend((0,addr,0xfd,actor,0x105,0,0xb3c,10)for addr,actor in (
        (0x2b62,0x154c),(0x2b62,0x155b),(0x2b94,0x155b),(0x2ba8,0x155b),
        (0x29fa,0x155b),(0x2874,0x153d),(0x2950,0x155b),(0x2dc4,0x153d),(0x32f6,0x1597),(0x379c,0x1597)))
    return tuple(rows)


def record(root,base,trial,*,side_cases=CASES,probes=True):
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    data,shots=q.run.k.inputs('cold',True)
    def side(tag,cart):
        path=root/tag
        q.run.k.c.capture(path/'cold',cart,data,shots,ram=sorted(set(shots)|set(SAMPLES)),
                        checkpoints=[q.run.FIRST,*TICKS])
        state=path/'cold'/f's{q.run.FIRST}.bin'
        for case in side_cases:
            q.run.capture(path/case,cart,tape(case),state,ram=q.IDLE if case=='idle' else ())
        if probes:
            v.draw.capture(path/'draws',cart,inputs())
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,tag,cart)for tag,cart in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


if __name__=='__main__':
    base=v.verbena.read()
    trial=v.apply(base)
    check(v.r.sha(trial)==v.SHA,'Unexpected trial')
    record(ROOT,base,trial)
