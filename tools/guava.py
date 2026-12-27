"""Guava · Ake, Tatyana and Ryblov."""
from html import escape
from .story_images import GUAVA as image
from . import ake as u,ake_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'guava'
SHA=image.SHA
read=image.read


def comparisons():
    for key,title,shots in (
        ('empty','No Root of Life','end'),('trade','Give her the root','menu end'),
        ('refuse','Keep it','menu'),('lord','Another leader accepts','menu end'),
        ('sword','Another leader declines','menu'),('full','No room in the bag','menu page1 end'),
        ('natural','An unforced draw','page1 page2 page3'),('crowd','Six in the party','page1'),
        ('remark','A short retort','page1'),('road','Ryblov by road','page1'),
        ('dock','Ryblov by boat','page1')):
        for shot in shots.split():
            old={('full','page1'):'end',('natural','page3'):'page2'}.get((key,shot),shot)
            yield key,title,old,shot
    for i,name in enumerate(tests.ALIASES):
        yield f'roll{i}',name,'page2','page3'


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            roles=row['roles']
            who=', '.join(u.voices.NAMES[i]for i in roles) if roles else 'All'
            if row['number']==17966 and isinstance(row['line'],tuple):
                who='Alias '+str(row['line'][1])
            table.append(f"<tr><th>{row['number']}</th><td>{who}</td>"
                         f"<td lang='ja'>{escape(row['ja'])}</td><td>{escape(row['en'])}</td></tr>")
    body="""<aside>Marula appears on the left and Guava on the right.
    Mesen loads these events in the opening room. The scenery belongs to the test room.
    Two longer messages need another page, so the same Japanese panel appears twice.</aside>
    <h2>Root of Life for Twig of Life</h2>
    <p>Two leaders accepted the trade and received the twig. Two declined.
    The full bag kept the root, and the player without a root saw no choice.
    The inventory and money matched Marula in all six cases.</p>
    <h2>Who joined the party?</h2>
    <p>The first run used the game’s own draw. The next eight supplied one value
    per possible name. Each displayed name matched the character added to the roster.
    Entering Ryblov removed Tatyana by either route.</p>
    <table><tr><th>Run</th><th>Draw</th><th>Party slot ID</th><th>Alias</th></tr>"""
    for key in tests.DRAWS:
        case=data['samples'][key]
        label='Game' if key=='natural' else 'Assisted'
        body+=f"<tr><td>{label}</td><td>{case['draw']}</td><td>{case['slot']}</td><td>{case['alias']}</td></tr>"
    body+='</table>'
    body+=checkpoint.search_table('Find a passage',('Steam','Leader or alias','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'The Ake trade and Tatyana’s eight aliases',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/guava.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Guava',ROOT,base,u.changes,SHA,review))
