"""Evidence for the two commander losses and the surprise strategy."""
from . import army_reports as reports,checkpoint
from .remaster import check

base,c,r=reports.base,reports.c,reports.r
prior=c.u.base
ROOT=r.WORK/'caladium'
SHA='10aa648ed4c70c2c20271ebc382ac390183f13d7dde08630dafe0dcfb84c1212'
HASHES=base.SHA,SHA


def read():
    return checkpoint.staged('Caladium',SHA)


def expected(ident,j,key,players,orders):
    h,i=divmod(ident,256)
    points=set()
    def put(ink,y):
        points.update((x,y*8-1+v) for x,v in ink)
    def line(text,y,left):
        put(c.w.lettering(text,left),y)
    cues=reports.CUES[i]
    title=''.join(cues)
    if key!='show':
        j=11
    first=2 if not i else 3
    line(''.join(cues[:first+j]),3,reports.center(title))
    if i!=22 and j>=len(cues)-first+1:
        if h in prior.CUSTOM or h==260:
            line(prior.CUSTOM.get(h,'Luna'),5,65)
        else:
            actor=(h-1 if h<=8 else h%256)
            put({(x+64,y) for x,y in c.t.m.title(*players[actor])},5)
        line(reports.ENDINGS[i],7,65)
    if i==22 and j>=5:
        ink=c.b.c.label(192,orders[max(0,h-1)])
        offset=(255-min(x for x,y in ink)-max(x for x,y in ink)+8)//16
        put({(x+8*offset,y)for x,y in ink},5)
        if j>=6:
            line(''.join(reports.INIT[:j-3]),7,reports.center('initiated!'))
    return points


def verify(cart):
    check(r.sha(cart)==SHA,'Wrong Caladium cartridge')
    players=c.t.m.names(cart)
    orders=c.b.c.names(cart)[192]
    counts={'show':413,'names':3976,'sides':1704,'strategies':5929}
    pictures=0
    for key,n in counts.items():
        before,after=prior.cleome.folders(key,reports.ROOT,(prior.JP,SHA))
        data=(before/'samples.tsv').read_bytes()
        check(len(data.splitlines())==n and data==(after/'samples.tsv').read_bytes(),'Changed battle '+key)
        if key=='strategies':
            cursors={(int(k),int(tick)):int(pc,16)-0xc00000 for k,tick,pc,*_ in
                     (row.split() for row in data.splitlines())}
            for slot in orders:
                pc=c.b.c.ORDER+12*slot
                for tick in range(60,66):
                    pc+=1+(cart[pc]<0x24)
                    check(cursors[256*(slot+1)+22,tick]==pc,'Wrong order '+str(slot))
        for ident,times in reports.samples(key).items():
            for j in range(len(times)):
                path=f'{ident}-{j}.png'
                ink=expected(ident,j,key,players,orders)
                prior.check_letters(before/path,after/path,(56,23,200,71),ink,path)
                pictures+=1
    return dict(samples=counts,pictures=pictures)


def previous():
    return prior.previous(HASHES,extra=[
        (c.a,'names',9880,48),(c.u,'names',4690,56),(c.b.c.live,'names',5265,171),
        (c.b.c.live,'reserved',216,8),(c,'warning',422,4),(c,'show',204,2),(c,'wait',298,3)])


def review(cart):
    from .fennel_preview import pic
    proof=verify(cart)
    proof['earlier']=previous()
    body="""<p>149 of 153 army messages with wording are translated. Both loss reports
    retain the live commander. Surprise strategy uses the order selected by the game.
    The reserved slots read Order 00 and Order 47 just as in the earlier battle screens.</p>
    <p>We checked 12,022 samples against Japanese v1.1 and every letter in 115
    assisted Snes9x captures. Another 42,000 samples and 737 earlier pictures matched
    Lobularia. Each order was checked at all six script positions.</p>
    <h2>Live orders and captains</h2><section>"""
    root=reports.ROOT/SHA[:8]
    for slot in (4,10,21,48):
        body+=pic(ROOT,root/'strategies'/f'{256*(slot+1)+22}-0.png',c.b.c.names(cart)[192][slot])
    for h,title in [(48,'Enemy commander'),(257,'Ally')]:
        body+=pic(ROOT,root/'sides'/f'{256*h}-0.png',title)
    body+='</section><details><summary>Lettering at the original sound cues</summary><section>'
    for i,times in reports.samples('show').items():
        for j,tick in enumerate(times[:-1]):
            body+=pic(ROOT,root/'show'/f'{i}-{j}.png',f'Report {i} · frame {tick}')
    body+='</section></details>'
    folders=prior.cleome.folders('show',reports.ROOT,HASHES)
    items=[(title,*(d/f'{i}-{j}.png'for d in folders))for i,j,title in
           [(0,7,'Commander down'),(1,5,'Commander escaped'),(22,11,'Surprise strategy · reserved order')]]
    return 'Commander losses and surprise strategy',body,items,[('Technical notes',r.ROOT/'docs/caladium.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Caladium',ROOT,base,reports.changes,SHA,review))
