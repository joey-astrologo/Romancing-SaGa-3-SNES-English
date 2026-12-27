"""Plum · Pidona smithing, the Vanguard inn attack and the retreat."""
from html import escape
from contextlib import closing
import sqlite3
from .story_images import PLUM as image
from . import nightwatch as night,nightwatch_check,smiths,smiths_check,checkpoint

base,r=night.base,night.r
ROOT=r.WORK/'plum'
SHA=image.SHA
read=image.read
LINES={**night.LINES,**smiths.LINES}
CHOICES=smiths.CHOICES


def comparisons():
    yield night,'duo0','Keeping watch','page1','page1'
    for role in (0,1,2,3,4,7):
        key=('one' if role==3 else 'duo')+str(role)
        if role in (0,2,4,7):
            yield night,key,night.voices.NAMES[role]+'’s party · before the attack','page2','page2'
        if role!=7:
            beat='beat8' if role==3 else 'beat12'
            yield night,key,night.voices.NAMES[role]+' · confronting the killer',beat,beat
    yield night,'retreat','The order to retreat','beat1','beat1'
    for kind,label in [('weapon','Weapons'),('armor','Armor')]:
        for key,title,a,b in [
            ('','Nora accepts','page2','page2'),('limit','Nora switches tasks','page2','page2'),
            ('first','First offers','menu','menu'),('late','Later offers','menu','menu'),
            ('onlyskip','No projects available','menu','menu'),
            ('material','Missing ingredient','end','end'),('supply','Choosing a project','menu','menu'),
            ('supply','Ingredient on hand','page2' if kind=='weapon' else 'page1','page2'),
            ('supply','Starting work','end','end'),('progress','In progress','end','end'),
            ('take','Finished','end','page1'),('take','Take it home','end','end'),
            ('full','No room in the bag','end','end')]:
            yield smiths,kind+key,label+' · '+title,a,b


def review(cart):
    data=dict(inn=nightwatch_check.verify(cart),smiths=smiths_check.verify(cart))
    before=base.read()
    table=[]
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        for i,ids in LINES.items():
            for n in ids:
                jp,en=db.execute('select ja,en from messages where line=?',(n,)).fetchone()
                table.append(f"<tr><th>{n}</th><td>{i:03X}</td><td lang='ja'>{escape(jp)}</td><td>{escape(en)}</td></tr>")
    body="""<aside>Apricot on the left, Plum on the right. These Mesen comparisons use assisted entry.
    The opening room stands in for the workshop and the outdoor scene. The ambush uses the actual inn map.</aside>
    <h2>The night watch</h2><p>The party shares four different bedroom replies. Khalid’s solo case
    goes directly to the confrontation. Five different battle cries keep the original timed pauses.
    The test stops at the fight. The separate retreat test starts after combat.</p>
    <h2>Working with Nora and the smiths</h2><p>Ask Nora for weapons or armor. If that team is full,
    she offers to work on the other one. The equipment list reflects the current projects and unlocks.
    We checked all 41 titles and 22 recipes that need a material. Compare the highlighted option,
    the missing and available ingredient, and the two outcomes at pickup. The first English page at
    pickup names the finished item. One button press reveals the rest of the Steam message.</p>
    <p>All tested choices, quest flags and inventory outcomes agree. On the later armor list, the
    first English version added 177 frames before selection. The final version adds 15.
    The trace tests cover the ordinary menu sizes sampled here. The original command table for
    unusually large menus stays in place. Check the actual unlock order and window placement in Phase 7.</p>
    <h2>Remaining checks</h2><p>Review the chest and door messages next. The separate tournament and
    dream item trials are still outside the playable image. See the verification notes for the
    older Japanese text found in Apricot.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Event','Japanese','English'),table)
    body+='<h2 id="scenes">Selected comparisons</h2>'
    pairs=[(t,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for u,k,t,a,b in comparisons()]
    return 'Pidona smithing and the Vanguard inn',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/plum.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Plum',ROOT,base,smiths.combined,SHA,review))
