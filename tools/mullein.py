"""Mullein · the rival mages of Moses."""
from html import escape
from . import moses as u,moses_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'mullein'
SHA='56fdc876e70edae7f902d67531c70445077279c1cce25e43018570536ab6bdc2'


def read():
    return checkpoint.staged('Mullein',SHA)


def comparisons():
    def pages(key,title,*pairs):
        for old,new in pairs:
            def name(x):
                return 'page'+str(x) if isinstance(x,int) else x
            yield key,title+' · '+name(new).replace('page','page '),name(old),name(new)
    yield from pages('northYes','Undine’s disciples',(1,1),(2,2),(2,3),(3,4),(4,5))
    yield from pages('northYes','Undine’s offer',(5,6),(5,7),(6,8),(7,9),(7,10),(7,11),(7,12),('menu','menu'))
    yield from pages('northYes','The advance',(8,13),(8,14),(9,15),(9,16))
    yield from pages('northNo','Decline',(8,13))
    yield from pages('northAttack','Julian challenges Undine',(8,13))
    yield from pages('southYes','Volcano’s offer',(1,1),(2,3),(4,5),(5,6),(5,7),(6,8),(6,9),(6,10),('menu','menu'))
    yield from pages('southYes','The advance',(7,11),(7,12),(8,13))
    yield from pages('southNo','Decline',(7,11),(7,12))
    yield from pages('northFight','A duel',('menu','menu'))
    yield from pages('southWait','Ellen waits',('menu','menu'),('end','end'))
    for side,title in [('north','Undine'),('south','Volcano')]:
        yield from pages(side+'Pay',title+' pays the reward',(1,1),('end','end'))
        yield from pages(side+'Request',title+' and Vanguard',(2,2),('end','end'))
        yield from pages(side+'Aid',title+' sends help',(1,1),(2,2),('end','end'))
        yield from pages(side+'Pass',title+' and the guard',(1,1))
    yield from pages('students','Finding other recruits',(1,1),(2,2),('end','end'))
    yield from pages('present','The rumor',('end','end'))
    yield from pages('past','After the feud',('end','end'))
    yield from pages('look','Deadman’s Well',(1,1))
    yield from pages('stay','Stay in the well',('menu','menu'))
    yield from pages('shield0','The shield dispute',('menu','menu'),(1,1),(2,2),(3,3),(4,4),(4,5),(5,6),(6,7),(7,8),(8,9),(8,10))
    yield from pages('shield7','Monika’s reply',(8,9),(8,10))


def review(cart):
    before=base.read()
    proof=tests.verify(cart,u.storage(before))
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            text='<hr>'.join('<br>'.join(escape(line) for line in page) for page in row['pages'])
            roles=row['roles']
            speaker=' / '.join(u.voices.NAMES[k] for k in roles) if roles else row['label']
            table.append(f'<tr><th>{i:03X}</th><td>{row["number"]}<br>{escape(speaker)}</td>'
                         f'<td lang="ja">{escape(row["ja"])}</td><td>{text}</td></tr>')
    body=f"""<h2>58 Steam entries · 22 scripts · 13 menu selections</h2>
    <aside>Quest spoilers for Moses and Deadman’s Well. Compare Begonia on the left and Mullein on the right.
    The two 2,000-aurum advances and both rewards match the original events.</aside>
    <p>The offers use a fixed wide panel. Undine’s last sentence continues above the two choices.
    English sometimes takes more pages, so the same Japanese capture can appear more than once.
    The five requests for Vanguard use the same eight protagonist versions.</p>
    <p>All {len(proof['samples'])} assisted Mesen pairs agree on the quest bytes and wallet.
    The checks cover {proof['pixels']:,} text pixels on {proof['screens']} English screens.
    This room uses stand-in actors. Some Japanese windows wrap around the screen here.
    The fixture skips two map transfers and resumes after the two opening battles and the joint fight.
    Natural triggers, actor placement and battle transitions still need playtesting.</p>"""
    body+=checkpoint.search_table('Search the dialogue by event and speaker',('Event','Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(old+'.png'),u.folder(cart,k)/(new+'.png'))
           for k,title,old,new in comparisons()]
    return 'Moses and Deadman’s Well',body,pairs,[
        ('Progress',r.WORK/'cumin/progress.html'),('Test notes',r.ROOT/'docs/mullein.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Mullein',ROOT,base,u.changes,SHA,review))
