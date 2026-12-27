"""Private Feverfew build and comparison."""
from html import escape
from . import voyages as u, voyages_check as tests, checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'feverfew'
SHA='397979a9c0292aa3185cb9d2f73aa23a7be278ff179428ead15e09885fede47f'
LABELS=dict(job='Negotiating the hunt',lake='Accepting the job',payment='Asking about payment',
            ship='Ship to Kyrdlund',busy='Before the job is finished',genbu='Finding sorcerers',
            theft='The missing dolphin',evacuated='Vanguard evacuation',island='The first position',
            mainland='The second position',palace='Undersea Palace available',
            depths='Diving for the palace',surfaced='Back on the surface',port='Ferry to World’s End',
            herman='Black Sparrow’s treasure',first='120 aurums',second='160 aurums',third='200 aurums',
            fourth='100 aurums and the dolphin',recruit='Inviting Black',crew='A full party',
            coral='Red coral · Herman',jackal='Red coral · Black',short='Without the coral',
            passage='Hidden room',gwain='Mountain encounter',bune='After Buné',
            warning='A warning',guest='A return visit',gold='The reward')
LABELS['return']='Undersea Palace from the second position'


def read():
    return checkpoint.staged('Feverfew',SHA)


def review(cart):
    before=base.read()
    groups=u.groups(before)
    proof=tests.verify(cart,groups)
    table=[]
    for i,(rows,_) in groups.items():
        for row in rows:
            text='<hr>'.join('<br>'.join(map(escape,page)) for page in row['pages'])
            if row['mode']=='variant':
                text='Would you<br>recognize him?<hr>Think you could<br>recognize him?'
            kind='<br>Choice' if row['mode']=='m' else ''
            table.append(f'<tr><th>{i:03X}{kind}</th><td>{row["line"]}<br>{escape(row["label"])}</td>'
                         f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    body=f"""<h2>Vanguard, the Arctic Lake and Black Sparrow’s treasure</h2>
    <aside>121 new Steam records in 55 scripts, including 52 selectable answers.
    Compare the two versions of the red coral question, three positions on the sea chart,
    and the two mountain visits. Search the complete list below.</aside>
    <p>These are assisted Mesen captures on Julian’s opening map. The people, locations and
    backgrounds belong to that map. We supplied initial flags and party size where needed.
    The game handled the choices, callbacks and quest flags. When the English needs an extra page
    the Japanese frame repeats. The horizontal lines in the table separate pages or speaker variants.</p>
    <p>Across 32 paired samples, the checks matched all 27 selections and all 256 quest bytes
    at entry and return. We compared {proof['pixels']:,} foreground pixels on {proof['screens']}
    English screens covering {proof['captured_records']} records. Full travel routes, battles
    and placement on the original maps remain for playtesting.</p>"""
    body+=checkpoint.search_table('Search all 121 records',('SFC','Steam','Japanese','English'),table)
    pairs=[]
    for key,names in [('job','menu page2 menu2 page4 menu3'),('payment','page2 page3 end'),
                      ('lake','page4 page5'),('ship','menu'),('busy','end'),
                      ('genbu','page2 end'),('theft','page1 page2 page3 page4 page5 end'),
                      ('evacuated','end'),('island','menu'),('palace','menu'),('mainland','menu'),
                      ('return','menu'),('depths','menu page2 menu2 menu4'),('surfaced','end'),
                      ('port','menu'),('herman','menu'),('first','menu'),('second','menu'),
                      ('third','menu'),('fourth','page2 menu'),('short','menu'),('crew','end'),
                      ('coral','menu page1 page2 page3 end'),('jackal','menu page3 page4 end'),
                      ('passage','page1'),('gwain','page1 menu'),('bune','page1'),('warning','page1'),
                      ('guest','page2 end'),('gold','page3 end')]:
        for name in names.split():
            old={('guest','page2'):'end',('gold','page3'):'page2'}.get((key,name),name)
            detail=name.replace('page','page ').replace('menu','choices ').replace('end','reply').strip()
            pairs.append((LABELS[key]+' · '+detail,u.folder(before,key)/(old+'.png'),
                          u.folder(cart,key)/(name+'.png')))
    return 'Voyages and requests',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
           ('Test notes',r.ROOT/'docs/feverfew.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Feverfew',ROOT,base,u.changes,SHA,review))
