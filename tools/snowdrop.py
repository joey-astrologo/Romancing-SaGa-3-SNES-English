"""Private staff roll and title demonstration review."""
from html import escape
from . import checkpoint,staff_roll as u,staff_roll_check as tests
base,r=u.base,u.r
ROOT=r.WORK/'snowdrop'
SHA='f31af84bf206f2ed5bcb26370f7a2b04cd2e1de99aac13e0428c938d599035ae'


def read():
    return checkpoint.staged('Snowdrop',SHA)


def review(cart):
    proof=tests.verify(cart)
    old,new=[u.folder(c)for c in (base.read(),cart)]
    body="""<h2>The 1995 staff</h2>
    <aside>All 18 cards are here in the original order. The names use the spellings in the
    remaster’s Original Staff section, set in title case. The last card splits the combined
    director credit across three lines.</aside>
    <p>These are assisted Mesen runs starting just before the staff roll. Each panel holds
    for 180 frames. All 17 battles keep their original lengths. The text takes slightly
    different times to draw, so some effects appear in different poses and the logo arrives
    12 frames earlier. The gallery includes a sample of that difference.</p>"""
    rows=[]
    labels={}
    for page,k,slot,y,ids,words in u.rows(cart):
        labels.setdefault(page,words[0])
        rows.append(f'<tr><td>{page}</td><td>{slot}</td><td>{", ".join(map(str,ids))}</td>'
                    f'<td>{escape(" · ".join(words))}</td></tr>')
    body+=checkpoint.search_table('All 63 rows and Steam references',['Card','SFC slot','Steam IDs','English'],rows)
    shots=[]
    for n,label in labels.items():
        shots.append((f'{n:02d} · '+label.rstrip(','),old/f'page{n}.png',new/f'page{n}.png'))
        if n==13:
            shots.append(('Battle 13 · lightning effect',old/'battle13.png',new/'battle13.png'))
    shots.append(('Final logo',old/'end.png',new/'end.png'))
    return 'The original staff roll',body,shots,[('Notes',r.ROOT/'docs/snowdrop.md'),
        ('Playtest progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Snowdrop',ROOT,base,u.changes,SHA,review))
