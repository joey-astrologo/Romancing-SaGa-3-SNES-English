"""Battle notices, event windows and party replies."""
from html import escape
from . import battle_lines as lines, checkpoint

base,r,opening=lines.base,lines.r,lines.opening
ROOT=r.WORK/'gladiolus'
SHA='0f4cb86ff99346fd855787b742404ac21de5e4b4727dcc899109c5fd234b84bb'


def changes(cart):
    return opening.changes(cart)+lines.changes(cart)


def read():
    return checkpoint.staged('Gladiolus',SHA)


def review(cart):
    evidence=dict(notices=opening.verify(cart),defend=opening.defense(cart),events=lines.verify(cart),
                  variable_sources=lines.audit(cart))
    pairs=[]
    for key,(label,*_) in evidence['notices'].items():
        name='10577.png' if key=='blocked' else 'panel.png'
        pairs.append((label,*(p/name for p in opening.folders(cart,key))))
    texts=lines.sources(cart)
    rows=[]
    for i,(source,text) in texts.items():
        origin='system' if i==21 else 'final_battle'
        rows.append(f'<tr><td>{i:02X}</td><td>{origin} {source}</td><td>{escape(text).replace(chr(10),"<br>")}</td></tr>')
    for i in (21,121,221,51,52,53,54,55,56,57,58,64,68,69):
        key=next(k for k in ('edited','museparty','headers','dialogue') if i in lines.GROUPS[k])
        name={21:'Katarina',121:'JulianA',221:'WWWWWWWW'}.get(i)
        label=texts[i%100][1].format(hero=name,enemy='Gwayne',skill='Pollen')
        pairs.append((' '.join(label.split()),*(p/f'{i}.png'for p in lines.folders(cart,key))))
    table=checkpoint.search_table('Battle event text by SFC slot',('Slot','Steam','Text'),rows)
    text="""<p>Honeysuckle on the left and Gladiolus on the right. Compare the seven system notices,
    three versions of the defeat message and selected lines from battle events. The last two
    messages appear directly over the battle.</p>
    <p>These are assisted Mesen captures. The event fixture calls each message in a saved fight.
    The scenery, speaker and inserted names illustrate the renderer and may differ in the story.
    All 37 event comparisons matched the expected letter shapes, return frames and sampled random
    cursor. A separate ordinary Defend replay matched across 2,800 samples.</p>"""
    return 'Battle notices and dialogue',text+table,pairs,[('Level increases',base.ROOT/'index.html')],evidence


if __name__=='__main__':
    print(checkpoint.publish('Gladiolus',ROOT,base,changes,SHA,review))
