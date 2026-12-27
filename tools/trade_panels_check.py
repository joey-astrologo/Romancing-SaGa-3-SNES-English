"""Compare the paired information routes and the assisted edge displays."""
from PIL import Image
from . import trade_panels as t,trade_firms_check as previous
from .remaster import check
f,r=t.f,t.r
RED=(198,0,0)


def inventory(cart):
    # The stock tables and their offsets must remain valid on both images.
    old=t.base.read()
    check(cart[0x3d7800:0x3d9800]==old[0x3d7800:0x3d9800],'Changed business source')
    rows=t.messages(cart)
    allrows=previous.inventory(t.base.base.read())
    result=[]
    for kind,i,jp,label,src in allrows:
        if kind=='Message':
            if i in rows:
                ja,label,src=rows[i]
                check(jp==ja,'Business inventory')
            elif i in t.base.m.LABELS:
                label,src=t.base.m.LABELS[i],'Amount and punctuation'
            elif i==25:
                label,src='President {HERO}'+t.AFTER,'system 1311 · live name'
            elif i in (0,1,2,3,53,55):
                src='Review remaining uses of units'
            ptr=0x6c6240+i*2
            if i in rows or i in t.base.m.LABELS:
                addr=0x6c0000+int.from_bytes(cart[ptr:ptr+2],'little')
                raw=f.encoded(label)
                check(cart[addr:addr+len(raw)]==raw,f'Panel pointer {i}')
                if i==523:
                    label+=' '+t.TOWN
                elif i==71:
                    label=t.CALL+'{GL_NAME}'+label
            else:
                check(cart[ptr:ptr+2]==old[ptr:ptr+2],'Other entry changed')
        result.append((kind,i,jp,label,src))
    return result


def compare(mode,left,right):
    def shows(trace,skip):
        return [s for tick,key,s in trace if key=='render' and tick>=1200 and not
                (s.startswith('message ') and int(s.split()[1]) in skip)]
    removed={'options':{25},'towns':{175},'capital':{59,51}}.get(mode,set())
    added={54} if mode=='towns' else set()
    if mode=='group':
        # An extra empty refresh after the last coin settles.
        removed=added={125}
    check(shows(left,removed)==shows(right,added),'Different render sequence '+mode)
    def samples(trace):
        return [(i,s.split()) for i,k,s in trace if k=='state']
    def screens(trace):
        return [(i,s)for i,k,s in trace if k=='screen']
    route=t.ROUTES[mode]
    n=len(route.lstrip('+'))
    start=1860 if route.startswith('+') else 1200
    times=[(start+60*(i+1),str(i)) for i in range(n)]
    check(screens(left)==screens(right)==times and left[-1]==right[-1]==(times[-1][0],'done',str(n-1)),
          'Incomplete '+mode)
    check(len(samples(left))==len(samples(right))==n,'Missing trade state')
    for (i,x),(j,y) in zip(samples(left),samples(right)):
        check(i==j and len(x)==len(y)==8 and x[:6]==y[:6],f'Selection or balance {mode} {i}')
        if i==2460 and mode in ('group','capital'):
            # One more coin animation increment at this sample. Pin the
            # amount and remaining animation counter on each side.
            pair=(['00261140','00339916'],['00274197','00326802']) if mode=='group' else (
                  ['00028567','00012202'],['00032648','00008100'])
            check((x[6:],y[6:])==pair,'Coin transfer changed')
        else:
            check(x[6]==y[6],'Contribution changed')
            if mode not in ('options','towns') and (mode,i) not in (('capital',2400),('capital',2580),('capital',2100),('capital',2160),('group',2100)):
                check(x[7]==y[7],'Estimate changed')
    if mode in ('group','capital'):
        check(samples(right)[-1][1][5:7]==(['00151516','00601056']if mode=='group' else
              ['00161059','00040800']),'Wrong closing bid')
    return n


def visuals(mode,folder,rows):
    count=0
    def im(n):
        with Image.open(folder/f'{n}.png') as img:
            return img.convert('RGB')
    def label(image,text,x,y,color=(0,0,0)):
        nonlocal count
        previous.ink(image,text,x,y,f.batch.width(text)-1,color)
        count+=1
    def field(image,i,x,y):
        label(image,rows[i][1],x,y)
    selected={'info':[(0,0)],'list':[(3,1)],'learned':[(2,2)],'towns':[(1,3),(5,4),(9,5)]}
    for n,choice in selected.get(mode,[]):
        image=im(n)
        for k in range(6):
            label(image,rows[19+k][1],(136,209,288)[k%3],94+32*(k//3),RED if k==choice else (0,0,0))
    if mode=='info':
        for i,x in enumerate((32,96,256,384),29):
            field(im(1),i,x,222)
        label(im(1),'Business Location: Pidona',128,94)
        field(im(1),306,128,126)
        label(im(2),'Farm Tools',128,94)
        t.base.amount(im(2),3,199,94)
    if mode=='list':
        field(im(4),229,48,208)
        field(im(4),277,128,94)
    if mode=='groups':
        for j in range(9):
            field(im(2),187+j,48+160*(j%3),(208,238,270)[j//3])
        field(im(2),235,128,94)
        field(im(5),242,128,94)
    if mode=='learned':
        for j,i in enumerate(k for k in range(85,101) if k!=90):
            field(im(3),i,48+160*(j%3),222+32*(j//3))
        for n,i in enumerate((107,108,109,110,114,117,120),3):
            field(im(n),i,128,94)
    if mode=='options':
        for n,active in [(1,0),(2,1),(4,1),(5,2)]:
            image=im(n)
            label(image,'President Julian'+t.AFTER,151,94)
            for k,x in enumerate((144,224,316)):
                label(image,rows[26+k][1],x,126,RED if active==k else (0,0,0))
        field(im(3),323,128,94)
        field(im(6),322,128,94)
    if mode=='towns':
        label(im(2),'Q',199,222)
        for i,x in enumerate((16,136,84,224,304,384),35):
            field(im(6),i,x,222)
        field(im(6),520,128,94)
        field(im(7),531,128,94)
        for i,x in enumerate((80,160,240),42):
            field(im(10),i,x,222)
        for j,i in enumerate((454,456,463,472)):
            field(im(10),i,224,254+32*j)
        field(im(10),41,128,94)
        label(im(10),'items our company deals in.',156,126)
    if mode=='bounds':
        label(im(2),'WWWWWWWW Conglomerate',64,254)
        field(im(6),523,128,94)
        label(im(6),t.TOWN,128,126)
        previous.ink(im(7),'',128,126,256)
        field(im(10),480,224,254)
    if mode=='capital':
        label(im(5),'The president'+rows[137][1],16,38)
        field(im(5),65,120,286)
        field(im(5),66,388,350)
        label(im(8),'Pidona Fisheries'+rows[153][1],16,38)
        label(im(9),'You put in',350,38)
        t.base.amount(im(9),40800,452,38)
    if mode=='group':
        field(im(3),229,64,286)
        text=t.CALL+rows[229][1]+rows[71][1]
        label(im(8),text,496-(f.batch.width(text)-1),38)
    return count


def verify(cart):
    rows=t.messages(cart)
    proof={'additional':len(rows),'samples':{},'labels':{}}
    for mode in t.ROUTES:
        parent,child=[t.ROOT/h[:8]/('test-'+mode)for h in (t.base.SHA,r.sha(cart))]
        check((child/'sha256.txt').read_text()==r.sha(cart),'Panel recording')
        if mode!='bounds':
            check((parent/'sha256.txt').read_text()==t.base.SHA,'Control recording')
            proof['samples'][mode]=compare(mode,r.read_trace(parent),r.read_trace(child))
        else:
            check(r.read_trace(child)[-1]==(1920,'done','11'),'Assisted panel captures')
        proof['labels'][mode]=visuals(mode,child,rows)
    proof['companies']=previous.grid(cart)
    for mode in ('normal','wide'):
        before,after=[f.ROOT/h[:8]/mode for h in (t.base.SHA,r.sha(cart))]
        check((after/'sha256.txt').read_text()==r.sha(cart),'Amount replay image')
        def actions(path):
            return [(i,k,s)for i,k,s in r.read_trace(path)if k in ('screen','state','done')]
        check(actions(before)==actions(after) and len(actions(after))==19,'First funding results')
        t.base.figures(after,wide=mode=='wide')
    return proof
