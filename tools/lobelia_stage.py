"""Check the integrated replay, compatibility and IPS before staging private Lobelia."""
import argparse
import json
from . import lobelia as l, lobelia_review as replay, expanded_patch
from . import jasmine_joined as staff, hibiscus_join as funds, kalmia_check as shop
from .remaster import check

PATCH = 'f239c6d877c14ccadf5b3da3df0c1b34e3bdbf608479eedab0c4b50193d82d18'
ROOT,r = l.ROOT,l.r


def verify():
    cart = l.read()
    check(l.build()==cart, 'Different components')
    source = r.rom_bytes()
    patch = expanded_patch.encode(source,cart,l.SHA)
    check(r.sha(patch)==PATCH and expanded_patch.apply(source,patch)==cart, 'Different IPS result')
    dialogue = shop.verify()
    dialogue['cold'] = replay.restored()
    check(dialogue['sha256']==l.HASHES['kalmia'] and dialogue['cold']==54350 and
          dialogue['marks']==705 and dialogue['ink']==52 and dialogue['pairs']==10 and
          dialogue['pulses']==6 and dialogue['probes']==[473605,12288],'Changed dialogue')
    menu = funds.verify()
    check(menu['sha256']==l.SHA and menu['assisted']==53 and menu['frames']==43260 and
          menu['screens']==121 and menu['timing']==54350 and menu['records']==l.hibiscus.RECORDS,
          'Incomplete government tests')
    battle = staff.verify()
    check(battle==json.loads((staff.ROOT/'results.json').read_text()) and
          battle['trial']==l.SHA and battle['ordinary']==19586 and battle['frames']==37581
          and battle['visible']==3593, 'Incomplete command replay')
    return dict(parent=l.iris_stage.SHA,sha256=l.SHA,patch=PATCH,source=r.sha(source),layers=l.HASHES,
                safety=l.safety(),dialogue=dialogue,battle=battle,menu=menu)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', action='store_true')
    args = parser.parse_args()
    report = verify()
    (ROOT/'verified.json').write_text(json.dumps(report,indent=2)+'\n')
    if args.stage:
        print(*expanded_patch.export(r.rom_bytes(),l.read(),l.SHA,'Lobelia'),sep='\n')
    print(report['safety']['saves'])
