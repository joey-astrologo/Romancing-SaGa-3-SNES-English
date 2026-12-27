"""Oak · Monika’s wedding and palace conversations."""
from html import escape
from .story_images import OAK as image
from . import betrothal as u,betrothal_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'oak'
SHA=image.SHA
read=image.read


def comparisons():
    for j,old in enumerate((1,1,2,3,3,4,5,6,6,7,8,9,9,10),1):
        if j==7:
            yield 'duke','Monika’s silence','beat1','beat1'
            yield 'duke','The Duke of Zweig arrives','beat3','beat3'
        yield 'duke','The visit · '+str(j),'page'+str(old),'page'+str(j)
    yield 'duke','The formal request','end','end'
    yield 'visit','The Duke greets an edited name','page7','page10'
    for shot,title in [('menu','The decision'),('beat1','Calling the chancellor'),('page2','Preparations'),
                       ('page3','Congratulations'),('page4','The bride'),('page5','The groom'),
                       ('page6','Mikhail answers'),('beat2','The chancellor reacts'),('page7','An objection'),
                       ('page8','A warning'),('page9','Mikhail’s response'),('page10','The order'),
                       ('beat4','The chancellor agrees'),('beat6','Julian arrives'),('page11','The betrothal'),
                       ('page12','An escort to Zweig'),('page13','Julian asks'),('page14','His answer'),
                       ('beat7','Dismissal'),('page15','Duty')]:
        yield 'wedding',title,shot,shot
    yield 'bride','Duty · eight W’s','page15','page15'
    yield 'quiet','Escort orders','end','end'
    yield 'guard','Mikhail hesitates','end','end'
    yield 'greet','Julian greets Monika','end','end'
    yield 'wait','The delayed greeting','end','end'
    for j,title in enumerate(('Monika’s plea','Julian addresses Luna','A question','Asking for help',
                              'A promise','A risk','The escape','Thanking Julian','Reassurance'),1):
        if j==4:
            yield 'escape','Monika’s choice','menu','menu'
        yield 'escape',title,'page'+str(j),'page'+str(j)
    for key in ('both','julian'):
        yield key,'Julian’s route · thanking '+u.NAMES[key],'page7','page7'
    for key,title in [('hair','Katarina returns'),('short','Luna returns with short hair'),
                      ('stay','A request to stay'),('full','A full party'),('strict','Katarina refuses')]:
        yield key,title,'end','end'
    for j,title in enumerate(('A familiar hairstyle','Earlier days','An invitation'),1):
        yield 'walk',title,'page'+str(max(1,j-1)),'page'+str(j)
    yield 'walk','Katarina’s choice','menu','menu'
    for key,hero in [('yes','Thomas'),('no','Sarah')]:
        for shot in ('page1','page2','menu'):
            yield key,hero+' · '+{'page1':'greeting','page2':'invitation','menu':'choice'}[shot],shot,shot
    yield 'yes','Accepting the invitation','page3','page3'
    yield 'no','Declining the invitation','end','end'


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for rows,_ in u.groups(before).values():
        for row in rows:
            table.append(f"<tr><th>{row['number']}</th><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en']).replace('@','[leader]')}</td></tr>")
    body="""<aside>Story spoilers. Walnut appears on the left and Oak on the right.
    The paired Mesen tests enter the scripts in the opening room. This accounts for the
    different scenery and actor positions. Two changes of map during the Duke’s visit
    are skipped in the tests only.</aside>
    <p>Follow the proposal and Mikhail’s orders, then see the escape from Monika’s side.
    Steam gives Julian’s version different wording. The shared thank-you uses Julian’s
    name on both routes, including a name typed by the player. The two versions of the
    reunion with Katarina show how her hairstyle affects the conversation.</p>
    <p>Oak covers 52 Steam records including one already present in Walnut. All 55 text
    variants appear in the 151 checked screens. The 24 paired runs include nine menu
    selections and compare quest flags and script handoffs. Actual travel, recruitment,
    palace staging and the full voyage are still due in Phase 7.</p>"""
    body+=checkpoint.search_table('Find a passage',('Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Monika’s wedding and palace conversations',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                                           ('Verification',r.ROOT/'docs/oak.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Oak',ROOT,base,u.changes,SHA,review))
