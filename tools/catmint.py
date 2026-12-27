"""Catmint, field choices and shared replies."""
from html import escape
from . import town_choices as u, town_choices_check as tests, checkpoint

base,r = u.base,u.r
ROOT = r.WORK/'catmint'
SHA = 'b34529c1f470c34007789b069e0b5cfd378bcdb0c7de4173d001d11f135bf123'
LABELS = dict(pub='Podorui · three choices',early='Podorui · two choices',
              snow='Snow Den',escort='The escort',mayor='The mayor',offer='The offer',
              moses='Moses',east='Xuan · three choices',restricted='Xuan · two choices',
              deal='Faros',cargo='Yarmouth',robes='The robes',mini='Mini Bar',
              small='Kyrdlund · small window',large='Kyrdlund · large window',
              nina='Nina',paul='Paul',nefte='Nefte',entry='At the entrance',
              hill='Outside town',baby='The baby',pier='Pier sign')


def read():
    return checkpoint.staged('Catmint',SHA)


def review(cart):
    before = base.read()
    groups = u.groups(before)
    proof = tests.verify(cart,groups)
    table = []
    for i,(rows,_) in groups.items():
        for row in rows:
            text = '<hr>'.join('<br>'.join(map(escape,page)) for page in row['pages'])
            kind = '<br>Choice' if row['mode']=='m' else ''
            table.append(f'<tr><th>{i:03X}{kind}</th><td>{row["line"]}<br>{escape(row["label"])}</td>'
                         f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    body = f"""<h2>73 scripts · 67 choices and 78 other passages</h2>
    <aside>Compare the two versions of each pub menu and the shared reply in both Kyrdlund windows.
    Search by place, text or Steam line number below. Horizontal rules mark page turns.</aside>
    <p>We triggered 22 conversations on Julian’s opening map in Mesen.
    The background and people belong to that map. The game runs the actual dialogue and choices.
    Each sample reached the expected destination with matching quest flags.
    We checked {proof['pixels']:,} foreground pixels on {proof['screens']} English screens.
    Natural placement and complete routes remain for playtesting.</p>
    <p>Where English takes an extra page the Japanese picture repeats.
    The two versions of Nina’s longer reply split at different words.</p>"""
    body += checkpoint.search_table('Search all 145 records',('SFC','Steam','Japanese','English'),table)
    pairs = []
    shots = tests.pictures()
    for key,label in LABELS.items():
        for k,name in shots:
            if k!=key:
                continue
            old = 'end' if key in ('small','large','hill','paul') else name
            if key=='nina' and name=='page5':
                old='page4'
            caption = label+' · '+name.replace('page','page ').replace('end','last page').replace('wait','greeting')
            pairs.append((caption,u.folder(before,key)/(old+'.png'),u.folder(cart,key)/(name+'.png')))
    return 'Town choices and replies',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
        ('Test notes',r.ROOT/'docs/catmint.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Catmint',ROOT,base,u.changes,SHA,review))
