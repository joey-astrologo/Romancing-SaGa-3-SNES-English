"""Combine the war camp, place, status and spell updates on Field."""
from . import camp_continued, field_build, places, regression as r, relocation, roster, spell_menu, status_panel
from .remaster import check

PARENT = "2c6b9b92369502b8ffd831bc6729a76d4cbac1d607b4dd4d3e086a1fbecedc25"
MODULES = (places,status_panel,spell_menu)


def build(parent=None):
    parent = parent or field_build.build()
    check(parent[2]["sha256"]==PARENT==r.sha(parent[1]),"Expected Field preview")
    camp = camp_continued.build(parent)
    chunks = [chunk for module in MODULES for chunk in module.edits(camp[1])]
    return roster.combine(camp,chunks,lineage="atlas_parent")


def control(parent,trial,module):
    check(module in MODULES,"Unknown Atlas component")
    chunks = module.edits(parent[1])
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    before = [(pos,parent[1][pos:pos+len(data)]) for pos,data in chunks]
    image = relocation.apply(trial[1],before,end)[0]
    check(relocation.apply(image,chunks,end)[0]==trial[1],"Atlas control drift")
    return image
