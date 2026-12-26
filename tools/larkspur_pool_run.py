"""Re-run the government Help controls at all four new bitmap slices."""
from concurrent.futures import ThreadPoolExecutor
from . import larkspur_pool as p,quince_run as q,directory_trial as d

ROOT=p.ROOT/'verified'


def probe(folder,cart):
    q.probe(folder/'cpu',cart,fixture='larkspur_bank.lua')
    d.sweep(folder,cart,[],direct=True)


def record(root=ROOT,*,screens=False):
    with ThreadPoolExecutor(2)as pool:
        jobs=[]
        for tag,(cart,_)in p.images().items():
            if screens:
                if tag=='full':
                    continue
                for key,route,button in q.help_run.matrix():
                    tape,shots=q.help_run.plan(route,button,True)
                    jobs.append(pool.submit(q.help_run.t.capture,root/tag/'help'/key,cart,tape,shots,
                                            route.mode,probes=(136565,136625)))
            else:
                jobs.append(pool.submit(probe,root/tag,cart))
        for job in jobs:
            job.result()


if __name__=='__main__':
    record()
    record(screens=True)
