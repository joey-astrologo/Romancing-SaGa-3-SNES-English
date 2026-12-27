"""Walnut · Paul in the bandit hideout."""
from html import escape
from .story_images import WALNUT as image
from . import paul as u,paul_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'walnut'
SHA=image.SHA
read=image.read


def comparisons():
    for k,title in [('solo','Julian alone'),('sarah','Sarah alone'),('group','Khalid’s party')]:
        yield k,title,'page1','page1'
    for j,title in enumerate(('Returned belongings','Julian’s question','Paul’s reason'),2):
        yield 'solo',title,'page'+str(j),'page'+str(j)
    yield 'group','Khalid’s question','page3','page3'
    for j,title in enumerate(('Checking on Sarah','The escape plan','Sarah’s question',
                              'Paul explains','An introduction'),2):
        yield 'sarah',title,'page'+str(max(2,j-1)),'page'+str(j)
    yield 'rescue','Thomas · a companion triggers the rescue','page3','page4'
    yield 'full','Monika · full party','page3','page4'
    for j,title in enumerate(('Paul’s plea','Kyrdlund','Introducing himself','Thomas decides'),1):
        yield 'stranger',title,'page'+str(max(1,j-1)),'page'+str(j)
    for k in ('secret','ellen','katarina','monika'):
        hero=u.voices.NAMES[u.ROUTES[k][1]]
        for j in range(3,6 if k=='secret'else 7):
            old=max(2,j-(1 if k=='secret'else 2))
            yield k,hero+' knows Nina · '+str(j-2),'page'+str(old),'page'+str(j)
    yield 'alarm','The alarm','beat1','beat1'
    yield 'parting','Paul says goodbye','page1','page1'


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            roles=row['roles']
            who=', '.join(u.voices.NAMES[j] for j in roles) if roles else ''
            n=row['number']
            if n==73757 and roles[0]>=4:
                n=73802
            table.append(f"<tr><th>{n}</th><td>{who}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'])}</td></tr>")
    body="""<aside>Quest spoilers. Mulberry appears on the left and Walnut on the right.
    The paired Mesen runs use the opening room, so the scenery and character sprites
    differ from the hideout. This also affects the old window positions.</aside>
    <p>The first three pairs show the captors’ two solo lines and their group line.
    Paul returns the belongings and answers the hero. Compare the rescue with Sarah,
    Thomas with a qualifying companion and Monika with a full party. Paul now speaks
    in the upper window and the hero in the lower one.</p>
    <p>Thomas has never met Nina. The other four examples of Paul asking for mercy
    show what happens if the hero knows her. The last pairs show the alarm and farewell.</p>
    <p>All 15 Steam records appear across 58 checked screens. The compiler checked
    41 text variants and Mesen showed 26 of them. The tests compare quest flags,
    waits and the handoffs to recruitment and removal. The actual party changes and
    map travel still need a full playthrough.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Leader','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Paul in the bandit hideout',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                                  ('Verification',r.ROOT/'docs/walnut.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Walnut',ROOT,base,u.changes,SHA,review))
