"""Retained Marigold trial. Do not stage, the outpost return shifts by 533 frames."""
from . import verbena as v, pidona_story as story, pidona_story_run as sr
from . import hibiscus_threats as threats, verbena_speed as speed
from .remaster import check

r=v.r
ROOT=r.WORK/'marigold'


def fields():
    base=v.read()
    return [*v.fields(),story.event(base),threats.event(base)]


def build():
    base=v.read()
    sx=story.event(base)['edits']
    tx=threats.event(base)['edits']
    join=v.prev.yew.join
    lone=speed.apply(base)
    check(r.sha(join(base,base,sx))==sr.SHA and r.sha(join(base,base,tx))==threats.SHA
          and r.sha(lone)==speed.SHA,'Changed Marigold source')
    control=join(base,base,sx+tx)
    final=speed.apply(control)
    without=join(lone,base,tx)
    check(join(without,base,sx)==join(lone,base,sx+tx)==final,'Order-dependent edits')
    return without,control,final


SHA='363577c1988ae314657fc542d9f4868ea94f1c284018f1bddf5cec9308f3e4e8'
WITHOUT='2a1028c728caba28fd5659980d05cfe9cafb941e1d2fbcb2f98e96cc00df512d'
CONTROL='2e9c08119661a76535d5339719de2227195f47866375600f73893797e87ce8dd'
IPS='d6125c653f3216320fcb14560973b2539e46695cfaea0da2b540b7e0340cab16'
FINAL=ROOT/SHA[:8]


def read():
    b=(FINAL/'test.sfc').read_bytes()
    check(r.sha(b)==SHA,'Changed Marigold image')
    return b


def pilot():
    images=build()
    check(tuple(map(r.sha,images))==(WITHOUT,CONTROL,SHA),'Changed Marigold controls')
    FINAL.mkdir(parents=True)
    for name,image in zip(('without','control','test'),images):
        (FINAL/(name+'.sfc')).write_bytes(image)


def replay():
    b=read()
    v.repair.a.record(FINAL/'repair',b)
    v.prev.prev.routes.capture(FINAL/'routes',b,2)


def menus():
    from . import hibiscus_advisors_join as menu, hibiscus_policy_join as policy, hibiscus_military_check as army
    b=read()
    menu.record(FINAL,b)
    army.capture(FINAL/'military',b)
    policy.capture(FINAL/'policy',b)
    v.dev.capture(FINAL/'development',b)


def scenes():
    from . import hibiscus_threats_check,pidona_story_check
    control=(FINAL/'without.sfc').read_bytes()
    check(r.sha(control)==WITHOUT,'Wrong Old Town control')
    sr.paired(FINAL/'story',control,read())
    pidona_story_check.verify(FINAL/'story',control=control,image=read(),reference=pidona_story_check.ROOT)
    (FINAL/'story/index.html').write_text(pidona_story_check.gallery(FINAL/'story'))
    hibiscus_threats_check.capture(FINAL/'threats',read())
