"""Test the confrontation directly after the translated door conversation."""
import json
from . import marjoram as parent, marjoram_intrusion as scene, marjoram_intrusion_town as walk
from .remaster import check
from . import marjoram_intrusion_gear as gear

ROOT=parent.r.WORK/'oregano/palace'
SHA=scene.JOINED


def overlay():
    base=parent.read()
    trial=scene.apply(base)
    check(parent.r.sha(trial)==SHA and parent.SHA==scene.JOIN_PARENT,'Unexpected palace build')
    return base,trial


def verify():
    results=scene.verify(ROOT,*overlay())
    results['town']=walk.verify(candidate=SHA)
    results['gear']=gear.verify(ROOT.parent/'gear',parent=parent.SHA,candidate=SHA)
    check(sum(item['ink']for item in results['cases'].values())==354 and
          sum(item['gaps']for item in results['cases'].values())==30,'Incomplete palace replay')
    return results


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--record',action='store_true')
    if parser.parse_args().record:
        scene.record(ROOT,*overlay(),workers=3)
        gear.record(ROOT.parent/'gear',*overlay())
    report=verify()
    scene.gallery(ROOT,label='Marjoram')
    (ROOT/'results.json').write_text(json.dumps(report,indent=2))
    print(report['sha256'])
