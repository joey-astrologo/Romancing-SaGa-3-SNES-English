"""Both growth layouts on the two-order army reader, with unchanged Myules scripts."""
from concurrent.futures import ThreadPoolExecutor,as_completed
from . import sorrel_army as army, coriander_growth as growth
from .remaster import check

c,r=army.c,army.c.r
ROOT=army.ROOT.parent/'growth'
HASHES={'A':'cdee1f30c82255a5c0ddf21881faa9474e74e346083eaab00e554a22472b3316',
        'B':'97588fcabc6e22c44b569f3fb3e67371dc87e99c434101efe20a863087cdb270'}


def build(layout):
    cart=growth.apply(army.build(),layout)
    check(cart==army.apply(growth.apply(c.read(),layout))and r.sha(cart)==HASHES[layout],
          'Different army and growth composition')
    return cart


def route(folder,cart):
    from . import thyme as t
    t.k.run(folder,cart,mode='start',points=t.SHOTS)


def run(layout):
    cart=build(layout)
    with ThreadPoolExecutor(2)as pool:
        pair=pool.submit(growth.replay,ROOT/layout,army.build(),cart,layout)
        route(ROOT/layout/'route',cart)
        pair.result()
    return verify(layout,write=True)


def verify(layout,*,write=False):
    cart=build(layout)
    root=ROOT/layout
    result=growth.verify(root,army.build(),cart,layout,write=write)
    growth.route(root,root/'route',HASHES[layout],layout)
    return result


if __name__=='__main__':
    import sys
    with ThreadPoolExecutor(2)as pool:
        jobs=[pool.submit(run if '--record'in sys.argv else verify,layout)for layout in HASHES]
        for job in as_completed(jobs):
            print(job.result(),flush=True)
