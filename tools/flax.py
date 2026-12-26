"""Combine the three Pidona studies and the new reader over Lavatera."""
from . import lavatera as l, firefly as f, foxglove_craft as craft, foxglove_town as town
from .remaster import check

n,a,p,r,c=l.n,l.a,l.p,l.r,f.c
ROOT=r.WORK/'flax'


def layers():
    b=n.read()
    residents=town.event(l.visit.build(b))
    story=f.event(b)
    workshop=craft.event(craft.parent())
    return residents,story,workshop


def build():
    base=l.read()
    residents,story,workshop=layers()
    n.a.p.validate_layer(base,residents)
    source=n.read()
    edits=c.edits(source,story['marks']+workshop['marks'])
    for part in (story,workshop):
        for pc,chunk in part['edits']:
            if pc in (c.LOW,c.HIGH,c.CODE)or c.HOOK<=pc<c.HOOK+256:
                continue
            if c.HIGH<=pc<c.HIGH+4096:
                check(dict(edits)[c.HIGH][pc-c.HIGH:pc-c.HIGH+len(chunk)]==chunk,'Wrong upper bitmap')
                continue
            edits.append((pc,chunk))
    trial=c.q.yew.join(base,source,edits+residents['edits'])
    for part in (residents,story,workshop):
        for pc,chunk in part['edits']:
            if pc!=c.HIGH:
                check(trial[pc:pc+len(chunk)]==chunk,'Missing combined bytes')
    return trial


def fields():
    return [*l.fields(),*layers()]


SHA='644a4cda319c0ac49bb24b473ed5604631b62dcd6dc7974a3ffe61a55d0199b5'
IPS='44100d6375cecaacd4f668cb6d21d5406ea14178a97de77a5f1cc6536cf46f61'
FINAL=ROOT/SHA[:8]


def read():
    cart=(FINAL/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Flax')
    return cart


def story():
    from . import firefly_run as v, foxglove_town_run as t, foxglove_craft_run as w
    cart=read()
    for path,run in [('thomas',v),('town',t),('workshop',w)]:
        run.paired(FINAL/path,l.read(),cart)


def visitors():
    from . import foxglove_follow_run as h, taftan_square_probe as guards
    cart=read()
    guards.extra(FINAL/'guards',cart)
    h.paired(FINAL/'visitors',l.read(),cart,h.ALL[1:])


def record():
    j=p.h.j
    t=read()
    j.fight.fight(FINAL/'outpost',t)
    print(j.fight.verify(FINAL/'outpost',t),flush=True)
    p.h.c.record_checks(FINAL,t)


def replay():
    from . import quince_run
    j=p.h.j
    cart=read()
    quince_run.probe(FINAL/"cosmos",cart,fixture="cosmos.lua")
    p.a.primula_probe.record(FINAL,cart,p.a.s.event(p.a.s.parent()))
    j.s.v.prev.prev.routes.capture(FINAL/'routes',cart,2)
    j.s.v.repair.a.record(FINAL/'repair',cart)
    p.h.door.run.capture_all(FINAL/'shadow',cart)


def cold_inputs():
    from . import firefly_run as audience, gon_run as gon
    first,shots=audience.inputs(True)
    # Adjust the return walk after the roamer approaches 34 frames later.
    tape=bytearray(first[:gon.ENTRY]+gon.inputs()[gon.ENTRY:])
    moves=('w305 D72 R102 U300 R119 D140 L197 U52 L16 U94 R32 U16 R16 U16 R16 '
           'U144 D125 R46 D105 R70 D1522 w139')
    exit_path=b''.join(bytes([255 if m[0]=='w'else 'B...UDLR'.index(m[0])])*int(m[1:])for m in moves.split())
    check(len(exit_path)==168850-165206,'Wrong gate arrival')
    tape[165206:168850]=exit_path
    return bytes(tape),sorted(shots+[t if t!=158528 else 156125 for t in gon.SHOTS])


def cold():
    from . import gon_run as gon
    tape,shots=cold_inputs()
    gon.capture(FINAL/'return',read(),tape,shots,checkpoints=[gon.ENTRY,gon.END-1],ram=shots)


def cross():
    from concurrent.futures import ThreadPoolExecutor
    from . import gon_run as gon
    tape,shots=cold_inputs()
    def replay(tag,cart,data,samples,folder):
        gon.capture(FINAL/tag,cart,data,samples,state=folder/f's{gon.ENTRY}.bin',ram=samples)
    with ThreadPoolExecutor(2)as pool:
        original=pool.submit(replay,'original',read(),gon.inputs(),gon.SHOTS,n.FINAL/'muse/walk/trial')
        control=pool.submit(replay,'control',l.read(),tape,[k for k in shots if k>gon.ENTRY],FINAL/'return')
        original.result()
        control.result()
