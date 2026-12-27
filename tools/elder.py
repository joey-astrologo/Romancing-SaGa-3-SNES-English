"""Elder · the Professor and the Moses gate pass."""
from html import escape
from . import professor as u,professor_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'elder'
SHA='e3c8e7e192c3ff1cbf79c48997111a1922edee989f0cd7a960aa1e23709455df'


def read():
    return checkpoint.staged('Elder',SHA)


def comparisons():
    def pages(key,title,*pairs):
        def name(x):
            return 'page'+str(x) if isinstance(x,int) else x
        for old,new in pairs:
            label=name(new).replace('page','page ').replace('beat','beat ').replace('line','line ')
            yield key,title+' · '+label,name(old),name(new)
    yield from pages('meeting','At the mansion',(1,1),(1,2),(2,3),(3,4))
    yield from pages('dance','The Professor performs',('line1','line1'),('line2','line2'),
                     ('beat4','line3'),('line3','line5'),('beat10','beat10'),('beat16','beat16'),(1,1))
    yield from pages('dance','A supernova',(2,2),(2,3),(3,4),(4,5),(5,6))
    yield from pages('dance','A certified genius',('beat24','beat24'),('beat25','beat25'),('beat26','beat26'),(6,7))
    yield from pages('dance','Julian’s answer',(7,8),(8,9),(9,10),(10,11))
    yield from pages('star','Sarah’s answer',(9,10),(10,11),(11,12),(11,13))
    yield from pages('room','The secret room',(1,1),(1,2),(2,3))
    yield from pages('job','A new commission',(1,1),('end',2),('end','end'))
    yield from pages('pet','A recovered pet',(1,1),('end','end'))
    yield from pages('four','The fourth pet',('beat1','beat1'),(2,2),(3,3),('end','end'))
    yield from pages('rat','Algernon',(1,1),(2,2),(3,3),(4,4),(6,5),(7,6),('end','end'))
    yield from pages('rat5','Ellen’s questions',(3,3),(6,5))
    yield from pages('rat7','Monika’s questions',(3,3),(5,5),(6,6))
    yield from pages('cheer','The machine',(1,1),(3,2),(4,3),(5,4),(7,5),('menu','menu'))
    yield from pages('space','Give her space',('menu','menu'))
    yield from pages('machine','Mikhail comforts her',(8,6))
    yield from pages('kind','Monika comforts her',(8,6))
    yield from pages('cheer','Thomas comforts her',(8,6),(8,7),(9,8),(10,9))
    yield from pages('cheer','A change of heart',('beat4','beat4'),('beat5','beat5'),('beat6','beat6'),
                     (11,10),(12,11),('end','end'))
    yield from pages('reward','After the chase',('end','end'))
    for role,name in enumerate(u.voices.NAMES):
        yield from pages('gate'+str(role),'Moses · '+name,(1,1))


def review(cart):
    before=base.read()
    proof=tests.verify(cart,u.storage(before))
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            text='<hr>'.join('<br>'.join(escape(line) for line in page) for page in row['pages'])
            roles=row['roles']
            speaker=' / '.join(u.voices.NAMES[k] for k in roles) if roles else row['label']
            numbers=', '.join(map(str,row.get('ids',(row['number'],))))
            table.append(f'<tr><th>{i:03X}</th><td>{numbers}<br>{escape(speaker)}</td>'
                         f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    body=f"""<h2>The Professor takes the stage</h2>
    <aside>Compare Mullein on the left with Elder on the right. The dance uses 63 short Steam
    fragments on nine scrolling lines. The last word finishes at the first manual pause,
    ten frames later in English. All movement and delay commands in the performance match.</aside>
    <p>These are stills from assisted Mesen runs. Some comparisons repeat a Japanese image
    where the English needs another page. The dance runs from its own event entry. The introduction
    and dance each stop at the original scene handoff. Check the natural transition during playtesting.</p>
    <p>We added 111 Steam records across 11 scripts. Two of those scripts already had one translated
    line each. Both earlier lines remain in English. The {len(proof['samples'])} paired cases compare
    both choices and the quest bytes. The English checks cover {proof['pixels']:,} foreground pixels
    across {proof['screens']} screens. The eight Moses replies appear at the end.</p>"""
    body+=checkpoint.search_table('Look up text, cues and speaker variants',('Event','Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(old+'.png'),u.folder(cart,k)/(new+'.png'))
           for k,title,old,new in comparisons()]
    return 'The Professor and the Moses gates',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Test notes',r.ROOT/'docs/elder.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Elder',ROOT,base,u.changes,SHA,review))
