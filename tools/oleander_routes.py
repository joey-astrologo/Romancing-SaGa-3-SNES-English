"""Check the earlier palace and workshop tapes on the combined trial."""
from concurrent.futures import ThreadPoolExecutor
from . import narcissus_check as c, primrose as p, pidona_workshop_check as shop
from .remaster import check
r=p.r
n=c.run


def capture(root,image,workers=2):
    root.mkdir(parents=True)
    w=p.w
    with ThreadPoolExecutor(workers)as pool:
        jobs=[pool.submit(c.c.d.run.victory,root,image),pool.submit(c.c.d.m.q.q.f.capture,root/'khalid',image)]
        cold=pool.submit(w.record,root/'workshop',image)
        for hero in n.j.START:
            jobs.append(pool.submit(n.j.capture,root/'jasmine'/hero,image,hero,'restore'))
        for key in n.CASES:
            jobs.append(pool.submit(n.capture,root/'narcissus'/key,image,key,45))
        cold.result()
        jobs.extend(pool.submit(w.record,root/'workshop',image,True,key)
                    for key in (*w.VOICES,*w.PIRATES,'decline','slow'))
        for job in jobs:
            job.result()


def verify(root,image):
    digest=r.sha(image)
    check(shop.joined(root/'workshop',image)==(12,97),'Incomplete Pidona proof')
    check((root/'workshop/trial/field.tsv').read_bytes()==(p.FINAL/'workshop/trial/field.tsv').read_bytes(),
          'Changed cold Pidona')
    pairs=[(root/key,p.FINAL/'battle'/key) for key in ('route','fight','khalid')]
    pairs.extend((root/'jasmine'/hero,p.FINAL/'battle/jasmine'/hero)for hero in n.j.START)
    pairs.extend((root/'narcissus'/case,p.FINAL/'battle'/case/'trial')for case in n.CASES)
    for current,ref in pairs:
        check((current/'sha256.txt').read_text().strip()==digest and
              (ref/'sha256.txt').read_text().strip()==p.SHA and
              c.c.d.digest(current)==c.c.d.digest(ref),'Changed palace recording '+str(current))
        if ref.with_suffix('.keys').is_file():
            check(current.with_suffix('.keys').read_bytes()==ref.with_suffix('.keys').read_bytes(),'Different input')
    return dict(palace_pairs=len(pairs),workshop=12,panels=97)
