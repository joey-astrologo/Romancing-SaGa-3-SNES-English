"""Compare the split dark-room conversations and the two reunions."""
from itertools import groupby
from . import larkspur_dark_run as u,anemone_check as field
from .remaster import check

s,r,p=u.s,u.r,u.s.p


def pages(route):
    top,left,right,low,mid=(16,15),(16,87),(96,159),(16,103),(56,15)
    static={47527:(right,(*top,47516,0)),47547:(right,(*left,47540,0)),47577:(right,(*left,47572,0)),
            47598:(right,),47608:(left,(*right,47598,0)),47615:(right,(*left,47608,0)),
            47635:(left,(*right,47615,1)),47648:(right,),47667:(left,),47678:(right,),
            47686:(left,),47692:((96,151),),47713:(right,),
            47784:(mid,),47800:(right,(*mid,47784,1)),47804:((32,15),(*right,47800,0)),
            47815:(low,),47826:(right,(*mid,47823,0)),47832:(low,),47836:(mid,(*low,47832,0)),
            47844:(low,(*mid,47836,0)),47850:((32,15),(*low,47844,0)),
            47866:(low,(32,15,47850,1)),47883:(mid,(*low,47866,1)),47890:(right,),
            47900:(top,(*right,47890,0)),47909:(right,(*top,47900,0)),47917:(low,),47961:((56,103),)}
    timed=u.steps(route)
    result={t-40:[(*static[k][0],k,j),*static[k][1:]]for (k,j),t in timed.items()}
    result[timed[47547,0]+120]=[(128,167,47559,0),(16,111,47564,0)]
    if u.u.three(route):
        result[timed[47917,2]+185]=[(*top,47953,0)]
        result[timed[47917,2]+75]=[(*top,47943,0),(*right,47946,0)]
    else:
        a=timed[47713,0]
        stanza=result[a-40]
        stanza.extend([(16,103,48128 if u.lead(route)else 48121,0),
                       (16,119,48131 if u.lead(route)else 48123,0)])
        result[a+55]=[(*left,47719,0),(16,119,47729,0),(*right,47729,0)]
        result[a+185]=[(*left,47736,0),(*low,47741,0),(*right,47746,0)]
        result[a+312]=[(*left,47758,0),(*right,47746,0)]
    return result


def text(name,route,label):
    actor=u.lead(route)
    words=label
    for tag,(idx,default)in s.old.TAGS.items():
        value=name if actor==idx and name not in ('stock','typed')else default
        words=words.replace(tag,value)
        if idx==6:
            words=words.replace('^',value[0])
    return words


def ink(folder,tick,route,name,items):
    expected=[(x,y+16*j,[row])for x,y,n,i in items for j,row in
              enumerate(text(name,route,s.LAYOUT[n].split('/')[i]).split('|'))if row]
    field.ink(folder,tick,expected)

ROOT=s.FINAL
AUDIENCE={'julian':151838,'monika':152738,'julian3':152754,'monika3':153654}
EXIT={'julian':152888,'monika':153789,'julian3':154289,'monika3':155190}


def visit(folder,route,name,digest,en=True,*,aligned=False):
    k=u.lead(route)
    tape,shots=u.controls(route,name,en,aligned)
    rows=field.kc.read(folder,digest,tape,shots,u.START)
    third=u.u.three(route)
    expected=['4A1','4A5',*(['4A6']if k else []),'4AB',
              *(['4AC']if third else ['4B0','4B1']if k else ['4B0']),
              '4AE'if third else'4AD','885','B37',*(['4AF']if k else [])]
    check([e for e,_ in groupby(rows,key=lambda z:z[1])]==expected,'Different event route')
    approach=AUDIENCE[route]+(0 if en or aligned else u.difference(route,name))
    check(next(int(z[0])for z in rows if z[1]in('4AD','4AE'))==approach,'Changed audience timing')
    check(all(x[7]==str(int(int(x[0])<EXIT[route]))for x in rows[146000-u.START:])and
          rows[-1][2:5]==['056'if k else '051','104','296'],'Wrong palace exit')
    for t in shots:
        if t>=approach:
            continue
        ram=(folder/f'w{t}.bin').read_bytes()
        check(ram[0xf300:0xf308]==u.v.q.names.encoded(k,name) and ram[0xf319]==1 and
              ram[0xef00:0xef02]==s.h('19f3'),'Changed lead, party test or scratch')
    return rows


def joined(folder,cart,digest,*,reference=ROOT):
    check(r.sha(cart)==digest,'Wrong joined image')
    p.check_reader(cart)
    for a,raw in s.event(s.parent())['edits']:
        check(cart[a:a+len(raw)]==raw,'Different dark-room overlay')
    frames=visits=screens=0
    for route in u.ROUTES:
        tape,shots=u.plan(route,True)
        for name in u.NAMES:
            here=folder/route/name
            old=reference/'trial'/route/name
            a=visit(old,route,name,s.SHA)
            z=visit(here,route,name,digest)
            check(a==z,'Joined trace changed '+route+' '+name)
            for t in [*shots,len(tape)]:
                check((here/f't{t}.png').read_bytes()==(old/f't{t}.png').read_bytes(),'Changed joined panel')
            visits+=1
            screens+=len(shots)+1
            frames+=len(z)
    return dict(routes=visits,frames=frames,screens=screens)


CONTROL={
    'julian':'59836eb36dbff3774620187590cf2d628a472d63303c2e1db114d6d27075f38d',
    'monika':'2413e745b4e1d3c99619b74043b21fbbd88d9db3026a6bc2f90b340a598653dd',
    'julian3':'14af189c4f704f2de5530e20c2ae7438c252f57114680757a3b0c0045717dc70',
    'monika3':'c8992d72063e12896581ef15d56076ede252f4da78a192037848d696df275bcd'}


def compare(root,route,name,info):
    shift=u.difference(route,name)
    trial=root/'trial'/route/name
    native=root/'control'/route/name
    before=root/'align'/route/name if shift else native
    actual=visit(trial,route,name,s.SHA)
    raw=visit(native,route,name,p.SHA,False)
    aligned=visit(before,route,name,p.SHA,False,aligned=True)if shift else raw
    tape,shots=u.plan(route,True)
    ticks=u.steps(route)
    arrival=AUDIENCE[route]
    # The replay retains both the same-advance and time-matched pairs.
    if shift:
        at=ticks[47713,0]
        edited=set(range(at,at+3))^set(range(at-shift,at-shift+3))
        check({int(x[0])for x,y in zip(aligned,raw)if x[14]!=y[14]}==edited,'Different final advance')
    for x,y,z in zip(aligned,actual,raw):
        tick=int(x[0])
        check(x[:5]+x[7:8]+x[9:13]==y[:5]+y[7:8]+y[9:13],'Different party or motion')
        check(z[7]==y[7]and z[9]==y[9]and z[11]==y[11],'Different activity, RNG or funds')
        if tick<min(arrival,arrival+shift):
            check(z[:5]+z[9:13]==y[:5]+y[9:13],'Different early state')
        if tick>=arrival:
            check(x[:13]==y[:13],'Changed control after reunion')
        if tick<(147248 if u.lead(route)else 146343):
            check(x==y,'Different Godwin approach')
        if x[8]!=y[8]:
            check(0x7ed56d<=int(x[5],16)<=0x7ed575 or x[1]in('4B0','4B1'),'Unexpected original lookup')
        if y[5].startswith('73'):
            check(any(a<=int(y[5],16)<=end and int(y[6],16)==end%65536 for a,end in info['events'].values()),
                  'Unexpected pool cursor')
    for key,t in ticks.items():
        check(int(actual[t-40-u.START][5],16)==info['waits'][key],'Missed manual wait '+str(key))
    panels=pages(route)
    check(set(shots)==set(panels)|{t-40 for t in u.palace(route)},'Missing panel')
    for t,items in panels.items():
        ink(trial,t,route,name,items)
        if name=='typed':
            check((trial/f't{t}.png').read_bytes()==(trial.parent/'stock'/f't{t}.png').read_bytes(),
                  'Typed and stock portraits of the same name differ')
    # The seven unaligned court comparisons are pinned by phases() below.
    for t in [*[a-40 for a in u.palace(route)],len(tape)]:
        photos=[(z/f't{t}.png').read_bytes()for z in (before,native,trial)]
        check(photos[0]==photos[2]and(shift and t!=len(tape) or photos[1]==photos[2]),'Changed reunion picture')
    for t in [*[a-40 for a in u.palace(route)],len(tape)-1]:
        x,y,z=[(d/f'w{t}.bin').read_bytes()[0xef00:0xfb00]for d in (before,trial,native)]
        check(x==y,'Different aligned outcome')
        if route=='julian'and shift:
            check(y[:0x40d]==z[:0x40d]and y[0x40e:]==z[0x40e:]and z[0x40d]==y[0x40d]+1,
                  'Wrong play timer difference')
        else:
            check(y==z,'Different unaligned outcome')
    return len(actual),len(panels),{int(row[5],16)for row in actual}


def routing(root,info):
    from . import larkspur_pool_check as top,lotan_check
    cart=s.build(s.parent())
    check(r.sha(cart)==s.SHA,'Wrong cave image')
    p.validate(cart,info['marks'])
    folder=root/'routing'
    report=top.probes(folder,s.SHA,info['marks'])
    check((folder/'selector/sha256.txt').read_text()==s.SHA,'Wrong route data')
    expected=(top.ROOT/'before/selector/lookups.tsv').read_text().splitlines()
    data=(folder/'selector/lookups.tsv').read_text().splitlines()
    for n,(lo,end)in info['events'].items():
        expected[n]=f'{n:03X}\t73\t{lo&65535:04X}\t{end&65535:04X}\t1'
    check(data==expected,'Wrong selector')
    lotan_check.selector(data)
    return dict(report,selectors=len(data))


def verify(root=ROOT):
    from . import larkspur_dark_initial as probe
    info=s.event(s.parent())
    result=routing(root,info)
    check(phases(root)==(26,2522,'539e7653bf1888c1968efb07eb3c9747ef2f5b18b1f5d32b0d1cd9194c71e5e8'),
          'Different lamp or cursor phase')
    seen=probe.verify(root)
    frames=panels=pairs=offsets=0
    for route in u.ROUTES:
        controls=b''.join((root/'control'/route/w/'field.tsv').read_bytes()for w in u.NAMES)
        check(r.sha(controls)==CONTROL[route],'Different unaligned control')
        for name in u.NAMES:
            n,m,pcs=compare(root,route,name,info)
            frames+=n
            panels+=m
            seen.update(pcs)
            pairs+=1
            offsets+=int(bool(u.difference(route,name)))
    check(set(info['marks'])<=seen,'Unexercised text blocks')
    return dict(result,frames=frames,panels=panels,pairs=pairs,offsets=offsets,initials=len(probe.CASES))


def phases(root):
    """Pin native and English RGB values at each changed lamp and arrow pixel."""
    from hashlib import sha256
    from PIL import Image
    digest=sha256()
    count=0
    samples=0
    for k in ('julian','monika'):
        for w in u.NAMES:
            if not u.difference(k,w):
                continue
            for t in u.palace(k):
                paths=[root/side/k/w/f't{t-40}.png'for side in ('control','trial')]
                if paths[0].read_bytes()==paths[1].read_bytes():
                    continue
                samples+=1
                digest.update(f'{k} {w} {t-40}\n'.encode())
                with Image.open(paths[0])as a,Image.open(paths[1])as b:
                    check(a.size==b.size==(256,224),'Wrong palace screen')
                    for i,(x,y)in enumerate(zip(a.convert('RGB').getdata(),b.convert('RGB').getdata())):
                        if x==y:
                            continue
                        col,row=i%256,i//256
                        lamp=(56<=col<=64 or 192<=col<=200)and 11<=row<=22
                        blink=t-40==153088 and w in ('typed','WWWWWWWW')and 232<=col<=239 and 114<=row<=118
                        check(lamp or blink,'Unexpected unaligned pixels')
                        digest.update(bytes([col,row,*x,*y]))
                        count+=1
    return samples,count,digest.hexdigest()


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Voices in the dark</title>
<style>{STYLE} img{{background:#100f08}} details{{margin:1rem auto}}</style><main>
<small>LOANNE · ASSISTED CAVE ROUTES · SNES9X</small>
<h1>Voices in the dark</h1>
<p>Julian calls to Monika. The cave goes dark, and the speakers appear in different parts of the screen.
The first five comparisons lead into two versions of the rescue.</p>
<aside>The test moves a blocking flame and sets the lead in working memory. The minstrel route
also borrows a third party slot for one comparison. Each visit continues through the audience
and back to field control. The controls use the earlier five English lines with Japanese in the other windows.</aside>''']
    def panel(route,name,t,tag,label):
        return pic(root,root/tag/route/name/f't{t}.png',f'{label} · {t:,}')
    def compare(route,t):
        items=pages(route)[t]
        source=', '.join(str(i)for i in sorted(set(item[2]for item in items)))
        old=min(tick for tick in u.plan(route,False)[1]if tick>=t)
        return (f'<p><small>Steam {source}</small></p><section>'+
                panel(route,'stock',old,'control','Earlier build')+
                panel(route,'stock',t,'trial','English')+'</section>')
    for title,k,lo,end in [('Calling through the dark','julian',147000,148000),
                           ('Julian and Monika','julian',148000,152000),
                           ('With the minstrel','julian3',148000,153000)]:
        html.append(f'<h2>{title}</h2>')
        samples=[t for t in sorted(pages(k))if lo<=t<end]
        split=2 if len(samples)<10 else 3
        html.extend(compare(k,t)for t in samples[:split])
        html.append(f'<details><summary>Show the other {len(samples)-split} comparisons</summary>')
        html.extend(compare(k,t)for t in samples[split:])
        html.append('</details>')
    html.append('''<h2>A name spoken twice</h2><p>Monika leads this branch. Her first letter appears
before the pause, followed by her full name. The final row uses every available letter in the long-name test.
The first row of the preceding exchange uses a native automatic line break to keep all three rows on screen.</p>''')
    for t in (150990,152050):
        html.append('<section>')
        for name,caption in [('stock','Monika'),('Luna','Luna'),('I','Single letter'),('WWWWWWWW','Eight Ws')]:
            html.append(panel('monika',name,t,'trial',caption))
        html.append('</section>')
    html.append('''<h2>The last advance</h2><p>Eight letters take four extra samples to draw in Julian’s
earlier version. The first comparison uses the regular advance, then the second uses an earlier A press to align
the lookup with the new script. Only the two torches differ in the first pair. The clock catches up with the adjusted press.</p>''')
    for tag,label in [('control','Original advance'),('align','Earlier by four ticks')]:
        html.extend(['<section>',panel('julian','WWWWWWWW',152188,tag,label),
                     panel('julian','WWWWWWWW',152188,'trial','English'),'</section>'])
    html.append('<h2>Back in the palace</h2><p>Both versions restore control on the same frame in all twenty visits.</p>')
    for k in ('julian','monika3'):
        t=len(u.plan(k,True)[0])
        html.extend(['<section>',panel(k,'stock',t,'control','Earlier build'),panel(k,'stock',t,'trial','English'),'</section>'])
    return ''.join(html)+'</main></html>'
