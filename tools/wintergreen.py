"""Wintergreen · The fifth gate and Anna’s questions in Lance."""
from html import escape
from .story_images import WINTERGREEN as image
from . import johannes as u,johannes_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'wintergreen'
SHA=image.SHA
read=image.read


def comparisons():
    for shot,title in [('beat3','Johannes hesitates'),('page1','Unfortunate news'),('page2','Julian answers'),
                       ('page3','The position of the stars'),('page4','A fifth gate'),('page5','The party gathers'),
                       ('page6','The Forgotten Lands'),('page7','The journey east'),('page8','Julian thanks Johannes'),
                       ('beat4','The rescue · Sarah'),('page9','Julian says farewell')]:
        yield 'julian',title,shot,shot
    for k,role in u.ROLES.items():
        if role==0:
            continue
        for shot,title in [('page2','the news'),('page8','thanks'),('beat4','the rescue · the boy'),('page9','farewell')]:
            if shot=='beat4' and role!=4 or role<4 and shot!='page8':
                continue
            yield k,u.voices.NAMES[role]+' · '+title,shot,shot
    yield 'forecast','Anna · the Aurora','end','end'
    yield 'about','Anna · a personal question','end','page2'
    yield 'about','Anna · her answer','end','end'
    yield 'sister','Anna · alternate introduction','end','end'


def review(cart):
    data=tests.verify(cart)
    table=[]
    before=base.read()
    for rows,_ in u.groups(before).values():
        for row in rows:
            roles=row['roles']
            who=', '.join(u.voices.NAMES[j] for j in roles) if roles else ''
            table.append(f"<tr><th>{row['number']}</th><td>{who}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'])}</td></tr>")
    body="""<aside>Story spoilers. Honeydew is on the left and Wintergreen on the right.
    These assisted Mesen runs start in the opening room. The scenery and actor sprites belong to
    that room. The scripts choose the actual dialogue from the supplied flags.</aside>
    <p>Follow Julian’s conversation, then compare the other seven protagonists.
    Sarah’s route changes the rescue target to the boy. The remaster omits her English tags for
    three replies. Both Japanese sources match Ellen in each case, so Sarah uses those official
    English lines here. All eight runs keep nine button pauses and the original timed holds.</p>
    <p>The last four pairs show Anna’s responses in Lance. The short menu leads to a personal
    question. The expanded menu lets us test her forecast and the alternate introduction.
    The latter was already in English and stays unchanged.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Leader','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Johannes and Anna',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                          ('Verification',r.ROOT/'docs/wintergreen.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Wintergreen',ROOT,base,u.changes,SHA,review))
