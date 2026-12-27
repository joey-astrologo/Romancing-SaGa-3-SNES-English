"""Locust · Khalid and Fatima."""
from html import escape
from .story_images import LOCUST as image
from . import noor as u,noor_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'locust'
SHA=image.SHA
read=image.read


def comparisons():
    def page(n,old,title):
        return 'khalid',title+' · '+str(n),'page'+str(old) if isinstance(old,int) else old,'page'+str(n)
    for j,old in enumerate((1,2,3,4,5,7,8,9),1):
        yield page(j,old,'The Sinon tavern')
    for j in (2,3,4,5,6,7,8,9,10,11,13,15):
        label='The search' if j<13 else 'Khalid’s thought' if j==13 else 'Fatima calls Khalid'
        yield 'khalid',f'{label} · beat {j}',f'beat{j}',f'beat{j}'
    for k in ('edited','wide'):
        yield k,'Name entered by controller · '+tests.NAMES[k],'beat15','beat15'
    for j,old in enumerate((10,11,12,12,13,14,15,16,16,17,18,19,20,20,21),9):
        yield page(j,old,'Under the tree')
    for j,old in enumerate((17,17,18,18),24):
        yield page(j,'beat'+str(old),'Fatima waits for a button')
    for j in range(1,9):
        yield 'rumor','The rumor · '+str(j),'page'+str(j),'page'+str(j)
    yield 'rumor','Khalid’s answer','end','end'
    for k in ('short','long'):
        yield k,'The rumor · '+tests.NAMES[k],'page3','page3'
    yield 'again','Return visit','end','end'


def review(cart):
    data=tests.verify(cart)
    table=[]
    before=base.read()
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            ja=row['ja'].replace('*newline',' ').replace('*pause','⏸')
            en=row['en'].replace('@','[Khalid’s name]')
            table.append(f"<tr><th>{i:03X}</th><td>{row['number']}</td><td lang='ja'>{escape(ja)}</td>"
                         f"<td>{escape(en)}</td></tr>")
    body="""<aside>Opening and quest spoilers. Wintergreen is on the left and Locust on the right.
    The opening runs start from power on in Mesen and use controller input throughout.
    The City of Kings conversation uses an assisted fixture in the opening room.</aside>
    <p>Follow Khalid from the tavern into his memory. His moving calls now use two lines
    where needed. Compare the default name, Luna and eight W’s. Only the speaker who resumes
    talking clears their old text. The other panel stays visible.</p>
    <p>Fatima’s last four pages wait for a button. The Luna run waits 100 extra frames at
    each of the four prompts. All three runs rejoin the same event with matching map,
    coordinates, party, inventory and quest data. Earlier panels repeat on the left where
    Steam splits a speech. The last two use the same pre-fade frame from Wintergreen.</p>
    <p>The second conversation includes the first visit and the shorter return visit.
    The remaster places the greeting and answer in one record. Here they stay with their
    original speakers.</p>"""
    body+=checkpoint.search_table('Find a passage',('Event','Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Khalid and Fatima',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                          ('Verification',r.ROOT/'docs/locust.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Locust',ROOT,base,u.changes,SHA,review))
