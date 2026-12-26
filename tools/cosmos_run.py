"""Exercise the third dialogue bank with control, empty, full and two Help images."""
from concurrent.futures import ThreadPoolExecutor
from . import cosmos as u, quince_run as run

ROOT=u.ROOT/'live'


def record(root=ROOT,*,screens=False):
    images=u.images()
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for tag,(cart,marks)in images.items():
            print(tag,u.r.sha(cart),len(marks),flush=True)
            if screens:
                if tag in ('empty','full'):
                    continue
                for key,route,button in run.help_run.matrix():
                    tape,shots=run.help_run.plan(route,button,True)
                    jobs.append(pool.submit(run.help_run.t.capture,root/tag/'help'/key,cart,tape,shots,
                                            route.mode,probes=(136565,136625)))
            else:
                jobs.append(pool.submit(run.probe,root/tag,cart,fixture='cosmos.lua'))
        for job in jobs:
            job.result()
