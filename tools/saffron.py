"""Controller comparisons of the Castle Leonid visit on the combined cartridge."""
import sys
from unittest.mock import patch
from . import anise as a, anise_victory as victory
from .remaster import check

road,r=a.road,a.r
castle,t=road.castle,road.t
ROOT=r.WORK/'saffron'
PADDING=(bytes.fromhex('2b014e01504e0150'),bytes.fromhex('4e0150'))
SHOTS=tuple(sorted(set(road.SHOTS+(73140,115609,117435))))
PIDONA=(121858,121888,122968)
VISIT={'A':'30b5163944c3e38d9bd5c8f3e5bc8eb1c3af2a359bdc1cf9ef0a52fef6e5fad2',
       'C':'b52a15398a66af72c03586062c5046f25a189287b6d8f2801e722c3725262113'}
JOINED={'A':'94be8f38882e7abd50dd0f019c68b926fc94e24ba04d83c2af26d69adbc3499d',
        'C':'bdaf6fbf33b28ff5af3681b70bb5788b14bf63af811c3426cf31c1e5394c8021'}


def clean():
    data=a.menu.apply(a.read('no-roster'),clean=True)
    check(r.sha(data)==a.menu.CLEAN,'Changed legacy save control')
    return data


def events(base):
    return [road.event(base,0x4e1,padding=PADDING),road.event(base,0x4cc)]


def welcome(layout):
    base=road.parent()
    visit=castle.preferred(base,layout)
    check(r.sha(visit)==castle.PREFERRED[layout],'Changed entrance')
    layers=a.peck.combined_edits(base)+a.menu.edits(base,clean=True)
    check(a.join(base,base,[e for ev in road.PAGES for e in road.event(base,ev)['edits']]+layers)==clean(),
          'Unexpected difference from the clean menu control')
    return a.join(visit,base,[e for event in events(base) for e in event['edits']]+layers)


def link(image,info):
    # Keep the welcome reader first. Its fallback used to enter the common name reader.
    jump=bytes.fromhex('5c2a2154')
    check(image[0x5ec044:0x5ec048]==bytes.fromhex('5c40105d') and
          image.count(jump,0x5d1040,0x5d10c0)==1,'Changed welcome fallback')
    pc=image.index(jump,0x5d1040,0x5d10c0)
    edits=info['edits']
    check(edits[-1]==(0x5ec044,bytes.fromhex('5c00425e')),'Wrong victory hook')
    joined=a.join(image,a.read(),edits[:-1])
    return a.join(joined,image,[(pc,edits[-1][1])])


def build(layout):
    before=welcome(layout)
    check(r.sha(before)==VISIT[layout],'Wrong combined castle entrance')
    image=link(before,victory.compile_event(a.read(),paired=True))
    check(r.sha(image)==JOINED[layout],'Unexpected Saffron castle image')
    return image


def record(path,image,mode='full',checkpoint=''):
    check(bool(checkpoint)==(mode in ('travel','journey')),'Unknown checkpoint')
    road.g.h._capture(path,image,r.sha(image),mode,str(checkpoint),module='tools.saffron')


def rehearsal(layout,root=ROOT):
    image=build(layout)
    path=root/'names'/layout
    point=castle.ROOT/'cold/entry.bin'
    castle.capture(path/'slow',image,point,(73140,*castle.SLOW_SHOTS,77160),'reading')
    for key in castle.EXTENDED:
        castle.capture(path/key,image,point,(73140,*castle.edit_frames(key),75176,75669),key)


if __name__=='__main__':
    digest,mode,path=sys.argv[1:]
    pages=castle.JAPANESE if digest==a.menu.CLEAN else castle.VISIT_PAGES
    windows={'travel':(109130,117435),'journey':(109130,t.STOP)}
    if mode=='town':
        pages+=PIDONA
        windows['dock']=(119350,123450)
        mode='base'
    with patch.object(road,'SHOTS',tuple(sorted(SHOTS+pages))),patch.dict(road.WINDOWS,windows):
        road.worker(digest,'read-'+mode,path)


def capture(layout,root=ROOT):
    from . import throne_promise as probe
    folder=root/'castle'/layout
    image=build(layout)
    record(folder,image,'base')
    probe.probes(folder,image)
    rehearsal(layout,root)
