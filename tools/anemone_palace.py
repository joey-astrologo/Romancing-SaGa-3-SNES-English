"""Walk from Old Town to the Archfiend Palace gates, with an assisted return."""
from . import anemone_run as u,pidona_dream_run as d
from .remaster import check
r,c=u.r,u.c
ENTRY=140762
ROOT=u.ROOT/'gate'


def approach():
    _,tape,_=d.inputs('palace',True)
    return tape[:139909]+b'\xff'*20+b'\x06'*100+b'\x04'*733


def walk(root,cart,side):
    tape=approach()
    check(len(tape)==ENTRY,'Changed palace entrance')
    shots=[137415,139395,139929,140029,140329,140482,140667,ENTRY]
    c.capture(root/'palace'/side,cart,tape+b'\xff'*31,shots,checkpoints=[139395,ENTRY],ram=shots)


def leave(root,cart,side,step,prior=None):
    path=(prior or root)/'palace'/side
    state=path/f's{ENTRY}.bin'
    data=state.read_bytes()
    ram=(path/f'w{ENTRY}.bin').read_bytes()
    check(data.count(ram)==1 and ram[0xf4c5]==0x44,'Unexpected palace state')
    folder=root/f'exit{step}'/side
    if step!=4:
        target=folder.parent/(side+'-state')/state.name
        target.parent.mkdir(parents=True)
        off=data.index(ram)+0xf4c5
        target.write_bytes(data[:off]+bytes([0x40+step])+data[off+1:])
        state=target
    tape,shots=inputs(step,side)
    c.capture(folder,cart,tape,shots,state=state,ram=shots)


def inputs(step,side):
    tape=bytearray(approach()+b'\x05'*180+b'\xff'*1258)
    shots=[140873,141170]if step==7 else[140873]
    if step==7:
        for tick in ([141190,141370,141550]if side=='trial'else [141550]):
            tape[tick:tick+3]=b'\x08'*3
        if side=='trial':
            shots.extend([141350,141530])
        shots.append(141600)
    if step==6:
        shots.append(141170)
        tape[141190:141193]=b'\x08'*3
    return bytes(tape),shots
