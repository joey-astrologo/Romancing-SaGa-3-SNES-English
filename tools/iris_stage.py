"""Iris pilot verification, visual report and private cartridge pair."""
import argparse
import json
from . import azalea_stage, dahlia_check, expanded_patch, freesia_check, gardenia_cold
from . import iris_pilot as pilot, pilot_battle, freesia_beats as beats
from .remaster import check

r, ROOT = pilot.r, pilot.ROOT
PATCH = '9f7d0ad876e8ed2a3374e2a03e5a88481f14e23dc309c79b62a96438f4aa6c3c'


def verify():
    cart = pilot.read()
    check(cart == pilot.build(), 'Combined image differs from source layers')
    source = r.rom_bytes()
    patch = expanded_patch.encode(source,cart,pilot.SHA)
    check(r.sha(patch) == PATCH and expanded_patch.apply(source,patch)==cart, 'Wrong Iris IPS')
    safety = pilot.safety()
    check(safety == json.loads((pilot.FINAL/'safety.json').read_text()), 'Changed safety recording')
    prior = json.loads((azalea_stage.ROOT/'verified.json').read_text())['safety']
    check(safety['routing']==dict(sha256=pilot.SHA,scripts=3072,added=73,probes=473605,glyphs53=8047)
          and all(safety[k]==prior[k] for k in ('boot','saves','player')), 'Incomplete matrix')
    check(dahlia_check.verify()==json.loads((dahlia_check.ROOT/'results.json').read_text()),
          'Dahlia report mismatch')
    battle = pilot_battle.verify()
    menu = gardenia_cold.verify()
    check(menu==json.loads((gardenia_cold.ROOT/'results.json').read_text()) and menu['sha256']==pilot.SHA,
          'Wrong government recording')
    dialogue = freesia_check.verify()
    dialogue['cold'] = freesia_check.joined(pilot.freesia.ROOT/'joined',cart)
    check(dialogue['cold']==39700 and dialogue['marks']==582 and menu['assisted']==39 and
          battle['sha']==pilot.SHA and battle['paired_frames']==19586, 'Incomplete route comparison')
    return dict(parent=pilot.a.SHA,sha256=pilot.SHA,patch=PATCH,source=r.sha(source),layers=pilot.HASHES,
                safety=safety,dialogue=dialogue,battle=battle,menu=menu,
                menu_ids=pilot.gardenia.RECORDS,menu_events=sorted(pilot.gardenia.NATIVE))


APPROVED = ROOT/'approved'
SHA = 'a3443179090b58302a8a4a4959e9a95e898940bc12139a52602745113f5e081d'
FINAL_PATCH = 'cf5e5cd24a81d818c647ecd16108c065f7d5837087412a19af96e6b7207c358b'


def approved():
    image = beats.adjust(pilot.read())
    check(r.sha(image)==SHA and image==(APPROVED/'test.sfc').read_bytes(), 'Wrong final Iris build')
    return image


def record_spacing(root):
    from concurrent.futures import ThreadPoolExecutor
    cart = beats.adjust(pilot.read())
    check(r.sha(cart)==SHA, 'Unexpected spacing build')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(cart)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(beats.t.joined,root,cart)]
        for j,ticks in enumerate(beats.BOUNDARIES):
            jobs.append(pool.submit(beats.t.c.capture,root/f'edge-{j}',cart,beats.t.route(True)[:28990],
                                    ticks,state=beats.t.ROOT/'trial/s27730.bin'))
        for task in jobs:
            task.result()


def verify_spacing():
    cart = approved()
    check(beats.verify_compact()==39700 and beats.verify_edges()==18, 'Wrong compact replay')
    check(freesia_check.joined(APPROVED,cart,reference=pilot.freesia.ROOT/'compact')==39700,
          'Combined replay changed')
    for j,ticks in enumerate(beats.BOUNDARIES):
        folder = APPROVED/f'edge-{j}'
        freesia_check.poppy_check.read(folder,SHA,beats.t.route(True)[:28990],ticks,[],27730)
        for t in ticks:
            name=f't{t}.png'
            check((folder/name).read_bytes()==(beats.ROOT/f'four-{j}'/name).read_bytes(),
                  'Wrong laugh at tick '+str(t))
    patch = expanded_patch.encode(r.rom_bytes(),cart,SHA)
    check(r.sha(patch)==FINAL_PATCH and expanded_patch.apply(r.rom_bytes(),patch)==cart,'Wrong final IPS')
    return dict(parent=pilot.SHA,sha256=SHA,patch=FINAL_PATCH,replay=39700,edges=9,gap=4)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',action='store_true')
    args = parser.parse_args()
    data = verify()
    (ROOT/'verified.json').write_text(json.dumps(data,indent=2)+'\n')
    spacing = verify_spacing()
    (APPROVED/'verified.json').write_text(json.dumps(spacing,indent=2)+'\n')
    if args.stage:
        print(*expanded_patch.export(r.rom_bytes(), approved(), SHA, 'Iris'), sep='\n')
    print(data['dialogue']['cold'], data['menu']['cold'], data['battle']['paired_frames'])
