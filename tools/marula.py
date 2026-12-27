"""Marula · Show of Wonders, the Dolphin Figurine and mountain camp."""
from html import escape
from .story_images import MARULA as image
from . import wonders as u,wonders_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'marula'
SHA=image.SHA
read=image.read


def comparisons():
    for key,title,shots in (
        ('sign','The poster','end'),('pitch','The invitation','page1 page2 page3'),
        ('first','Pay before entering','end'),('exact','Pay the last 10 aurums','menu'),
        ('decline','Keep the money','menu'),('short','One aurum short','end'),
        ('paid','Already paid','end'),
        ('fairy','Behind the curtain','page1 page2 beat3 beat4 beat5 page3'),
        ('crowd','The second tent','page1 page2'),('bystander','A spectator','end'),
        ('refuse','A reluctant visitor','page1'),
        ('exit','Leave the cave','menu'),('stay','Stay in the cave','menu'),
        ('figurine','Dolphin Figurine','end'),('full','Full inventory','end'),
        ('basecamp','Mikhail makes camp','menu'),('spot','Khalid makes camp','menu'),
        ('climb','Continue up the mountain','menu'),('again','Return to camp','menu')):
        for shot in shots.split():
            yield key,title,shot,shot


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            roles=row['roles']
            who=', '.join(u.voices.NAMES[i]for i in roles) if roles else 'All'
            table.append(f"<tr><th>{row['number']}</th><td>{who}</td>"
                         f"<td lang='ja'>{escape(row['ja'])}</td><td>{escape(row['en'])}</td></tr>")
    body="""<aside>Compare Acorn on the left and Marula on the right.
    These Mesen checks load each conversation in the opening room.
    The captions identify the events. The sprites and scenery come from the opening.</aside>
    <p>The poster keeps Steam’s four lines. The audience now responds in English
    in both tents. The game still reveals the six short replies on the original cues.
    At the mountain camp, the first question stays visible above both choices.</p>
    <h2>Ticket booth and treasure</h2>
    <p>The tests read the game’s money and inventory before and after each event.
    The Japanese and English paths produced identical changes.</p>
    <table><tr><th>Case</th><th>Aurums</th><th>Outcome</th></tr>"""
    for k,title,result in (('buy','Buy','Admitted'),('exact','Exact amount','Admitted'),
            ('short','One short','Refused'),('decline','Decline','Kept money'),
            ('paid','Paid already','No second charge'),('figurine','Open slot','One Dolphin Figurine'),
            ('full','Full inventory','No item added')):
        a,b=data['samples'][k]['wallet']
        body+=f'<tr><td>{title}</td><td>{a} → {b}</td><td>{result}</td></tr>'
    body+='</table><p>All 24 Steam records in this group appear in the checked screens. Four already had English elsewhere or in earlier parts of these scenes.</p>'
    body+=checkpoint.search_table('Find a passage',('Steam','Leader','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Show of Wonders, the Dolphin Figurine and mountain camp',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/marula.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Marula',ROOT,base,u.changes,SHA,review))
