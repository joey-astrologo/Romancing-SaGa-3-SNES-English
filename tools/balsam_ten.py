"""Purslane plus the bow-safe Broadsword, aligned through Julian's attack."""
import json
from . import balsam_exact as e, balsam_check as c
from .remaster import check

r,b,u,h=e.r,e.b,e.u,e.h
ROOT=b.ROOT/'ten'
THOMAS=e.PROOF/'ten/long'
SHA='a27bd7de88b000b8855636de822ac365e15f315d005780cd6b3506e287309a49'


def edits(base):
    spans=dict(e.edits(base))
    # The bow-safe fallback added three comparisons to the Broadsword hit.
    # Move three loop iterations into straight-line code. On Snes9x this
    # removes the residual four-clock phase difference after cancellation.
    before=spans[0x689b80]
    check(len(before)==72 and before.startswith(h('da ea8000 a2ca05 cad0fd')),'Changed sword delay')
    spans[0x689b80]=h('da')+h('ea')*10+h('a2c705')+before[7:]
    check(len(spans[0x689b80])==79 and 0x689b80+79<=0x689c00,'Sword code overflow')
    return sorted(spans.items())


def apply(base):
    return b.d.yew.join(base,base,edits(base))


def record(root,base,trial):
    b.record(root,base,trial,build=apply)


def assisted(root,base,trial,workers=2):
    b.assisted(root,base,trial,workers,build=apply)
    for tag,cart in zip(('base','fresh'),(base,trial)):
        u.c.m.capture(root/'seven'/tag,cart,e.EXTRA,workers,False)


def verify(root,base,trial,*,long,earlier=False):
    return e.verify(root,base,trial,long=long,earlier=earlier,build=apply)


def publish(root,base,trial,*,long,earlier=False):
    result=e.verify(root,base,trial,long=long,earlier=earlier,export=True,build=apply)
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    (root/'index.html').write_text(render(root,result))
    return result


render=e.render


def extension(root,trial):
    reference=b.parent.FINAL/'battle/trial/cold'
    keys,shots=u.c.parent.f.cold_inputs()
    u.c.u.g.capture(root,trial,keys,[t for t in shots if t>103162],
                    state=reference/'s103162.bin',checkpoints=[153960])


def extended(root,trial):
    reference=b.parent.FINAL/'battle/trial/cold'
    keys,shots=u.c.parent.f.cold_inputs()
    check(root.with_suffix('.keys').read_bytes()==keys==reference.with_suffix('.keys').read_bytes()and
          (root/'sha256.txt').read_text().strip()==r.sha(trial)and
          (reference/'sha256.txt').read_text().strip()==b.parent.SHA,'Changed extended capture')
    lines=(root/'field.tsv').read_bytes().splitlines()
    check(len(lines)==66609 and lines==(reference/'field.tsv').read_bytes().splitlines()[103162:],
          'Extended controller mismatch')
    pics=[f't{t}.png'for t in (*shots,len(keys))if t>103162]
    for name in [*pics,'s153960.bin','w153960.bin','w169770.bin']:
        check((root/name).read_bytes()==(reference/name).read_bytes(),'Later difference '+name)
    return len(lines),len(pics)
