"""From the Myules ferry to Zweig’s residential streets and the pub."""
from concurrent.futures import ThreadPoolExecutor
from . import zweig_streets as t,verbascum_run as u
from .remaster import check

r,c,decode=t.r,u.c,u.decode
ROOT=t.ROOT/'paired'
HUB=28440
STREET=u.voyage(5)+decode('U140 R140 w5 U228 w147')
PUB='U138 L87 U89 w170 U49 R25 U132 L105 D43 w12 U53 L24 w9 '
MOVE={'animals':'U138 L271 U1 L110 U147 R14 U12 w9','inventor':'U138 L206 U177 R37 U157 R61 U31 L47 w5',
      'village':'U102 w2','pride':'U138 L271 U164 D22 w7 R59 w6'}
ALL=('walk',*MOVE,'news','banter','back','part')


def inputs(key,en):
    check(len(STREET)==HUB,'Changed approach')
    if key=='walk':
        return STREET+bytes([255])*33,[21950,25780,27780,28060,HUB]
    if key in MOVE:
        prefix=STREET+decode(MOVE[key])
        turns=3 if key=='village'else 1
        clicks=turns if en else 1
        shots=[len(prefix)+190*(i+1)-25 for i in range(turns-clicks,turns)]
        path='A3 '+('w187 A3 '*(clicks-1))+'w'+str(187+190*(turns-clicks))+' A3 w134'
        return prefix+decode(path),shots
    start=STREET+decode(PUB+'A3 w114 ')
    check(len(start)==29493,'Unexpected arrival')
    cursor={'news':'w84 A3 ','banter':'D3 w32 D3 w46 A3 ','back':'w84 B3 ','part':'D3 w81 A3 '}[key]
    if key=='part':
        return start+decode(cursor+'w205 B3 w250'),[29474,29560,29741]
    return start+decode(cursor+'w191 A3 w188'),[29474,29560,29741]


def record(side,cart,en):
    for key in ALL:
        tape,shots=inputs(key,en)
        path=side/key
        if key=='walk':
            c.capture(path,cart,tape,shots,checkpoints=[HUB],ram=shots)
        else:
            ram=[HUB,*shots]
            if key in MOVE:
                at=len(STREET)+len(decode(MOVE[key]))
                ram.extend(range(at+14,at+45))
            c.capture(path,cart,tape,shots,state=side/'walk/s28440.bin',ram=ram)


def paired(root,control,image):
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(record,root/name,cart,en)for name,cart,en in [('base',control,False),('trial',image,True)]]
        for job in jobs:
            job.result()
