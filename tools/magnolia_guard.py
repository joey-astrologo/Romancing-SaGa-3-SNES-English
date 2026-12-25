"""Retain the hidden accumulator byte for item labels outside the low FD spell table."""
from . import magnolia as m
from .remaster import check

r=m.r
ROOT=m.ROOT/'guard'


def guard(image):
    check(r.sha(image)==m.SHA and image[0x5bda80:0x5bda9a]==bytes.fromhex(
        'c90a d010 c220 a5aa 20bcda e220 9005 68 20f4da 6b 68 6b 00000000'),
        'Wrong command width reader')
    # A is 8-bit here. The stock maximum scan preserves its hidden upper
    # byte for long item names. Test the high pointer bit before REP.
    code=bytes.fromhex('c90a d014 24ab 3010 c220 a5aa 20bcda e220 9005 68 20f4da 6b 68 6b')
    return m.s.h.join(image,image,[(0x5bda80,code)])


SHA='a838073c87487791c2a15cb1196d213277ea305bb06388adbb9142446f269e2a'


def items(root,image):
    cy=m.s.h.h.larch.yew.items.cypress
    check(r.sha(image)==SHA,'Unknown guard')
    with m.ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(cy.join.skills.creation_cedar.capture,root/name,image,index,driver=script)
              for name,index,script,_ in cy.battles()]
        for job in jobs:
            job.result()
    return cy.verify_battles(root,image,candidate=SHA)


def balanced(image):
    """Offset BIT and BMI with local jumps instead of a call and return."""
    trial=guard(image)
    old=image[0x5bdabc:0x5bdaf4]
    check(old[-4:]==bytes.fromhex('38601860') and image[0x5bdf98:0x5be000]==bytes(104),
          'Unexpected width predicate')
    # Branches that test the table and frame still converge at the SEC
    # and CLC exits. Using a BRA to skip the CLC would change the timing,
    # so replace the old branches to No with their new relative offsets.
    block=bytearray(old[:-4]+bytes.fromhex('38 4c8fda 18 4c8fda'))
    for i in (29,36,44,51):
        check(block[i-1]==0xd0 and i+1+block[i]==54,'Unknown Find branch')
        block[i]+=2
    return m.s.h.join(trial,trial,[(0x5bda8c,bytes.fromhex('4c98df')),(0x5bdf98,block)])


FINAL='60e56b16a07fab97c5a35735ae71e30f5dbec591be8ba076c067a16c081998d8'
TRIAL=m.ROOT/'bit16'


def protected(image):
    """BIT inspects the whole FD pointer without loading its high byte into B."""
    guard(image)
    check(image[0x5bda96:0x5bdaa0]==bytes(10) and image[0x5bdf98:0x5be000]==bytes(104),
          'Occupied command area')
    code=bytes.fromhex('c90a d014 c220 24aa 3010 a5aa 4c98df e220 9005 68 20f4da 6b 68 6b e220 80fa')
    start=0x5bdf98
    block=bytearray(image[0x5bdabc:0x5bdaf0])
    # Keep the spell table, actor and command-row tests. The last CMP
    # sets carry on equality. Failure returns directly to SEP and BRA,
    # regardless of the comparison flags. Neither exit uses the stack.
    for i in (29,36,44,51):
        check(block[i-1]==0xd0 and i+1+block[i]==54,'Unexpected predicate')
        block[i]+=1
    for addr in (0x5bda8f,0x5bda9a):
        block.extend(b'\x82'+((addr-start-len(block)-3)&65535).to_bytes(2,'little'))
    result=m.s.h.join(image,image,[(0x5bda80,code),(start,block)])
    check(r.sha(result)==FINAL,'Unexpected Magnolia guard')
    return result
