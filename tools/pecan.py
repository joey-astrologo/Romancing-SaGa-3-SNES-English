"""Pecan · Loanne, Myules, Castle Leonid and Pidona."""
from html import escape
from .story_images import PECAN as image
from . import court as u,court_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'pecan'
SHA=image.SHA
read=image.read


def comparisons():
    titles={'intercept':'Mikhail and Monika','sister':'Monika','wide':'Eight wide letters',
            'male':'Guard · alternate address','female':'Guard · Monika','yo':'Greeting',
            'advice':'Advice in Myules','gate':'Castle door · Julian','door':'Castle door · Ellen',
            'grail':'The Holy Grail','ring':'The ring','nora':'Nora leaves the workshop'}
    for key,shot in tests.screens():
        if key not in titles or (key,shot) in {('door','page1'),('male','page2'),('wide','end')}:
            continue
        old='end'if key in ('sister','wide')else shot
        yield key,titles[key],old,shot


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            table.append(f"<tr><th>{row['number']}</th><td lang='ja'>{escape(row['ja']).replace('@','[leader]')}</td>"
                         f"<td>{escape(row['en']).replace('@','[leader]')}</td></tr>")
    body="""<aside>Story spoilers. Compare Oak on the left with Pecan on the right.
    The test loads each event into the opening room. The scenery and visible actors
    belong to that room. The alternate guard address uses an artificial party state.</aside>
    <p>Mikhail pauses after Monika’s name as he does in the Steam text. Try the same
    line with eight wide letters. At Castle Leonid, Julian and Ellen react differently
    to the door. Monika uses the same Steam reply as Ellen.</p>
    <p>Nora’s line after you decline to help now has about 3.8 seconds of reading time.
    The second delay and both quest flag changes match Oak. The 13 paired runs check
    all 13 versions of 11 Steam records in 22 English screens.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Loanne, Myules, Castle Leonid and Pidona',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                                               ('Verification',r.ROOT/'docs/pecan.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Pecan',ROOT,base,u.changes,SHA,review))
