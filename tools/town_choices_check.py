"""Check the cartridge's control bytes, English layout, selector bitmap and paired choices."""
from . import town_choices as u, residents_check, cartridge_audit, latin
from .remaster import check
from .trade_actions_check import trace,image

# Ordered event transfers and menu size. The last number is the chosen zero-based index.
REQUESTS = {'small':'002','large':'002','pub':'07E','early':'07D 07E','snow':'09C 0A0',
            'mayor':'00C','east':'A09 8B9','restricted':'A0C A09 8B9','deal':'99A 998',
            'cargo':'99A 996','paul':'013'}
MENUS = {'pub':3,'early':2,'snow':2,'escort':2,'mayor':2,'offer':2,'moses':3,'east':3,
         'restricted':2,'deal':2,'cargo':2,'robes':2,'mini':3}
DELTAS = {'offer':[(0xf4ae,0,48)],'nina':[(0xf4c1,0,16)],'nefte':[(0xf492,0,2),(0xf4bb,1,4)],
          'entry':[(0xf477,0,16),(0xf4d7,0,4)],'robes':[(0xf477,0,16)],'mini':[(0xf46c,0,64)]}
# Coordinates for the assisted room. Pages are numbered from 1.
def pictures():
    result = {}
    def screen(key,shot,*parts):
        result[key,shot] = parts
    def series(key,line,x,y,n,first=1,end=True):
        for j in range(n):
            screen(key,'end' if j==n-1 and end else f'page{first+j}',(line,x,y,j+1))
    def menu(key,x,y,options,*other):
        check(len(options)==MENUS[key],'Expected menu height')
        screen(key,'menu',*other,*[(line,x,y+16*j) for j,line in enumerate(options)])
    series('small',42322,16,31,2)
    series('large',42322,16,15,2)
    menu('pub',96,135,[68318,68320,68322],(68313,56,15))
    menu('early',96,135,[68334,68336],(68313,56,15))
    for k in ('pub','early'):
        screen(k,'end',(68349,56,15))
    screen('snow','wait',(71435,48,15))
    menu('snow',48,39,[71438,71440])
    screen('escort','page1',(51023,16,31))
    menu('escort',96,135,[51027,51029],(51023,16,31))
    screen('mayor','page1',(42418,16,15))
    menu('mayor',96,135,[42435,42437],(42418,16,15,2))
    screen('offer','page1',(51122,16,31))
    menu('offer',96,135,[51130,51132],(51122,16,31))
    series('offer',51140,16,31,2,2)
    screen('moses','wait',(57594,16,15))
    menu('moses',48,39,[57597,57599,57601])
    screen('moses','end',(57611,16,15))
    for k in ('east','restricted'):
        screen(k,'wait',(31270,16,15))
    menu('east',48,39,[31273,31277,31279])
    menu('restricted',48,39,[31273,31349])
    series('nina',42483,16,31,3,end=False)
    series('nina',42497,16,15,3,4)
    series('nefte',29732,16,15,6)
    for k,line,choices in [('deal',69293,[69306,69308]),('cargo',69243,[69256,69258])]:
        screen(k,'page1',(69345,16,15))
        screen(k,'page2',(line,16,15))
        menu(k,96,135,choices,(line,16,15))
    screen('entry','page1',(74677,16,15))
    screen('entry','end',(74684,16,15))
    screen('robes','page1',(74720,16,15))
    screen('robes','page2',(74731,16,15))
    menu('robes',96,135,[74743,74745],(74731,16,15))
    screen('paul','page1',(42592,16,31))
    screen('paul','end',(42598,16,31))
    series('hill',68701,16,31,2)
    menu('mini',48,39,[39842,39844,39846],(39839,72,135))
    screen('mini','end',(39855,16,135))
    screen('baby','end',(42380,32,55))
    screen('pier','end',(42386,24,47))
    return result


def directory(cart,groups,*,bank='73',relocated=None,survey=None):
    pool = cartridge_audit.pool
    status = (survey or cartridge_audit.survey(cart))[bank]
    from . import story_space
    if bank in story_space.regions(cart):
        p=story_space.regions(cart)[bank]
        marks=cartridge_audit.marker_set(p.FIRST,cart[p.TABLE:p.TABLE+p.SIZE])
    elif bank=='75':
        p=cartridge_audit.cosmos
        marks=cartridge_audit.marker_set(p.FIRST,cart[p.LOW:p.LOW+4096]+cart[p.HIGH:p.HIGH+4096])
    elif bank in ('4D','4F'):
        p=cartridge_audit.primula if bank=='4F' else cartridge_audit.quince
        marks=cartridge_audit.marker_set(p.FIRST,cart[p.TABLE:p.TABLE+p.SIZE])
    else:
        marks=cartridge_audit.marker_set(pool.FIRST,b''.join(cart[p:p+2048] for p in pool.TABLES))
    total = blocks = choices = pages = 0
    lines = {}
    native,forms = u.archive()
    for i,(rows,tail) in groups.items():
        a,b = residents_check.bounds(cart,i)
        check(status['occupied'][f'{i:03X}']==[a,b] and a%8==0 and cart[b]==0,'Event span')
        # Gate opcodes can skip a two-byte destination without using 4E.
        # Check all forward targets against the original instruction boundaries.
        pc = stop = 0
        boundaries=set()
        targets=set()
        for code,args,count in native[i].get('ops',()):
            op = u.windows.Op(pc,code,tuple(args),count,extra_format=forms.get(code))
            boundaries.add(pc)
            if op.glyph or code in (36,44,59,74):
                if pc<stop:
                    check(relocated and i in relocated,'Relative skip crosses translated text')
                    relocated[i](cart,a,b)
            for target in op.successors():
                if target>op.end:
                    targets.add(target)
                    stop=max(stop,target)
            pc=op.end
        outside=targets-(boundaries|{pc})
        if i==0x4e6 and outside:
            # At 99 items, the grant reads an event ID inside the window
            # operands. Require the original pair and an independent check
            # of all three outcomes in the replacement.
            source=u.event_rebuild.encode(native[i],forms)
            check(outside=={108} and source[102:110]==bytes.fromhex('420004e83c050123')
                  and relocated and i in relocated,'Embedded Grail destination')
            relocated[i](cart,a,b)
        elif outside:
            # The original shipwreck script also executes a flag operand as
            # a glyph, and can read a destination across the name command.
            # Require the archive proof AND the new script's branch check.
            alt=native[i].get('alternate_edges',())
            check(i==0x8c and outside=={5,8} and relocated and i in relocated and
                  [(x['target']-native[i]['start'],x['kind']) for x in alt]==
                  [(5,'glyph'),(8,'destination')],'Skip off command boundary')
            relocated[i](cart,a,b)
        start = a
        expected = set()
        def take(data):
            nonlocal start
            check(cart[start:start+len(data)]==data,f'Wrong field control at {start:06X}')
            start+=len(data)
        for row in rows:
            n = row['line']
            check(n not in lines,'Duplicate line')
            lines[n] = row
            actual = ' '.join(line.strip() for page in row['pages'] for line in page)
            if row['mode']=='book':
                actual=' '.join(actual.split())
            if row['mode']=='variant':
                check(n==14833 and actual=='Would you Think you could recognize him?','Coral variants')
            else:
                check(actual==' '.join(row['en'].replace('⏸',' ').split()),f'Lost words at {n}')
            take(row['pre'])
            if row['mode']=='m':
                check(len(row['pages'])==len(row['pages'][0])==1,'Multiline option')
                choices+=1
            for j,page in enumerate(row['pages']):
                if j:
                    take(row['joins'][j-1] if 'joins' in row else u.residents.NEXT)
                pages+=1
                check(0<len(page)<=row['height'],'Page height')
                wrapped=False
                for k,line in enumerate(page):
                    if k and not wrapped:
                        take(b'\x24')
                    wrapped=False
                    if not line and row['mode']=='book':
                        continue
                    offset = start
                    if row.get('auto_wrap'):
                        # A full row advances without a newline. Bound the
                        # read by its block count so adjacent rows stay separate.
                        count=(u.batch.width(line)+15)//16
                        wrapped=count==row['width']
                        check(0<count<=row['width'] and not (wrapped and k+1==row['height']),
                              f'Automatic wrap {n}')
                        for _ in range(count):
                            check(start<b and 0x50<=cart[start]<=0x5f,'Missing field block')
                            expected.add(start)
                            start+=1
                            while start<b and cart[start]>=128:
                                start+=1
                        check(u.batch.decode(cart[offset:start])==(latin.compose(line,u.batch.FONT)[0],count),
                              f'Wrapped line {n}')
                        blocks+=count
                        continue
                    if 'cues' in row and k==0:
                        chunks=[]
                        for part in range((u.batch.width(line)+15)//16):
                            take(row['cues'].get(part,b''))
                            check(0x50<=cart[start]<=0x5f,'Missing timed letter block')
                            expected.add(start)
                            offset=start
                            start+=1
                            while start<b and cart[start]>=128:
                                start+=1
                            chunks.append(cart[offset:start])
                        ink,count=u.batch.decode(b''.join(chunks))
                        check(ink==latin.compose(line,u.batch.FONT)[0] and 0<count<row['width'],'Timed text')
                        blocks+=count
                        continue
                    while start<b and (0x50<=cart[start]<=0x5f or cart[start]>=128):
                        if cart[start]<128:
                            expected.add(start)
                        start+=1
                    if '@' in line:
                        count=(u.batch.width(line.replace('@','WWWWWWWW'))+15)//16
                        template=bytes([255])+bytes(255 if ch=='@' else 128+u.batch.CODES[ch] for ch in line)
                        check(cart[offset:start]==b''.join(bytes([0x50+j])+template for j in range(count)),
                              'Live name template')
                    else:
                        ink,count = u.batch.decode(cart[offset:start])
                        check(ink==latin.compose(line,u.batch.FONT)[0],f'Ink {n}')
                    check(0<count<row['width'],f'Bounds {n}')
                    blocks+=count
            take(row['post'])
        take(tail)
        check(start==b and marks.intersection(range(a,b+1))==expected,f'Markers {i:03X}')
        total+=b-a
    return lines,dict(records=len(lines),events=len(groups),pages=pages,options=choices,
                      size=total,blocks=blocks,**{'free'+bank:status['available']})


def compare(cart,before,key):
    event,pick,_ = u.CASES[key]
    logs = [trace(c,u.folder(c,key)) for c in (before,cart)]
    def values(log,name):
        return [v for _,k,v in log if k==name]
    for c,log in zip((before,cart),logs):
        check(values(log,'request')==REQUESTS.get(key,'').split(),'Branch '+key)
        expected = [str(MENUS[key])] if key in MENUS else []
        check(values(log,'menu')==expected and values(log,'choice')==[f'{pick} {v}' for v in expected],
              'Cursor '+key)
        check(len(values(log,'wait'))==int(key in ('snow','moses','east','restricted','nina')),
              'Unexpected delay '+key)
        check(values(log,'return')[-1]=='1' and len(values(log,'exit'))==1,'Return '+key)
        # Substitution opcodes in the old text can enter a nested temporary script.
        pcs = [int(v[:6],16) for v in values(log,'op')]
        check(pcs[0]==residents_check.bounds(c,event)[0],'Entry '+key)
        for n in [event,*map(lambda v:int(v,16),values(log,'request'))]:
            if n in u.SPECS:
                check(residents_check.bounds(c,n)[0] in pcs,f'Event {n:03X} not run')
    states = []
    for k in ('start','state'):
        left,right = [values(log,k) for log in logs]
        check(left==right and len(left)==1 and len(left[0])==512,'Quest state '+key)
        states.append(bytes.fromhex(left[0]))
    changes = [(0xf46a+j,a,b) for j,(a,b) in enumerate(zip(*states)) if a!=b]
    check(changes==DELTAS.get(key,[]),'Flag changes '+key)
    return dict(requests=values(logs[1],'request'),choice=values(logs[1],'choice'),flags=changes,
                waits=[int(log[-1][-1]) for log in logs],finish=[log[-1][0] for log in logs])


def verify(cart,groups):
    lines,data = directory(cart,groups)
    before = u.base.read()
    data['samples'] = {k:compare(cart,before,k) for k in u.CASES}
    shots = pictures()
    pixels = 0
    seen = set()
    for (key,name),parts in shots.items():
        im = image(u.folder(cart,key)/(name+'.png'))
        want = set()
        for n,x,y,*page in parts:
            seen.add(n)
            for j,line in enumerate(lines[n]['pages'][(page or [1])[0]-1]):
                want.update((x+a,y+b+16*j) for a,b in latin.compose(line,u.batch.FONT)[0])
        # Selected rows pulse from red to white at a phase set by the draw time.
        actual = {(p%256,p//256) for p,color in enumerate(im.getdata())
                  if color[0]==255 and color[1]==color[2] and (name=='menu' or color[1]==255)}
        check(im.size==(256,224) and actual==want,f'{key} {name} pixels')
        pixels+=len(actual)
    # The three-choice Xuan menu returns four frames earlier. Only two
    # dark background pixels can change, and both must match the shared reply
    # reached through the two-choice menu on the original parent.
    a,b = [image(u.folder(c,'east')/'end.png') for c in (before,cart)]
    diff = {(p%256,p//256):(x,y) for p,(x,y) in enumerate(zip(a.getdata(),b.getdata())) if x!=y}
    check(diff=={(21,y):((33,41,57),(24,33,49)) for y in (49,57)} and
          b.tobytes()==image(u.folder(before,'restricted')/'end.png').tobytes(),'Xuan background')
    for key in ('restricted','snow'):
        check(len({(u.folder(c,key)/'end.png').read_bytes() for c in (before,cart)})==1,
              'Earlier reply changed '+key)
    data.update(pixels=pixels,captured_records=len(seen),screens=len(shots))
    return data
