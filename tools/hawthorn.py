"""Combine the throne, compact lists and centered battle spells on Laurel."""
from concurrent.futures import ThreadPoolExecutor
import shutil
from . import laurel, laurel_palace as throne, holly_center as center, larch_levels as levels
from .remaster import check

h=laurel.holly
r=h.r
ROOT=r.WORK/'hawthorn'
join=h.larch.yew.join


def images():
    parent=laurel.build()
    scene=throne.build(parent)
    check(r.sha(scene)==throne.SHA,"Unexpected throne trial")
    old=levels.original()
    menus=levels.edits(old)
    price=laurel.costs_trial()
    check(r.sha(price)==laurel.COSTS_TRIAL,"Unexpected uncorrected list")
    fixed=levels.reader(price)
    check(r.sha(fixed)==levels.JOINED and r.sha(join(fixed,old,menus))==levels.FINAL,
          "Unexpected cost correction")
    out=bytearray(fixed)
    h.larch.juniper_merge.overlay(out,parent,scene,throne.AREAS)
    base=h.larch.yew.ash.pine.join.banner.checksum(out)
    source=center.parent.CART.read_bytes()
    for module in (center.parent,center.short,center):
        edits=module.edits(source)
        source,base=join(source,source,edits),join(base,source,edits)
        check(r.sha(source)==module.SHA,"Unexpected spell trial")
    return base,join(base,old,menus)


EARLY_BASE='a289c0d722a1b3e5f11d97fd0f69d272ad9167e3f9a4d9a13f2a74e6db75ab5e'
EARLY='0e3dbb60b0ea610a1761026cef438f0cddb7cb2d3f7c01ca59dd19fb1f5f5aa8'


FIRST_BASE='8a714d890e41667b727dd9146254e78e1ef9fab484b983d1c0ed28de893092bb'
FIRST='3d75debf2546b1a022eb2cb0dbc978868e8cd62093cc444b129fa21d7a4f3287'


BASE='6f7d4b1ea4e6852db57ee1b665913253fdfdb54bbe2b28419b9b2e083a03b1ff'
SHA='4a032320cf440bfb4d5dc188ae6453dd23a159f7ebefc5bd3da99b92d8faffab'


def first_guard(image):
    # Widths below seven already return via the BCC at EA:0F66. Seven
    # follows Cedar. Only eight should enter the new spell checks.
    check(image[0x2a0ee0:0x2a0eeb]==bytes.fromhex('08c22048a580c90700d07b') and
          image[0x2a0f55:0x2a0f5d]==bytes.fromhex('c22068285c40e1ff') and
          image[0x2a0f66:0x2a0f6c]==bytes.fromhex('90ef5c80a35b') and
          image[0x3fe140:0x3fe14b]==bytes.fromhex('08c22048a5aac9c002d023') and
          image[0x5ba380:0x5ba385]==bytes.fromhex('c90800d05b') and
          image[0x5ba3e4:0x5ba400]==bytes(28),'Changed width dispatch')
    # A and P are already saved in the same order and width as FF:E140.
    # Skip the redundant restore and re-save. The two branches balance
    # the time to FF:E144, which reloads A and compares before using flags.
    return join(image,image,[(0x5ba384,b'\x63'),(0x5ba3e8,bytes.fromhex('80005ceea35b5c44e1ff'))])


def width_guard(image):
    # Reuse the original saved A and P for actors other than Thomas.
    # FF:E144 loads A and compares before using flags. This bypasses
    # the restore and save at EA:0F55 and FF:E140 for an equivalent stack.
    first_guard(image)
    check(image[0x5ba3d6:0x5ba3dd]==bytes.fromhex('a29c04cad0fdfa'),
          'Changed spell delay')
    # Two NOPs keep the ordinary path on schedule. For Thomas, reload
    # width and balance this test against five iterations of the delay.
    gate=bytes.fromhex('a59e c97915 f006 eaea 5c44e1ff a580 8000 c90800 4c80a3')
    return join(image,image,[(0x2a0f69,bytes.fromhex('e8a35b')),
                             (0x5ba3d7,b'\x97'),(0x5ba3e8,gate)])


def build():
    pair=images()
    check(tuple(map(r.sha,pair))==(EARLY_BASE,EARLY),"Wrong Hawthorn")
    fixed=tuple(map(width_guard,pair))
    check(tuple(map(r.sha,fixed))==(BASE,SHA),"Wrong width correction")
    return fixed


def extra(root,image):
    tasks=[]
    for k in (*center.LABELS,*center.short.ROWS,*(n for n in center.parent.ROWS if n not in center.LABELS),
              *h.magic.ROWS,*h.magic.parent.ROWS):
        driver=('holly_short' if k in center.short.ROWS else 'holly_center' if k in center.LABELS
                else 'larch_strips' if k in center.parent.ROWS else 'larch_magic')
        for mode in center.short.yew.SCENES:
            tasks.append((root/mode/f'{k:02x}',driver+'.lua'))
    tasks.extend((root/f'{k:02x}','ash_actions.lua')for k in h.magic.a.PINS)
    with ThreadPoolExecutor(3) as pool:
        jobs=[pool.submit(levels.costs.spell_menu.capture,path,image,script=script) for path,script in tasks]
        for job in jobs:
            job.result()


def capture(root):
    base,image=build()
    root.mkdir(parents=True)
    shutil.copytree(throne.ROOT/'evidence/control',root/'throne/control')
    with ThreadPoolExecutor(4) as pool:
        jobs=[pool.submit(h.campaign,root,image,candidate=SHA,prepared=True,spell_checks=extra),
              pool.submit(h.additional,root,image,candidate=SHA),
              pool.submit(throne.capture,root/'throne/trial',image,candidate=SHA),
              pool.submit(levels.replay,root/'levels',base,image)]
        for job in jobs:
            job.result()
    throne.capture(root/'throne/samples/trial',image,candidate=SHA,checkpoint=root/'throne/trial/entry.bin')
    shutil.copytree(throne.ROOT/'evidence/samples/control',root/'throne/samples/control')


def check_spell(d,k,scene):
    check((d/scene/f'{k:02x}'/'sha256.txt').read_text().strip()==SHA,'Wrong trial spell')
    if k in center.LABELS:
        return center.compare(center.ROOT,k,scene,trial=d)
    if k in center.short.ROWS:
        return center.short.compare(center.ROOT,k,scene,trial=d)
    return center.parent.compare(center.parent.PAIR,k,scene,trial=d,candidate=SHA)


def spells(root):
    d=root/'magic'
    original=h.magic_panels(root,candidate=SHA)
    cases=[check_spell(d,k,mode) for k in (*center.parent.ROWS,*center.short.ROWS)
           for mode in center.short.yew.SCENES]
    return dict(previous=original,cases=cases,frames=sum(row['frames']for row in cases),
                commands=original['previous']+(len(cases)+len(original['rows']))//3)
