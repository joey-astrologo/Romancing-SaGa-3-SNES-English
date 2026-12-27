"""Evidence for the castle gate defeat, enemy warning and army role call."""
from . import army_castle as castle,checkpoint
from .remaster import check

base,r,u=castle.base,castle.r,castle.u
prior=u.base
ROOT=r.WORK/'lobularia'
SHA='6b59654c545c55c276344f6ad01db9c3261ecb51cf7a2a3ee98a213ef328c08d'
HASHES=base.SHA,SHA
COUNT={'show':204,'names':2856,'warning':422,'lords':2448,'wait':298,'roles':2170}


def read():
    return checkpoint.staged('Lobularia',SHA)


def expected(ident,j,players,titles):
    h,i=divmod(ident,256)
    if i!=76:
        name=prior.CUSTOM[h] if h in prior.CUSTOM else players[h-1][0]
    out=set()
    def put(s,x,y):
        out.update((v,y*8-1+k) for v,k in u.w.lettering(s,x))
    if i==19:
        if j==0 and not h:
            put(castle.STORM,10,20)
        else:
            put('Commander',10,18)
            put(name,74,18)
            put(castle.FAILED,10,20)
    elif i==76:
        if not j:
            put('Lord',68,3)
            put(players[h or 48][0]+',',96,3)
        start,end,y=[(0,2,5),(2,4,3),(2,5,3),(5,7,3)][j]
        for k,s in enumerate(castle.LINES[start:end]):
            put(s,65,y+2*k)
    elif j<2:
        put("I've been waiting...",65,3)
        title=titles[h%8 if h else 4]
        put(title,127-max(x for x,y in u.t.a.ink(title)),5)
        put('...',129,5)
        if j:
            put(name+'...',65,7)
    else:
        put('All forces advance!',65,5)
    return out


def compare(before,after,key):
    left,right=[(p/'samples.tsv').read_text().splitlines() for p in (before,after)]
    check(len(left)==len(right)==COUNT[key],'Sample length '+key)
    changed=0
    for old,new in zip(left,right):
        if old==new:
            continue
        fields=old.split()
        check(int(fields[0])%256==19 and (fields[2] in ('fdc417','fdc41a') or
              fields[2].startswith('7ef3')) and fields[6]=='18','Unexpected difference '+old[:38])
        fields[5]=str(int(fields[5])+2)
        check(new.split()==fields,'Changed castle battle '+new[:38])
        changed+=1
    check(changed=={'show':6,'names':85}.get(key,0),'Unexpected pen count')


def verify(cart):
    check(r.sha(cart)==SHA,'Lobularia hash')
    players=u.t.m.names(cart)
    titles=castle.roles(cart)
    pictures=0
    for key in COUNT:
        before,after=prior.cleome.folders(key,castle.ROOT,(prior.JP,SHA))
        compare(before,after,key)
        for ident,times in castle.samples(key).items():
            for j in range(len(times)):
                path=f'{ident}-{j}.png'
                area=(8,143,248,191)if ident%256==19 else (56,23,200,71)
                reference=before
                if ident==191 and j==2:
                    # This formation already has English on Amaryllis.
                    # Compare its pixels directly and verify the new line below.
                    reference=prior.cleome.folders(key,castle.ROOT,HASHES)[0]
                    area=(56,39,200,71)
                points=expected(ident,j,players,titles)
                prior.check_letters(reference/path,after/path,area,points,path)
                pictures+=1
    earlier=prior.previous(HASHES,extra=[(u.a,'names',9880,48),(u,'names',4690,56),
                                        (u.b.c.live,'start',325,11)])
    return dict(samples=COUNT,pictures=pictures,earlier=earlier)


def review(cart):
    from .fennel_preview import pic
    proof=verify(cart)
    items=[]
    for key,i,titles in [('show',19,['The gate falls','Commander Luna']),
                         ('warning',76,['A warning for Godwin','The first answer','After the pause','Orders at the gate']),
                         ('wait',191,['The title','The commander','The formation and the order'])]:
        folders=prior.cleome.folders(key,castle.ROOT,HASHES)
        for j,title in enumerate(titles):
            items.append((title,*(d/f'{i}-{j}.png'for d in folders)))
    body="""<p>146 of the 153 army messages with wording are in English. The two gate scenes use
    Steam’s dialogue. The remaster left the third scene in Japanese. The draft keeps
    the game’s choice of title, commander and formation.</p>
    <p>These assisted Snes9x tests cover eight default names, seven edited names, 48
    opponent slots and all eight titles. We checked 99 pictures and 8,398 samples
    against Japanese v1.1, then repeated 35,920 earlier samples and 560 pictures.</p>
    <details><summary>See all titles and the shortest and widest names</summary><section>"""
    for h,title in enumerate(castle.roles(cart)):
        body+=pic(ROOT,castle.ROOT/SHA[:8]/'roles'/f'{(h or 8)*256+191}-1.png',title)
    for h,title in [(10,'One letter'),(9,'Eight Ws')]:
        body+=pic(ROOT,castle.ROOT/SHA[:8]/'names'/f'{h*256+19}-0.png',title)
    body+='</section></details>'
    return 'The castle gate and the challenge',body,items,[('Technical notes',r.ROOT/'docs/lobularia.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Lobularia',ROOT,base,castle.changes,SHA,review))
