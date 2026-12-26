"""Join the first three independent Azalea batches, rejecting overlapping writes."""
from . import azalea_run as a, dahlia_fix, gardenia, freesia, yew
from .remaster import check

r = a.r
ROOT = r.WORK / 'iris-pilot'
FINAL = ROOT / 'joined'
HASHES = dict(dahlia=dahlia_fix.SHA,
              gardenia='21aa2e24135c213971b33661066d8458407b33aea765dfcdfacd52b8e610b413',
              freesia='92000604fd46444f70cfb66aefd87a34a49e38913dfab63c40a11aa43582d0cd')


def parent():
    cart = (a.ROOT/'test.sfc').read_bytes()
    check(r.sha(cart) == a.SHA, 'Wrong Azalea parent')
    return cart


def layers(base):
    result = dict(dahlia=dahlia_fix.edits(base), gardenia=gardenia.event(base)['edits'],
                  freesia=freesia.event(base)['edits'])
    for name, edits in result.items():
        check(r.sha(yew.join(base,base,edits)) == HASHES[name], 'Changed ' + name)
    return result


def build():
    base = parent()
    edits = layers(base)
    result = yew.join(base, base, [row for layer in edits.values() for row in layer])
    other = base
    for layer in reversed(list(edits.values())):
        other = yew.join(other, base, layer)
    check(other == result, 'Order-dependent pilot')
    return result


SHA = 'dfbed6e4fcf10cf4643ee9600195522f1c7ba2ffd87bf4e9ca47313f5452011a'


def read():
    data = (FINAL/'test.sfc').read_bytes()
    check(r.sha(data)==SHA, 'Changed combined pilot')
    return data


def record():
    from . import sycamore
    check(build()==read(), 'Changed pilot components')
    check(not (FINAL/'safety').exists(), 'Use a fresh capture folder')
    sycamore.save_matrix(FINAL,read())


def safety():
    base = parent()
    return check_matrix(FINAL, read(), SHA, [freesia.event(base), gardenia.event(base)])


def check_matrix(root, cart, digest, profile, *, kitchen=False):
    from . import azalea_routes, elm_preview as elm, sycamore_saves
    check(r.sha(cart)==digest, 'Wrong matrix candidate')
    folder = root / 'safety'
    jp = r.rom_bytes()
    juniper = (r.WORK / 'juniper2/test.sfc').read_bytes()
    commands = elm.command_preview.builds()[1][1]
    return dict(boot=elm.check_boot(folder, cart, r.WORK / 'juniper2/matrix'),
                routing=azalea_routes.verify(folder / 'routing', digest, profile, kitchen=kitchen),
                saves=sycamore_saves.verify(folder, (jp, juniper), (jp, cart), commands, candidate=digest),
                player=elm.player_check.verify(folder, cart, version=elm.VERSIONS[1]))
