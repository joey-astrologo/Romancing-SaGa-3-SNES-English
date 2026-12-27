"""Phase 2 private menu checkpoint on Chamomile."""
from . import checkpoint, menu_objectives as events, menu_formation_help as forms, menu_capacity as bag
from . import menu_inventory as inventory
from .remaster import check

base=events.base
r=base.r
ROOT=r.WORK/'celandine'
SHA='78371768075ee2772accffa93759135559c7dc6daba9eeda375ff1c1f26e358a'


def changes(parent):
    return events.changes(parent)+forms.changes(parent)+bag.changes(parent)


def build():
    parent=base.read()
    image=checkpoint.compose(parent,base.SHA,changes(parent))
    check(r.sha(image)==SHA,'Celandine build changed')
    return image


def replay():
    cart=build()
    events.capture(cart)
    bag.capture([cart])
    forms.replay([cart])


def read():
    cart=(ROOT/'test.sfc').read_bytes()
    check(r.sha(cart)==SHA,'Wrong Celandine')
    return cart


def publish():
    """Check all three features together before writing the private build pair."""
    import json
    from . import expanded_patch
    cart=build()
    parent=base.read()
    source=r.rom_bytes()
    proof=checkpoint.verify(parent,base.SHA,changes(parent),cart,SHA)
    data=inventory.inventory(cart)
    data['equipment']=bag.verify(cart)
    data['formation'],seen=forms.verify(cart)
    data['events']=events.verify(SHA)
    data['cartridge']=proof
    summary,pairs=events.section(SHA,data['events'])
    def sample(key,t):
        return tuple(bag.ROOT/d[:8]/key/f'{t}.png' for d in (base.SHA,SHA))
    front=[('Equipment · 32 occupied slots',*sample('full',1320)),
           ('Equipment · 31 occupied slots',*sample('space',1200))]
    front.extend((f'Formation · {seen[k][0]}',*seen[k][1:]) for k in (10,9,5,30,31))
    page="""<p>Hold Y on a formation to read its description. All 21 choices now use Steam text.
    Both rows fit on screen without paging. The solo Free For All uses the Steam description for
    the active formation. The original Japanese points to Desert Lance instead.</p>
    <p>The Equipment list shows Page in place of three stray numbers. Full appears in red when
    the bag has no space left. It disappears with one slot free. The game still decides which
    items can be equipped.</p>
    <p>All 97 Formation and 42 Equipment party samples match Chamomile, including play time.
    One fade image differed. A second recording matched the original frame with the same trace.
    The ordinary one- and two-member formation visits use controller input. The other tests
    adjust party size, available formations or item stacks in memory.</p>
    <h2>Events in Progress</h2><p>The SFC objectives use Steam terminology. Direct translations
    keep the task active where the remaster log describes the outcome.</p>"""+summary
    ROOT.mkdir(exist_ok=True,parents=True)
    paths=expanded_patch.export(source,cart,SHA,'Celandine')
    check(paths[0].read_bytes()==cart==expanded_patch.apply(source,paths[1].read_bytes()),'Private pair')
    target=ROOT/'test.sfc'
    if not target.exists():
        target.write_bytes(cart)
    check(read()==cart,'Build mismatch')
    (ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    links=[('Private ROM',paths[0]),('Japanese v1.1 IPS',paths[1]),('Checks',ROOT/'verified.json'),
           ('Original inventory',inventory.ROOT/'index.html'),('Steam log titles',r.WORK/'dogwood-journal/index.html')]
    (ROOT/'index.html').write_text(checkpoint.report(ROOT,'Celandine · Menus',page,front+pairs,links,proof))
    return proof


if __name__=='__main__':
    print(publish())
