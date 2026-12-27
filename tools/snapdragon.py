"""Private selectable commands checkpoint."""
from html import escape
from . import battle_lists as lists, checkpoint

base=lists.base
r=base.r
ROOT=r.WORK/'snapdragon'
SHA='e5ec11edb5b47846a9a9f27bcb3ad20039971ae8aa50942313c02a4a7da54738'


def read():
    return checkpoint.staged('Snapdragon',SHA)


def review(cart):
    info=lists.audit(cart)
    info.update(panels=lists.verify_panels(cart),controls=lists.controls(cart))
    rows=[]
    labels=lists.entries(cart)
    for src,(offset,name) in sorted(labels.items()):
        group='Equipment or item' if src<0x1000 else 'Skill' if src<0x31c0 else (
            'Formation' if src<0x3e40 else 'Unarmed')
        art='Shared' if cart[0x640000+offset+6]!=0x64 else 'List'
        rows.append(f'<tr><td>FD {src:04X}</td><td>{group}</td><td>{escape(name)}</td><td>{art}</td></tr>')
    table=checkpoint.search_table('Search 403 command sources',('Address','Group','English','Artwork'),rows)
    pairs=[]
    for src in (0x9b1a,0x388,0x4f8,0x2b26,0x301c,0x3bc0,0x3e18,0x498):
        pairs.append((labels[src][1]+' · assisted row',
                      *(d/f'{src}.png' for d in lists.folders(cart,'list/assist'))))
    for key,name in (('spear','Long Spear and Sweep'),('punch','Punch'),('balm','Quality Balm'),
                     ('squall','Squall')):
        pairs.append((name+' · restored with B',*(d/'02.png' for d in lists.folders(cart,key))))
    body="""<p>Buttercup is on the left and Snapdragon is on the right.
    The selectable commands now use the same pointer for the initial list and after
    canceling Defend or Flee. Every name starts at the same left edge. The frame fits
    the widest command.</p><p>The first examples change the row for display only.
    The last four use normal controls from a checkpoint. There are 350 different names.
    The source table includes unassigned entries and does not predict what a particular
    party can learn. Pincer uses Steam skill 262. The Japanese version keeps it
    outside the ordinary skill list.</p>
    <details><summary>Testing and timing</summary><p>18 assisted rows and six controller sequences
    passed. Target selection, shortcuts, attacks and rewards matched Buttercup on the same frames.
    Of 5,220 samples, 489 differed only by one tick on the clocks. The first forest fight
    agreed throughout. The earlier test that changed the enemy actions is excluded.
    Spoken moves, battle notices and army commands still have separate work.</p></details>"""
    links=[('Move titles',base.ROOT/'index.html'),('Enemy names',base.base.ROOT/'index.html'),
           ('Field menus',base.base.base.ROOT/'index.html')]
    return 'Battle commands',body+table,pairs,links,info


def publish():
    return checkpoint.publish('Snapdragon',ROOT,base,lists.changes,SHA,review)


if __name__=='__main__':
    print(publish())
