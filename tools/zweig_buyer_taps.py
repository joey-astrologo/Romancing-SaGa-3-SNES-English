"""Single-tick A, B and arrow checks at the first and second offers."""
import json
from concurrent.futures import ThreadPoolExecutor
from . import zweig_buyer_run as u, anemone_check as field
from .remaster import check
r=u.r
TESTS=('sell','cancel','down','repeat')


def inputs(key,delay):
    repeat=key=='repeat'
    first=30609 if repeat else 30011
    tick=first+delay
    tape=u.inputs('once'if repeat else 'sale')[0][:tick]+bytes([255])*151
    pad=5 if key=='down'else 0 if key=='cancel'else 8
    tape=tape[:tick]+bytes([pad])+tape[tick+1:]
    return tape,tick


def record(root,control,image,delays):
    def side(path,cart):
        for key in TESTS:
            for delay in delays:
                tape,tick=inputs(key,delay)
                p=path/f'{key}-{delay}'
                with p.with_suffix('.keys').open('xb')as out:
                    out.write(tape)
                state=path/'walk'/f's{u.DOOR}.bin'
                opts=dict(lo=u.DOOR,state=str(state.resolve()),shots=[tick,len(tape)],ram=[tick],
                          checkpoints=[],sha=r.sha(tape),key='sale')
                u.c.road.g.h._capture(p,cart,r.sha(cart),str(p.with_suffix('.keys').resolve()),json.dumps(opts),
                                      module='tools.zweig_buyer_run')
    with ThreadPoolExecutor(2)as pool:
        tasks=[pool.submit(side,root/s,c)for s,c in [('base',control),('trial',image)]]
        for job in tasks:
            job.result()


DELAYS=(*range(-6,6),65)


def red(file):
    from PIL import Image
    with Image.open(file)as im:
        return sum(v[0]==255 and abs(v[1]-v[2])<=3 and v[1]!=255 for v in im.convert('RGB').getdata())


def verify(root,control,trial):
    count=0
    for key in TESTS:
        for delay in DELAYS:
            tape,tick=inputs(key,delay)
            for side,digest in [('base',control),('trial',trial)]:
                folder=root/side/f'{key}-{delay}'
                rows=field.kc.read(folder,digest,tape,[tick],u.DOOR)
                ref=root/side/('once'if key=='repeat'else 'sale')
                before=(ref/'field.tsv').read_text().splitlines()
                check(all(row[:-1]==old.split()[:-1] for row,old in zip(rows[:tick-u.DOOR],before)),
                      'Different lead-in to single tap')
                selected,ask=(81,76)if side=='base'else(146,401)
                first=2 if side=='trial'else -4 if key=='repeat'else -3
                visible=delay>=first
                check(red(folder/f't{tick}.png')==(selected if visible else 0),'Wrong menu onset')
                accepted=delay>=first+int(key in ('sell','repeat'))
                closed=accepted and key!='down'
                amount=(300 if key=='repeat'else 200)if closed and key!='cancel'else 0
                want=0 if closed else ask if key=='down'and accepted else selected
                check(rows[-1][7]==str(int(not closed))and int(rows[-1][11])==1600+amount
                      and red(folder/f't{len(tape)}.png')==want,'Wrong single tap result')
            count+=1
    return dict(pairs=count,first=[30008,30013],repeat=[30605,30611],accept_after_highlight=1)
