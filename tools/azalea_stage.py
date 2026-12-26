"""Verify the private Azalea cartridge against its own boot, save and routing evidence."""
import argparse
import json
from . import azalea_check as a, azalea_routes, elm_preview as elm, expanded_patch
from . import sorrel_preview, sycamore, sycamore_saves
from .remaster import check

r = a.r
ROOT = r.WORK / 'azalea-staging' / a.SHA[:10]
PATCH_SHA = '6fd163e3be6a6fdce9f9a88b6b28e19d36d822a199d9b6b308b07ec29bcc1efe'


def image():
    cart = (a.ROOT / 'test.sfc').read_bytes()
    check(r.sha(cart) == a.SHA and cart == a.a.build(a.a.parent()), 'Changed Azalea image')
    return cart


def safety(cart, root=ROOT):
    folder = root / 'safety'
    jp = r.rom_bytes()
    juniper = (r.WORK / 'juniper2/test.sfc').read_bytes()
    commands = elm.command_preview.builds()[1][1]
    return dict(boot=elm.check_boot(folder, cart, r.WORK / 'juniper2/matrix'),
                routing=azalea_routes.verify(folder / 'routing', a.SHA),
                saves=sycamore_saves.verify(folder, (jp, juniper), (jp, cart), commands, candidate=a.SHA),
                player=elm.player_check.verify(folder, cart, version=elm.VERSIONS[1]))


def verify(cart, root=ROOT):
    check(cart == image(), 'Mismatched Azalea ROM')
    report = safety(cart, root)
    check(report['routing'] == dict(sha256=a.SHA, scripts=3072, added=54, probes=473605, glyphs53=7933)
          and len(report['boot']) == 12 and report['saves']['reloads'] == 27 and
          report['player']['imports'] == 6, 'Missing integration evidence')
    check(sorrel_preview.v.PAIR == 'AB', 'Expected approved Sorrel layouts')
    sorrel_preview.validate(json.loads((sorrel_preview.root / 'results.json').read_text()))
    replay = a.verify()
    check(replay == json.loads((a.ROOT / 'results.json').read_text()) and
          a.gallery(replay) == (a.ROOT / 'index.html').read_text(), 'Stale battle evidence')
    source = r.rom_bytes()
    patch = expanded_patch.encode(source, cart, a.SHA)
    check(r.sha(patch) == PATCH_SHA and expanded_patch.apply(source, patch) == cart, 'Incorrect IPS')
    return dict(sha256=a.SHA, patch=PATCH_SHA, source=r.sha(source), safety=report, routes=replay)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', action='store_true')
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    cart = image()
    if args.record:
        ROOT.mkdir(parents=True)
        sycamore.save_matrix(ROOT, cart)
    report = verify(cart)
    (ROOT / 'verified.json').write_text(json.dumps(report, indent=2) + '\n')
    if args.stage:
        print(*expanded_patch.export(r.rom_bytes(), cart, a.SHA, 'Azalea'), sep='\n')
    print(report['safety']['routing'])
