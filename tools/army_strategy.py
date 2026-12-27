"""Draw all six awards on the original C3:4518 instruction schedule."""
from . import army_learn as learn,checkpoint
from .remaster import check
c,t,r,base,src=learn.calls,learn.t,learn.r,learn.base,learn.src
raw,word,w=c.raw,c.word,c.w
TITLES=['Attack','Courageous','Defense','Ironwall','Blitz','Surprise']


def lines(i):
    first=i%2
    return (['','develops a new strategy','from the battle!'] if first else ["That's not all!"])+[
        TITLES[i-43]+' strategy','','is added to the book!'if first else 'is also acquired!']


def literal(cart):
    rows=src.roster(cart)
    for i,pc,data in src.directory(cart):
        if not 43<=i<=48:
            continue
        runs=src.runs(pc,data)
        copy=lines(i)
        text=src.TAG.sub('',rows[i]['target'].replace('$24',' ').replace('$2f',' '))
        check(' '.join(text.split())==' '.join(filter(bool,copy)),'Award text '+str(i))
        check(len(copy)==len(runs),'Award lengths')
        # Slots 0..5 belong to the live order. Avoid the native captain
        # tiles on the first page. Every page is cleared before the next.
        used=20
        for j,(title,run)in enumerate(zip(copy,runs)):
            y=7-2*((len(copy)-1-j)%3)
            if len(copy)==4 and j==0:
                y=5
            if j==len(copy)-3:
                used=6
            steps=[(addr,(k+(6 if j==len(copy)-2 else 0))%8==0)for k,addr in enumerate(run)]
            left=(257-w.flow.width(title))//2 if len(copy)==4 and not j else 66
            ink=w.lettering(title,left) if title else set()
            yield from c.tiles(y,ink,steps,used)
            used+=len(steps)


def formation(cart):
    for slot,name in learn.names(cart).items():
        if slot<96:
            continue
        pc=c.ORDER+12*slot
        steps=[]
        for j in range(6):
            pc+=1+(cart[pc]<0x24)
            steps.append((pc,j==0))
        yield from c.tiles(5,c.label(192,name),steps,0)


def changes(cart):
    check(r.sha(cart)==base.SHA,'Wrong award parent')
    previous=c.changes(c.base.read())
    def gaps(bank):
        used=[(pc%65536,pc%65536+len(data))for pc,_,data in previous if pc>>16==bank]
        return checkpoint.mirror_gaps(r.rom_bytes(),cart,bank,0x1810,0x1811,reserved=used)
    art=gaps(0x51)
    free=[(a+a%2,min(0x7e00,z))for a,z in gaps(0x56) if a+16<0x7e00]
    edits=[]
    def put(pc,data):
        edits.append((pc,cart[pc:pc+len(data)],bytes(data)))
    def reserve(data):
        pos=0x560000+checkpoint.fit(free,len(data)+len(data)%2)
        put(pos,data)
        return pos
    def jump(data):
        return b'\x5c'+c.long(reserve(data))
    def read(at):
        return int.from_bytes(cart[at:at+2],'little')
    masks={data:pc&65535 for pc,_,data in previous if pc>>16==0x51}
    records={}
    def insert(job):
        pc,y,x,tile,n,mask,short=job
        if mask not in masks:
            masks[mask]=checkpoint.fit(art,len(mask))
            put(0x510000+masks[mask],mask)
        rec=c.renderer.describe(y,x,tile,n,masks[mask],short)
        if rec not in records:
            runs=[(z-a,a,z)for a,z in free if z-a>=16 and a<0x1df0]
            _,a,z=min(runs)
            free.remove((a,z))
            free.append((a+16,z))
            put(0x560000+a,rec)
            records[rec]=0x8200+a
        return records[rec]
    check(not any(cart[0x714030:0x714040]+cart[0x7140b0:0x7140c0]),'Blank glyph')
    for job in literal(cart):
        page,lo=divmod(job[0]-src.DATA,256)
        pc=0x650000+read(0x651200+page*2)+lo*2
        check(read(pc)==0,'Occupied literal')
        # The number of captain glyphs determines the length of the next
        # DMA. The regular blank lets the game make that choice at runtime.
        put(pc,word(0x4030 if job[0]in (0x3dc6cc,0x3dc726,0x3dc780)else 0xffff-insert(job)//2))
    table=bytearray(264)
    for job in formation(cart):
        j=(job[0]-c.FORM)*2
        check(j<len(table) and table[j:j+2]==bytes(2),'Duplicate slot')
        table[j:j+2]=word(insert(job))
    forms=reserve(table)

    # The saved parent address identifies a commander call independently
    # of the spelling. Use Arnica's live player name masks on all primary
    # awards. The index is verified against the entire saved word.
    parents=(0xd795,0xd7ae,0xc6c9,0xc723,0xc77d)
    labels=bytearray([0xfe]*257)
    for key in parents:
        labels[key%256:key%256+2]=word(key)
    labels[0xfe]=1
    check([i for i in range(65536) if labels[i%256:i%256+2]==word(i)]==sorted(parents),'Call collision')
    gate=raw('ad5bc9 29ff00 aa bf')+c.long(reserve(labels))+raw('cd5bc9 f019 8000 8000 5c00b668')
    put(0x662aab,gate)
    put(0x662b00,t.v.f.delay(384))
    # The name compositor stores the advance times 28 at $0409.
    # A low byte of $7C would send a name to the wide DMA queue.
    # Clear the scratch word before outlining and pay for the extra
    # jump and store from the existing custom-name delay.
    check(cart[0x6624d8:0x6624dd]==raw('ab5c00c369'),'Name compositor end')
    put(0x6624d8,jump(raw('6409 ab 5c00c369')))
    put(0x662b0d,t.v.f.delay(1938-64)+raw('5c201866'))

    # Reuse the six Scilla transfers for an order in the middle row.
    # A learned formation runs on the order clock. The shorter timing
    # used by the formation menu changes the random cursor in this call.
    def draw(table,cursor,cost,limit):
        begin=c.gate(0x560000,w.begin()[3:])
        wait=w.DELAY-c.renderer.COST+404+38+limit-920-cost-48-24
        return raw('bf')+c.long(table-cursor)+begin+w.delay(wait)+raw('e220 5cca11c3')
    def address(data):
        pc=cart.index(data,0x560000,0x567e00)
        check(cart.count(data,0x560000,0x567e00)==1,'Ambiguous code')
        return pc
    def native(wait):
        return raw('ad8500 0a aa bf00a868')+t.a.finish(0xec,t.a.p.delay(wait))
    # C95B now points just before the $38 in one of six contiguous
    # entries. Other commands in this interval never read the order pool.
    lookup=address(raw('c935c9 f009 c9b4d4 f008 5c00a269'))
    reader=int.from_bytes(cart[lookup+19:lookup+22],'little')
    orders=int.from_bytes(cart[reader+1:reader+4],'little')+0xa580
    check(cart[lookup+18]==0x5c and cart[reader]==0xbf and orders==0x56401a,'Order table')
    low=native(124)
    high=native(84)
    order=raw('c9edc6 90')+bytes([5+len(high)+4])+raw('c9c6c7 90')+bytes([len(high)])+high
    put(lookup+10,jump(order+jump(draw(orders,0xa580,536+86+32,932))+low))

    former=cart[0x681001:0x681053]
    at=address(raw('8000')+former[3:])
    # Miss paths take 102 clocks, just as the previous two comparisons.
    # Preserve the earlier branch destinations at the end of this block.
    tail=former[13:former.index(raw('bf005069'))]
    live=jump(draw(forms,0x280,558+86+32,932))
    payload=raw('c9edc6 9007 c9c6c7 9006 8004 eaeaeaea')+tail
    payload=payload[:9]+bytes([6+len(tail)])+payload[10:]+live
    check(len(payload)<=len(former)-1,'Formation reader size')
    put(at,payload)
    return edits


def trial():
    return checkpoint.compose(base.read(),base.SHA,changes(base.read()))
