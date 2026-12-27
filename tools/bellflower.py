"""Bellflower, an initial Phase 5 batch of town conversations."""
from html import escape
from . import residents as u, residents_check as tests, checkpoint

base,r = u.base,u.r
ROOT = r.WORK/'bellflower'
SHA = '4827dd897dfdb4ad0c5eff828db2525866cad7ff60a694fee31f88772a940066'
LABELS = {0x008:'Kyrdlund · a worried parent',0x04d:'Flowing Sands · two flag changes',
          0x079:'Podorui · life near the castle',0x0a1:'The Everfrost Crystal',
          0x0ba:'Undersea Palace · the coordinates',0x0ef:'Rashkuta · the missing boy',
          0x5c6:'The Professor · an unexpected visit',0x66a:'Undine and Volcano',
          0x6b1:'Ake · figures in the jungle',0x5d8:'Vanguard · the captain',
          0x981:'Lance · Johannes’s sister'}


def read():
    return checkpoint.staged('Bellflower',SHA)


def review(cart):
    before = base.read()
    rows = u.source(before)
    proof = tests.verify(cart,rows)
    table = []
    for i,row in rows.items():
        text = '<hr>'.join('<br>'.join(map(escape,page)) for page in row['pages'])
        table.append(f'<tr><th>{i:03X}</th><td>{row["line"]}<br>{escape(row["label"])}</td>'
                     f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    body = f"""<h2>86 conversations · 118 English pages</h2>
    <aside>Each entry keeps the Steam wording and the original SFC speaker and quest commands.
    The table shows the actual line breaks. A horizontal rule separates pages.</aside>
    <p>These are assisted Mesen comparisons. The test starts the selected conversation
    on Julian’s opening map, so the background and people in the pictures belong to that map.
    The game draws the text and processes the choices of reply based on the story flags.
    The left picture repeats when English takes an extra page.</p>
    <p>All 11 comparisons reached the expected script end with matching quest flags.
    We checked all {proof['captured_pixels']:,} foreground pixels on {proof['captured_pages']} English pages.
    Full scene context and natural routes remain for later testing.</p>"""
    body += checkpoint.search_table('Search all 86 conversations',
                                    ('SFC','Steam','Japanese','English'),table)
    pairs = []
    for i in (0x079,0x0ef,0x008,0x04d,0x0a1,0x0ba,0x5c6,0x66a,0x6b1,0x5d8,0x981):
        row = rows[tests.TARGETS.get(i,i)]
        count = len(row['pages'])
        for j in range(count):
            old = f'page{j+1}' if j<row['native'] else ('page1' if row['wait'] else 'end')
            name = LABELS[i]+(f' · {j+1} of {count}' if count>1 else '')
            pairs.append((name,u.folder(before,i)/(old+'.png'),u.folder(cart,i)/(tests.picture(row,j)+'.png')))
    return 'Town conversations',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
        ('Test notes',r.ROOT/'docs/bellflower.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Bellflower',ROOT,base,u.changes,SHA,review))
