"""Bramble · Huang City and the eastern gate."""
from html import escape
from . import huang as u,huang_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'bramble'
SHA='b361b1e3310d7cd4c40fbc8b46bf47bdcebd6c6d59369160e95158659d348d17'


def read():
    return checkpoint.staged('Bramble',SHA)


def comparisons():
    for k,title in [('entry','At the gate'),('default','Five companions'),('other','Aliases'),
                    ('pick4','Last choice'),('diversion','Xuan'),('stop','Rooftop'),('tch','Alternate reply'),
                    ('rooftop','Child of Destiny'),('rival','Alternate threat'),('move','Departure')]:
        pages={'entry':'11 22 mm 33','rooftop':'11 12 23 24 35 46 bb','rival':'11 22 23 bb',
               'move':'11','default':'mm','other':'mm','pick4':'mm'}
        def shot(ch):
            if ch=='b':
                return 'beat4' if k in ('rival','rooftop') else 'beat1'
            return 'menu' if ch=='m' else 'page'+ch
        for a,b in pages.get(k,'bb').split():
            yield k,title+' · '+shot(b),shot(a),shot(b)


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[f"<tr><th>{i:03X}</th><td>{row['line']}</td><td lang='ja'>{escape(row['ja'])}</td>"
           f"<td>{escape(row['en'])}</td></tr>" for i,(rows,_) in u.groups(before).items() for row in rows]
    body="""<aside>Late story spoilers. Peach appears on the left and Bramble on the right.
    These are assisted Mesen captures. The gate sequence loads its own scenery. Some other
    scenes use actors from the opening room. The rooftop fight is skipped in both runs.</aside>
    <p>The first four comparisons follow one party through the gate. The Minstrel stays behind.
    The Young Boy joins. All five selections and a party with an open slot gave the same
    party, inventory and quest flags as Peach. The English menu opens 5–7 frames later.</p>
    <p>On the rooftop, Steam has extra pauses in two speeches. Some Japanese images repeat
    to show each English page. The moving cry after the battle was already in English.</p>"""
    body+=checkpoint.search_table('Find a passage',('Event','Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Huang City and the eastern gate',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                                        ('Verification',r.ROOT/'docs/bramble.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Bramble',ROOT,base,u.changes,SHA,review))
