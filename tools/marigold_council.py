"""Separate dormant crisis checks from unrelated Pidona and combat changes."""
from concurrent.futures import ThreadPoolExecutor
from . import marigold as m, hibiscus_advisors_join as menu, hibiscus_military_check as army
from . import hibiscus_policy_join as policy
from .remaster import check

v,r=m.v,m.r
ROOT=m.ROOT/'crisis-only'


def capture():
    cart=m.threats.build(v.read())
    check(r.sha(cart)==m.threats.SHA,'Different crisis control')
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(f,root,cart)for f,root in [(menu.record,ROOT),(army.capture,ROOT/'military'),
              (policy.capture,ROOT/'policy'),(v.dev.capture,ROOT/'development')]]
        for job in jobs:
            job.result()


def inputs():
    tape,shots=menu.run.plan('outpost',8,True)
    buf=bytearray(tape+b'\xff'*(152000-len(tape)))
    for t in range(138600,152000,43):
        buf[t:t+3]=b'\x08'*3
    return bytes(buf),[*shots,138479,139201,140713]


def fight(path,b):
    menu.run.capture(path,b,'outpost',*inputs())


def replay(root=m.ROOT/'play'):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(fight,root/key,b)for key,b in
              [('old',v.read()),('new',m.read()),('crisis',m.threats.build(v.read()))]]
        for job in jobs:
            job.result()


GOOD='a56cc89e81a6e3d43a6ab55820a26ba74fca1096809559f7063862956d9b4ea5'
BAD='5b7a57afa53af244a462fd0e31d6d8b624fececd050b3f7cece05db52f30541b'


def verify(path,cart):
    """Require matching full WRAM on the extended fight, including the throne return."""
    tape,shots=inputs()
    old,bad,only=[m.ROOT/'play'/k for k in ('old','new','crisis')]
    def trace(d,digest,pin):
        check((d/'sha256.txt').read_text().strip()==digest and d.with_suffix('.keys').read_bytes()==tape,
              'Wrong outpost recording '+d.name)
        data=(d/'field.tsv').read_bytes()
        check(r.sha(data)==pin,'Outpost trace changed '+d.name)
        rows=[line.split()for line in data.decode().splitlines()]
        check(len(rows)==15700 and all(int(row[0])==i and int(row[14])==tape[i]
              for i,row in enumerate(rows,136300)),'Incomplete outpost run')
        for tick in (136300,136325,136565,136625,*shots,len(tape)-1):
            ram=(d/f'w{tick}.bin').read_bytes()
            check(r.sha(ram)==rows[tick-136300][13]and len(ram)==131072,'Incorrect memory capture')
        return rows
    a=trace(old,v.SHA,GOOD)
    b=trace(bad,m.SHA,BAD)
    trace(only,m.threats.SHA,BAD)
    trace(path,r.sha(cart),GOOD)
    for t in [*shots,len(tape)]:
        def pic(d):
            return (d/f't{t}.png').read_bytes()
        check(pic(path)==pic(old) and pic(bad)==pic(only)and (pic(bad)!=pic(old))==(t in (140713,152000)),
              'Changed battle frame '+str(t))
    def end(rows):
        return next(int(row[0])for row in rows if row[1]=='962')
    first=next(int(x[0])for x,y in zip(a,b)if x[12]!=y[12])
    check((first,end(a),end(b))==(139830,142578,142045),'Wrong combat regression')
    return dict(frames=len(a),screens=len(shots)+1,first_party_difference=first,
                restored=end(a),held=end(b),sha256=r.sha(cart))
