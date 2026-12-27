"""Seafoam · Vanguard at night private build."""
from html import escape
from . import launch as u, launch_check as tests, checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'seafoam'
SHA='4f67aff9d8363f7b6dcad6501f6aaac93e34353ac94db7eba1bcb8115b219206'
SCENES=[
    ('night','A disturbance at night','beat4'),
    ('blood','The discovery','beat2 beat3 beat4 beat5'),
    ('bar0','The bartender’s confession','beat1 page1 page2 page3 end'),
    *((f'bar{k}',name+' · the buyer','page3') for k,name in enumerate(u.HEROES[1:4],1)),
    ('bar4','Shared reply · Sarah, Ellen, Katarina and Monika','page3'),
    *((f'item{k}',name+' · placing the figurine','page1 end') for k,name in enumerate(u.HEROES)),
    ('power','The first launch attempt','beat2 beat4 beat6 beat8 page1')]


def read():
    return checkpoint.staged('Seafoam',SHA)


def review(cart):
    groups=u.storage(base.read())
    proof=tests.verify(cart,groups)
    event={n:i for i,nums in u.LINES.items() for n in nums}
    rows=sorted((row for rr,_ in groups.values() for row in rr),key=lambda x:(event[x['number']],x['number']))
    table=[]
    for row in rows:
        n=row['number']
        text='<hr>'.join('<br>'.join(escape(line) for line in page) for page in row['pages'])
        who=', '.join(u.HEROES[i] for i in row['roles']) if row['roles'] else ('Choice' if row['mode']=='m' else 'Shared')
        table.append(f'<tr><th>{event[n]:03X}<br>{who}</th><td>{n}<br>{escape(row["label"])}</td>'
                     f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    samples=proof['samples']
    body=f"""<h2>14 new Steam entries · 26 versions checked · 6 scenes</h2>
    <aside>Watch the night scene unfold one line at a time, follow the stolen dolphin
    and compare the power warning. The earlier build switched from Japanese to English
    halfway through the warning. Both lines now use Bold.</aside>
    <p>The left image shows Samphire and the right shows Seafoam. Mesen starts each
    event separately. The night scenes use different starting maps and may show
    Julian’s party in place of the residents. The speaker flag controls the dialogue.
    The last scene stops after the unsuccessful attempt.</p>
    <p>All {len(samples)} paired cases matched the earlier delays, page counts and quest bytes.
    With the figurine in the first slot the game removed it once. With no figurine the
    event ended immediately. The checks cover {proof['screens']} screens and
    {proof['pixels']:,} text pixels, including all eight replies after placing the figurine.
    The 15 Steam IDs include one previously translated question.</p>"""
    body+=checkpoint.search_table('Search all 26 versions',('Event and speaker','Steam','Japanese','English'),table)
    before=base.read()
    pairs=[]
    for key,title,names in SCENES:
        for shot in names.split():
            label={'wait':'timed line','menu':'choices','menu2':'counteroffer','end':'reply'}.get(shot,shot.replace('page','page ').replace('beat','beat '))
            pairs.append((title+' · '+label,u.folder(before,key)/(shot+'.png'),u.folder(cart,key)/(shot+'.png')))
    return 'Vanguard at night and the stolen dolphin',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
            ('Test notes',r.ROOT/'docs/seafoam.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Seafoam',ROOT,base,u.changes,SHA,review))
