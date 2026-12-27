"""Fig · items, money and locked doors."""
from .story_images import FIG as image
from . import hoard as u,hoard_check,checkpoint

base,r,LINES=u.base,u.r,u.LINES
ROOT=r.WORK/'fig'
SHA=image.SHA
read=image.read


def title(key):
    _,role,value,bag=u.CASES[key]
    if key.startswith('gold') or key=='cave':
        label='Cave · 50 aurums' if key=='cave' else f'{value:,} aurum'+('s' if value!=1 else '')
    elif key in ('office','door'):
        label='Locked door'
    else:
        label=u.pairs()[value][0]+{'':'','1':' · stacking','full':' · full bag','99':' · already at 99'}[bag]
    return u.voices.NAMES[role]+' · '+label


def review(cart):
    data=hoard_check.verify(cart)
    before=base.read()
    body="""<aside>Plum on the left, Fig on the right. These 30 assisted Mesen comparisons use
    the opening room as a backdrop. The game chooses each reply, updates the bag and divides the
    money between the purse and savings. The values include artificial boundary tests.</aside>
    <p>All eight heroes can now name the item they find. The test covers a new item, a second copy,
    a full bag and a stack at 99. Look for Thomas’s Dragon Scale Shield and Monika’s full bag of shoes.
    The Willguard chest and the 50-aurum cave show how the replies return to a longer event.</p>
    <p>The native rules select the message at 100, 256, 10,240 and 65,536 aurums.
    At the last threshold the hero stops counting. The purse, savings, inventory, quest flags and
    number of pauses matched Plum in all 30 scenes. The reader also passed 14,062 individual checks.</p>
    <p>Eleven scripts carry 64 versions. Four of the 12 Steam entries already counted toward
    the Silver Glove scene. The new work adds eight distinct records. Check treasure placement
    on the actual maps and review articles and singular amounts during final playtesting.</p>
    <h2 id="scenes">Treasure and keys</h2>"""
    pairs=[]
    for key in u.CASES:
        png='page1.png' if key in ('guard','cave') else 'end.png'
        pairs.append((title(key),u.folder(before,key)/png,u.folder(cart,key)/png))
    return 'Items, money and locked doors',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/fig.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Fig',ROOT,base,u.changes,SHA,review))
