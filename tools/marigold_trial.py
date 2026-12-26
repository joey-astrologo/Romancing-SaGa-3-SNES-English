"""Rejected speech pilot. Retain the four controls for palace regressions."""
from . import verbena as v, pidona_story as story, pidona_story_run as sr
from . import hibiscus_threats as threats, verbena_robin as robin, verbena_speed as speed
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
    pair=robin.apply(lone)
    check(r.sha(join(base,base,sx))==sr.SHA and r.sha(join(base,base,tx))==threats.SHA
          and r.sha(lone)==speed.SHA and r.sha(pair)==robin.SHA,'Changed Marigold source')
    control=join(base,base,sx+tx)
    title=speed.apply(control)
    final=robin.apply(title)
    without=join(pair,base,tx)
    check(join(without,base,sx)==join(pair,base,sx+tx)==final,'Order-dependent edits')
    return without,control,title,final


SHA='4d5f1b847420e641e12863d23cd7dff7d6083ccbd95fcdde53ab5f5a5dbb864d'
WITHOUT='4da7b329214c10fd73e046c1a6e12ff1c7771ce3429aa2054ee4ef7dc5948a5c'
CONTROL='2e9c08119661a76535d5339719de2227195f47866375600f73893797e87ce8dd'
TITLE='363577c1988ae314657fc542d9f4868ea94f1c284018f1bddf5cec9308f3e4e8'
IPS='873bc246032a8694d2403b508944cdd19d888f866323a9e24e12a6d558df3f01'
FINAL=ROOT/SHA[:8]


def read():
    b=(FINAL/'test.sfc').read_bytes()
    check(r.sha(b)==SHA,'Changed Marigold image')
    return b


def pilot():
    from . import verbena_speed_run
    images=build()
    check(tuple(map(r.sha,images))==(WITHOUT,CONTROL,TITLE,SHA),'Changed Marigold controls')
    FINAL.mkdir(parents=True)
    for name,image in zip(('without','control','title','test'),images):
        (FINAL/(name+'.sfc')).write_bytes(image)
    verbena_speed_run.record(FINAL/'speed',*images[1:3])
    robin.record(FINAL/'robin',*images[2:])


def battle_gallery():
    from . import verbena_speed_review as review
    control,title=[(FINAL/(k+'.sfc')).read_bytes()for k in ('control','title')]
    check((r.sha(control),r.sha(title))==(CONTROL,TITLE),'Wrong battle controls')
    return review.publish(FINAL/'battle-report',FINAL/'speed',FINAL/'robin',control,title,read())


def regression():
    """Repeat only the earlier routes that distinguish this overlay."""
    from . import pidona_story_check
    b=read()
    without=(FINAL/'without.sfc').read_bytes()
    check(r.sha(without)==WITHOUT,'Changed story control')
    sr.paired(FINAL/'story',without,b)
    pidona_story_check.joined()
    (FINAL/'story/index.html').write_text(pidona_story_check.gallery(FINAL/'story'))
    n=v.prev.prev.routes.n
    for key in n.CASES:
        n.capture(FINAL/'routes/narcissus'/key,b,key,45)
