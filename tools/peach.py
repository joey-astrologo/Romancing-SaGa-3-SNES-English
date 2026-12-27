"""Peach · Bai Meiniang, the Zelnam Tribe and Rashkuta."""
from html import escape
from . import east as u,east_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'peach'
SHA='86f7219a0664a5813e2b7d4863378ff837e548c5071a1de2caf9bb34932ffaf8'


def read():
    return checkpoint.staged('Peach',SHA)


def comparisons():
    def pair(k,title,old,new=None):
        def page(v):
            return 'page'+str(v) if isinstance(v,int) else v
        return k,title,page(old),page(new or old)
    for j,title in enumerate(('Zhi Ling recognizes a visitor','Calling the master'),1):
        yield pair('arrival',title,f'beat{j}')
    yield pair('west','Visitors from the west',1)
    yield pair('west','Bai Meiniang’s question',2)
    for j in range(4):
        yield pair('west',f'Julian · the Flowing Sands · {j+1} of 4',3,3+j)
    for j in range(3):
        yield pair('research',f'Monika · the Flowing Sands · {j+1} of 3',3,3+j)
    for j,title in enumerate(('Surviving the crossing','The road to Xuan','An offer','General Yang')):
        yield pair('west',title,[4,5,7,8][j],7+j)
    yield pair('west','Julian’s reply',9,11)
    yield pair('research','Monika’s reply',9,10)
    yield pair('research','Interest in western magic',10,12)
    yield pair('research','Selecting a companion',11,13)
    yield pair('research','After the party change',11,14)
    yield pair('gates','The other explanation','beat3')
    yield pair('gates','Sarah’s story',3)
    yield pair('gates','Sarah’s story · continued',3,4)
    for j in range(12,15):
        yield pair('gates',('The Abyss Gates','The Sinistrals','The Child of Destiny')[j-12],f'beat{j}')
    yield pair('gates','Asking for a clue',4,5)
    yield pair('gates','Bai Meiniang’s offer',5,6)
    yield pair('gates','Sarah’s answer',6,7)
    yield pair('west','Visiting the Nefte Tribe',11,13)
    yield pair('west','A guide for the journey',12,14)
    yield pair('west','Linny',13,15)
    yield pair('west','Zhi Ling’s objection',14,16)
    yield pair('west','Zhi Ling’s reply',15,17)
    for j,title in enumerate(('The missing helmet','A stern reminder','Replacing the helmet'),1):
        yield pair('replace',title,'end',j if j!=3 else 'end')
    yield pair('nefte','A word from the Nefte','end')
    for j in (1,2,'end'):
        yield pair('zelnam','The Zelnam Tribe · '+str(j),j)
    yield pair('return','Reporting back',1)
    yield pair('return','The bargain',2)
    yield pair('return','Heading east',3)
    yield pair('return','Investigating the Zelnam Tribe',4)
    yield pair('xuan','Returning to Xuan with a companion',3)
    yield pair('xuan','A promise to discuss the gate',4)
    for p,title in [(1,'Relief'),(2,'Warriors from the West'),('end','The way home')]:
        yield pair('victory',title,p)
    for j,title in enumerate(('The Archfiend’s Armor','An aura','The missing gate','A rumor',
                              'Huang City','A question','The Emperor','An explanation','See for yourself')):
        yield pair('capital',title,[1,1,2,3,3,4,5,6,6][j],j+1)
    for k,who in [('sarah','Sarah'),('boy','The Young Boy')]:
        for j in (4,5,6):
            yield pair(k,who+' · awakening '+str(j-3),f'beat{j}')
        for j in range(1,5):
            yield pair(k,who+' · reply '+str(j),j)
    yield pair('friend','Sarah in the party',3)


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            speaker=u.voices.NAMES[row['roles'][0]] if row['roles'] else ''
            table.append(f"<tr><th>{i:03X}</th><td>{row['number']}</td><td>{speaker}</td>"
                         f"<td lang='ja'>{escape(row['ja'])}</td><td>{escape(row['en'])}</td></tr>")
    last=u.folder(cart,'boy')/'page5.png'
    body=f"""<aside>Jacaranda on the left, Peach on the right. Spoilers for the eastern quests.
    The images come from assisted Mesen runs in the opening room. The actors and scenery belong to
    that room. Some Japanese views repeat when English needs another page.</aside>
    <p>Three exchanges have eight English voices each. Search the table for a character’s name.
    The tests check all 24 voices in the ROM and sample Julian, Sarah and Monika on screen.
    These 14 pairs of runs also check the borrowed companion, their return and the replacement helmet.
    The Zelnam cases start at the story branch after battle.</p>
    <p>In Rashkuta the Young Boy’s version now holds the
    <a href="../east/{last.parent.parent.name}/boy/page5.png">last thank-you</a>
    until a button press. Check its pace in the actual town during playtesting.</p>"""
    body+=checkpoint.search_table('Find a passage',('Event','Steam','Voice','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Bai Meiniang and Rashkuta',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                              ('Verification',r.ROOT/'docs/peach.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Peach',ROOT,base,u.changes,SHA,review))
