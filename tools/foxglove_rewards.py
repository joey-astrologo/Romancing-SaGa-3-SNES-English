"""Combined guarded chest overlays. Neither changes the shared 801, B55 or B56."""
from . import foxglove_glove as glove,foxglove_bag_run as u
from .remaster import check

bag,g,r=glove.bag,glove.g,glove.r
SHA='715042e901413450ca3e9088792e04eafe24c053021a9f0fb52846f6f3604814'
ROOT=bag.ROOT/'rewards'
LINES={**glove.LINES,**bag.LINES}
KEYS={**{k:v for k,v in u.KEYS.items()if v[1]!=2},**u.GLOVE}


def event(cart):
    first=glove.event(cart)
    second=bag.event(cart)
    edits=sorted(first['edits']+second['edits'])
    check(all(p+len(d)<=stop for(p,d),(stop,_)in zip(edits,edits[1:])),'Overlapping rewards')
    return dict(events={**first['events'],**second['events']},edits=edits,
                marks=first['marks']+second['marks'],glove=first,bag=second)


def build(cart):
    return bag.p.q.yew.join(cart,cart,event(cart)['edits'])


def paired(root,control,trial):
    u.paired(root,control,trial,KEYS)
