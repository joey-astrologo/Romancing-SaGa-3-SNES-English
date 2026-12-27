"""Check both bid routes and the display-only negotiation and company sweeps."""
from PIL import Image
from . import trade_actions as t,trade_firms_check as previous
from .remaster import check
r,f=t.r,t.f


def inventory(cart):
    parent=t.base.read()
    names={**f.source(cart),**t.trade_owners.extra(cart)}
    def pointer(directory,i,label):
        addr=0x6c0000+directory+2*i
        ptr=0x6c0000+int.from_bytes(cart[addr:addr+2],'little')
        data=f.encoded(label)
        check(cart[ptr:ptr+len(data)]==data,'Business pointer '+str(i))
    for i,(_,name,_) in names.items():
        pointer(0x5820,i,name)
    for i,name in t.SPECIAL.items():
        pointer(0x6240,i,name)
    messages={}
    for key,(label,ids) in t.sentences(cart).items():
        i=(125+key%41 if key<82 else 73 if key==84 else 72)
        messages.setdefault(i,[]).append((label,', '.join(map(str,ids))))
    rows=[('Company',i,*name)for i,name in names.items()]
    for kind,i,jp,en,src in t.base.tests.inventory(parent):
        if kind=='Company':
            continue
        if i in messages:
            en=' / '.join(dict.fromkeys(s for s,_ in messages[i]))
            src='trade_events '+', '.join(n for _,n in messages[i])
        if i in t.SPECIAL:
            en,src=t.SPECIAL[i],'SFC draft'
        rows.append((kind,i,jp,en,src))
    check(len(rows)==817 and sum(src.startswith('Review') for *_,src in rows)==82,'Trade inventory')
    return rows


def limits(cart):
    names={**f.source(cart),**t.trade_owners.extra(cart)}
    widest=max((s for _,s,_ in names.values()),key=f.batch.width)
    skills={**{i:en for i,(_,en,_) in t.base.panels.messages(cart).items() if 85<=i<=106},**t.SPECIAL}
    longest=max(skills.values(),key=f.batch.width)
    widths=[]
    for text,ids in t.sentences(cart).values():
        s=text.format(HERO='W'*8,H_COMP_NAME='W'*8+' Conglomerate',E_COMP_NAME=widest,
            ART_NAME=widest,OWNER=widest,T_SKILL=longest)
        widths.append(f.batch.width(s))
    check(max(widths)<=480,'Negotiation overflow')
    return max(widths)


def image(path):
    with Image.open(path)as im:
        return im.convert('RGB')


def banner(path,label,right,live=False):
    x=497-f.batch.width(label)-int(live) if right else 16
    im=image(path)
    previous.ink(im,'',16,38,x-16)
    previous.ink(im,label,x,38,496-x)


def trace(cart,path):
    check((path/'sha256.txt').read_text()==r.sha(cart),'Wrong image '+path.name)
    data=r.read_trace(path)
    check(data[-1][1]=='done','Incomplete '+path.name)
    return data


def displays(cart):
    root=t.folder(cart,'owners')
    data=trace(cart,root)
    check(data[-1][2]=='grid','Grid sweep')
    calls=[s for _,key,s in data if key=='render' and s.startswith('company ')]
    names={**f.source(cart),**t.trade_owners.extra(cart)}
    for page in range(29):
        im=image(root/f'{page}.png')
        for cell in range(9):
            i=min(255,9*page+cell)
            check(calls[12*page+cell]==f'company {i} FD{0x3e40+14*i:04X} 14','Company dispatch')
            previous.ink(im,names[i][1] if i!=255 else '',60+160*(cell%3),208+30*(cell//3),116)
    root=t.folder(cart,'matrix')
    check(trace(cart,root)[-1][2]=='matrix','Sentence sweep')
    rows=t.sentences(cart)
    for k,(text,ids) in rows.items():
        label=text.format(HERO='W'*8,H_COMP_NAME='W'*8+' Conglomerate',E_COMP_NAME=names[249][1],
            ART_NAME=names[105][1],OWNER=names[249][1],T_SKILL='Smile')
        right=k<41 or k>=82
        banner(root/f'case-{k}.png',label,right,right and ('{HERO}' in text or '{H_COMP_NAME}' in text))
    return len(rows)


def before(mode):
    if mode=='capital':
        return t.base.panels.ROOT/t.base.SHA[:8]/'test-capital'
    return t.ROOT/t.base.SHA[:8]/mode


def compare(left,right,mode):
    def samples(data):
        return [(i,k,v) for i,k,v in data if k in ('screen','state','done')]
    a,b=samples(left),samples(right)
    check(len(a)==len(b)==2*len(t.ROUTES[mode][1:])+1,'Input count')
    for (i,k,u),(j,l,v) in zip(a,b):
        if mode=='smile' and k=='state' and i in (2340,2400,2460):
            # Only the scratch byte at 0A01 differs during Smile.
            check(u.endswith('0700') and v.endswith('0000'),'Smile scratch')
            u=u[:-4]+'0000'
        check((i,k,u)==(j,l,v),'Bid replay '+mode+str(i))
    return len(a)//2


def verify(cart):
    parent=t.base.read()
    for a,b in [(0x42bf4,0x43a89),(0x44904,0x44b72),(0x44b86,0x44b8e),
                (0x44c09,0x44c3c),(0x2f1cd0,0x2f1fe0),(0x3d3e40,0x3d4c40),(0x3d7800,0x3d9800)]:
        check(cart[a:b]==parent[a:b],'Negotiation source or mechanics')
    for a,raw in t.layout(parent).items():
        check(cart[0x6c0000+a:0x6c0000+a+len(raw)]==raw,'Negotiation data')
    samples={}
    for mode in t.ROUTES:
        path=t.folder(cart,mode)
        samples[mode]=compare(trace(parent,before(mode)),trace(cart,path),mode)
    path=t.folder(cart,'smile')
    banner(path/'7.png','Julian smiled gently.',True,True)
    banner(path/'resisted.png','Smile did not work on Pidona Fisheries.',True)
    path=t.folder(cart,'capital')
    banner(path/'5.png','The president talked to everyone in the company.',False)
    banner(path/'8.png','The representatives are calming down.',False)
    return dict(samples=samples,companies=255,displays=displays(cart),width=limits(cart),open=82)
