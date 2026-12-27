"""Seagrass · The launch and the Abyss Gates private build."""
from html import escape
from . import anchors as u, anchors_check as tests, checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'seagrass'
SHA='2ba2b8ab86a3dcee4d35f78e60170a986f335beb8f64b18f63d91b52f091af56'
SCENES=[
    ('west0','Vanguard · launch','beat8 beat11 beat14 beat22 beat23 beat24'),
    ('west0','Choosing a course','page1 page2 beat25'),
    ('sail7','World’s End · alternate exchange','page1 page2 page3 beat26'),
    *((name+str(j),name.title()+' gate · first visit','menu page2 taunt')
      for j,name in enumerate(u.GATES)),
    ('light4','The light · shared reply','page2'),
    ('seawait','Leaving the gate','menu'),
    ('sea4','Approaching another gate','menu'),
    *((key,u.HEROES[i]+' · incoming Sinistral','beat2')
      for i,key in enumerate(('return0','return1','return2','return3','sea4','fire5','wind6','earth7'))),
    *((f'closed{i}',(u.HEROES[i] if i<4 else 'Shared reply')+' · gate already closed','end')
      for i in range(5))]


def read():
    return checkpoint.staged('Seagrass',SHA)


def review(cart):
    groups=u.groups(base.read())
    proof=tests.verify(cart,groups)
    event={n:i for i,nums in u.LINES.items() for n in nums}
    rows=sorted((row for rr,_ in groups.values() for row in rr),key=lambda x:(event[x['number']],x['number']))
    table=[]
    for row in rows:
        n=row.get('source',row['number'])
        text='<hr>'.join('<br>'.join(escape(line) for line in page) for page in row['pages'])
        who=', '.join(u.HEROES[i] for i in row['roles']) if row['roles'] else ('Choice' if row['mode']=='m' else 'Shared')
        table.append(f'<tr><th>{event[n]:03X}<br>{who}</th><td>{n}<br>{escape(row["label"])}</td>'
                     f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    samples=proof['samples']
    body=f"""<h2>29 new Steam entries · 14 scripts · 41 versions</h2>
    <aside>Watch the output rise, compare both courses for World’s End, then
    check the four gate menus and the responses of the eight protagonists.</aside>
    <p>Seafoam appears on the left and Seagrass on the right. Mesen starts the launch
    at the control switch. The gates start on Julian’s map with the relevant quest
    and speaker flags, so the surroundings and sprites can differ from normal play.</p>
    <p>All {len(samples)} pairs matched the original delays, manual page counts and quest bytes.
    We checked {proof['screens']} English screens and {proof['pixels']:,} text pixels.
    The {proof['menus']} selections include leaving all four gates and reaching five distinct
    battle commands. The checks stop at those commands. The fights and their aftermath
    are outside this comparison.</p>"""
    body+=checkpoint.search_table('Search all 41 versions',('Event and speaker','Steam','Japanese','English'),table)
    before=base.read()
    pairs=[]
    for key,title,names in SCENES:
        for shot in names.split():
            label={'taunt':'challenge','menu':'choices','end':'reply'}.get(shot,shot.replace('page','page ').replace('beat','beat '))
            pairs.append((title+' · '+label,u.folder(before,key)/(shot+'.png'),u.folder(cart,key)/(shot+'.png')))
    return 'Vanguard launches and the Abyss Gates',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
            ('Test notes',r.ROOT/'docs/seagrass.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Seagrass',ROOT,base,u.changes,SHA,review))
