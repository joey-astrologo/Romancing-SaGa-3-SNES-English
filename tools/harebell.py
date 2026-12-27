"""Harebell · the Minstrel's old and new tales."""
from html import escape
from . import minstrel as u,minstrel_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'harebell'
SHA='b56641112a6819970bea4ffbfc1407fcba974f87031685eb2fd9510b84ad6d26'


def read():
    return checkpoint.staged('Harebell',SHA)


def comparisons():
    def pair(k,title,old,new=None):
        def page(v):
            return 'page'+str(v) if isinstance(v,int) else v
        return k,title,page(old),page(new or old)
    yield pair('recent','Care for a tune?','menu')
    yield pair('recent','The end of the verse · Julian',2)
    yield pair('recent','The invitation gets its own window',2,3)
    yield pair('recent','Joining the party',4,5)
    for k,label in zip(tests.SONGS,('Loanne','Vanguard','Aunus','Buné','Alloces')):
        yield pair(k,label+' · first beat','beat1')
        if k!='loanne':
            yield pair(k,label+' · before the final line','beat3')
        yield pair(k,label+' · final line',1 if k=='loanne' else 'end',1)
    yield pair('old','An old song','menu')
    for j in range(1,5):
        yield pair('ferdinand',f'Ferdinand · {j} of 4',f'beat{j}' if j<4 else 1,j)
    for j in range(1,6):
        yield pair('sea',f'Forneus · {j} of 5',j)
    for j in range(1,6):
        yield pair('more',f'Buné and Dora · {j} of 5',j)
    yield pair('more','The Minstrel offers to continue',6)
    yield pair('more','Hear the rest','menu')
    yield pair('stop','Decline the second half','menu')
    for j in range(1,6):
        yield pair('more',f'Dora’s fate · {j} of 5',6+j,7+j)
    for j in range(1,4):
        yield pair('relics',f'The relics · {j} of 3',j)


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            table.append(f"<tr><th>{i:03X}</th><td>{row['line']}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'].replace('@','[leader]'))}</td></tr>")
    body="""<aside>Compare Elder on the left with Harebell on the right. The Minstrel tells the stories of
    Ferdinand, Forneus, Buné and Dora. All five new verses and the list of relics are included.
    The optional second half of Dora’s story contains spoilers.</aside>
    <p>These Mesen captures use the opening room as a test setting. The first comparisons
    follow the Minstrel’s menu through recruitment. The other tests enter individual scenes.
    The English verses keep the original timed beats. Four now wait for a button at the end
    so the invitation can open separately. The invitation comparison repeats the last Japanese frame.</p>
    <p>We checked 35 Steam records in 11 scripts, 15 paired cases and 60 English screens.
    New text storage passed 242,696 reader checks and 3,072 event lookups on this build.
    Natural pub visits and reading pace remain for playtesting.</p>"""
    body+=checkpoint.search_table('Find a passage',('Event','Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'The Minstrel’s tales',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                            ('Verification',r.ROOT/'docs/harebell.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Harebell',ROOT,base,u.changes,SHA,review))
