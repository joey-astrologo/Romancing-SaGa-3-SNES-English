"""Commander Mode private checkpoint."""
from . import checkpoint

r=checkpoint.r
ROOT=r.WORK/'camellia'
SHA='f3861f3a955bef0c4ac5a7e8649ab167ed81694f0cdfe771dd7ba0085dfa68e9'


def read():
    return checkpoint.staged('Camellia',SHA)


def review(cart):
    from . import commander as c
    base=c.base
    evidence=dict(records=c.audit(cart),ordinary=c.ordinary(cart),states=c.states(cart),labels=c.visuals(cart))
    pairs=[]
    for key,t,label in [
        ('leader',1530,'Moving the leader to the reserve slot'),
        ('movescost',10550,'Formation Skill and the WP cost'),
        ('movescost',10730,'Cancel Flee on Delayed Attack'),
        ('movescost',11030,'Fusion spell with insufficient WP'),
        ('ordercost',10610,'All seven strategies'),
        ('lastrow',10730,'Flee on the seventh strategy'),
        ('lastrow',10790,'Return to Power Offense'),
        ('packtime',10610,'Backpack with one and two digit quantities'),
        ('packtime',10850,'Return to Quality Balm'),
        ('compare',10730,'Desert Lance after canceling Flee'),
        ('roster',10790,'Free For All after canceling Flee')]:
        pairs.append((label,*(p/f'{t}.png' for p in c.folders(cart,key))))
    body="""<p>Gladiolus on the left and Camellia on the right. The field formation screen and the battle
    list now share English names. The Strategy window is wide enough for Concentrated Offense.
    The game still positions the counts, shows WP and dims unavailable moves.</p>
    <p>These Mesen examples use a party flag to enter Commander Mode. The Backpack and skill lists
    use sample items and moves. Ten button sequences matched 134 snapshots of the combatants, party
    and commands. The random cursor matched too. Two ordinary shortcut replays matched all 1,060
    recorded states and their video samples. Full playthroughs remain for the final test phase.</p>"""
    links=[('Battle notices',base.ROOT/'index.html'),('Battle commands',r.WORK/'snapdragon/index.html')]
    return 'Commander Mode',body,pairs,links,evidence


if __name__=='__main__':
    from . import commander as c
    print(checkpoint.publish('Camellia',ROOT,c.base,c.changes,SHA,review))
