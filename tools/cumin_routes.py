"""Capture the extended opening routes on the combined Cumin trial."""
from concurrent.futures import ProcessPoolExecutor,as_completed
from . import cumin as c
from .remaster import check

JOBS=('campaign','guest','town','quest','probes','saves','batteries','bedroom','formation','exits','squall','spells')
ROOT=c.FINAL


def capture(job):
    check(job in JOBS,'Unknown opening job')
    c.v.c.prev.record_on(job,c.ROOT,ROOT,c.read,c.SHA,'cumin')


if __name__=='__main__':
    import sys,json
    check(json.loads((ROOT/'results.json').read_text())['sha256']==c.SHA,'Check the changes together first')
    with ProcessPoolExecutor(4)as pool:
        jobs={pool.submit(capture,k):k for k in sys.argv[1:]or JOBS}
        for job in as_completed(jobs):
            print(jobs[job],job.exception()or 'ok',flush=True)
        for job in jobs:
            job.result()
