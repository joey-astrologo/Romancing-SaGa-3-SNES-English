"""Private Zweig tournament checkpoint."""
from html import escape
from . import bracket,bracket_check as tests,checkpoint
base,r=bracket.base,bracket.r
ROOT=r.WORK/'hollyhock'
SHA='2d9b24aa50db51989c9efffc5ba6053e0d727a956687b62410a1cf68ab3de5e8'


def read():
    return checkpoint.staged('Hollyhock',SHA)


def review(cart):
    proof=tests.verify(cart)
    parent=base.read()
    body="""<h2>The Zweig tournament</h2>
    <aside>All 16 names use Steam’s team IDs. Look for The Goblins and By the Gobs on the same page.
    Both teams have the same Japanese name. Team SaGa leaves room for the leader to raise an arm.</aside>
    <p>The first comparison starts at a saved checkpoint outside the tournament. The draw and all
    1,206 input and state samples matched. Registration dialogue belongs to the story phase.</p>
    <p>The other captures use assisted tests. Two draws reached the first fight on the same frame.
    The winner panels use forced results to check the lettering. There was a walking pose difference
    and a small change in the hall lighting during playback. See the notes for details.</p>"""
    rows=[f'<tr><td>{i}</td><td>{i+1}</td><td>{escape(ja)}</td><td>{escape(en)}</td></tr>'
          for i,(ja,en) in enumerate(bracket.labels(cart))]
    body+=checkpoint.search_table('All 16 team names',['SFC slot','Steam ID','Japanese','English'],rows)
    shots=[(title,bracket.folder(parent,mode)/file,bracket.folder(cart,mode)/file)
           for mode,file,title in [
               ('gate','t30686.png','Saved gate checkpoint · original draw'),
               ('draw','1200.png','Two teams named ゴブリンズ'),
               ('left','1350.png','Alternate roster · player on the left'),
               ('win','1350.png','Team SaGa wins · raised arm'),
               ('win','1510.png','Team SaGa wins · next pose'),
               ('final','1350.png','The Goblins win'),
               ('draw','2250.png','First fight · Tournament formation')]]
    return 'Zweig tournament',body,shots,[('Notes',r.ROOT/'docs/hollyhock.md'),
        ('Playtest progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Hollyhock',ROOT,base,bracket.changes,SHA,review))
