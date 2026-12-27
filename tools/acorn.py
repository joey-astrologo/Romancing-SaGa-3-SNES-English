"""Acorn · returning companions, Pidona ruins and the northern inn."""
from html import escape
from .story_images import ACORN as image
from . import ruins as u,ruins_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'acorn'
SHA=image.SHA
read=image.read


def comparisons():
    for key,title,shots in (
        ('ship','The shipwreck','page1 page2 page3 menu'),
        ('wreck','Monika greets a renamed leader','page1'),
        ('lost','A full party','end'),
        ('kat','Katarina’s original detour','page1 end'),
        ('sister','Sarah recognizes Ellen','menu'),
        ('sarah','Sarah greets a renamed Monika','menu'),
        ('ellen','Ellen greets Mikhail','menu'),
        ('elder','Ellen greets a renamed Sarah','menu'),
        ('party','No room to recruit Ellen','end'),
        ('pub','Alone at the pub','end'),
        ('alloces','After Alloces','page1 page2 end'),
        ('empty','Khalid opens the chest','beat1'),
        ('monika','Monika opens the chest','page1'),
        ('stone','Thomas reads the inscription','page1 beat2 beat3 beat4'),
        ('hunter','Julian and the hunter','end'),
        ('lord','Mikhail and the hunter','end'),
        ('woods','Monika and the hunter','end'),
        ('warm','Khalid at the inn','menu'),
        ('cold','Sarah at the inn','menu'),
        ('rest','Returning to the inn','menu')):
        for shot in shots.split():
            old='end' if key=='alloces' and shot=='page2' else shot
            yield key,title,old,shot


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            roles=row['roles']
            who=', '.join(u.voices.NAMES[i]for i in roles) if roles else 'All'
            if (row['number'],who) in ((53151,'Sarah'),(53209,'Ellen')):
                continue
            table.append(f"<tr><th>{row['number']}</th><td>{who}</td>"
                         f"<td lang='ja'>{escape(row['ja']).replace('@','[leader]')}</td>"
                         f"<td>{escape(row['en']).replace('@','[leader]')}</td></tr>")
    body="""<aside>Story spoilers. Pecan is on the left and Acorn on the right.
    Mesen enters each event in the opening room. The scenery and sprites belong to that
    room. Use the captions to identify the speakers.</aside>
    <p>Monika now greets the leader without an extra Japanese character. The original
    game sends Katarina to an unrelated conversation. Compare that detour on both
    builds. The party limit still suppresses the invitation.</p>
    <p>Watch the inscription grow one line at a time. The longer second and third
    lines stay up for about 1.9 seconds each before the next instruction.
    The comparison includes both forms of the inn menu and three replies to the hunter.</p>
    <p>All 25 new Steam records appear in the 55 checked English screens.
    The script checks cover 58 variants, including two unused self-greetings omitted
    from the table. The 22 paired runs include 11 selections.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Leader','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'The shipwreck, Pidona ruins and the northern inn',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/acorn.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Acorn',ROOT,base,u.changes,SHA,review))
