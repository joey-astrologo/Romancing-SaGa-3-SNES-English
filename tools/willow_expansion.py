"""Direct event table for the entire relocated E1 pool in the ExHiROM experiment."""
from . import directory_trial, event_bank, event_direct, maple_expansion, regression as r, selector, selector_probe
from .remaster import check


def relocate(trial,expected):
    image,spans,moving=event_bank.relocate(trial,expected=expected,selected=maple_expansion.EVENTS)
    blank=bytearray(b"\xff"*8192)
    if trial[2].get("rowan_tables_parent"):
        from . import rowan_tables
        a,b=rowan_tables.ENTRY
        blank[a-0x216000:b-0x216000]=trial[1][a:b]
    check(image[0x216000:0x218000]==blank,"Incomplete E1 move")
    return event_direct.install(image,trial[4],spans,align=True),spans,moving


def capture(root,trial,expected):
    cart,_,_=relocate(trial,expected)
    event_bank.capture(root,trial,cart,direct=True,routes=maple_expansion.routes(trial))
    stress=root/"stress"
    stress.mkdir()
    rows=event_direct.stress_rows()
    directory_trial.sweep(stress,event_direct.install(cart,rows,{},align=True),rows,direct=True)


def verify(root,trial,reference,expected,version):
    cart,spans,moving=relocate(trial,expected)
    check(set(maple_expansion.routes(trial))==set(maple_expansion.LIMITS),"Missing direct lookup tests")
    result=event_bank.compare(root,trial,reference,cart,spans,moving,version=version,
                              expected=expected,limits=maple_expansion.LIMITS)
    folder=root/"stress/selector"
    rows=event_direct.stress_rows()
    check((folder/"sha256.txt").read_text()==r.sha(event_direct.install(cart,rows,{},align=True)),
          "Wrong full table fixture")
    result["full"]=selector_probe.verify(trial[0],rows,(folder/"lookups.tsv").read_text())
    check(result["full"]["hits"]==selector.COUNT and result["full"]["max_probes"]==
          result["selector"]["max_probes"]==1,"Expected exactly one lookup per slot")
    return result
