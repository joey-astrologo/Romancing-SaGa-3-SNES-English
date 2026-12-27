"""Lychee · Loanne's defense and the merchant rewards."""
from html import escape
from .story_images import LYCHEE as image
from . import campaign as u,campaign_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'lychee'
SHA=image.SHA
read=image.read


def comparisons():
    yield 'swamp','Orders and the Sitrep option','menu','menu'
    for j in (1,2):
        yield 'swamp',f'The swamp · {j}',f'page{j}',f'page{j}'
    for k,t in zip(u.BRIEFS,('The swamp · 3','Trebuchets','Troop strength','Morale','The air battle',
                            'The Pappenheim soldiers','The false baron','Forest tactics','Changing terrain')):
        if k=='soldiers':
            yield k,'The Pappenheim army','end','page1'
        yield k,t,'end','end'
    for key,title in zip(tests.OFFICERS,('Bradley','Collins','Patton')):
        yield key,'Defend the outpost · '+title,'menu','menu'
    for key,title in [('charge','Rally the troops'),('reinforce','Reinforcements'),('retreat','The withdrawal'),
                      ('peace','The treaty'),('loanne','For Loanne!'),('west','Victory in the west'),('victory','After defeat')]:
        if key=='charge':
            yield key,'The charge','end','page1'
        name='page1' if key=='loanne' else 'end'
        yield key,title,name,name
    for key,t,prior in [('league','The Abyss League',(1,1,2,3)),('war','The war continues',(1,1,2)),
                        ('goods','The contraband trade',(1,1,2,3))]:
        for j,old in enumerate(prior,1):
            yield key,f'{t} · {j}',f'page{old}',f'page{j}'


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[f"<tr><th>{row['number']}</th><td>{i:03X}</td><td lang='ja'>{escape(row['ja'])}</td>"
           f"<td>{escape(row['en'])}</td></tr>" for i,(rows,_) in u.groups(before).items()for row in rows]
    body="""<aside>Papaya on the left and Lychee on the right. These Mesen comparisons
    use the opening room with campaign and merchant flags set for each conversation.
    We skipped map and combat transitions. The actual battles and route through the quests
    remain for playtesting. Some original pages appear twice where the English needs another pause.</aside>
    <h2>Orders and the defense of Loanne</h2>
    <p>All nine reports open through Sitrep. Standby exits without a briefing.
    The three officers appear below the question. Each choice sets the same officer number
    and keeps both 64-frame delays. The victory and defeat branches agree with Papaya.</p>
    <h2>Payments</h2>
    <p>The test party starts with 175 aurums. Both 10,000 rewards
    fill the purse and leave 175 in savings. The 20,000 reward leaves 10,175 in savings.
    The treaty adds 500,000 to the reserve on success. No inventory slots changed.</p>
    <h2>Room for the next scenes</h2>
    <p>The cartridge stays at 8 MiB. Eight more banks leave 158,632 usable bytes for field
    dialogue after this build. The largest free stretch grew from 488 to 2,584 bytes.
    Checks cover the new reader, earlier field text, all script lookups and the Help pages.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Event','Japanese','English'),table)
    body+='<h2 id="scenes">Selected comparisons</h2>'
    pairs=[(t,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,t,a,b in comparisons()]
    return 'The defense of Loanne and merchant rewards',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/lychee.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Lychee',ROOT,base,u.changes,SHA,review))
