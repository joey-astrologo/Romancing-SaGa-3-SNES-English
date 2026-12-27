"""Samphire · captain and dolphin private build."""
from html import escape
from . import captain as u, captain_check as tests, checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'samphire'
SHA='caceb8ece0caf5d62613d3317e579993c6e702f6ed3c17e21a97f848cb40ba93'
SCENES=[
    ('bid0','The attack on Vanguard','page1 page2 page3 page4 page6'),
    ('volunteer','Helping for free','menu end'),
    ('accept','Accepting 3,000 aurums','menu2 end'),
    ('bid0','Negotiating for 5,000','page8 page9 page10 page11 page12 page14 end'),
    ('again1','Thomas returns','page7 page11'),
    ('again7','Monika returns','page7 page11'),
    *((f'bid{k}',name+' · Vanguard','page3 page4') for k,name in enumerate(u.HEROES) if k),
    ('stairs','The hidden entrance','wait page2 page3 page4 page5 end'),
    ('room','The control room','page1 menu'),
    ('room','Mahzoz · via the diagram','page4 end'),
    ('genbu','Mahzoz · direct route','page3 end'),
    ('missing','The missing figurine','page2 page3 page4'),
    ('found0','Returning the dolphin','end'),
    ('found','Returning the dolphin · alternate line','end'),
    ('hiring','Harman and the treasure','page2 page3 page4 page5 page6 page7 page8 page9 menu page11'),
    ('full','No room left','end'),
    *((f'dolphin{k}',name+' · the dolphin','page2 page9') for k,name in enumerate(u.HEROES) if k!=6)]


def earlier(key,shot):
    if key in ('genbu','room') and shot in ('page3','page4'):
        return 'end'
    if key.startswith(('bid','again')) and shot.startswith('page'):
        page=int(shot[4:])
        if page>4:
            return 'page'+str(page-1 if page<=7 else max(7,page-3))
    return shot


def read():
    return checkpoint.staged('Samphire',SHA)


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
    amounts=''.join(f'<tr><th>{label}</th><td>{samples[key]["wallet"]:,}</td></tr>'
                    for key,label in [('volunteer','Volunteer'),('accept','Accept the first offer'),
                                      ('bid0','Ask for more'),('again1','Return to negotiate')])
    body=f"""<h2>37 new Steam records · 108 English versions · 8 scripts</h2>
    <aside>Follow the captain’s offers, compare all eight protagonists and look for
    the repaired directions to Mahzoz. Harman’s recruitment and the full-party reply come last.</aside>
    <h3>Starting with 100 aurums</h3><table><tr><th>Choice</th><th>Final balance in both builds</th></tr>{amounts}</table>
    <p>Mesen ran {len(samples)} paired cases from controlled starting states.
    The first image shows Vervain. The second shows Samphire. The fixture sets the original
    speaker flag on Julian’s map, so the sprite can differ from the speaker. Some Japanese
    pictures repeat where English needs more pages.</p>
    <p>Checks include {proof['menus']} choices and {proof['pixels']:,} foreground pixels on
    {proof['screens']} English screens. The comparison includes the quest flags, offers and
    final balance. Full gameplay routes remain for later.</p>"""
    body+=checkpoint.search_table('Search all 108 versions',('Event and speaker','Steam','Japanese','English'),table)
    before=base.read()
    pairs=[]
    for key,title,names in SCENES:
        for shot in names.split():
            label={'wait':'timed line','menu':'choices','menu2':'counteroffer','end':'reply'}.get(shot,shot.replace('page','page '))
            pairs.append((title+' · '+label,u.folder(before,key)/(earlier(key,shot)+'.png'),u.folder(cart,key)/(shot+'.png')))
    return 'The captain of Vanguard and Harman',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
            ('Test notes',r.ROOT/'docs/samphire.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Samphire',ROOT,base,u.changes,SHA,review))
