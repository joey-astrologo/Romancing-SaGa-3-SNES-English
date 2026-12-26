"""Controller route through the Archfiend Palace, including Y + direction for a jump."""
import json
from . import cumin_walk as c
from .remaster import check

r=c.r
ROOT=r.WORK/'gon-route'
ENTRY=150060


class Dash:
    def __init__(self,button):
        self.button=button

    def __eq__(self,key):
        # core_boot polls each joypad button independently.
        return key in (1,self.button)


def decode(code):
    if code==255:
        return None
    if 20<=code<=23:
        return Dash(code-16)
    check(0<=code<12,'Unexpected input')
    return code


def capture(folder,cart,tape,shots=(),*,state=None,checkpoints=(),ram=()):
    path=folder.with_suffix('.keys')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as out:
        out.write(tape)
    opts=dict(lo=int(state.stem[1:])if state else 0,state=str(state.resolve())if state else '',
              shots=sorted(set([*shots,len(tape)])),checkpoints=checkpoints,ram=ram,sha=r.sha(tape))
    c.road.g.h._capture(folder,cart,r.sha(cart),str(path.resolve()),json.dumps(opts),module='tools.gon_run')


if __name__=='__main__':
    import sys
    c.worker(*sys.argv[1:],decode=decode)


SHOTS=[151515,152648,153345,154060,154126,157430,158528,159088,159148,159479,
       159646,159826,160006,160186,160366,160681,162292,164836,165251,167943,
       168850,169030,169210]
END=169771
TAPE='4ede28c6ad333524c4fe81ed3da5bf8da827d5a83cb81373c27c3021e77be32f'


def inputs():
    from . import foxglove_run as u
    walk=('U1446 L12 U12 L12 U24 L48 U12 L12 U12 w15 L12 D12 U19 w115 D200 L16 D16 L16 D16 '
          'L32 D80 R16 D48 R167 U150 L100 D16 L16 D288 L64 U48 L16 U91 w144 U32 R16 U32 R32 U16 R48 U120 R65 ')
    battles=('w268 D4 w16 D4 w16 A4 w24 A4 w28 A4 w30 D4 w19 A4 w29 A4 w1056 '+'A3 w87 '*7+
             'A3 w157 A4 w28 A4 w48 A4 w28 A4 w1196 '+'A4 w56 '*29)
    rescue=('y60 R104 D9 R48 A4 w150 U16 R3 A4 w160 '+'A4 w176 '*4+'D38 L126 U55 x96 L64 ')
    third='D52 w235 '+'A4 w56 '*21+'U4 w20 '+'A4 w56 '*42
    leave=('D135 L80 D155 w48 D72 R102 U300 w180 R119 D140 L197 U52 L16 U94 R32 U16 R16 U16 R16 '
           'U144 R56 D14 R14 D14 R45 D178 R66 D1448 w249 A3 w177 A3 w177 A3 w558')
    tail=b''.join(bytes([255 if token[0]=='w'else 'B...UDLRAXlr........udxy'.index(token[0])])*int(token[1:])
                  for token in (walk+battles+rescue+third+leave).split())
    tape=u.inputs('walk')[1][:ENTRY]+tail
    check(len(tape)==END and r.sha(tape)==TAPE,'Different rescue inputs')
    return tape


def record(root,base,trial):
    from concurrent.futures import ThreadPoolExecutor
    tape=inputs()
    def side(key,image):
        state=root/'muse/walk'/key/f's{ENTRY}.bin'
        capture(root/'journey'/key,image,tape,SHOTS,state=state,ram=SHOTS,checkpoints=[END-1])
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(side,key,image)for key,image in [('base',base),('trial',trial)]]
        for job in jobs:
            job.result()
