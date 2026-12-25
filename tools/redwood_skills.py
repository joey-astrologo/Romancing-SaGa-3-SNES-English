"""Guard the separate Skills entry overlay on the combined Redwood candidate."""
from . import hemlock_categories as skill, redwood
from .remaster import check

r=redwood.r
ROOT=redwood.ROOT.parent/'skills'
SHA='b031393c258ea2cd2a80f922b34591a573779425ce42137ab391d415e4cb62d5'


def apply(base):
    check(r.sha(base)==redwood.SHA,'Expected the original Redwood combination')
    compact=skill.source()
    check(r.sha(compact)==redwood.COMPACT and r.sha(skill.apply(compact))==skill.SHA,
          'Unknown standalone Skills fix')
    image=redwood.yew.join(base,compact,skill.edits(compact))
    check(r.sha(image)==SHA,'Changed Skills combination')
    return image


def record(root=ROOT):
    base=(redwood.ROOT/'test.sfc').read_bytes()
    image=apply(base)
    root.mkdir(parents=True)
    with (root/'test.sfc').open('xb') as f:
        f.write(image)
    skill._replay(root,base,image)


def verify(root=ROOT):
    base=(redwood.ROOT/'test.sfc').read_bytes()
    image=apply(base)
    check((root/'test.sfc').read_bytes()==image,'Different trial')
    return dict(sha256=SHA,parent=redwood.SHA,**skill._verify(root,base,image))


def gallery(root=ROOT):
    return skill._gallery(root,verify(root))
