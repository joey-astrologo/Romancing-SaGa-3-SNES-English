"""Joined pilot regressions for the Katarina and Khalid palace routes."""
from concurrent.futures import ThreadPoolExecutor
from . import dahlia_check as c
from .remaster import check

r=c.r
ROOT=r.WORK/'iris-pilot/battle'
SOURCE=ROOT.parent/'joined/test.sfc'
SHA='dfbed6e4fcf10cf4643ee9600195522f1c7ba2ffd87bf4e9ca47313f5452011a'


def read():
    image=SOURCE.read_bytes()
    check(r.sha(image)==SHA,'Wrong joined pilot cartridge')
    for start,blob in c.f.edits(c.d.parent()):
        check(image[start:start+len(blob)]==blob,'Panel conflict at '+hex(start))
    return image


def record(root=ROOT):
    image=read()
    root.mkdir(parents=True)
    with ThreadPoolExecutor(2)as pool:
        khalid=pool.submit(c.m.q.q.f.capture,root/'khalid',image)
        c.run.victory(root,image)
        khalid.result()


def verify(root=ROOT):
    read()
    for key in ('route','fight','khalid'):
        folder=root/key
        check((folder/'sha256.txt').read_text().strip()==SHA,'Wrong joined replay '+key)
        check(c.digest(folder)==c.PINS[key][1],'Changed pilot '+key)
    for key in ('route','fight'):
        check((root/(key+'.keys')).read_bytes()==(c.ROOT/(key+'.keys')).read_bytes(),
              'Changed Katarina tape')
    for n,top in ((22435,True),(23100,False)):
        c.review.screen(root/'route'/f't{n}.png',True,top)
    return dict(sha=SHA,reference=c.f.SHA,katarina=30977,khalid=76480,
                paired_frames=8449+11137,targets=19+15,attackers=7+5)
