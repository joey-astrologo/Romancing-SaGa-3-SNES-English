"""Private combined level and mastery verification."""
from html import escape
from . import battle_mastery as m, checkpoint

base,r,g=m.base,m.r,m.growth
ROOT=r.WORK/'honeysuckle'
SHA='fffd52d641ca9f99bdebb004545e84a25fceb36b6d08537a197413ea28f9ff27'


def changes(cart):
    return g.changes(cart)+m.changes(cart)


def read():
    return checkpoint.staged('Honeysuckle',SHA)


def review(cart):
    shots=g.verify(cart)
    evidence=dict(growth=shots,awards=m.audit(cart),examples=m.verify(cart))
    pairs=[]
    seen=set()
    for key,idx,slot in shots:
        if slot in seen:
            continue
        seen.add(slot)
        pairs.append((g.labels()[slot],*(g.ROOT/h[:8]/key/f'{idx}shot.png' for h in (base.SHA,SHA))))
    names=m.names(cart)
    for idx in (16,94,214,220,244,248):
        pairs.append((names[idx],*(p/f'{idx}.png' for p in m.folders(cart,'width' if idx==214 else 'awards'))))
    rows=[f'<tr><td>{i}</td><td>FD {0x27c0+10*i:04X}</td><td>You acquire {escape(s)}</td></tr>'
          for i,s in enumerate(names)]
    table=checkpoint.search_table('Search all 256 skill and ward slots',('ID','Source','Message'),rows)
    text="""<p>Nasturtium on the left, Honeysuckle on the right. Some notices already had English in
    selected positions. The new reader uses the same full wording across party slots. The
    level messages keep WP to match Equipment. Growth examples come from assisted party and solo
    checkpoints. Each skill level is awarded by the game.</p>
    <p>All 20 growth images passed, covering 14 messages. A first trial changed later level
    rolls. The corrected build preserves every recorded roll and final party block in these
    eleven cases. Acquisitions use a separate fixture that supplies an award ID after combat.
    Twelve paired examples check the two lines including the longest ward. The table includes
    placeholders. It describes display support, without implying every entry is learnable.</p>"""
    links=[('Speech and drops',base.ROOT/'index.html'),('Commands',base.base.ROOT/'index.html')]
    return 'Level increases and new skills',text+table,pairs,links,evidence


if __name__=='__main__':
    print(checkpoint.publish('Honeysuckle',ROOT,base,changes,SHA,review))
