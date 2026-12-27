"""Apricot · Katarina's Masquerade, Frostburg, Gwayne and the Holy Grail."""
from html import escape
from .story_images import APRICOT as image
from . import impostor as scene,frostfall as frost,impostor_check,frostfall_check,checkpoint

base,r=scene.base,scene.r
ROOT=r.WORK/'apricot'
SHA=image.SHA
read=image.read
LINES={**scene.LINES,**frost.LINES}
CHOICES=()


def comparisons():
    for j,title in [(1,'The courtyard'),(2,'An unexpected visitor')]:
        yield scene,'lady',title,f'beat{j}',f'beat{j}'
    titles=('Milord','Katarina’s name','Duty','Worry','A bodyguard','His reply','His reply continued',
            'A hesitation','Katarina answers','The sword','Always','The Masquerade','The heirloom',
            'The heirloom continued','A question','The impostor','Too slow')
    old=(1,2,3,4,5,6,6,7,8,9,10,11,12,12,13,14,15)
    for j,(prior,title) in enumerate(zip(old,titles),1):
        if j==16:
            yield scene,'lady','Realization before the disguise falls','realization','realization'
        yield scene,'lady',title,f'page{prior}',f'page{j}'
    for j,title in enumerate(('The theft','The farewell','Stop!'),10):
        yield scene,'lady',title,f'beat{j}',f'beat{j+1}'
    for key,label in [('short','One letter'),('wide','Eight wide letters')]:
        for a,b in [(2,2),(9,10)]:
            yield scene,key,label+' · '+titles[b-1],f'page{a}',f'page{b}'
    for j,title in enumerate(('A talking snowman','Keep still','Ticklish','Cover blown','Welcome to Frostburg'),1):
        p=f'page{j}' if j<=4 else 'end'
        yield frost,'snow',title,p,p
    yield frost,'duel','Gwayne’s challenge','beat1','beat1'
    for p,title in [('entrance','Entering battle'),('command','First command')]:
        yield frost,'fight',title,p,p
    for j,title in enumerate(('Gwayne remembers','The Matriarch'),1):
        yield frost,'return',title,f'page{j}',f'page{j}'
    yield frost,'grail','Leonid’s praise','page1','page1'
    yield frost,'grail','The Holy Grail','page2','page2'
    yield frost,'grail','The Grail’s history','page2','page3'
    yield frost,'grail','The receipt','page3','page4'
    yield frost,'full','No room in the bag','page3','page4'
    yield frost,'full','Leonid’s response','page3','page5'


def review(cart):
    before=base.read()
    data=dict(palace=impostor_check.verify(cart),other=frostfall_check.verify(cart))
    table=[]
    for u in (scene,frost):
        for key,(rows,_) in u.groups(before).items():
            event=0xb59 if u is scene else key
            for row in rows:
                table.append(f"<tr><th>{row['number']}</th><td>{event:03X}</td>"
                             f"<td lang='ja'>{escape(row['ja'])}</td><td>{escape(row['en'])}</td></tr>")
    body="""<aside>Kiwi on the left, Apricot on the right. Four events already had some
    English. Finishing these passages adds 27 distinct Steam records. The script count stays
    the same. In the table, @ stands for the player’s name.</aside>
    <h2>The theft in Loanne</h2>
    <p>Mesen starts just before the courtyard transfer. The visitor addresses Katarina twice.
    Compare the default name, one letter and eight wide letters. The warning now stays visible
    for an extra 67 frames before the transformation. Two more button presses fit the longer dialogue.</p>
    <h2>Frostburg, Gwayne and Castle Leonid</h2>
    <p>These assisted tests run in a stand-in room. The snowmen keep their original timing.
    Gwayne gives the player about four seconds to read before battle. Both battle pictures
    match Kiwi pixel for pixel. A separate test skips the fight to show his closing lines.
    Leonid awards one Grail with room in the bag. A full bag and a stack of 99 each kept
    their original inventory and script path.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Event','Japanese','English'),table)
    body+='<h2 id="scenes">Selected comparisons</h2>'
    pairs=[(t,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for u,k,t,a,b in comparisons()]
    return 'The Masquerade, Frostburg, Gwayne and the Holy Grail',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/apricot.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Apricot',ROOT,base,scene.combined,SHA,review))
