"""Thistle · the two reunion scenes before the final battle."""
from html import escape
from . import abyss as u,abyss_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'thistle'
SHA='3f5d33c9710af80abf41f059a0086fa84cc73c897eda043fb0f884dc9a1847f5'


def read():
    return checkpoint.staged('Thistle',SHA)


def comparisons():
    def show(key,title,old,new=None):
        def shot(x):
            return f'page{x}' if isinstance(x,int) else x
        return key,title,shot(old),shot(new or old)
    for j in range(1,4):
        yield show('julian','The reunion',j)
    for k in ('solo','monika'):
        yield show(k,'Edited name · '+tests.NAMES[k],2)
    for j,old in enumerate((4,5,5,5,6),4):
        yield show('julian','Sarah’s warning',old,j)
    for k in ('julian','khalid','monika','solo'):
        name=u.voices.NAMES[u.ROLES[k][0]]
        yield show(k,name+' · changing fate',7,9)
        if k=='khalid':
            yield show(k,name+' · changing fate continued',7,10)
    for j in range(7,10):
        yield show('julian','The power of destruction','beat'+str(j))
    for k in ('julian','monika','solo','khalid'):
        name=u.voices.NAMES[u.ROLES[k][0]]
        for j,(old,title) in enumerate(((8,'creation'),(9,'solo reply' if k=='solo' else 'group reply'),
                                        (10,'preparations'),(10,'equipment')),11):
            yield show(k,name+' · '+title,old,j+int(k=='khalid'))
    for j,old in enumerate((1,2,3,4,5,6,6,6,7),1):
        yield show('sarah','Sarah’s route · '+str(j),old,j)


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            who=', '.join(u.voices.NAMES[j] for j in row['roles']) if row['roles'] else ''
            table.append(f"<tr><th>{row['number']}</th><td>{who}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'].replace('@','[leader]'))}</td></tr>")
    body="""<aside>Final battle spoilers. Bramble is on the left and Thistle on the right.
    These assisted Mesen runs use the opening map. The scenery and actors belong to that map.
    We enter after the local door and stop before the original battle preparations.</aside>
    <p>The first route includes seven possible leaders. See the live name at three lengths,
    Khalid’s two-page response and Mikhail’s solo reply. Sarah’s route has its own conversation
    and appears at the end. Some earlier screens repeat to show every English page.</p>
    <p>All 50 English versions were checked in the ROM. Five paired runs cover 34 of those
    versions and all 23 Steam records. Two records on Sarah’s route already had English.
    The other 21 are new. The speaker column identifies the version chosen by the game.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Speaker','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'The reunion in the Abyss',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                                 ('Verification',r.ROOT/'docs/thistle.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Thistle',ROOT,base,u.changes,SHA,review))
