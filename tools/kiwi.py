"""Kiwi · Spell scrolls and field conversations."""
from html import escape
from .story_images import KIWI as image
from . import scrolls as u,scrolls_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'kiwi'
SHA=image.SHA
read=image.read


def comparisons():
    for k,old,titles in [
        ('sisters',(1,2,3,4,5,7,8,11,12),('Sarah wants to leave','Ellen objects','Ellen asks Tom',
          'Grandfather’s plan','Tom explains','Ellen’s warning','Sarah objects','Sarah answers','Ellen gives in')),
        ('sinon',(1,2,3,5,6,7,8),('Rest a little longer','Back to Sinon','A large family','The village',
          'The misunderstanding','Thanks for the hospitality','Time to leave'))]:
        for j,(prior,title) in enumerate(zip(old,titles),1):
            if k=='sinon' and j==2:
                yield k,'The hesitation','beat1','beat1'
            yield k,title,f'page{prior}',f'page{j}'
    for j,k in enumerate(u.SCROLLS):
        for role in (j,7-j):
            title=u.voices.NAMES[role]+' · '+u.SPELLS[69418+75*j]
            if j==1 and role==1:
                yield k+str(role),'Thomas · before the reveal','page1','page1'
            yield k+str(role),title,'page2','page2'
    for k,t in [('muse','Muse'),('charl','Charl')]:
        yield k,'Clemens calls to '+t,'page1','page1'
        yield k,t+' answers','page2','page2'
    yield 'both','Charl answers with Muse present','page2','page2'
    for k,t in [('ake','Ake · take a break'),('akeno','Ake · keep going'),
                ('village','The village · rest'),('villageno','The village · decline')]:
        yield k,t,'menu','menu'
    for k,t in [('cargo','The 1,000-aurum delivery'),('goods','The 2,000-aurum delivery')]:
        yield k,t,'end','end'
    for j,t in enumerate(('Fullbright’s praise','The payment','The invitation to Wilmington'),1):
        yield 'reward',t,f'page{j}',f'page{j}'
    for role,name in enumerate(u.voices.NAMES):
        yield 'job'+str(role),name+' reflects on the job','end','end'


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            who=u.voices.NAMES[row['roles'][0]] if row['roles'] else ''
            table.append(f"<tr><th>{row['number']}</th><td>{i:03X}</td><td>{who}</td>"
                         f"<td lang='ja'>{escape(row['ja'])}</td><td>{escape(row['en'])}</td></tr>")
    body="""<aside>Lychee is on the left, Kiwi on the right. These assisted Mesen scenes use
    the opening room with selected quest flags. Names below the scrolls identify the voice
    chosen by the game. The party sprites belong to the fixture.</aside>
    <h2>Sarah, Ellen and Tom · the house in Faros</h2>
    <p>Two partly translated scenes now use English throughout. Ellen’s first reply stays on
    screen when she questions Tom. The Faros conversation keeps the 32-frame hesitation after
    “I-I”. Some earlier pages were already in English. Steam combines several Japanese pauses.</p>
    <h2>Finding the fusion scrolls</h2>
    <p>The spell name appears on the next press, below the sentence. All 32 combinations of
    protagonist and spell passed the script checks. The gallery shows two per spell, with
    all eight protagonists represented. The fixture stops after the unlock and before the lesson.</p>
    <h2>Rest stops, the dream and trade</h2>
    <p>Both choices work at each stop. We stop the acceptance paths before the overnight
    transition. The dream tests skip the actor animation. The deliveries pay 1,000 or 2,000
    aurums. Fullbright’s payment fills the purse and leaves the original 175 in savings.
    All eight reflections on the failed job have their own Steam wording.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Event','Voice','Japanese','English'),table)
    body+='<h2 id="scenes">Selected comparisons</h2>'
    pairs=[(t,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,t,a,b in comparisons()]
    return 'Fusion scrolls, family conversations and trade',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/kiwi.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Kiwi',ROOT,base,u.changes,SHA,review))
