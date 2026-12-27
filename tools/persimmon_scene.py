"""Palace summons and the optional report on Godwin’s forces."""
from unittest.mock import patch
from . import army_next,batch,cartridge,checkpoint,field_blocks,chicory_assist as assist
from .story_images import CITRON as base
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'persimmon'
LINES={0xb70:(72987,),0x85d:(62067,)}
SUMMON='Summon Julian at once!'
ROLES=('B60','B61')


ROWS=("Baron Godwin's vassals are our foes this",
      'fine day. The enemy has 4,000 men. We also',
      'have 4,000 men. It may be a balanced fight,',
      'but I know that we will secure victory!')
SPACE=0xd6
REPORT=0x977


def report():
    check(' '.join(ROWS)==' '.join(line for page in army_next.layout()[62067] for line in page),
          'Steam report differs')
    check(len(batch.FONT)==SPACE-128,'Narrow space slot')
    result=field_blocks.Script()
    for row,text in enumerate(ROWS):
        if row==1:
            result.raw(b'\x24')
        letters=[]
        pen=0
        for char in text:
            code=SPACE if char==' ' else 128+batch.CODES[char]
            width=2 if code==SPACE else batch.WIDTHS[code-128]
            letters.append((pen,pen+width,code))
            pen+=width
        check(pen+1==(206,218,216,191)[row],'Unexpected report width')
        for left in range(0,pen+1,16):
            group=[(x,c) for x,end,c in letters if x<left+16 and end>=left]
            result.marks.append(len(result.data))
            result.raw(bytes([0x50+left-group[0][0],*(code for x,code in group)]))
            # A blank at the end of each of these two independently positioned
            # blocks restores the CPU phase at combat entry. Neither paints ink.
            if row==3 and left in (144,160):
                result.raw(b'\x80')
    return result


def changes(cart):
    orig=cart[0x3cd80c:0x3cd834]
    check(orig.hex()=='21f9e8244a007c2134ddea2c2a480003816f00172048000401112800172e480003816c0117202b40','Summons')
    script=field_blocks.Script()
    script.rows((SUMMON,),9,3)
    script.raw(orig[11:])
    check(cart[0x3c327d:0x3c32c7]==r.rom_bytes()[0x3c327d:0x3c32c7] and
          cart[0x3c327d:0x3c3286].hex()=='2f085c0aad4e022e2e','Native army menu')
    # Only the third destination changes. The first option still goes to 85C.
    changes=field_blocks.edits(cart,{0xb70:script,REPORT:report()},bank='61')
    changes.extend([(0x3c3282,b'\x4e\x02',REPORT.to_bytes(2,'big')),
                    (cartridge.FINAL_WIDTHS+len(batch.WIDTHS),b'\xff',b'\x02'),
                    (cartridge.TRIAL_MASKS+len(batch.MASKS),b'\xff'*64,bytes(64))])
    return changes


def build(cart):
    return checkpoint.compose(cart,base.SHA,changes(cart))


def folder(cart,role):
    return ROOT/r.sha(cart)[:8]/role/'trial/stock'


def capture(cart,role):
    if (folder(cart,role)/'t80700.png').exists():
        return
    lo,state,tape,_=assist.case(role,True)
    with patch.object(assist,'case',return_value=(lo,state,tape[:80700],[80200,80600])):
        assist.capture(ROOT/r.sha(cart)[:8],cart,role,'stock',True)


if __name__=='__main__':
    before=base.read()
    after=build(before)
    print(r.sha(after),flush=True)
    from . import persimmon_replay
    for cart in before,after:
        persimmon_replay.capture(cart)
        for role in ROLES:
            capture(cart,role)
