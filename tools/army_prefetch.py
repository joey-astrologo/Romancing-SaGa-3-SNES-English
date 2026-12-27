"""Reuse the spare bytes in a three-column draw to prepare the next column."""
from . import army_cues as cues
from .remaster import check

base,w,r,t,src=cues.base,cues.w,cues.r,cues.t,cues.src
raw,word=w.raw,w.word
STANDARD={66,69,236}
# A descriptor below 8000 now occupies an even address. The upper block
# is reserved for adjacent pairs of three-column and four-column draws.
SPECIAL=0x800e
COST=412


def routines():
    original=w.queue()
    split=original.index(raw('bf020065'))
    check(original[split-1]==0xaa,'Expected TAX')
    # For three or four tiles, rewrite the last two columns in the map.
    alternate=original[split:].replace(raw('652c 3a3a a8'),raw('652c 3a3a3a3a a8'))
    alternate=alternate.replace(raw('4a3a18 7f020065 990000 18 691000 994000 7a'),
        raw('4a3a3a18 7f020065 990000 1a 990200 18 691000 994200 3a 994000 7a'))
    a=alternate.index(raw('bf040065'))
    b=alternate.index(raw('bf0a0065'),a)
    alternate=alternate[:a]+raw('bf040065 991c05 18 698000 992505 bf100065 992e05 18 698000 993705 '
                                 'bf060065 992005 bf080065 992905 bf120065 993205 bf140065 993b05')+alternate[b:]
    return original[:split],t.a.p.delay(350)+original[split:],alternate


def regular(plans,cart):
    for i,pc,data in src.directory(cart):
        if i in STANDARD:
            runs=src.runs(pc,data)
            lines=plans[i][1]
            check(len(lines)==len(runs),'Timed runs')
            for (text,y,planes,end,page),run in zip(lines,runs):
                check(run[-1]==end,'Timed row end')
                points={(x-64,v)for x,v in planes[0]}
                check(min(x for x,v in points)>=0 and max(x for x,v in points)<t.available(len(run)),'Ink overflow')
                yield text,run,64,0,points


def describe(y,x,tile,n,ptr,short,alternate=None):
    check(n in (2,3,4) and (not short or n==2)and tile%16+n<=16,'Tile width')
    dest=0x6800+tile*8
    if n==4:
        # The first 14 bytes of each half are already present. Finish
        # the first tile from byte 4 and transfer the last three in full.
        values=(dest+2,ptr+4,ptr+68,8,48,12,dest+8,ptr+16,ptr+80)
    elif alternate:
        other,start=alternate
        check(n==3 and not short,'Prefetch budget')
        values=(0x6800+8*other,start,start+64,6,48,14,dest,ptr,ptr+48)
    else:
        values=(dest,ptr,ptr+16*n,2*n,16*n,1 if short else 68-18*n)
    check(sum(values[3:6])*2==(74 if short else 136),'Transfer size')
    return bytes([y,x])+b''.join(word(v) for v in (0x2100+tile,*values))


def changes(cart):
    check(cart==base.read(),'Wrong Cowslip parent')
    b=t.base.read()
    plans=cues.plans(b)
    extra=w.flow.extra(b,src.roster(b))
    edits=t.changes(b,extra=extra,additional=regular(plans,b))
    # Rebuild the table within the same guarded expansion regions.
    stock=r.rom_bytes()
    free=t.checkpoint.mirror_gaps(stock,b,0x65,0x1100,0x1230)
    for pc,old,data in edits:
        if pc>>16==0x65 and len(data)==512:
            check(t.checkpoint.fit(free,512)==pc%65536,'Page allocation')
    check((SPECIAL,0x81f8) in free,'Missing extension area')
    free.remove((SPECIAL,0x81f8))
    images=t.checkpoint.mirror_gaps(stock,b,0x7c,0x1200,0x1201)
    add=[]
    def put(pc,data):
        check(b[pc:pc+len(data)]==stock[pc-0x400000:pc-0x400000+len(data)],'Occupied area')
        add.append((pc,cart[pc:pc+len(data)],data))
    def allocate(data):
        offset=t.checkpoint.fit(free,len(data))
        put(0x650000+offset,data)
        return word(offset)+b'\x65'
    start,ordinary,alternate=routines()
    route=allocate(start+raw('3004 5c')+allocate(ordinary)+raw('5c')+allocate(alternate))
    hook=w.dispatch(int.from_bytes(route,'little'))
    add.append((0x30811,cart[0x30811:0x3084f],hook))
    old=t.router()[0]
    at=old.index(raw('a8290f00'))
    shorter=old[at:].replace(t.v.f.delay(210),t.v.f.delay(170))
    gate=old[:at]+raw('c900b0 b0')+bytes([len(shorter)])+shorter
    gate+=w.begin()[:3]+raw('0a')+w.begin()[3:]+w.delay(w.DELAY-COST)+raw('e220 5cca11c3')
    check(len(gate)<=256,'Dispatcher')
    records=[(a+a%2,z)for a,z in free if z<=0x8000]
    allrows=list(w.transfers(b))
    for i,(rows,lines)in plans.items():
        if i not in STANDARD:
            allrows.extend(rows)
    masks={}
    for pc,y,x,tile,n,mask,short in allrows:
        if mask not in masks:
            masks[mask]=t.checkpoint.fit(images,len(mask))
            put(0x7c0000+masks[mask],mask)
    tables={pc:bytearray(data)for pc,old,data in edits if pc>>16==0x65 and len(data)==512}
    pointers=dict((pc,data)for pc,old,data in edits)[0x651200]
    seen={}
    limit=SPECIAL
    for j,(pc,y,x,tile,n,mask,short) in enumerate(allrows):
        ahead=None
        if j+1<len(allrows) and allrows[j+1][4]==4:
            nextpc,ny,nx,other,ncols,pixels,small=allrows[j+1]
            check(0<nextpc-pc<=2 and not small and tile+3<=other,'Prefetch order')
            ahead=(other,masks[pixels])
        rec=describe(y,x,tile,n,masks[mask],short,ahead)
        if rec not in seen:
            if len(rec)==22:
                index=limit
                limit+=22
                check(limit<=0x81f8,'Too many prefetch pairs')
            else:
                index=t.checkpoint.fit(records,16)
            check(index%2==0,'Unaligned descriptor')
            put(0x650000+index,rec)
            seen[rec]=index
        page,lo=divmod(pc-src.DATA,256)
        start=0x650000+int.from_bytes(pointers[2*page:2*page+2],'little')
        check(not any(tables[start][2*lo:2*lo+2]),'Duplicate cursor')
        tables[start][2*lo:2*lo+2]=word(0xffff-seen[rec]//2)
    for pc,prior,data in edits:
        if pc==0x651100:
            data=gate
        if pc in tables:
            data=bytes(tables[pc])
        saved=cart[pc:pc+len(data)]
        if saved!=data:
            add.append((pc,saved,data))
    return add


def trial():
    cart=base.read()
    return t.checkpoint.compose(cart,base.SHA,changes(cart))
