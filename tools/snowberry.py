"""Snowberry · protagonist epilogues and the theatre recital."""
from html import escape
from . import epilogue as u,epilogue_check as tests,checkpoint
from .fennel_preview import pic

base,r=u.base,u.r
ROOT=r.WORK/'snowberry'
SHA='629b98e227b22f2c44343ed27c10afd6e894fc5252f18d2d7ee697c8a5eceff6'
TITLES={'return':'Katarina · The Masquerade','proposal':'Katarina · The proposal',
        'release':'Julian · Palace life','home':'Julian · Coming home','baron':'Julian · Baron of Loanne',
        'monika':'Monika · The betrothal','marriage':'Monika · Baron of Loanne',
        'ellen':'Ellen · The sisters','sisters':'Sarah · The sisters','sarah':'Sarah · Goodbye',
        'sinon':'Thomas · Grandfather’s estate','trade':'Thomas · The trading company',
        'miracle':'Khalid · The miracle','memory':'Khalid · The promise',
        'shadow':'Mikhail · The double','duke':'Mikhail · Duke of Loanne','king':'Mikhail · King of Loanne',
        'song':'The final stage recital'}


def read():
    return checkpoint.staged('Snowberry',SHA)


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            who=u.NAMES[row['actor']] if row['actor'] is not None else ''
            table.append(f"<tr><th>{row['number']}</th><td>{who}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'].replace('@','[leader]'))}</td></tr>")
    body=['''<aside>Ending spoilers for all eight protagonists. The left column shows Thistle and the
    right shows Snowberry. Select an ending below. Click a screenshot to open it at its native size.</aside>
    <p>These Mesen runs start at the ending selector with a supplied leader, name and event flags.
    The game loads the maps and performs each scene automatically. The opening party’s sprites
    can appear in place of the final cast. No buttons advance the text.</p>
    <p>There are 104 comparisons. The times show how long the script waits after drawing the line.
    Text can remain visible as the next line appears. Several English pages share a Japanese screen.
    The final stage recital uses a deliberately wide name to check the available space.</p>''',
    checkpoint.search_table('Search all 81 versions',('Steam','Leader variant','Japanese','English'),table),
    '<nav id="scenes">']
    body.extend(f'<a href="#{key}">{escape(title)}</a>' for key,title in TITLES.items())
    body.append('</nav>')
    for key,title in TITLES.items():
        body.append(f'<h2 id="{key}">{escape(title)}</h2><p>Player name · {tests.leader(key)}'
                    ' &nbsp; <a href="#scenes">All endings ↑</a></p>')
        for item in data['samples'][key]:
            a,b=item['before'],item['after']
            body.append('<section>'+pic(ROOT,u.folder(before,key)/f'beat{a}.png','Thistle')+
                        pic(ROOT,u.folder(cart,key)/f'beat{b}.png',
                            f"Snowberry · {item['record']} · {item['frames']/60:.2f} s")+'</section>')
    return 'The eight epilogues',''.join(body),[],[('Progress',r.WORK/'cumin/progress.html'),
                                                   ('Verification',r.ROOT/'docs/snowberry.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Snowberry',ROOT,base,u.changes,SHA,review))
