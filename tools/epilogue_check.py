"""Read back the ending selector, timed pages, identity, outcomes and return paths."""
from . import epilogue as u,cartridge_audit,town_choices_check as town,residents_check,latin
from .trade_actions_check import trace,image
from .remaster import check

ROUTES={'return':'','proposal':'AF3','release':'AF4','home':'AF4 AF6','baron':'AF4 AF5',
        'ellen':'AF7','sarah':'AF8','sinon':'AF9','trade':'AF9 AFA','miracle':'AFB','memory':'AFB AFC',
        'duke':'AFD','king':'AFD','shadow':'AFD AFE','monika':'AFF','marriage':'AFF AF5','sisters':'AF8 AF7','song':''}


# For each route list the original beat index carrying each successive Steam record.
# Multiple English pages can share a single original screen.
def original(key):
    return dict(
        **{'return':[2,3,4,5,7]},proposal=range(2,11),release=[2,3],home=[2,3,*range(4,12)],
        baron=[2,3,4,6,7,8,9,11,12],marriage=[2,3,4,6,7,8,9,11,12],
        ellen=[3,4,5,6],sisters=[3,4,5,6],sarah=range(3,10),sinon=range(1,4),trade=range(1,5),
        miracle=[2,3,4,7,8,9],memory=[2,3,4,6,7,8,10],duke=[3,4],king=[3,4],
        shadow=[2,4],monika=[2,3,4],song=range(2,8))[key]


def locations(cart,groups):
    # Index only the waits immediately following a translated page.
    data={}
    for i,(rows,tail) in groups.items():
        pc,end=residents_check.bounds(cart,i)
        for row in rows:
            pc+=len(row['pre'])
            for j,page in enumerate(row['pages']):
                block=u.field_blocks.Script()
                block.rows(page,row['width'],row['height'])
                pc+=len(block.data)
                final=j+1==len(row['pages'])
                post=row['post'] if final else row['joins'][j]
                offset=post.rindex(b'\x2b')
                short=row['number']==32294 and j==0
                check(pc+offset not in data and post[offset+1]>=(16 if short else u.ticks(page)),'Short scene hold')
                data[pc+offset]=row['line'],j+1,post[offset+1]
                pc+=len(post)
        check(pc+len(tail)==end,'Epilogue length')
    return data


def leader(k):
    actor,_,name=u.CASES[k]
    return u.NAMES[actor] if name=='stock' else name


def ink(row,page,k):
    return {(x,y+16*j) for j,s in enumerate(row['pages'][page-1])
            for x,y in latin.compose(s.replace('@',leader(k)),u.batch.FONT)[0]}


def white(path):
    im=image(path)
    check(im.size==(256,224),'Ending capture size')
    return {(j%256,j//256)for j,c in enumerate(im.getdata())if c==(255,255,255)}


def beats(log,loc):
    beat=0
    for p,(frame,kind,v) in enumerate(log):
        if kind!='beat':
            continue
        beat+=1
        pc=int(log[p-1][2][:6],16)
        check(log[p-1][2].endswith(' 2B') and log[p+1][1]=='panel','Beat trace')
        if pc in loc:
            line,page,ticks=loc[pc]
            check(int(v)==ticks,'Scene hold')
            yield beat,line,page,log[p+2][0]-frame


def placements():
    result={}
    def put(x,y,*ids):
        for n in ids:
            check(n not in result,'Duplicate page anchor')
            result[n]=(x,y)
    put(56,135,32261)
    put(56,47,32272,32278)
    put(16,135,32289,32294,32732,32777,32783,32800,32807)
    put(16,63,32310,32328,32345,32352,32357,32421,32455,32461,32467,32964)
    put(72,63,32321,32338)
    put(16,79,32361)
    put(48,39,32367,32519,32836,32851,32883)
    put(64,143,32392,32487,32493)
    put(64,63,32401,32449,32939,32947,32979,33008)
    put(16,71,32437,33021,33028)
    put(40,71,32475)
    put(16,143,32526,32564,32582,32914,32922)
    put(96,117,32541)
    put(96,135,32556,32572)
    put(96,151,32575)
    put(56,127,32609,32637,32665)
    put(96,15,32627,32630,32683,32686,32711)
    put(16,127,32698,32701)
    put(96,31,32714)
    put(16,23,32739,32767,32861,32868,32873)
    put(64,135,32749,32760)
    put(16,167,32805)
    put(88,135,32841)
    put(8,47,34163,34175,34189)
    put(8,79,34168)
    put(8,95,34182,34194)
    return result


# Earlier text that should still be visible in each capture, including
# the other speaker's panel when both remain on screen.
OVERLAYS={32272:(32261,),32278:(32261,),32361:(32357,),32526:(32519,),32575:(32572,),
          32627:(32609,),32630:(32609,),32637:(32630,),32683:(32665,),32686:(32665,),
          32711:(32701,),32714:(32701,32711),32739:(32732,),32767:(32760,),
          32805:(32800,),32841:(32836,),34168:(34163,),34182:(34175,),34194:(34189,)}


def check_skips(cart,groups):
    count=0
    for i in (0xaf5,0xaf7,0xafd):
        rows,_=groups[i]
        pc,end=residents_check.bounds(cart,i)
        for j,row in enumerate(rows):
            pc+=u.size([row])
            n=row['number']
            if n in (32922,32947) or n in u.ALTERNATES and row['actor']==u.ALTERNATES[n][0]:
                predicate=u.h('33f0ce') if i==0xafd else bytes([51,48+row['actor'],204])
                a=pc-u.size([dict(row,pre=b'')])-7
                second=2 if n==32922 else u.size([rows[j+1]])
                target=pc-2 if n==32922 else pc
                check(cart[a:a+6]==predicate+u.h('4e024e') and a+7+cart[a+6]==target and
                      cart[target-2:target]==bytes([78,second]) and target+second<end,'Wrong ending branch')
                if n==32922:
                    check(cart[target:target+2]==u.h('0a3f'),'King speech')
                count+=1
    check(count==7,'Conditional speeches')


def directory(cart):
    groups=u.groups(u.base.read())
    survey=cartridge_audit.survey(cart)
    lines={}
    data=dict(regions={})
    check_skips(cart,groups)
    for bank,ids in u.BANKS.items():
        # Both original AFD skips crossed Japanese text. Validate the
        # relocated commands and destinations instead of the old sizes.
        rows,stats=town.directory(cart,{i:groups[i]for i in ids},bank=bank,survey=survey,
                         relocated={0xafd:lambda c,a,b:check_skips(c,groups)})
        check(not lines.keys()&rows.keys(),'Repeated ending')
        lines.update(rows)
        data['regions'][bank]=stats
    numbers=set(sum(u.LINES.values(),()))
    check({r['number']for r in lines.values()}==numbers==placements().keys(),'Endings source')
    data.update(records=len(numbers),versions=len(lines),scripts=len(u.LINES))
    for key in ('size','blocks','pages'):
        data[key]=sum(stats[key] for stats in data['regions'].values())
    return lines,locations(cart,groups),data


def expected(k):
    actor=u.CASES[k][0]
    if k in ('king','duke'):
        return [32914,32939] if k=='king' else [32922,32947]
    if k=='memory':
        return [32800,32805,32807,*u.LINES[0xafc]]
    scenes={'return':[0xaf2],'home':[0xaf4,0xaf6]}.get(k,[int(ROUTES[k].split()[-1],16)] if ROUTES[k] else [0xb1b])
    return [(n,actor) if n in u.ALTERNATES else n for i in scenes for n in u.LINES[i]]


def compare(k,before,cart,lines,loc):
    base,target=(trace(c,u.folder(c,k)) for c in (before,cart))
    def values(name):
        a,b=([v for _,kind,v in log if kind==name]for log in (base,target))
        check(a==b,'Ending '+name+' '+k)
        return a
    check(values('start')==values('state') and len(values('state'))==1,'Ending flags '+k)
    check(values('leader')==[str(u.CASES[k][0])] and len(values('name'))==1,'Leader '+k)
    check(values('done')==['0'] and not values('wait'),'Unexpected button '+k)
    oldmaps=[]
    entries=expected(k)
    for log in (base,target):
        calls=ROUTES[k].split()+(['A3F'] if k=='king' and log is target else [])
        check([v for _,kind,v in log if kind=='request']==calls,'Ending route '+k)
        check([v for _,kind,v in log if kind=='return'][-1:] == ['1'] and
              len([v for _,kind,v in log if kind=='exit'])==1,'Ending exit')
        maps=[v.split()[0]for _,kind,v in log if kind=='panel']
        if log is base:
            oldmaps=maps
        else:
            check(set(oldmaps)==set(maps),'Ending maps')
    check(len(entries)==len(original(k)),'Ending reference count')
    sources=dict(zip(entries,original(k)))
    pictures=[]
    shown={}
    masks=placements()
    for beat,line,page,dt in beats(target,loc):
        row=lines[line]
        n=row['number']
        x,y=masks[n]
        extra=n==32294 and page==2
        if extra:
            y+=16
        panel={(x+i,y+j)for i,j in ink(row,page,k)}
        other=OVERLAYS.get(n,()) if not extra else (n,)
        want=panel.union(*(shown[m] for m in other))
        actual=white(u.folder(cart,k)/f'beat{beat}.png')
        check(want==actual,f'{k} {n}.{page} missing {len(want-actual)}, extra {len(actual-want)}')
        check(oldmaps[sources[line]-1]==maps[beat-1],'Wrong ending map '+k)
        shown[n]=panel
        ticks=row['post'] if page==len(row['pages']) else row['joins'][page-1]
        duration=ticks[ticks.rindex(b'\x2b')+1]*2
        check(duration<=dt<=duration+5,f'Ending timing {k} {n} {dt}/{duration}')
        pictures.append(dict(record=n,page=page,before=sources[line],after=beat,frames=dt,pixels=len(actual)))
    check([(p['record'],p['page'])for p in pictures]==[(lines[n]['number'],j+1)
          for n in entries for j in range(len(lines[n]['pages']))],'Missing speech '+k)
    return pictures


def verify(cart):
    lines,loc,data=directory(cart)
    before=u.base.read()
    check({line for k in u.CASES for line in expected(k)}==set(lines),'Missing ending variant')
    data['samples']={k:compare(k,before,cart,lines,loc)for k in u.CASES}
    data.update(screens=sum(map(len,data['samples'].values())),
                pixels=sum(p['pixels']for shots in data['samples'].values()for p in shots))
    return data
