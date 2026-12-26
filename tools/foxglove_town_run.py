"""Walk from Myules to the pub, the mansion, and both floors of the neighboring house."""
from . import foxglove_town as town, fennel_input, pidona_order_run as order
from .remaster import check

ROOT,r,c=town.ROOT,town.r,town.prior.c
SHA='212e24b1148bffa23b6f6d3385414e30a1f668e88ea9b5b99ef8f62ca8924363'
ROOM='R304 U403 .147 U80 '
FLOOR=ROOM+'R20 U88 R115 U26 R95 .152 '
PATH={
    'west':(26300,'R54 U76 .132 U104 L34 A3 .207 A3 .105'),
    'pub':(26300,'.7 U237 .36 D520 R83 U85 .148 U55 R123 U30 L19 A3 .217 A3 .114'),
    'ryblov':(26300,ROOM+'L62 .169 A3 .133'),
    'lance':(26300,ROOM+'R20 U88 R115 L34 D54 R36 .227 A3 .192 A3 .117'),
    'ring':(26300,FLOOR+'D205 R57 U75 D50 A3 D22 .161 A3 .112'),
    'arch':(26300,FLOOR+'D56 L339 R12 D135 L143 R24 U192 L79 D145 L31 A3 .193 A3 .188 A3 .60 U26 L76 D74 R48 A3 .357 A3 .111')}
ALL=tuple(PATH)
SCREENS={
    'west':{0x541:(26890,)},'pub':{0x540:(27843,)},'ryblov':{0x53c:(27445,)},
    'lance':{0x53a:(27788,27983)},'ring':{0x53e:(28283,)},
    'arch':{0x53b:(29062,29253),0x53d:(29690,29900)}}
EXTRA=29710


def inputs(key,en):
    check(key in PATH,'Unknown talk')
    first,moves=PATH[key]
    data=bytearray(order.inputs('order',True)[1][:first])
    for t,val in fennel_input.town(town.v.nigella.read()).items():
        data[t]=255 if val is None else val
    for item in moves.split():
        data.extend(bytes([255 if item.startswith('.')else'B...UDLRA'.index(item[0])])*int(item[1:]))
    shots=[t for events in SCREENS[key].values()for t in events]
    if key=='arch':
        if en:
            data[EXTRA:EXTRA+3]=b'\x08'*3
        else:
            shots.remove(EXTRA-20)
    if key=='west':
        shots[:0]=[25040,first,26562]
        first=0
    return first,bytes(data),shots


def record(root,cart,en=True,key='west'):
    side='trial'if en else'base'
    start,tape,shots=inputs(key,en)
    state=root/'west'/side/f's{start}.bin'if start else None
    c.capture(root/key/side,cart,tape,shots,state=state,checkpoints=[]if start else[26300],ram=[*shots])


def paired(root,control,trial,keys=ALL):
    from concurrent.futures import ThreadPoolExecutor
    def side(en):
        for key in keys:
            record(root,trial if en else control,en,key)
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(side,(False,True)))
