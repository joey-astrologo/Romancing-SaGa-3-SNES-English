"""Lunaria, party invitations and quest conversations."""
from html import escape
from . import recruits as u, recruits_check as tests, checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'lunaria'
SHA='bb9427c6b43e18cc24d1333ea2929c89d3c0284f916d618f7016d400592c14bc'
# Each page pair names the same part of the conversation on Feverfew and Lunaria.
SCENES=[
    ('katarina','The hairstyle question · Katarina','menu'),
    ('leave','The hairstyle question · Luna','menu'),
    ('wide','The hairstyle question · eight W’s','menu'),
    ('ellen','Julian’s request · Ellen','page1 menu'),
    ('luna','Julian’s request · Luna','page1 menu'),
    ('link','Zhi Ling · first trip west','end'),
    ('return','Zhi Ling · returning west','end'),
    ('nefte','Zhi Ling · the helmet','page1 page2 page3 page4'),
    ('first','Boston · first trip','end'),
    ('second','Boston · another trip','end'),
    ('boston','Boston · boarding','menu'),
    ('flurry','Flurry · the search','menu end'),
    ('blade','Flurry · party full','end'),
    ('ice','Flurry · with the blade','menu'),
    ('khalid','Khalid','menu'),('paul','Paul · introduction','menu'),
    ('again','Paul · meeting again','menu'),('boy','The boy','menu end'),
    ('grail','The Holy Grail','menu'),('mikhail','Mikhail','menu'),
    ('minstrel','The Minstrel','page1 page2 page3'),
    ('artifacts','The Professor’s pets','page1 page2 end'),
    ('elevator','The elevator','page1 page2 page3 menu'),
    ('sultan','The tomb and the Khamsin','page1 page2 page3 page4 menu'),
    ('proof','Proof of worth','page2 menu2'),
    ('hunter','Trial of hunters','page1 page2'),
    ('royalty','Trial of royalty','page2 page3 page4 page5'),
    ('trial','Trial of hardship','menu'),
    ('lance','Lance · the Matriarch','page1 menu page3 page7 end'),
    ('accept','Accepting the challenge','page3 page4 end'),
    ('door','The ring and the door','page2 page4 end'),
    ('gates','The Abyss Gates','menu page4 page7 page15 page16 page17 page18 page19'),
    ('history','Huang and the eastern gate','page1 page3 page4 page7'),
    ('letter','The Chief Commander’s letter','page1 page2 page3'),
    ('guard','Huang · room for another member','menu'),
    ('full','Huang · full party','menu'),
    ('yan','Yang Fan’s second question','menu2'),
    ('strategy','Starting the operation','end')]


def earlier(key,shot):
    if not shot.startswith('page'):
        return shot
    page=int(shot[4:])
    if key=='gates':
        return 'page'+str(2 if page==4 else page-4)
    numbers={'nefte':[1,1,2,3],'minstrel':[1,1,2],'artifacts':[1,1],
             'elevator':[1,1,2],'hunter':[1,1],'accept':[1,2,3,'end'],
             'door':[1,2,2,3],'history':[1,2,2,3,4,5,5]}
    n=numbers[key][page-1] if key in numbers else page
    return 'end' if n=='end' else f'page{n}'


def read():
    return checkpoint.staged('Lunaria',SHA)


def review(cart):
    before=base.read()
    groups=u.groups(before)
    proof=tests.verify(cart,groups)
    table=[]
    for i,(rows,_) in groups.items():
        for row in rows:
            pages=['<br>'.join(escape(t).replace('@','<b>[name]</b>') for t in page) for page in row['pages']]
            text=('<br>' if row['line']==31157 else '<hr>').join(pages)
            kind='<br>Choice' if row['mode']=='m' else ''
            table.append(f'<tr><th>{i:03X}{kind}</th><td>{row["line"]}<br>{escape(row["label"])}</td>'
                         f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    body=f"""<h2>116 Steam records · 46 scripts · 51 choices</h2>
    <aside>Compare the default and edited names in the palace, Zhi Ling’s two replies
    about the West, and the menu with a full party at Huang. The table shows in-game
    line breaks and uses <b>[name]</b> for the live party leader.</aside>
    <p>Mesen ran {len(proof['samples'])} paired conversations on Julian’s opening map.
    The fixture sets the initial party, leader name and quest flags where needed.
    The people and scenery in the pictures belong to that test map. A Japanese picture
    can repeat when the translation needs an extra page.</p>
    <p>Checks cover {proof['menus']} menu selections and {proof['pixels']:,} foreground pixels
    on {proof['screens']} English screens. The ring and eastern gate comparisons stop at
    the last command of the translated passage. Full routes remain for playtesting.</p>"""
    body+=checkpoint.search_table('Search all 116 records',('SFC','Steam','Japanese','English'),table)
    pairs=[]
    for key,title,names in SCENES:
        for shot in names.split():
            detail=shot.replace('page','page ').replace('menu','choices ').replace('end','reply').strip()
            pairs.append((title+' · '+detail,u.folder(before,key)/(earlier(key,shot)+'.png'),
                          u.folder(cart,key)/(shot+'.png')))
    return 'Companions and trials',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
           ('Test notes',r.ROOT/'docs/lunaria.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Lunaria',ROOT,base,u.changes,SHA,review))
