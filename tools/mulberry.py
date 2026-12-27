"""Mulberry · Nina and the fate of Kyrdlund."""
from html import escape
from .story_images import MULBERRY as image
from . import nina as u,nina_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'mulberry'
SHA=image.SHA
read=image.read


def comparisons():
    for shot,title in [('page1','The mayor leads the way'),('end','At the cave entrance')]:
        yield 'mayor',title,shot,shot
    for role in (0,1,2,3,7):
        yield 'paul'+str(role),u.voices.NAMES[role]+' remembers Paul','page4','page4'
    yield 'paul7','The adventurer','page4','page5'
    yield 'paul7','Nina’s question','end','end'
    for j,title in enumerate(('The sacrifice','An interruption','Wait...'),5):
        yield 'julian',title,'beat'+str(j),'beat'+str(j)
    for j,title in enumerate(('A familiar face','Not a hair','A hidden meal','How Nina escaped'),1):
        yield 'julian',title,'page'+str(min(3,j)),'page'+str(j)
    yield 'julian','Julian’s reaction','beat8','beat8'
    for j,title in enumerate(('Relief','Thanks to Julian','No more sacrifices','Leaving together'),5):
        yield 'julian',title,'page'+str(j-1),'page'+str(j)
    for k in ('edited','wide'):
        yield k,'Edited name · '+u.NAMES[k],'page5','page6'
    yield 'hold','Katarina · after two extra seconds without input','reading','reading'
    for name in u.voices.NAMES[1:]:
        for old,new,title in [('beat5','beat5','after the battle'),('page7','page8','leaving')]:
            yield name.lower(),name+' · '+title,old,new
    for role in (0,4,5,6,7):
        yield 'bye'+str(role),u.voices.NAMES[role]+' · farewell','end','end'


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for _,n,_,rows,_ in u.content(before):
        for row in rows:
            roles=row['roles']
            who=', '.join(u.voices.NAMES[j] for j in roles) if roles else ''
            label='42800 / 42875' if n==42800 else str(n)
            table.append(f"<tr><th>{label}</th><td>{who}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en']).replace('@','[leader]')}</td></tr>")
    body="""<aside>Quest spoilers. Hickory is on the left and Mulberry on the right.
    These are paired Mesen runs in the opening room. The actors and scenery belong to that room.</aside>
    <p>Nina’s question about Paul has five possible answers. The mayor’s second sentence
    now appears in English when you reach the cave. After the battle, follow Julian’s
    conversation, compare two edited names and see how each protagonist responds.</p>
    <p>Compare Katarina’s four lines after two extra seconds of waiting. The game waits
    for input before Nina interrupts. Her account of the escape takes one extra page.
    The two Japanese versions of the sacrifice line use the same English for solo and group
    in Steam. The table shows the singular Japanese wording.</p>
    <p>All 59 English variants appear in the 234 screens checked. The 24 paired tests
    include retreat, both victory outcomes and the farewell. The fixture supplies the
    battle result and skips the local map jumps. Check the full fight and map transitions
    in Phase 7.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Leader','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Nina and the fate of Kyrdlund',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                                  ('Verification',r.ROOT/'docs/mulberry.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Mulberry',ROOT,base,u.changes,SHA,review))
