"""One cold ferry journey and four controller-only visits in the Rzhyev house."""
from concurrent.futures import ThreadPoolExecutor

from . import foxglove_ryblov_run as town, foxglove_family as t
from .remaster import check

r, c, decode = t.r, town.c, town.decode
ROOT = t.ROOT / 'paired'
SHA = '07525bb2d587d0ac1b8b42174f70224d518af7ed044121dd1e3c0474c07c2643'
WALK = town.WALK[:28393] + decode(
    'D85 R176 D55 R86 U69 w192 R47 U54 w165 '
    'U43 R63 U57 w160 D32 R129 U97 w7 A3 w154 L87 U41 w179 L28 D58 R195 U4 w30')
STOPS = (29322, 30544, 30689)
MOVES = {
    '709': (29322, 'U27 R179 U81 A3 U99 A3 w96 D17 R11 w5 A3 w144 R6'),
    '70A': (30689, 'D28'),
    '70B': (30689, 'R47 D33'),
    '70C': (30544, 'D8 L10'),
}
ALL = ('walk', *MOVES)
READ = 218


def inputs(key, en):
    check(key in ALL and len(WALK) == 30689, 'Unexpected Rzhyev visit')
    if key == 'walk':
        return 0, WALK+bytes([255])*31, [21950, 25200, 27780, 28393, 29322, 30374, 30544, 30689]
    lo, move = MOVES[key]
    approach = WALK[:lo] + decode(move)
    start = len(approach)
    pages = len(t.PAGES[t.LINES[int(key, 16)]])
    reading = pages if en else 1
    turns = [start + i*READ for i in range(reading)] + [start + pages*READ]
    tape = bytearray(approach + bytes([255])*(turns[-1]+152-start))
    for tick in turns:
        tape[tick:tick+3] = bytes([8])*3
    return lo, bytes(tape), [tick-36 for tick in turns[1:]]


def record(root, cart, en, key):
    folder = root / ('trial' if en else 'base')
    lo, tape, shots = inputs(key, en)
    c.capture(folder / key, cart, tape, shots,
              state=folder / 'walk' / f's{lo}.bin' if lo else None,
              checkpoints=STOPS if not lo else (), ram=[lo, *shots])


def paired(root, control, trial, keys=ALL):
    def side(en):
        for key in keys:
            record(root, trial if en else control, en, key)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(side, (False, True)))
