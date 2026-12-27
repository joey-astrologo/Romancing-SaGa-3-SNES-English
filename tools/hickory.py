"""Hickory · Kyrdlund cave and Nina's rescue."""
from html import escape
from .story_images import HICKORY as image
from . import kyrdlund as u,kyrdlund_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'hickory'
SHA=image.SHA
read=image.read


def comparisons():
    def title(k,what):
        return u.voices.NAMES[u.ROUTES[k][1]]+' · '+what
    for j,old in enumerate((1,2,2,2,3,4,4,4,5),1):
        yield 'mayor',('Julian' if j in (1,5) else 'The mayor')+' · '+str(j),'page'+str(old),'page'+str(j)
    for k in ('mayor','lord','sarah','ellen','lady','group'):
        yield k,title(k,'calling after the mayor'),'end','end'
    for k in ('escape','danger','again'):
        for shot in tests.screens(k):
            yield k,title(k,'retreat'),shot,shot
    yield 'door',title('door','still locked'),'end','end'
    for j,what in enumerate(('At the door','A voice outside','Julian answers','Thanks','Who are you?',
                             'Nina introduces herself','Safe at last','Why help?','The adventurer',
                             'A reminder','The sacrifice','A question','His name','A promise'),1):
        yield 'rescue',what,'page'+str(j-(j>10)),'page'+str(j)
        if j==3:
            yield 'rescue','The rescue · timed reply','beat1','beat1'
    yield 'rescue','Nina thanks Julian','end','end'
    for j,what in enumerate(('His name','Recognition','News of Paul','Monika answers','Reunion'),13):
        yield 'paul',what,'page'+str(j-1),'page'+str(j)
    yield 'paul','Nina’s hopes','end','end'
    for k in ('friends','known'):
        for shot in ('page5','end'):
            yield k,title(k,'Nina skips her introduction' if shot=='page5' else 'farewell'),shot,shot
    for k in ('rats','chewing'):
        for j in range(1,5):
            yield k,title(k,'the rats · '+str(j)),'beat'+str(j),'beat'+str(j)


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            roles=row['roles']
            who=', '.join(u.voices.NAMES[j] for j in roles) if roles else ''
            table.append(f"<tr><th>{row['source']}</th><td>{who}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'])}</td></tr>")
    body="""<aside>Quest spoilers. Locust is on the left and Hickory on the right.
    The 18 paired Mesen tests run the cave scripts in the opening room. The backdrop and
    sprites belong to that room. Two local map jumps are bypassed in the tests only.</aside>
    <p>Compare the mayor’s speech and six different calls after him. Some Japanese panels
    appear beside several English pages so you can read the full Steam dialogue.</p>
    <p>Julian is meeting Nina for the first time. Monika already knows Paul.
    Mikhail knows both of them and Ellen knows only Nina. The game checks those two
    introductions independently. All four combinations produced the same quest flags
    as Locust. The last eight pairs show the four timed lines for two leaders.</p>
    <p>All 34 new Steam records appear in the captures. The checks covered 158 English screens
    and 70 of 122 text variants in Mesen. The compiler checked every variant and all 15
    speaker selections. Check cave movement and the actual battle during full playtesting.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Leader','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Kyrdlund and Nina',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                         ('Verification',r.ROOT/'docs/hickory.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Hickory',ROOT,base,u.changes,SHA,review))
