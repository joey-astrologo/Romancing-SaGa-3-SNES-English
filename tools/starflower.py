"""Private fusion spell guide and position diagrams."""
from . import fusion as u,fusion_check as tests,checkpoint
base,r=u.base,u.r
ROOT=r.WORK/'starflower'
SHA='088b1262ac250857d2cde103d18a75df870a4bd57da870251b441296ebe61c6e'


def read():
    return checkpoint.staged('Starflower',SHA)


def review(cart):
    proof=tests.verify(cart)
    old=base.read()
    shots=[]
    def pair(key,name,title,after=None):
        shots.append((title,u.folder(old,key)/(name+'.png'),u.folder(cart,key)/((after or name)+'.png')))
    body="""<h2>Learning fusion spells</h2>
    <aside>These Mesen captures put Anna’s conversation in Julian’s opening scene.
    The test sets the available scrolls. The game checks each choice and awards the skill.
    All four grants and both unavailable replies match Meadowsweet.</aside>
    <p>Each spell has a description followed by a map of five caster positions.
    “Any” marks a position with no magic requirement. Light Wall keeps the original
    pause before the formation name. The empty row in its diagram is intentional.</p>
    <p>The first menu takes two extra frames to draw on an early visit and 18 more
    on a later visit. We pressed Down and A relative to each menu opening.
    These tests stop at the end of the lesson or at the last reply.
    Anna’s other conversations and the scroll chest scenes are still in the story queue.</p>"""
    pair('short','menu1','The greeting and first visit')
    pair('0','menu1','Six topics')
    pair('0','menu2','Four fusion spells')
    for key,name in enumerate(u.SPELLS):
        case=str(key)
        pair(case,'page2',name[:-1]+' · effect')
        if key==2:
            pair(case,'page3','Light Wall · formation')
        pair(case,'page4' if key==2 else 'page3',name[:-1]+' · caster positions')
    pair('none','end','No scrolls yet')
    pair('unknown','end','Asking about a missing scroll')
    pair('power','page2','Powerful spells · the four spells')
    pair('power','page2','Powerful spells · extra Steam page about the Matriarch','page3')
    pair('power','end','Powerful spells · the Abyss Gates')
    return 'Anna’s spell lessons',body,shots,[('Verification notes',r.ROOT/'docs/starflower.md'),
        ('Progress',r.WORK/'cumin/progress.html')],proof


if __name__=='__main__':
    print(checkpoint.publish('Starflower',ROOT,base,u.changes,SHA,review))
