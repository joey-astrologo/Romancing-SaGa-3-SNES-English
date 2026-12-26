"""Jasmine controls, repeated on the joined Lobelia image."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from unittest.mock import patch
from . import jasmine_check as c, lobelia
from .remaster import check

ROOT=c.j.ROOT/'timed'
r=c.r


def record(root=ROOT,cart=None):
    trial=lobelia.read()if cart is None else cart
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(trial)
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(c.d.run.victory,root,trial),pool.submit(c.d.m.q.q.f.capture,root/'khalid',trial)]
        for hero in c.run.START:
            for case in c.CASES:
                folder=root/'buttons'/hero/case
                folder.mkdir(parents=True)
                for name in ('control','control.keys'):
                    (folder/name).symlink_to((c.ROOT/'buttons'/hero/case/name).resolve())
                jobs.append(pool.submit(c.run.capture,folder/'trial',trial,hero,case))
        for job in jobs:
            job.result()
    for tag in ('draws','guards'):
        c.draw.capture(root/tag,trial,negative=tag=='guards')


def verify(root=ROOT,cart=None,*,export=False):
    trial=lobelia.read()if cart is None else cart
    check((root/'test.sfc').read_bytes()==trial,'Wrong Lobelia image')
    for key in ('route','fight','khalid'):
        check((root/key/'sha256.txt').read_text().strip()==r.sha(trial) and
              c.d.digest(root/key)==c.d.PINS[key][1],'Changed ordinary route '+key)
    clocks=c.draw.verify(root,r.sha(trial))
    check(all(delta==c.CLOCKS.get(key,[0,0])for key,delta in clocks.items()),'Unexpected return')
    result=dict(parent=c.j.PARENT,trial=r.sha(trial),mesen=clocks,ordinary=19586,frames=0,visible=0)
    # Only the recording identity differs from Jasmine. All files, clock
    # values, input schedules and every frame retain the original pins.
    from types import SimpleNamespace
    with patch.object(c,'q',SimpleNamespace(SHA=r.sha(trial))):
        for hero in c.run.START:
            hashes=sha256(),sha256()
            data={case:c.sequence(root,hero,case,export,hashes)for case in c.CASES}
            check(tuple(h.hexdigest()for h in hashes)==c.PINS[hero],'Changed outcome '+hero)
            result[hero]=data
            for key in ('frames','visible'):
                result[key]+=sum(v[key]for v in data.values())
    return result


def publish(root=ROOT,cart=None):
    data=verify(root,cart,export=True)
    (root/'results.json').write_text(c.json.dumps(data,indent=2)+'\n')
    (root/'index.html').write_text(c.gallery(data,root).replace('Jasmine · Steam English','Lobelia · Steam English'))
    return data
