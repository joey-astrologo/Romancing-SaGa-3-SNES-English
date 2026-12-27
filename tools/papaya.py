"""Papaya · Maximus's tower, the falling companion and the relics."""
from html import escape
from .story_images import PAPAYA as image
from . import maximus as u,maximus_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'papaya'
SHA=image.SHA
read=image.read


def comparisons():
    for page,(k,t) in zip((1,2,4,7,7,8,9,11,12,13,15,16),[('hero0','Tiberius invites Julian to pray'),('hero4','Sarah asks for Maximus'),
                ('hero1','Thomas reveals the identity of Jackal'),('hero3','Khalid questions Tiberius'),
                ('hero6','Katarina’s accusation'),('hero2','Mikhail and Tiberius'),
                ('hero0','The tower changes hands'),('hero0','Tiberius objects'),
                ('hero0','Maximus answers'),('hero0','The relics and the monsters'),
                ('hero5','Ellen asks where he went'),('hero7','Monika’s warning')]):
        yield k,t,f'page{page}'
    for k,title in [('hold','Leave someone behind'),('decline','Thomas declines'),
                    ('alone','No one to spare'),('second','The second switch'),
                    ('leave','The way back'),('stay','Katarina considers retreat')]:
        yield k,title,'menu'if k in ('hold','decline')else 'end'if k=='alone' else 'page1'
    for k,t in [('lady','Julian calls to Monika'),('royal','Mikhail calls to Monika'),
                ('lord','Julian calls to Mikhail'),('brother','Monika calls to Mikhail'),
                ('sis','Sarah calls to Ellen'),('plain','Sarah calls to Mikhail'),
                ('wide','Bai Meiniang'),('dessert','Mille Feuille')]:
        yield k,t,'end'
    for j,t in [(1,'The confrontation'),(2,'The threat'),(3,'The victory message'),
                (6,'The first three relics'),(7,'The list scrolls'),(8,'The fifth relic')]:
        yield 'relics',t,f'page{j}'


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            roles=row['roles']
            who=', '.join(u.voices.NAMES[i]for i in roles) if roles else 'All'
            if row['number'] in (75645,75651,75683,75688):
                who='Companion'
            table.append(f"<tr><th>{row['number']}</th><td>{who}</td>"
                         f"<td lang='ja'>{escape(row['ja'])}</td><td>{escape(row['en'])}</td></tr>")
    body="""<aside>Guava is on the left and Papaya on the right.
    These Mesen captures run the events in the opening room. They skip the map change,
    the fall animation and the fight. The actual locations and battle are due for playtesting.</aside>
    <h2>The confrontation</h2>
    <p>All eight protagonists retain their Steam dialogue and all sixteen pauses.
    The shared pirate reveal comes from Steam 38181. Tiberius’s reply about judgement
    was already in English. The question at the first switch stays visible above both options.</p>
    <h2>The falling companion</h2>
    <p>Sarah calls Ellen “Sis!” and Monika calls Mikhail “Brother!”.
    Mikhail calls his sister “Monika!” while Julian uses “Lady Monika!”.
    The tests cover all 42 name slots with each protagonist, including Tatyana’s eight aliases.
    Thirteen paired examples ran in Mesen. The name lookup finishes before the bubble opens.
    The Sherbert bubble opens 46 frames later. The largest measured difference was 62 frames for slot 41.
    Check these against the fall animation during the full playthrough.</p>
    <h2>The five relics</h2>
    <p>The list advances one item per press. Both versions gave the same five items.
    With a full bag, one Triones Blade joined the existing stack and the other four
    items went into storage.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Speaker','Japanese','English'),table)
    body+='<h2 id="scenes">Selected comparisons</h2>'
    pairs=[(t,u.folder(before,k)/(s+'.png'),u.folder(cart,k)/(s+'.png'))for k,t,s in comparisons()]
    return 'Maximus’s tower and the relics of the Matriarch',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/papaya.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Papaya',ROOT,base,u.changes,SHA,review))
