"""Citron · Kyrdlund, the hunters’ trial and final party statistics."""
from .story_images import CITRON as image
from . import citron_scene as u,citron_check as tests,checkpoint

r,base,ROOT,LINES=u.r,u.base,u.ROOT,u.LINES
read,SHA=image.read,image.SHA


def comparisons():
    for key,label in [('village','Kyrdlund'),('trial','Hunters’ trial'),('offer','The monster'),
                      ('nina','Nina'),('danger','Local danger'),('heroism','Asking for help'),
                      ('chief','The mayor'),('ferry','A ship to Justerm'),('resolved','After the quest')]:
        if key in ('ferry','resolved'):
            yield key,'page1',label+' · first page'
        yield key,'end',label
    for key,label in [('leader','Julian'),('wide','Eight wide letters'),('levels','Bai Meiniang'),
                      ('alias','Tatyana as Mille Feuille'),('minstrel','Minstrel'),('robin','Robin'),
                      ('sparse','Rukh · hidden zero values'),('maximum','Every row active · scroll limit'),
                      ('boy','Young boy'),('sarah','Sarah')]:
        yield key,'end',label
    yield 'staff','page1','The first staff card'


def review(cart):
    before=base.read()
    data=tests.verify(cart)
    body="""<aside>Fig on the left, Citron on the right. The Mesen scenes use assisted entry.
    The opening room stands in for the final backgrounds and towns. Each side uses the same game state.</aside>
    <h2>What changed</h2><p>Three speakers share Kyrdlund’s introduction. Their six other replies
    were already translated. The small greeting window cut off the start of Nina’s story and
    split words in other rumors. All outcomes now use the larger window.
    Twenty actor entries at the Matriarch Mausoleum use the hunters’ welcome.</p>
    <p>The final panels show the party’s live names, HP, WP, MP and skill levels. Steam uses SP for
    weapon points here. We kept WP to match Equipment. The two longest weapon labels omit “Lvl”
    so the weapon names and numbers fit together. Zero skills stay hidden. An artificial all-skills
    example scrolls the first rows off the screen in both versions.</p>
    <p>All 25 dialogue and status captures matched the expected text pixels. The first staff card
    is identical. The final reading interval lasts 513 frames on both versions. The full credits
    and the endings on their actual backgrounds remain on the playtest list.</p>
    <h2 id="scenes">Selected comparisons</h2>"""
    pairs=[(title,u.folder(before,k)/(name+'.png'),u.folder(cart,k)/(name+'.png'))for k,name,title in comparisons()]
    return 'Kyrdlund and the final party statistics',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Verification',r.ROOT/'docs/citron.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Citron',ROOT,base,u.changes,SHA,review))
