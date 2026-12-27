"""Honeydew · The fourth Abyss Gate."""
from html import escape
from .story_images import HONEYDEW as image
from . import fourth as u,fourth_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'honeydew'
SHA=image.SHA
read=image.read


def comparisons():
    titles=dict(call='A custom name',sister='Ellen',highness='Mikhail',lady='Monika',boy='The Young Boy',
                stranger='An unfamiliar voice',tyrese='Tyrese',shout='Calling Sarah',shock='Surprise',
                sarah='Sarah',destiny='Child of Destiny',leave='The Young Boy’s farewell',
                julian='A custom name',ellen='Ellen',lord='Mikhail',monika='Monika')
    for k in titles:
        for route,shot in tests.screens():
            if route!=k:
                continue
            old=shot
            if k=='leave' and shot.startswith('page'):
                old='page'+str(max(1,int(shot[-1])-1))
            yield k,titles[k]+' · '+('pause '+shot[4:] if shot.startswith('page') else 'automatic'),old,shot


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            table.append(f"<tr><th>{i:03X}</th><td>{row['number']}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'].replace('@','[leader]'))}</td></tr>")
    body="""<aside>Story spoilers. Snowberry appears on the left and Honeydew on the right.
    These Mesen comparisons run the game’s events in the opening room. The scenery and visible
    characters belong to that room. Dialogue and names follow the supplied story flags.</aside>
    <p>All 24 records appear below. Look for the change from Sarah to Miss Sarah and the four
    ways Sarah addresses the leader. The Young Boy has an extra manual page for his first speech.
    The lower panel stays open while Sarah answers above it. The three centered lines in the
    prophecy keep the original delay.</p>
    <p>Two additional runs exercised the Young Boy’s equipment transfer with space available and
    with a full bag. Both matched Snowberry. The scenes stop before the next transition.
    The subsequent conversation with Johannes still has Japanese text.</p>"""
    body+=checkpoint.search_table('Find a passage',('Event','Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'The fourth Abyss Gate',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                              ('Verification',r.ROOT/'docs/honeydew.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Honeydew',ROOT,base,u.changes,SHA,review))
