"""Combine the field menu, equipment, technique and camp updates on Roster."""
from . import camp_next, field_menu, gear_labels, menu_cells, regression as r
from . import relocation, roster, tech_categories
from .remaster import check

PARENT = "59f9c206c08ccb4fe1d8569adefe4e1d5a936692c721f62d62c7403bb04b4b30"
MODULES = (menu_cells,field_menu,gear_labels,tech_categories)


def edits(image,module):
    if module is gear_labels:
        return module.edits(image,categories=True)
    if module is tech_categories:
        return module.edits(image,shared=True)
    return module.edits(image)


def build(parent=None):
    parent = parent or roster.build()
    check(parent[2]["sha256"]==PARENT==r.sha(parent[1]),"Expected Roster preview")
    camp = camp_next.build(parent)
    chunks = [chunk for module in MODULES for chunk in edits(camp[1],module)]
    return roster.combine(camp,chunks,lineage="field_parent")


def control(parent,trial,module):
    check(module in MODULES,"Unknown field component")
    chunks = edits(parent[1],module)
    end = int(trial[2]["events"]["401"]["end"],16)-relocation.BUS
    before = [(pos,parent[1][pos:pos+len(data)]) for pos,data in chunks]
    if module is gear_labels:
        # Retain the independent category DMA. Restore both gear readers.
        before = [(gear_labels.GUARD+7,bytes.fromhex("20 03 DE")),
                  (gear_labels.STATS,bytes.fromhex("20 00 2E"))]
    if module is tech_categories:
        before.append((gear_labels.GUARD,b"\xea"*3))
    image = relocation.apply(trial[1],before,end)[0]
    redo = chunks
    if module is gear_labels:
        redo = [(gear_labels.GUARD+7,bytes.fromhex("20 AA 2A")),
                (gear_labels.STATS,bytes.fromhex("20 B2 2A"))]
    if module is tech_categories:
        redo = [*chunks,(gear_labels.GUARD,bytes.fromhex("20 D4 F9"))]
    check(relocation.apply(image,redo,end)[0]==trial[1],"Field control drift")
    return image
