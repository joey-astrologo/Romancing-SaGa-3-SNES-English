"""Separate current-parent trials for Zweig and the dream inventory."""
from . import duke,duke_check,foxglove_items as items,foxglove_items_check as dreams
from . import checkpoint,field_inventory
from .story_images import DAMSON as base
from .remaster import check

r=checkpoint.r
ROOT=r.WORK/'loquat'
BANK='46'
LINES={**duke.LINES,0x572:tuple(items.WORDS)}


def changes(cart,hold=80,bank=BANK):
    body,_=items.script(cart,hold)
    return duke.changes(cart,parent=base,bank=bank,additional={0x572:body})


def build(cart,hold=80,bank=BANK):
    return checkpoint.compose(cart,base.SHA,changes(cart,hold,bank))


def inventory(before,cart,hold):
    a,z=field_inventory.spans(cart)[0x572]
    body,offsets=items.script(before,hold)
    check(cart[a:z+1]==body.data+b'\0','Relocated dream event')
    paths={k:[a+j for j in row]for k,row in offsets.items()}
    return dict(marks=[a+j for j in body.marks],paths=paths,edits=[(a,bytes(body.data)+b'\0')])


def capture_items(before,cart,hold=80):
    root=ROOT/r.sha(cart)[:8]/'items'
    for speed,image in [(0,before),(hold,cart)]:
        for mask in dreams.u.ALL:
            folder=root/str(mask)/dreams.u.SIDES[speed]
            if not (folder/'sha256.txt').is_file():
                dreams.u.record(root,image,speed,mask)
    return dreams.verify(root,hold,control=before,image=cart,relocated=inventory(before,cart,hold))


def capture_tournament(before,cart):
    for c in (before,cart):
        for key in ('signup','signup1','signup2','help','no','back'):
            duke.route(c,key)
        for key in (*duke.CASES,'draw','final'):
            duke.capture(c,key)
    return duke_check.verify(cart,parent=base,bank=BANK)


if __name__=='__main__':
    import sys
    before=base.read()
    cart=build(before)
    print(r.sha(cart),flush=True)
    if 'dream' in sys.argv:
        print(capture_items(before,cart))
    if 'duke' in sys.argv:
        print(capture_tournament(before,cart))
