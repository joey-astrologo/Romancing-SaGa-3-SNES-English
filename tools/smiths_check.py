"""Validate the two Pidona crafting loops, role endings, names and outcomes."""
from contextlib import closing
import sqlite3
from . import smiths as u,smiths_gate as gate,field_samples,residents_check
from .trade_actions_check import trace
from .remaster import check


def sources(before,cart):
    entries,forms=u.town.archive()
    originals={i:u.original(i)for i in range(0xa75,0xaac)}
    check(u.r.sha(b''.join(originals.values()))=='286ede2a55b9f46fd6bce7e9ef4bb732d7c9f7f073825ebebb0d6f32183520db',
          'Crafting archive')
    allowed=dict((p,(old,new))for p,old,new in u.links(before))
    for i,blob in originals.items():
        a=entries[i]['start']
        check(before[a:a+len(blob)]==blob,'Original workshop script')
        want=bytearray(blob)
        for p,(old,new) in allowed.items():
            if a<=p<a+len(blob):
                check(want[p-a:p-a+len(old)]==old,'Workshop call')
                want[p-a:p-a+len(old)]=new
        check(cart[a:a+len(blob)]==want,'Changed workshop control')
    for i,items in ((0xa75,u.WEAPONS),(0xa8d,u.ARMOR)):
        actual=[args for op,args,_ in entries[i]['ops']if op==0x40]
        check(actual==[[0xe0+j,n]for j,n in enumerate(items)],'Equipment list')
    with closing(sqlite3.connect((u.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        glyphs={int(k,16):v for k,v in db.execute('select code,glyph from glyphs')}
        glyphs.update(u.residents.GLYPHS)
        glyphs.update(u.night.fairies.GLYPHS)
        glyphs[0x22e0]='掛'
        messages=u.records(db)
    for i,ids in u.LINES.items():
        if i in u.NORA:
            continue # captain.passages matches these four at compile time.
        _,runs=u.town.split(entries[i],forms)
        words=[''.join(glyphs[x.code]for x in run if x.glyph)for run in runs]
        item='[*item $20]'
        if i in (0xa86,0xaa2):
            vals=[words[0]+words[1],words[0]+words[1][2:]]
        elif i in (0xa87,0xaa3):
            vals=[words[0]+words[1]+'。',words[0]+words[2]]
        elif i in (0xa88,0xaa4):
            vals=[item+words[0]+words[1]+'。',item+words[0]+words[2]]
        elif i in (0xa89,0xaa5):
            vals=[item+words[0]+words[1]+'！',item+words[0]+words[2],words[3]]
        elif i==0xa8c:
            vals=[item+words[0]+'[*item $21]'+words[1]]
        else:
            vals=words
        norm=u.residents.japanese
        check(list(map(norm,vals))==[norm(messages[n][0])for n in ids],f'Smith wording {i:03X} {words}')


def controls(cart,i):
    a,b=residents_check.bounds(cart,i)
    body=cart[a:b]
    # Both Japanese forms become the same whole English sentence. No AA
    # skip remains inside the text. Require all exits and grants verbatim.
    check(u.h('33aa') not in body,'Old inflection')
    if i in (0xa86,0xaa2):
        check(body.startswith(u.residents.NEXT) and body.endswith(u.residents.NEXT+u.original(i)[-3:]),'Material pauses')
    if i in (0xa87,0xaa3):
        check(body.endswith(u.original(i)[-24:]),'Start crafting')
    if i in (0xa88,0xaa4):
        check(body.startswith(u.original(i)[:9]) and body.endswith(u.h('36aa00')),'Craft check')
    if i in (0xa89,0xaa5):
        check(body.count(u.h('4220'))==1 and u.residents.NEXT+u.h('4220')+u.call(i+1) in body and
              body.endswith(u.h('36aa00')),'Craft grant')


def screens():
    shots={}
    for j,kind in enumerate(('weapon','armor')):
        product=(0x3b,0xb4)[j]
        choices=(u.h('3b170c3c49'),u.h('b4a1d9cb95'))[j]
        late=(u.h('4a'),u.h('a6566aa3'))[j]
        craft=(27775,28423)[j]
        def recipe(item):
            return [(28000,16,15),((0x976,item),16,31),('craft',16,47),((0x975,item),16,63)]
        for suffix in ('first','material','supply','skip','late'):
            menu=late if suffix=='late'else choices
            shots[kind+suffix,'menu']=[((0x970+j,item),56,15+n*16)for n,item in enumerate(menu)]+[(27579,56,15+len(menu)*16)]
        shots[kind,'page2']=[((28709,28734)[j],16,15)]
        shots[kind+'limit','page2']=[((28694,28719)[j],16,15)]
        shots[kind+'first','end']=[(craft,16,15)]
        shots[kind+'late','end']=recipe(0xa6)if j else [(craft,16,15)]
        shots[kind+'material','end']=recipe(choices[2])
        shots[kind+'supply','page1']=recipe(choices[2])
        shots[kind+'supply','page2']=[((27754,28401)[j],16,15)]
        shots[kind+'supply','end']=[(craft,16,15)]
        shots[kind+'progress','end']=[((27800,28447)[j],16,15),((0x973+j,product),16,31)]
        for suffix,final in [('take',(27849,28494)),('full',(27840,28485))]:
            shots[kind+suffix,'page1']=[((27821,28467)[j],16,15),((0x975,product),16,31)]
            shots[kind+suffix,'end']=[(final[j],16,15)]
        shots[kind+'onlyskip','menu']=[(27579,56,15)]
    for page in ('menu','page1','page2','end'):
        shots['smithsupply',page]=shots['weaponsupply',page]
    return shots


def paired(before,cart,key):
    a,b=[trace(c,u.folder(c,key))for c in (before,cart)]
    def values(log,t):
        return [v for _,name,v in log if name==t]
    for t in ('start','state','account','item','menu','choice','handoff'):
        check(values(a,t)==values(b,t),'Smith '+key+' '+t)
    accounts=values(b,'account')
    check(len(accounts)==2 and all(len(x)==672 for x in accounts),'Smith bag')
    check(len(values(b,'start'))==len(values(b,'state'))==1 and
          len(values(b,'handoff' if key.endswith('skip') else 'exit'))==1,'Smith exit')
    if not key.endswith('skip'):
        # C0:3756 observes depth zero with the last event bank still in 7A.
        # The no-material path returns from the original FC ingredient check.
        for log,bank in ((a,'FC'),(b,'FC' if key.endswith('material') or key=='armorlate' else '4A')):
            check(values(log,'return')[-1]=='1' and values(log,'op')[-1][:2]==bank and
                  values(log,'exit')==[bank+'08EF'],'Workshop return '+key)
    calls=values(b,'request')
    check([v for v in calls if int(v,16) not in u.BANKS['46']]==values(a,'request'),'Smith path')
    count=values(b,'menu')
    pick=u.CASES[key][1]
    check(values(b,'choice')==([pick+' '+count[0]] if pick else []),'Smith cursor')
    delay=0
    if count:
        first,second=[next(f for f,t,v in log if t=='menu')for log in (a,b)]
        delay=second-first
        check(abs(delay)<=16,'Menu speed')
    extra=int(key.endswith(('full','take')) or key=='armorsupply')
    check(int(b[-1][2])==int(a[-1][2])+extra,'Unexpected pauses')
    return dict(added_frames=b[-1][0]-a[-1][0],menu_delay=delay,pauses=extra,calls=calls)


def verify(cart):
    before=u.base.read()
    sources(before,cart)
    groups=u.groups(before)
    def relocate(i):
        def test(c,a,b):
            check((a,b)==residents_check.bounds(c,i),'Workshop bounds')
            controls(c,i)
        return test
    checks={i:relocate(i)for i in (0xa86,0xa87,0xa88,0xa89,0xaa2,0xaa3,0xaa4,0xaa5)}
    lines,data=u.voices.directory(u,cart,groups,relocated=checks)
    for i in checks:
        controls(cart,i)
    for i in gate.HELPERS:
        _,_,targets=gate.targets(cart,i)
        check(set(targets)==(set(u.recipes()) if i==0x976 else set(u.LABELS[i][1])),'Product coverage')
    shots=screens()
    pixels,seen,_=field_samples.lettering(u,cart,lines,shots)
    samples={k:paired(before,cart,k) for k in u.CASES}
    data.update(samples=samples,records=sum(map(len,u.LINES.values())),screens=len(shots),pixels=pixels,
                probes=gate.proof(cart),menus=sum(bool(v[1]) for v in u.CASES.values()))
    return data
