"""Begonia · Yarmouth, the bandit, the temple and the snowman."""
from html import escape
from . import shorts as u,shorts_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'begonia'
SHA='f4acb181ba565618486ca568ad1eafe5831afe49c0db1a3e62b5f320b918743a'
SCENES=[
    ('third','The third offer · Japanese v1.1 and English','menu3'),
    ('first','The first offer','menu'),('second','The second offer','menu2'),
    ('fight','Rejecting all three','page4'),
    ('exit','Wrong exit','page1'),
    ('pub','At the Seahawk','page1 page2 page5 page7 page8 page9 page10 page11 page14 page15 page16 end'),
    ('step','Robin intervenes','page1 page2 page3 menu page4 page5 page6 page7'),
    ('watch','Wait and see','menu'),
    ('robin','Recruit Robin','menu'),('decline','Send him away','menu page2'),
    ('fake','The temple','beat1 beat2 menu beat4'),
    ('death','The prayer of death','menu beat3 beat4 beat5'),
    ('sea','Looking out to sea','beat1 beat2 end'),
    ('rest','After the rescue','page2 end'),
    ('show','Show of Wonders','page1 page2 page3 page4 page5 page6'),
    ('fairy','The fairy','end'),
    ('give','Give the Everfrost Crystal','page1 page2 menu'),
    ('cold','Keep the crystal','menu page3')]


def earlier(key,name):
    if key=='pub' and name=='page16':
        return 'page15'
    if key=='show' and name=='page6':
        return 'page5'
    return name


def read():
    return checkpoint.staged('Begonia',SHA)


def review(cart):
    before=base.read()
    proof=tests.verify(cart,u.storage(before))
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            n=row['line']
            text='<hr>'.join('<br>'.join(escape(line) for line in page) for page in row['pages'])
            number='79653 + 79655' if n==79653 else str(n)
            table.append(f'<tr><th>{i:03X}</th><td>{number}<br>{escape(row["label"])}</td>'
                         f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    body=f"""<h2>70 Steam entries · 15 scripts · 20 menu selections</h2>
    <aside>The bandit promises 3,000 aurums but pays 2,745. The untouched Japanese v1.1 ROM,
    Seagrass and Begonia all took the wallet from 100 to 2,845. The English preserves the
    promise and the payout. Review this discrepancy during editing.</aside>
    <p>Each comparison shows Seagrass on the left and Begonia on the right, except for the
    first image, which uses the untouched Japanese ROM on the left. Mesen starts each
    situation from an assisted state. The two pub scripts use the Yarmouth door to the
    Seahawk. Some actors are missing in this setup, so the Japanese bubbles can appear
    offscreen. Normal triggers and speaker placement still need a playthrough.</p>
    <p>All {len(proof['samples'])} pairs match the quest bytes and choices.
    The tests check {proof['pixels']:,} foreground pixels on {proof['screens']} English screens,
    including the three offers, the handoff to battle, and keeping or giving the crystal.
    The pub and circus each gain one manual page. Their earlier images appear twice.</p>"""
    body+=checkpoint.search_table('Look up all 69 text runs',('Event','Steam','Japanese','English'),table)
    pairs=[]
    for key,title,names in SCENES:
        for name in names.split():
            label=name.replace('page','page ').replace('beat','beat ')
            old=u.r.rom_bytes() if key=='third' else before
            pairs.append((title+' · '+label,u.folder(old,key)/(earlier(key,name)+'.png'),
                          u.folder(cart,key)/(name+'.png')))
    return 'Yarmouth, the bandit and the Everfrost Crystal',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Test notes',r.ROOT/'docs/begonia.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Begonia',ROOT,base,u.changes,SHA,review))
