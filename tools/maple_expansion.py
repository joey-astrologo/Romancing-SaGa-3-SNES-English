"""Test moving the entire E1:6000 script pool into the extended cartridge."""
from . import event_bank, maple_build
from .remaster import check

EVENTS = (0x84C,0x847,0x510,0x40D,0x4C0,0x424,0x631,0x4DD,
          0xAF3,0x097,0x5C5,0x4BA,0x4E6,0x4E3,0x4B3,0x8F2)


def relocate(trial):
    image,spans,moving = event_bank.relocate(trial,expected=maple_build.MAPLE,selected=EVENTS)
    check(image[0x216000:0x218000]==b"\xff"*8192,"Incomplete E1 evacuation")
    return image,spans,moving


def routes(trial):
    keys = {f"{n:03X}" for n in EVENTS}
    result = tuple(key for key,_ in event_bank.mc.routes(trial[2]) if key[-3:] in keys)
    check(len(result)==len(EVENTS),"Missing E1 route")
    return result


def capture(root,trial):
    cart,_,_=relocate(trial)
    event_bank.capture(root,trial,cart,direct=False,routes=routes(trial))


LIMITS = {
    "deep84C":(18500,58), "passages847":(12774,21), "follow510":(13854,22),
    "extra40D":(12100,17), "passages4C0":(10074,9), "passages424":(8274,2),
    "deep631":(9500,9), "passages4DD":(9174,3), "extraAF3":(9720,5),
    "passages097":(8634,4), "extra5C5":(9700,7), "extra4BA":(11300,2),
    "extra4E6":(11300,3), "extra4E3":(8530,4), "extra4B3":(11300,14), "extra8F2":(11300,4)
}


def verify(root,trial,reference):
    check(set(routes(trial))==set(LIMITS),"Wrong E1 trials")
    return event_bank.compare(root,trial,reference,*relocate(trial),version="maple",
                              expected=maple_build.MAPLE,limits=LIMITS)
