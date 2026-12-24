"""Build compact MP independently of the next expanded dialogue."""
from dataclasses import replace

from . import digits_juniper, juniper_columns, profile_guard, regression as r, roster
from . import rowan_audit, rowan_build, rowan_columns, rowan_expansion, sprite_streams
from .remaster import check


def build(parent=None):
    parent=parent or rowan_build.build()
    packed=juniper_columns.build(parent)
    trial=roster.combine(packed,digits_juniper.edits(packed[1]),lineage="juniper_mp_parent",
                         replacements=digits_juniper.REPLACEMENTS)
    check(digits_juniper.control(packed,trial)==packed[1],"Cannot undo isolated MP change")
    check(rowan_columns.decode(trial[1])[0]==rowan_columns.decode(parent[1])[0] and
          parent[3:]==trial[3:],"MP update altered scripts or skill records")
    rowan_audit.audit(trial[1])
    profile_guard.sources(trial[1])
    sprite_streams.audit(trial[0],trial[1])
    return trial


def expand(parent,trial):
    baseline,old_spans,old_bits=rowan_expansion.relocate(parent)
    layout=replace(rowan_expansion.layout_for(parent),parent=trial[2]["sha256"])
    image,spans,bits=rowan_expansion.exp.relocate(trial,layout=layout)
    check(spans==old_spans and bits==old_bits,"Changed event migration")
    # MP and the repacked columns should change exactly the same bits on
    # both copies. ExHiROM owns the direct directory and two checksums.
    expected=bytearray(baseline)
    for span in trial[2]["spans"]:
        pos=int(span["offset"],16)
        if pos==0xffdc:
            continue
        end=pos+span["size"]
        if parent[1][pos:end]==trial[1][pos:end]:
            continue
        for bank in (0,0x400000):
            check(expected[pos+bank:end+bank]==parent[1][pos:end],"MP conflicts with expansion")
            expected[pos+bank:end+bank]=trial[1][pos:end]
    for pos in (0xffdc,0x40ffdc):
        expected[pos:pos+4]=image[pos:pos+4]
    check(expected==image,"Unexpected expanded MP layout")
    return image
