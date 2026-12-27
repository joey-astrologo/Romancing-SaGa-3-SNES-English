"""Verify the four possessive commander reports and publish their gallery."""
from . import army_unit as unit,checkpoint
from .remaster import check

base,r=unit.base,unit.r
ROOT=r.WORK/'amaryllis'
SHA='1a99864918e125d822b3173f180385c0b0b0126cb737bc27b51857f45a4d2bee'
HASHES=base.SHA,SHA


def read():
    return checkpoint.staged('Amaryllis',SHA)


def matchup(before,after):
    # The letter source bank at $0409 changes only during the eight default names.
    old,new=before.splitlines(),after.splitlines()
    check(len(old)==len(new),'Incomplete matchup')
    changes=0
    for l,h in zip(old,new):
        if l==h:
            continue
        row=l.split()
        check(row[1] in (b'01f37e',b'02f37e',b'03f37e',b'04f37e') and
              row[2]==b'95d7' and row[5].startswith(b'66'),'Unexpected matchup difference')
        row[5]=b'54'+row[5][2:]
        check(row==h.split(),'Changed matchup state')
        changes+=1
    check(changes==28,'Missing default name cells')


def verify(cart):
    check(r.sha(cart)==SHA,'Amaryllis hash')
    players=unit.t.m.names(cart)
    counts={}
    pictures=0
    for key,n in [('show',335),('names',4690)]:
        before,after=base.cleome.folders(key,unit.ROOT,(base.JP,SHA))
        data=(before/'samples.tsv').read_bytes()
        check(len(data.splitlines())==n and data==(after/'samples.tsv').read_bytes(),'Different battle '+key)
        counts[key]=n
        for ident in unit.samples(key):
            h,i=divmod(ident,256)
            name=base.CUSTOM[h] if h in base.CUSTOM else players[h-1][0]
            top=name+(unit.SHORT if i==114 else unit.UNIT)
            ink={(x,143+16*j+y)for j,line in enumerate([top]+unit.COPY[i])
                 for x,y in unit.w.lettering(line,10 if j else 9)}
            path=f'{ident}-0.png'
            base.check_letters(before/path,after/path,(8,143,248,191),ink,path)
            pictures+=1
    earlier=base.previous(HASHES,matchup,[(unit.a,'names',9880,48)])
    return dict(samples=counts,pictures=pictures,earlier=earlier)


def review(cart):
    from .fennel_preview import pic
    proof=verify(cart)
    pair=base.cleome.folders('show',unit.ROOT,HASHES)
    items=[(title,*(p/f'{i}-0.png' for p in pair))for i,title in
           [(15,'Rendezvous'),(52,'Into the forest'),(53,'Across the forest'),(114,'Failed diversion')]]
    body="""<p>143 of 153 army messages with wording are in English. These four retain Steam’s
    wording and use the live commander name. The apostrophe follows the final letter.</p>
    <p>In 60 assisted Snes9x captures, every letter matched the expected pixels.
    All 5,025 battle samples agreed with Japanese v1.1. We also checked 30,905 earlier
    samples and 493 pictures against Lantana.</p>
    <h2>Default and edited names</h2><section>"""
    for h,i,label in [(5,52,'Default Khalid'),(13,52,'Typed Khalid'),(10,15,'One letter'),(9,15,'Eight Ws')]:
        body+=pic(ROOT,unit.ROOT/SHA[:8]/'names'/f'{256*h+i}-0.png',label)
    return 'Rendezvous, forest and diversion',body+'</section>',items,[('Technical notes',r.ROOT/'docs/amaryllis.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Amaryllis',ROOT,base,unit.changes,SHA,review))
