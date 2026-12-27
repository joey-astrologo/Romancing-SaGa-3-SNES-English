"""Army formation and order calls. Select the live label by its six native cursors."""
from . import army_live as live, rosemary_orders, checkpoint
from .remaster import check
base,t,r,src=live.base,live.t,live.r,live.src
w,renderer=base.w,base.renderer
raw,word=t.raw,t.word
FORM=0x3d5740
ORDER=0x3d52c0
LINES={6:['Chaaarge!'],7:['All forces advance!'],67:[],192:['Counter...'],
       237:['...You fool!','You think you','can win with','that formation?!','Attack!']}


def names(cart):
    forms={k-1:s for k,s in t.f.names(cart).items()}
    orders={k:v[3]for k,v in rosemary_orders.labels(cart).items()}
    for k in (0,45,46,47):
        number='00' if not k else '47'
        digits=raw('7152795223'+number[0].zfill(2)+'23'+number[1].zfill(2))
        check(cart[ORDER+12*k:ORDER+12*k+12]==digits+b'P'*4,'Reserved order')
        orders[k]='Order '+number
    return {6:forms,7:forms,237:forms,67:orders,192:orders}


def label(i,name):
    points=rosemary_orders.lettering(name)
    left=min(x for x,y in points)
    points={(x-left,y)for x,y in points}
    if i!=192:
        extra=t.a.ink('?'if i==237 else '!')
        offset=max(x for x,y in points)+4-min(x for x,y in extra)
        points.update((x+offset,y)for x,y in extra)
    left=(256-max(x for x,y in points))//2 if i==67 else 66
    return {(x+left,y)for x,y in points}


def tiles(y,points,steps,start):
    planes=w.planar(points)
    a=min((x for x,v in planes[1]),default=184)//8
    z=max((x for x,v in planes[1]),default=199)//8+1
    check(7<=a<z<=25,'Army call too wide')
    chunks=w.chunks([z-a],steps)
    check(chunks,'Insufficient draws')
    for k,(address,p,n,short)in enumerate(chunks[0],start):
        tile=k//5*32+k%5*3
        yield address,y,a+p,tile,n,w.strip(planes,(a+p)*8,n),short


def plans(cart):
    rows=src.roster(cart)
    slots=names(cart)
    for i,pc,data in src.directory(cart):
        if i not in LINES:
            continue
        y=3 if i in (6,7,237)else 5
        head=FORM if y==3 else ORDER
        suffix='?' if i==237 else '' if i==192 else '!'
        body=src.TAG.sub('',rows[i]['target'].replace('$24',' ').replace('$2d',' ')).strip()
        check(body==' '.join([suffix,*LINES[i]]).strip(),'Wording '+str(i))
        if i!=7:  # 7 uses the same formation art and suffix as 6
            for slot,name in slots[i].items():
                cursor=head+slot*12
                steps=[]
                for j in range(6):
                    cursor+=1+(cart[cursor]<0x24)
                    steps.append((cursor,j==0))
                yield (i,slot),list(tiles(y,label(i,name),steps,0))
        runs=src.runs(pc,data)
        lines=([''] if suffix else [])+LINES[i]
        check(len(runs)==len(lines),'Army call breaks')
        jobs=[]
        for line,run in zip(lines,runs):
            steps=[(addr,(j+(6 if not jobs else 0))%8==0) for j,addr in enumerate(run)]
            # A silent suffix redraws two blank columns outside the label.
            ink=w.lettering(line,66) if line else set()
            if i==192:
                y=7
            jobs.extend(tiles(y,ink,steps,6+len(jobs)))
            y+=2
        yield (i,None),jobs


def long(n):
    return n.to_bytes(3,'little')


def gate(bank,body):
    # Inverted offsets from 8200 up select an additional transfer pool.
    # Use a negative bias in the long indexed operands so X still carries
    # that high offset when the native game schedules the DMA.
    for op in (0xbf,0x7f):
        for i in range(16):
            body=body.replace(bytes([op,i,0,0x65]),bytes([op])+long(bank+i-0x8200))
    return body


def changes(cart):
    check(r.sha(cart)==base.SHA,'Wrong army parent')
    stock=r.rom_bytes()
    def available(bank):
        return checkpoint.mirror_gaps(stock,cart,bank,0x1810,0x1811)
    art=available(0x51)
    free=[(a+a%2,min(z,0x7e00))for a,z in available(0x56)if a+16<0x7e00]
    edits=[]
    def put(pc,data):
        edits.append((pc,cart[pc:pc+len(data)],bytes(data)))
    def reserve(data):
        pc=0x560000+checkpoint.fit(free,len(data)+(len(data)%2))
        put(pc,data)
        return pc
    def jump(data):
        return b'\x5c'+long(reserve(data))
    def skip(op,body):
        check(len(body)<128,'Branch overflow')
        return bytes([op,len(body)])+body
    tables={i:bytearray(24*(49 if i in (67,192)else 28)) for i in (6,237,67,192)}
    offsets={i:0x560000+checkpoint.fit(free,len(table)) for i,table in tables.items()}
    masks={}
    desc={}
    plans_by_id=dict(plans(cart))
    # Literal cells use the existing page directory. Allocate these first
    # so all inverted descriptor indices stay at or above B000.
    for (i,slot),jobs in sorted(plans_by_id.items(),key=lambda item:item[0][1] is not None):
        for pc,y,x,tile,n,mask,short in jobs:
            if mask not in masks:
                masks[mask]=checkpoint.fit(art,len(mask))
                put(0x510000+masks[mask],mask)
            record=renderer.describe(y,x,tile,n,masks[mask],short)
            if record not in desc:
                if slot is None:
                    runs=[pair for pair in free if pair[1]<=0x1e00 and pair[1]-pair[0]>=16]
                    a,z=min(runs,key=lambda pair:pair[1]-pair[0])
                    free.remove((a,z))
                    free.append((a+16,z))
                    put(0x560000+a,record)
                    desc[record]=0x8200+a
                else:
                    desc[record]=reserve(record)-0x560000+0x8200
            index=desc[record]
            check(0x8200<=index<0x10000 and not index%2,'Odd descriptor')
            if slot is None:
                page,lo=divmod(pc-src.DATA,256)
                at=0x651200+page*2
                addr=0x650000+int.from_bytes(cart[at:at+2],'little')+lo*2
                check(cart[addr:addr+2]==bytes(2) and index<0xa000,'Occupied literal')
                put(addr,word(0xffff-index//2))
            else:
                j=2*(pc-(FORM if i in (6,237)else ORDER))
                check(0<=j<len(tables[i]) and tables[i][j:j+2]==bytes(2),'Name cursor')
                tables[i][j:j+2]=word(index)
    for i,table in tables.items():
        put(offsets[i],table)

    # Keep the Bergenia queue and both of its clocks intact. Restore N
    # from X before the original BMI that selects prefetch transfers.
    start,ordinary,_=renderer.routines()
    old=cart[0x65602f:0x65602f+len(start)+10]
    check(old.startswith(start+raw('30045c')),'Queue changed')
    extra=gate(0x560000,ordinary).replace(raw('a97c'),raw('a951'))
    code=start+raw('c90082 9004')+jump(extra)+raw('8a')+old[len(start):]
    put(0x30811,w.dispatch(reserve(code)))
    delay=w.DELAY-renderer.COST
    begin=w.begin()[:3]+raw('0a')+w.begin()[3:]
    end=raw('e220 5cca11c3')
    check(cart[0x65117e:0x6511bf]==begin+w.delay(delay)+end,'Unknown transfer entry')
    new=gate(0x560000,begin)
    prior=jump(begin+w.delay(delay-104-60)+end)
    put(0x65117e,jump(raw('c900bf 9004')+prior+new+w.delay(delay-78-24)+end))

    # Enter at 65:1109 with the page minus FDC2 and carry set. A range
    # miss reaches the original page checks after the original 238 clocks.
    pad=t.a.p.delay
    def draw(i,cost,limit):
        cursor=0x280 if i in (6,237)else ORDER*2&65535
        # X is still twice the script cursor. A direct table read replaces
        # the inversion and doubling of an ordinary descriptor address.
        wait=delay+404+38+limit-920-cost-48-24
        return raw('bf')+long(offsets[i]-cursor)+new[4:]+w.delay(wait)+end
    # The mode bit distinguishes the 16-pixel order menu from a title
    # embedded in dialogue. Preserve the award reader on all other calls.
    menu=pad(88)+raw('5c0dd068')
    order=(raw('a8 afed0300 890100')+skip(0xf0,menu)+raw('ad5bc9'))
    # Use short branches on an ordinary comparison miss. Each matched
    # branch takes 46 clocks and bypasses the normal renderer.
    def compare(pc,rel):
        return raw('c9')+word(pc)+bytes([0xf0,rel])
    fallback=raw('5c00a269')
    order+=compare(0xc935,9)+compare(0xd4b4,8)+fallback
    order+=jump(draw(67,384+40+46+32,932))+jump(draw(192,384+40+40+46+32,932))
    # The four test names have no order-menu mask. Retain the digits
    # stored in the SFC name, including the three copies of Order 47.
    def native(wait):
        return raw('ad8500 0a aa bf00a868')+t.a.finish(0xec,t.v.f.delay(wait))
    miss=native(196)
    unused=(raw('ad5bc9')+compare(0xc935,len(miss)+5)+compare(0xd4b4,len(miss)+4)+miss+
            jump(draw(67,406+40+46+32,932))+jump(draw(192,406+40+40+46+32,932)))
    reserved=raw('8a 38 e980a5 c99904')+skip(0xb0,unused)+native(310)
    order=raw('afd60300 0a aa bf002d68')+skip(0xf0,order)+jump(reserved)
    # Gazania marks the shorter formation paths with bit 14 of Y.
    def form(i,elapsed):
        elapsed+=32
        test=raw('98 890040')
        short=jump(draw(i,elapsed+38+16+32,880))
        normal=jump(draw(i,elapsed+38+22+32,932))
        return jump(test+skip(0xf0,short)+normal)
    former=cart[0x681001:0x681053]
    check(former.endswith(raw('5cad0fc3')),'Earlier formation gate')
    forms=(raw('afd60300 e9ff55 0a aa bf001768')+
           skip(0xd0,pad(110)+raw('5c005469'))+raw('a8 ad5bc9')+
           compare(0xc2d1,10+len(former)-1)+compare(0xc2e6,9+len(former)-1)+
           compare(0xd7f9,8+len(former)-1)+raw('8000')+former[3:]+
           form(6,406+46+32)+form(6,406+40+46+32)+form(237,406+80+46+32))
    router=(raw('696f00 c90700')+skip(0xb0,raw('c90400')+skip(0xb0,order)+raw('c90700 b000')+jump(forms))+
            pad(104)+raw('5c00bc68'))
    put(0x651109,jump(router))
    return edits


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))
