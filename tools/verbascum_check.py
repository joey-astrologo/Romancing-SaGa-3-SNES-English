"""Verify every destination, both ways of declining and each exact port panel."""
from PIL import Image
from . import verbascum_run as u, anemone_check as old, latin
from .fennel_preview import header,pic
from .remaster import check

t,r,ROOT=u.t,u.r,u.ROOT
SHA='2d72e7f2926c662830d4b3941496df37b275418651647ed5d873fb46a7925a48'
RELEASE={0:29810,2:29810,3:29826,4:29820,5:29822,6:30477,7:30639}
QUESTION={0:27797,2:27797,3:27853,4:27853,5:27853,6:27854,7:27853}
MENU={0:28018,2:28018,3:28018,4:28018,5:28027,6:28176,7:28184}


def ink(path,i,key,menu):
    ask,opts=((48,31),(64,135))if i in (0,2)else ((64,143),(48,39))
    if i==6:
        ask,opts=(72,127),(64,119)
    if i==7:
        ask,opts=(64,103),(48,103)
    expected=set()
    def add(x,y,text,red):
        expected.update((x+a,y+b,red)for a,b in latin.compose(text,t.f.batch.FONT)[0])
    if not menu or i not in (6,7):
        add(*ask,t.ASK[i],False)
    if menu:
        select={'leave':len(t.CHOICES[i])-1,'ride':int(i==5),'cancel':0,'other':int(i==7)}[key]
        for j,line in enumerate(t.CHOICES[i]):
            add(opts[0],opts[1]+16*j,line,j==select)
    with Image.open(path)as im:
        actual={(j%256,j//256,px!=(255,255,255))for j,px in enumerate(im.convert('RGB').getdata())
                if px[0]==255 and abs(px[1]-px[2])<=3}
        check(im.size==(256,224)and actual==expected,'Wrong port lettering '+str(path))


def timing(rows,i,en,info):
    n=t.EVENTS[i]
    qa,ma=info['waits'][i]
    if not en:
        first={0:0xe876,2:0xf0bf,3:0xaf5e,4:0xeea7,5:0x8aa5,6:0xaae7,7:0xd16a}
        qa=0xfb0000+first[i]
        ma=qa+{5:19,7:21}.get(i,14)
    q=QUESTION[i]+({5:3,7:1}.get(i,0)if en else 0)
    for addr,begin,stop in [(qa,q,28002),(ma,MENU[i],28312 if i in (6,7)else 28156)]:
        actual=[int(x[0])for x in rows if int(x[5],16)==addr]
        check(actual==list(range(begin,stop)),f'Unexpected {n:X} wait {addr:X} at {actual[:1]} to {actual[-1:]}')


def outcome(rows,path,i,key):
    start=27790 if i in (0,2)else 27846
    if key=='ride':
        release=RELEASE[i]
        dest=['004','600','256']
    elif key=='other':
        release,dest=(29787,['061','600','288'])if i==5 else (30555,['151','416','40'])
    else:
        release=28318 if i in (6,7)else 28164
        dest=[t.fares.ROUTES[i][4],*map(str,{0:(416,224),2:(416,224),3:(600,296),4:(408,296),
                                         5:(600,296),6:(168,112),7:(432,464)}[i])]
    flags=[int(y[0])for x,y in zip(rows,rows[1:])if x[7]!=y[7]]
    check(flags==[start,release]and rows[-1][7]=='0'and rows[-1][2:5]==dest,'Changed exit '+str(path))
    w=(path/f'w{rows[-1][0]}.bin').read_bytes()
    check(w[0xf319]==(1 if i==0 else 2)and w[0xf080:0xf082]==t.h('0000'if i==0 else'2512')
          and int(rows[-1][11])==2100-t.fares.FARES[i]and rows[-1][9]=='560','Changed fare or party')


def compare(pair,i):
    pcs=old.compare(pair)
    at={6:28165,7:28168}.get(i,28007)
    depth=[(int(x[0]),int(x[5],16),x[8],y[8])for x,y in zip(*pair)if x[8]!=y[8]]
    expected=[(at+j,0x7ed56d+j,'1','0')for j in range(5 if i==5 else 4)]
    if i==5:
        expected.extend((28016+j,0x7ed56d+j,'1','0')for j in range(4))
    check(depth==expected,'Different place calls')
    return pcs


def verify(root=ROOT,*,control=None,image=None):
    parent=t.parent.read()
    info=t.event(parent)
    if control is None:
        control=parent
    if image is None:
        image=t.build(parent)
        check(r.sha(image)==SHA,'Changed Verbascum')
    check(all(image[a:a+len(d)]==d and control[a:a+len(d)]==parent[a:a+len(d)]for a,d in info['edits']),
          'Changed port edits')
    seen=set()
    frames=panels=pairs=0
    def load(key,tape,shots,lo):
        nonlocal frames,pairs
        rows=[]
        for side,cart in [('base',control),('trial',image)]:
            path=root/side/key
            rec=old.kc.read(path,r.sha(cart),tape,shots,lo)
            if lo:
                source=root/side/'walk'if lo==u.PORT else path.parent/'arrive'
                check(rec[0][13]==r.sha((source/f'w{lo}.bin').read_bytes())and
                      tape[:lo]==source.with_suffix('.keys').read_bytes()[:lo],'Wrong approach')
            rows.append(rec)
        frames+=len(rows[0])
        pairs+=1
        before,after=root/'base'/key,root/'trial'/key
        for tick in [*shots,len(tape)]:
            if not 27980<=tick<=28289:
                check((before/f't{tick}.png').read_bytes()==(after/f't{tick}.png').read_bytes(),
                      'Changed non-menu frame '+str(after)+' '+str(tick))
        return rows
    a,b=load('walk',u.PREFIX+bytes([255])*65,[21950,u.PORT],0)
    check(a==b,'Different power-on')
    for i in u.PORTS:
        a,b=load(f'{i}/arrive',u.voyage(i)+bytes([255])*30,[25780,27140,u.ARRIVAL],u.PORT)
        check(a==b and a[-1][2]==t.fares.ROUTES[i][4],'Different outbound trip')
        for key in u.cases(i):
            rel=f'{i}/'+u.case_name(i,key)
            suffix,shots=u.commands(i,key)
            pair=load(rel,u.voyage(i)+suffix,shots,u.ARRIVAL)
            for en,rows in enumerate(pair):
                timing(rows,i,en,info)
                outcome(rows,root/('trial'if en else'base')/rel,i,key)
            pcs=compare(pair,i)
            check(pcs&set(info['marks'])==set(info['paths'][i]),'Incomplete ferry script')
            seen.update(pcs&set(info['marks']))
            for tick in shots:
                if tick<=28289:
                    ink(root/'trial'/rel/f't{tick}.png',i,key,tick in (28133,28289))
                    panels+=1
    check(seen==set(info['marks']),'Missing port')
    return dict(pairs=pairs,frames=frames,panels=panels,marks=len(seen))


def boundaries(root=ROOT):
    info=t.event(t.parent.read())
    results=[]
    for i in (5,7):
        for en in (False,True):
            folder=root/('trial'if en else'base')/str(i)
            digest=SHA if en else t.parent.SHA
            q,m=info['waits'][i]if en else ((0xfb8aa5,0xfb8ab8)if i==5 else(0xfbd16a,0xfbd17f))
            first=27855+({5:3,7:1}[i]if en else 0)
            for n in range(27851,27860):
                rows=old.kc.read(folder/f'fast{n}',digest,u.fast_tape(i,n),[],u.ARRIVAL)
                check(rows[0][13]==r.sha((folder/'arrive/w27780.bin').read_bytes()),'Wrong tap origin')
                check(int(rows[-1][5],16)==(q if n<first else m if i==5 else q+1),'Changed input threshold')
            results.append(first)
    return results


def gallery(root=ROOT):
    out=[header('Seven return ferries','PRIVATE PLAYTEST').replace('FENNEL','VERBASCUM'),
         '<aside>Each pair starts with the same ticket out of Pidona. Try the return trip, choose Leave or cancel with B. '
         'All seven lists wait for a choice on the original frame. The first tap on the longer greeting works '
         'three frames later at Zweig and one later at Great Arch. All pictures come from Snes9x.</aside>']
    for i in u.PORTS:
        title=t.fares.DEST[i]
        out.append(f'<h2 id="port{i}">{title}</h2>')
        cue='Walk up to the sailor.'if i in (0,2)else 'Speak to the sailor.'
        if i in (6,7):
            cue+=' The menu replaces the greeting.'
        out.append(f'<p>{cue} The choices are ready on frame {MENU[i]:,}. '
                   f'Back in Pidona, control returns at {RELEASE[i]:,}.</p>')
        def pair(k,ts,caption):
            key=u.case_name(i,k)
            images=[]
            for name,tag in [('base','Before'),('trial','English')]:
                images.append(pic(root,root/name/str(i)/key/f't{ts}.png',f'{tag} · {caption} · {ts:,}'))
            out.append('<section>'+''.join(images)+'</section>')
        menu=28289 if i in (6,7)else 28133
        pair('ride',27980,'Greeting')
        pair('ride',menu,'To Pidona')
        pair('leave',menu,'Leave')
        if i in (5,7):
            place='Myules'if i==5 else'Ache'
            pair('other',menu,place)
            pair('other',u.ARRIVAL+len(u.commands(i,'other')[0]),'Arrival in '+place)
        pair('ride',u.ARRIVAL+len(u.commands(i,'ride')[0]),'Back in Pidona')
    return ''.join(out)+'</main></html>'
