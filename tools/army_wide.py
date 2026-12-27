"""Expanded mass combat notices. Keep the original script and the number of tile transfers."""
from . import army_reflow as flow, cleome
from .remaster import check

t=flow.t
r,src,word,raw=t.r,t.src,t.word,t.raw
base=cleome
ROOT=r.WORK/'army-wide'


def dispatch(dest):
    # Combine pairs of consecutive $01 and $18 writes into one 16-bit store.
    # The redundant $7F load is included in the clock allowance.
    head=raw('a97f 991005 991905 992205 992b05 993405 993d05')
    pack=raw('c220 a90118 990c05 991505 991e05 992705 993005 993905 e220')
    test=raw('af090400 c97c d004 5c')+dest.to_bytes(3,'little')
    return head+pack+test+raw('48 68 8001 ea')


def begin():
    # Decode the inverted descriptor address. Save the original window
    # coordinates, then let the native renderer prepare its DMA slot.
    return raw('49ffff aa 8607 e220 a97c 8509 afdc0300 851e afde0300 851f '
               'bf000065 8fdc0300 bf010065 8fde0300 c220')


def queue():
    # Enter with X at the tile map in bank 7F and Y indexing the DMA list.
    # First two columns, then the last. With two columns this repeats column 2.
    setup=raw('5a c220 8a a8 af070400 aa bf020065 990000 1a 990200 '
              '18 691000 994200 3a 994000 98 852c bf0a0065 18 652c 3a 3a a8 '
              'bf0a0065 4a 3a 18 7f020065 990000 18 691000 994000 7a')
    # Every frame still has six transfers. The first pair updates the map.
    # The other pairs write the prefix and then the full tile strip.
    send=raw('bf040065 991c05 992e05 18 698000 992505 993705 '
             'bf060065 992005 993205 bf080065 992905 993b05 '
             'bf0a0065 991105 991a05 bf0c0065 993505 993e05 '
             'bf0e0065 992305 992c05 e220 a97c 992205 992b05 993405 993d05 '
             'af1e0400 85dc af1f0400 85de 5c4f08c3')
    return setup+send


def planar(points):
    outline={(x-u,y+v)for x,y in points for u in (0,1,2) for v in (-1,0,1)}
    return (points,outline)


def strip(planes,x,n):
    return bytes(sum((128>>k) for k in range(8) if (x+8*j+k,y) in plane)
                 for half in (0,8)for j in range(n)for y in range(half,half+8)for plane in planes)


def groups(pc,data):
    # Group by clear or wait. Within each interval, line breaks can move.
    page=0
    pending=[]
    for offset,cell in src.commands(data):
        op=cell[0]
        if op==0x2f:
            page+=1
        if op<0x24 or op>=0x50:
            pending.append(pc+offset+len(cell))
        elif op in (0x3a,0x2e):
            if pending:
                yield page,pending
                pending=[]
    check(not pending,'Unterminated page')


def chunks(letters,runs):
    # Find consecutive transfers that cover each line. A short DMA has
    # room for two tiles, and regular frames have room for three.
    from functools import lru_cache
    @lru_cache(None)
    def solve(row,start):
        if row==len(letters):
            return (0,()) if start==len(runs) else None
        n=letters[row]
        options=[]
        for end in range(start+1,len(runs)+1):
            maxes=[2 if short else 3 for addr,short in runs[start:end]]
            if sum(maxes)<n:
                continue
            rest=solve(row+1,end)
            if rest is not None:
                score,tail=rest
                options.append((score+(n-2*len(maxes))**2,((start,end),)+tail))
        return min(options,default=None)
    answer=solve(0,0)
    if answer is None:
        return
    result=[]
    for tiles,(start,end)in zip(letters,answer[1]):
        done=0
        row=[]
        for j,(address,short) in enumerate(runs[start:end],start):
            count=2 if short or tiles-done<=2*(end-j) else 3
            pos=min(done,tiles-count)
            row.append((address,pos,count,short))
            done=pos+count
        check(done==tiles,'Missing tiles')
        result.append(row)
    return result


BREAKS={
    (25,1):['Damage to morale has','completely recovered!'],
    (30,1):["The unit's ATK",'decreases.'],
    (35,0):['The soldiers were','fooled by the','false report!'],
    (74,1):['The trebuchets','are incapacitated...'],
    (84,0):['Aaagh! Trebuchet unit,','where are you aiming!','Focus!'],
    (100,0):['The parent','elephant helps!'],
    (102,0):['More troops','than expected!'],
    (190,0):['Relentless','charge attack!'],
    (253,0):['The commander','has fallen. The','remaining soldiers...'],
}


def pause_lines(i,groups):
    """Continue an opening phrase on its original line after the wait."""
    if i==80:
        intro='Wh-what!?'
        lines=['Wh-what!? Are they trying','to break through the castle','gate with sheer force!?']
    else:
        intro='Looks like'
        lines=['Looks like the jig is up.','Oh well...']
    check(' '.join(lines)==' '.join(s for group in groups for s in group),'Changed pause text')
    return intro,lines


def lettering(text,left,tight=False):
    if not tight:
        return {(x+left,y)for x,y in t.a.ink(text)}
    ink=set()
    for token in text.split():
        points=t.a.ink(token)
        ink.update((x+left,y)for x,y in points)
        left+=max(x for x,y in points)+3
    return ink


def plans(cart):
    rows=src.roster(cart)
    done=src.direct(cart,rows)|flow.extra(cart,rows)
    result={}
    for i,pc,data in src.directory(cart):
        row=rows[i]
        if row['group']!='Static' or i in done:
            continue
        blocks=list(groups(pc,data))
        messages=flow.groups(row['target'])
        check(len(blocks)==len(messages),'Mismatch '+str(i))
        sizes={addr:j%8==0 for run in src.runs(pc,data)for j,addr in enumerate(run)}
        counts={}
        for k,(page,run) in enumerate(blocks):
            counts[page]=counts.get(page,0)+len(BREAKS.get((i,k),messages[k]))
        pauses=i in (80,126)
        if pauses:
            intro,continuation=pause_lines(i,messages)
        align={}
        for k,(page,run)in enumerate(blocks):
            longest=max(map(flow.width,BREAKS.get((i,k),messages[k])))
            align[page]=min(align.get(page,66),60 if longest>130 else 62 if longest>126 else 66)
        yrow=used=0
        last=-1
        records=[]
        captions=[]
        for k,((page,run),original)in enumerate(zip(blocks,messages)):
            lines=BREAKS.get((i,k),original)
            if pauses:
                lines=[intro] if k==0 else continuation
                yrow=0
            else:
                check(' '.join(original)==' '.join(lines),'Changed Steam '+str(i))
            if last!=page:
                last=page
                yrow=used=0
            banner=row['source'].startswith('$40')
            center=counts[page]==1
            pieces=[]
            for text in lines:
                width=flow.width(text)
                left=(257-width)//2 if center else align[page]
                if i==80:
                    left=59
                ink=lettering(text,left,i==80)
                planes=planar(ink)
                first=min(x for x,y in planes[1])//8
                if pauses and k and not yrow:
                    first=(left+flow.width(intro)-2)//8
                stop=max(x for x,y in planes[1])//8+1
                check((banner or first>=7 and stop<=25)and stop<=32 and yrow<3,
                      f'Window {i}/{k} {text} {first} {stop}')
                y=20 if banner else 3+(2 if center else 0)+2*yrow
                pieces.append((text,y,first,stop-first,planes))
                yrow+=1
            sections=chunks([n for _,_,_,n,_ in pieces],[(a,sizes[a])for a in run])
            if not sections:
                break
            for (text,y,first,tiles,planes),jobs in zip(pieces,sections):
                for address,pos,n,short in jobs:
                    tile=used//5*32+used%5*3
                    used+=1
                    check(tile<0x170,'Army allocation')
                    records.append((address,y,first+pos,tile,n,strip(planes,(first+pos)*8,n),short))
                captions.append((text,y,planes,jobs[-1][0],page))
        else:
            result[i]=records,captions
    return result


def transfers(cart):
    for records,captions in plans(cart).values():
        yield from records


def changes(cart):
    b=t.base.read()
    check(cart==base.read(),'Wrong Cleome build')
    art=flow.extra(b,src.roster(b))
    edits=t.changes(b,extra=art)
    old=t.router()[0]
    at=old.index(raw('a8290f00'))
    shorter=old[at:].replace(t.v.f.delay(210),t.v.f.delay(170))
    gate=old[:at]+raw('c900b0 b0')+bytes([len(shorter)])+shorter
    gate+=begin()+delay(DELAY)+raw('e220 5cca11c3')
    check(len(gate)<=256,'Dispatcher')
    stock=r.rom_bytes()
    free=t.checkpoint.mirror_gaps(stock,b,0x65,0x1100,0x1230)
    for pc,old,data in edits:
        if pc>>16==0x65 and len(data)==512:
            check(t.checkpoint.fit(free,512)==pc%65536,'Page allocation')
    body=queue()
    entry=t.checkpoint.fit(free,len(body))
    records=[(a,min(z,0x5000)) for a,z in free if a<0x5000]
    images=t.checkpoint.mirror_gaps(stock,b,0x7c,0x1200,0x1201)
    add=[]
    def put(pc,data):
        saved=cart[pc:pc+len(data)]
        check(saved==stock[pc-0x400000:pc-0x400000+len(data)],'Occupied DMA area')
        add.append((pc,saved,data))
    put(0x650000+entry,body)
    masks={}
    tables={pc:bytearray(data)for pc,old,data in edits if pc>>16==0x65 and len(data)==512}
    pointers=dict((pc,data) for pc,old,data in edits)[0x651200]
    for pc,y,x,tile,n,mask,short in transfers(b):
        if mask not in masks:
            masks[mask]=t.checkpoint.fit(images,len(mask))
            put(0x7c0000+masks[mask],mask)
        ptr=masks[mask]
        check(n in (2,3) and (not short or n==2) and tile%16+n<=16,'Tile width')
        record=bytes([y,x])+b''.join(word(v) for v in (0x2100+tile,0x6800+8*tile,ptr,ptr+16*n,
                                                    n*2,n*16,1 if short else 68-18*n))
        index=t.checkpoint.fit(records,len(record))
        put(0x650000+index,record)
        page,lo=divmod(pc-src.DATA,256)
        start=0x650000+int.from_bytes(pointers[2*page:2*page+2],'little')
        check(not any(tables[start][2*lo:2*lo+2]),'Overlap')
        tables[start][2*lo:2*lo+2]=word(0xffff-index)
    for pc,prior,data in edits:
        if pc==0x651100:
            data=gate
        if pc in tables:
            data=bytes(tables[pc])
        saved=cart[pc:pc+len(data)]
        if saved!=data:
            add.append((pc,saved,data))
    hook=dispatch(0x650000+entry)
    check(len(hook)==0x84f-0x811,'Queue length '+str(len(hook)))
    add.append((0x30811,cart[0x30811:0x3084f],hook))
    return add


DELAY=20538


def delay(ticks):
    n=ticks//36-5
    return b'\xa2'+word(n)+raw('ca d0fd')+t.v.f.delay(ticks-18-36*n)


def trial():
    cart=base.read()
    return t.checkpoint.compose(cart,base.SHA,changes(cart))


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_wide')


def schedule(cart):
    ticks={}
    for line in (t.ROOT/t.base.SHA[:8]/'survey/samples.tsv').read_text().splitlines():
        i,tick,cursor,*_=line.split()
        ticks.setdefault((int(i),int(cursor,16)-0xc00000),int(tick))
    return {i:[ticks[i,end]+1 for _,_,_,end,_ in rows]for i,(_,rows)in plans(cart).items()}


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=schedule(t.base.read()))
