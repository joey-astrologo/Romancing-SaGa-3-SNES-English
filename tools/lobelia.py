"""Build the second integration trial on the four-pixel Iris cartridge."""
from . import iris_stage, iris_pilot as iris, jasmine_cancel as staff, kalmia_run, hibiscus, yew
from .remaster import check

r = iris.r
ROOT = r.WORK / 'lobelia'
REJECTED = ROOT / 'joined'
SECOND = ROOT / 'corrected'
FINAL = ROOT / 'timed'
HASHES = dict(kalmia=kalmia_run.SHA,
              hibiscus=hibiscus.SHA,
              jasmine=staff.SHA)


def layers(base):
    pilot = iris.read()
    edits = dict(kalmia=kalmia_run.k.event(base)['edits'],
                 hibiscus=hibiscus.event(pilot)['edits'],
                 jasmine=staff.combined(pilot))
    for name, rows in edits.items():
        origin = base if name == 'kalmia' else pilot
        check(r.sha(yew.join(origin,origin,rows)) == HASHES[name], 'Changed ' + name)
        for pc, chunk in rows:
            check(origin[pc:pc+len(chunk)] == base[pc:pc+len(chunk)], 'Iris spacing conflict')
    return edits


def build():
    base = iris_stage.approved()
    edits = layers(base)
    cart = yew.join(base,base,[edit for group in edits.values() for edit in group])
    reverse = base
    for group in reversed(list(edits.values())):
        reverse = yew.join(reverse,base,group)
    check(cart == reverse, 'Order-dependent layers')
    return cart


def fields():
    base = iris.parent()
    return [iris.freesia.event(base),iris.gardenia.event(base),
            kalmia_run.k.event(iris_stage.approved()),hibiscus.event(iris.read())]


REJECTED_SHA = 'f2a03e1d1108daadb72d1ad59e1ff548bc0e10cc7ec84425af09b251717c20ab'


SECOND_SHA = '9ffdb831735dce675a1dbc65ccd2e0bc923ad5c008b5e654e42a7347be922cb3'


SHA = 'e6a300de25d469ad5d5497e9eba2f9009c67b10e7c046ce35cd80f3f901f7c08'


def read():
    image = (FINAL/'test.sfc').read_bytes()
    check(r.sha(image)==SHA, 'Changed Lobelia image')
    return image


def record():
    from . import sycamore, kalmia_probes
    from concurrent.futures import ThreadPoolExecutor
    image = build()
    check(r.sha(image)==SHA, 'Changed input layers')
    FINAL.mkdir(parents=True)
    (FINAL/'test.sfc').write_bytes(image)
    from . import kalmia_check
    kalmia_run.cold(FINAL/'yarmouth',image)
    check(kalmia_check.joined(FINAL/'yarmouth',image)==54350, 'Failed shop regression')
    print('Yarmouth replay passed',flush=True)
    with ThreadPoolExecutor(2) as pool:
        tasks = [pool.submit(sycamore.save_matrix,FINAL,image),
                 pool.submit(kalmia_probes.edges,FINAL/'edges',image)]
        for task in tasks:
            task.result()


def safety():
    from . import kalmia_probes
    import json
    cart = read()
    result = iris.check_matrix(FINAL,cart,SHA,fields())
    prior = json.loads((iris.ROOT/'verified.json').read_text())['safety']
    check(all(result[k]==prior[k] for k in ('boot','saves','player')), 'Changed compatibility')
    check(result['routing']==dict(sha256=SHA,scripts=3072,added=79,probes=473605,glyphs53=8131),
          'Incomplete routing check')
    result['high_edges'] = kalmia_probes.check_edges(FINAL/'edges',cart)
    check((FINAL/'edges/routes.bin').read_bytes()==(kalmia_run.ROOT/'route/edges/routes.bin').read_bytes(),
          'Changed dispatch on another bank')
    return result
