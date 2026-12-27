"""Private map release with the eastern list boundary repair."""
from contextlib import closing
from html import escape
import sqlite3
from . import checkpoint,world_map_check as tests
m,w,r=tests.m,tests.w,tests.r
base=w.base
ROOT=r.WORK/'edelweiss'
SHA='1caa554786024cd4147ce7dbfb284033ed062e80ca9b80fe334b0a87ee8d6445'


def read():
    return checkpoint.staged('Edelweiss',SHA)


def review(cart):
    proof=tests.verify(cart)
    ref=tests.control()
    shots=[]
    def show(label,key,file):
        paths=[m.folder(c,key)/file for c in ((base.read() if key=='travel' else ref),cart)]
        shots.append((label,*paths))
    show('Loanne · coming out of the palace','travel','t18540.png')
    show('Myules · moving the cursor west','travel','t19099.png')
    for key in ['Xuan','Huang']:
        show(key+' · eastern map, both markers unlocked',key.lower(),'t18515.png')
    body="""<h2>52 names at 64 map stops</h2>
    <aside>Use Edelweiss or a later build for the eastern map. An older character setup graphic
    occupied the byte that ends the destination list. The repaired map stops after Xuan, Huang
    and the two exits. All 22 character setup captures still match.</aside>
    <p>The first two comparisons follow Katarina’s controller route. The other comparisons use
    assisted checks. Xuan and Huang appear on their own map. The placement tests use Loanne
    as a common background, so the landmarks there stand in for other locations.
    The Japanese comparison cartridge for those tests already has the list repair.</p>
    <p>Open the directory for every placement. The coordinates describe the original marker.
    The English label moves inward at the screen edge. Holding Left reaches Myules at the same
    cursor position and the same time as before.</p>"""
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        names={i:(j,e)for i,j,e in db.execute("select slot,decoded,unity_en from slots where category='places'")}
    rows=[]
    for k,(region,_,_,i,x,y,_)in enumerate(m.STOPS):
        ja,en=names[i]
        links=[]
        for c,label in ((ref,'Before'),(cart,'After')):
            f=m.folder(c,'sweep')/f'{k}.png'
            links.append(f'<a href="../{f.relative_to(r.WORK)}">{label}</a>')
        rows.append(f'<tr><td>{region}</td><td>{i}</td><td>{escape(ja)}</td><td>{escape(en)}</td>'
                    f'<td>{x}, {y}</td><td>{" · ".join(links)}</td></tr>')
        if k in (1,46,47,54,57):
            show(en+f' · marker at {x}, {y}','sweep',f'{k}.png')
    body+=checkpoint.search_table('All 64 placements',['Map','Slot','Japanese','English','Marker','Assisted captures'],rows)
    shots.append(('Star selection · unchanged',w.ROOT/'stars-parent/stars4.png',w.ROOT/SHA[:8]/'stars/stars4.png'))
    return 'World map destinations',body,shots,[('Notes',r.ROOT/'docs/edelweiss.md'),
        ('Playtest progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Edelweiss',ROOT,base,w.changes,SHA,review))
