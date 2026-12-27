"""Vervain private build and paired gallery."""
from html import escape
from . import fairies as u, fairies_check as tests, checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'vervain'
SHA='a6ef513206564a27c679a08ff1655e1313d381f354a8f82e52529688381cc311'
SCENES=[
    ('refuse','Tea at the fairy village','menu end'),
    ('trick','Accepting the invitation','wait'),
    ('thanks','The rescued fairy','page1 page2 end'),
    ('scarlet','A second red butterfly hint','end'),
    *((f'path-{color}',color.title()+' butterfly','end') for color in ('white','yellow','blue','green','purple')),
    ('invite','Inviting the fairy','menu'),
    ('summit','Starting from the lair','menu'),('camp','Starting from camp','menu'),
    ('return','Returning or continuing','menu'),
    ('fortress','Outside the fortress','page1 end'),('foothills','At the foothills','end'),
    ('vanguard','Back on the Vanguard','page1 page2 end'),
    ('zelnam','Spoilers ahead · The eastern campaign','page1 page4 page6 page9 page12 page14 page15'),
    ('pair','Two volunteers','page16 page17 page18'),('ally','One volunteer','page17'),
    ('mission','Returning to General Yang','page8'),
    ('huang','The defenses of Huang','page1 page2 page4 page6 page7 page11 page12 end'),
    ('siege','The other report · smaller windows','page1 page2 page3 page4 page8 page10'),
    ('ready','Before the last fight','menu'),
    ('julian','Julian','page1'),('sister','Ellen calls to Sarah','page1'),
    ('luna','An edited name','page1'),('wide','The widest edited name','page1 page2'),
    ('robin','Robin','page1 page2'),('chaos','The pause before the verb','wait page1'),
    ('fear','Overcoming fear','page1'),('magic','Mystical arts','page1'),
    ('boston','Boston','page1 page2'),('elephant','The elephant','page1 page3'),
    ('flurry','Flurry','page1'),('monika','Monika','page1 end'),('ellen','Ellen','wait page1'),
    ('bune','Buné','page1')]


def earlier(key,shot):
    if key in ('thanks','wide','robin','boston','elephant') and shot.startswith('page'):
        return 'page1'
    if key in ('pair','ally','zelnam') and shot.startswith('page') and int(shot[4:])>=3:
        return 'page'+str(int(shot[4:])-1)
    if key=='vanguard' and shot=='page2':
        return 'end'
    return shot


def read():
    return checkpoint.staged('Vervain',SHA)


def review(cart):
    before=base.read()
    groups=u.groups(before)
    proof=tests.verify(cart,groups)
    rows={row['line']:row for group,_ in groups.values() for row in group}
    table=[]
    for i,lines in u.LINES.items():
        for n in lines:
            row=rows[n]
            pages=['<br>'.join(escape(t).replace('@','<b>[name]</b>') for t in page) for page in row['pages']]
            text=('<br>' if n==44973 else '<hr>').join(pages)
            kind='<br>Choice' if row['mode']=='m' else '<br>Retained' if n in (30931,30970) else ''
            table.append(f'<tr><th>{i:03X}{kind}</th><td>{n}<br>{escape(row["label"])}</td>'
                         f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    body=f"""<h2>101 new Steam records · 69 additional scripts</h2>
    <aside>Compare the two red butterfly hints and the directions for the other five colors.
    The rescued fairy follows the quest state. Another fairy draws a hint at random.
    The eastern campaign and final battle follow the Vanguard pictures. <b>These scenes and the searchable table contain spoilers.</b></aside>
    <p>Before shows Lunaria. After shows Vervain. Mesen ran {len(proof['samples'])} pairs
    with assisted starting states on Julian’s opening map. The people and scenery can belong to that map.
    The checks cover {proof['screens']} English screens, {proof['pixels']:,} foreground pixels and
    {proof['menus']} menu selections. A Japanese picture repeats where the English needs more pages.</p>
    <p>Huang had two translated records already. Both are marked in the table.
    All 103 records passed cartridge readback. Full playthroughs remain for the testing phase.</p>"""
    body+=checkpoint.search_table('Search 103 Steam records including two retained lines',('Event','Steam','Japanese','English'),table)
    pairs=[]
    for key,title,names in SCENES:
        for shot in names.split():
            label={'wait':'timed line','menu':'choices','end':'reply'}.get(shot,shot.replace('page','page '))
            pairs.append((title+' · '+label,u.folder(before,key)/(earlier(key,shot)+'.png'),
                          u.folder(cart,key)/(shot+'.png')))
    return 'Fairy village and the eastern campaign',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
            ('Test notes',r.ROOT/'docs/vervain.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Vervain',ROOT,base,u.changes,SHA,review))
