"""Independent upper target name comparison on Sorrel."""
from pathlib import Path
from functools import lru_cache
from . import yew
from unittest.mock import patch
from . import sorrel_target_survey as s, target_cedar as cedar, anise_peck as wait
from .remaster import check

q,r,h=s.q,s.r,bytes.fromhex
ROOT=r.WORK/'sorrel-target-trial'
SIDES=('control','trial')
HEROES=('thomas','khalid')
LABELS=('Caldawing','Archanoid','Helldiver')
IDS=('fd1178','fd1080','fd1100','fd0b78','fd0b80','fd1200')
COUNTS=(7,6,6)
STARTS={'thomas':(12665,44045,81515,78036,42365),'khalid':(10145,53735,65408,52776)}


@lru_cache(None)
def times(hero):
    last={}
    turns=[]
    ledger=(s.ROOT/hero/'turns.tsv').read_bytes()
    check(r.sha(ledger)=={'thomas':'a0a983d0f6fec85720e66ef887605f625b53c255349ed6fa79d84c722b24030e',
                         'khalid':'711040e2a4e13d5b03cf1a903f98d9ab3c602179ccbd3931ce95f5c17ea3e82a'}[hero],
          'Different prior survey')
    for row in ledger.decode().splitlines():
        t,addr,_,pos,*_=row.split()
        if addr in IDS and pos=='0105':
            t=int(t)
            if t-last.get(addr,0)>10:
                turns.append((t,addr))
            last[addr]=t
    return tuple(turns)


def steps(hero):
    return sorted(set(s.STEPS[hero]).union(t+i for t,_ in times(hero)for i in range(-5,65)))


if __name__=='__main__':
    import sys
    hero=sys.argv[2]
    from contextlib import ExitStack
    original=r.sha
    with ExitStack()as stack:
        archive=stack.enter_context(Path('masks.bin').open('wb'))
        def observe(raw):
            digest=original(raw)
            if len(raw)==131072:
                # On detached bytes only. Preserve both the original hash and
                # the stack content alongside the stack-independent digest.
                clean=original(raw[:0x1f00]+raw[0x1f80:])
                archive.write(bytes.fromhex(digest+clean)+raw[0x1f00:0x1f80])
            return digest
        stack.enter_context(patch.object(r,'sha',observe))
        stack.enter_context(patch.object(q,'FRAMES',{hero:steps(hero)}))
        stack.enter_context(patch.object(q,'TURNS',{hero:STARTS[hero]}))
        q.worker(*sys.argv[1:])


def capture(root,image,hero):
    q.n.th.loanne_gate.h._capture(root/hero,image,r.sha(image),hero,module='tools.sorrel_targets')


def parent():
    image=s.BASE.read_bytes()
    check(r.sha(image)==s.SHA,'Wrong Sorrel parent')
    return image


def probe(root,image):
    import shutil
    root.mkdir(parents=True,exist_ok=True)
    shutil.copy(wait.a.b.shortcuts.center.CONTROL/'start.mss',root/'start.mss')
    wait.a.b.shortcuts.spell_menu.capture(root/'assist',image,script='sorrel_targets.lua',last=13210,tavern_hold=5850)

DATA=(0x8780,0x89c0,0x8bc0)
PAUSE=(248,322,236,196,310,434,248,120)
ACTIVE=((399,38230),(972,20942),(972,20952))


def tiles(i):
    mask=cedar.tiles(LABELS[i],COUNTS[i])
    half=len(mask)//2
    count=224 if i==0 else 192
    return mask[:count]+mask[half:half+count]


def word(n):
    return n.to_bytes(2,'little')


def padding(delay):
    _,n,b=min((i+j,i,j)for i in range(40) for j in range(40)if 14*i+22*j==delay)
    return b'\xea'*n+h('8000')*b


@lru_cache(None)
def reader():
    body=cedar.name_entry.assemble('sorrel_targets')
    check(len(body)<=144,'Selector overflow')
    return body


def recipe(passive,params):
    # C2:44D6 writes a byte immediately overwritten by STX. BIT #$FF
    # saves eight master clocks, and PLX resets N and Z. The FastROM
    # prefix uses the original X and A for the native stack saves. All
    # target pages apart from $10xx and $11xx resume before FE:C22F.
    entry=h('da 48 a5ab 29fe c910 f00e a51d 29fb 851d a67e 8672 5ceeaafe 5c728261')
    result=[(0x244d6,h('89ff')),(0x2a4b50,h('22 70 60 ed')),(0x2d6070,entry),(0x618272,reader())]
    # Continuation mode reuses $74. The square-grid case uses a
    # 16-byte column stride in place of the proportional lookup.
    square=h('c220 a572 29ff00 0a0a0a0a 8566 a572 2900ff 0a 18 6566 690082 8566')
    square+=padding(passive[6])+h('18 a566 e220 5cf1aafe')
    other=h('a6c4 86c6 a51d 8901 f0')+bytes([len(padding(passive[7]))+8])
    other+=padding(passive[7])+h('a674 8666 5cf1aafe')+square
    result.append((0x618484,other))
    for i,n in enumerate(passive[:6]):
        code=padding(n)+h('18 a566 e220 5cf1aafe')
        check(len(code)<=64,'Wait overflow')
        result.append((0x618304+i*64+(i==2),code))
    for i,(lead,delay)in enumerate(params):
        mask=tiles(i)
        n=len(mask)//2
        # Change only this call's return address. Keep the original depth
        # through the remaining Japanese glyphs, skipping the first one
        # while keeping the original pointer and bank on the stack.
        code=h('a9')+word(0x8533+i*256)+h('8304 e220 a961 8306 e6aa e672 e672')
        code+=h('a0')+word(lead)+h('88d0fd c220 a95084 8566 8574 aa e220 5cf5aafe')
        check(len(code)<=48,'Prefix overflow')
        code=code.ljust(48,b'\0')+h('08 e664 c230 48 da 5a 8b')
        code+=q.transfer(DATA[i],0x8430,n,0x61)+q.transfer(DATA[i]+n,0x8630,n,0x61)
        code+=wait.wait(delay)+h('cad0fd ab 7a fa 68 28 5c544bea')
        check(len(code)<=128,'Draw overflow')
        result.extend([(0x618504+i*256,code),(0x610000+DATA[i],mask)])
    return result





def placements(hero):
    return [(tick,LABELS[IDS.index(src)]) for tick,src in times(hero) if src in IDS[:3]]


def visible(hero):
    wanted={}
    for tick,label in placements(hero):
        lo=4 if label=='Caldawing'else 3
        hi=26 if hero=='thomas'or label=='Caldawing'else 56
        for k in range(tick+lo,tick+hi):
            check(k not in wanted,'Overlapping selections')
            wanted[k]=label
    return wanted


@lru_cache(None)
def _pixels(label):
    from . import latin,batch
    ink,width=latin.compose(label,batch.FONT)
    stroke={(x+i,y+j)for x,y in ink for i,j in ((0,1),(0,-1),(-1,0),(1,0))}-ink
    return ink,stroke


def _panel(raw,label):
    ink,stroke=_pixels(label)
    for rgb,points in ((h('fbde'),ink),(h('c318'),stroke)):
        shown={(i%64,i//64) for i in range(64*16) if raw[2*i:2*i+2]==rgb}
        check(shown==points,'Changed target ink or outline '+label)


def video(folders,hero,*,write=False):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from hashlib import sha256
    stamps=steps(hero)
    visible_labels=visible(hero)
    titles={v[5][hero]:label for label,v in s.TARGETS.items() if hero in v[5]and label in LABELS}
    streams=[s.z.stream(d/'screens.z',114688,stamps)for d in folders]
    ledgers=[(d/'frames.tsv').read_text().splitlines()for d in folders]
    check(all(len(l)==len(stamps)for l in ledgers),'Changed video count')
    count=0
    digest=sha256()
    previous=set()
    for n,tick in enumerate(stamps):
        (a,old),(b,new)=[next(stream)for stream in streams]
        check(tick==a==b and all(l[n].split()==[str(tick),'256','224',r.sha(raw)]
            for l,raw in zip(ledgers,(old,new))),'Detached upper label picture')
        check((old!=new)==(tick in visible_labels),'Different title visibility at '+str(tick))
        if old==new:
            continue
        label=visible_labels[tick]
        count+=1
        length=136 if label=='Caldawing'else 120
        panel=s._crop(new,(32,7,96,23))
        if (label,panel)not in previous:
            _panel(panel,label)
            previous.add((label,panel))
        restored=bytearray(new)
        for y in range(7,23):
            left,right=512*y+60,512*y+length*2
            restored[left:right]=old[left:right]
            digest.update(old[left:right])
            digest.update(new[left:right])
        check(restored==old,'Changed scene outside title at '+str(tick))
        if tick in titles:
            check(label==titles[tick],'Wrong panel selected')
            with TemporaryDirectory()as tmp:
                for d,raw in zip(folders,(old,new)):
                    file=Path(tmp)/(label+'.png')
                    s.z.gate.a.CORE.png(file,raw,256,224,512,2)
                    if write:
                        (d/file.name).write_bytes(file.read_bytes())
                    check(file.read_bytes()==(d/file.name).read_bytes(),'Stale review picture')
    check(all(next(stream,None)is None for stream in streams),'Extra target pictures')
    return count,digest.hexdigest()

SHA='b998a287fca5f39914dde12ec42c19ce40125193b9fd3d905e8603c14aec44ce'
MARKS=((0x618270,0x618d40,'5da238bc7ebbf8aec924d8484187d0be6417c1bf1fe1660d302d688f2733562d'),
       (0x446070,0x446090,'0d2ece871fdb34ae12df5ef306316de22e6c069e4728a26af3a6444a911aacfc'),
       (0x244a7,0x244ef,'05f72deeff6d62e2c95c9245ff000815e306ae37e284ecd618cf68455519c06a'),
       (0x3eaada,0x3eab45,'02dcc956eb017d66dbbad964a51cfeb496438023be3f5fbcb0d471902cfe5e49'),
       (0x3ec22f,0x3ec28a,'9883b8eae5bf3db32b849d433ad39eb1144fcf4c8e2fbc40ae08777532ed6689'),
       (0x3ea414,0x3ea6b0,'320ee7db5724d566eff7c63b5c49314972af0a3cf605170c64037f1cbe8a00c7'))


def edits(image):
    import re
    s.sources()
    baseline=parent()
    for start,end,digest in MARKS:
        check(r.sha(image[start:end])==digest,'Unexpected target setup at '+hex(start))
    start,end,_=MARKS[0]
    check(image[start:end]==image[start-0x400000:end-0x400000]==r.rom_bytes()[start-0x400000:end-0x400000],
          'Modified target mirror')
    check(image[0x2d6070:0x2d6090]==r.rom_bytes()[0x2d6070:0x2d6090]==b'\xff'*32 and
          image[0x41299a:0x41299f]==h('0000429a0d'),'Former event area no longer free')
    for addr in range(0x410000,0x413c00,5):
        pc=int.from_bytes(image[addr:addr+3],'little')
        limit=pc+int.from_bytes(image[addr+3:addr+5],'little')
        check(not (pc<0xed6090 and 0xed6070<limit or pc<end and start<limit),'Existing event reference')
    for match in re.finditer(rb'(?=[\x22\x5c]..[\x61\xed])',image,re.S):
        i=match.start()+1
        dest=int.from_bytes(image[i:i+3],'little')
        check(not(start<=dest<end or 0xed6070<=dest<0xed6090),'Existing target call')
    for code,name in ((cedar.CODE,'target_cedar'),(cedar.target_grove.CODE,'target_grove')):
        program=cedar.name_entry.assemble(name)
        check(image[code:code+len(program)]==program,'Changed earlier target '+name)
    for name in LABELS:
        pc=s.TARGETS[name][2]
        check(image[pc:pc+8]==baseline[pc:pc+8],'Changed upper name '+name)
    check(image[0x17e5e7:0x17e5eb]==h('30005000'),'Changed tile origin')
    chunks=sorted(recipe(PAUSE,ACTIVE))
    prev=0
    for pos,blob in chunks:
        limit=pos+len(blob)
        check(prev<=pos<limit and (pos in (0x244d6,0x2a4b50) or
               pos==0x2d6070 and limit<=0x2d6090 or start<=pos<limit<=end),'Overlapping target reader')
        prev=limit
        if pos>=start:
            check(pos.to_bytes(3,'little')not in image,'Existing target data reference')
    for dest in (0xed6070,0x618534,0x618634,0x618734):
        check(dest.to_bytes(3,'little')not in image,'Existing transfer destination')
    return chunks


def apply(image):
    changed=yew.join(image,parent(),edits(image))
    check(r.sha(image)!=s.SHA or r.sha(changed)==SHA,'Different Sorrel title cartridge')
    return changed


def replay(root,control,trial,*,workers=2):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(control)==trial,'Unrelated target pair')
    with ThreadPoolExecutor(workers)as pool:
        jobs=[]
        for side,cart in zip(SIDES,(control,trial)):
            for hero in HEROES:
                jobs.append(pool.submit(capture,root/side,cart,hero))
        for side,cart in zip(SIDES,(control,trial)):
            jobs.append(pool.submit(probe,root/side,cart))
        for job in jobs:
            job.result()


def _source_rows(hero):
    rows={}
    for tick,name in placements(hero):
        if name=='Caldawing':
            rows[tick+1]=('fd1179','fd117a')
            rows[tick+2]=('fd117e','fd1178')
        elif name=='Archanoid':
            rows[tick+1]=('fd1082','fd1083')
            if hero=='khalid' and tick>=54995:
                rows[tick+8]=('fd1083','fd1084')
        else:
            rows[tick+1]=('fd1102','fd1103')
    return rows


def _turns(dirs,hero):
    expected=_source_rows(hero)
    lengths=(129416,68481)
    first,second=[(d/'turns.tsv').read_text().splitlines()for d in dirs]
    check(len(first)==len(second)==lengths[HEROES.index(hero)],'Wrong turn count')
    for t,(x,y) in enumerate(zip(first,second),8000):
        if t not in expected:
            check(x==y,'Changed selection or battle state at '+str(t))
            continue
        a,b=x.split(),y.split()
        check(a[0]==b[0]==str(t) and a[2:]==b[2:] and (a[1],b[1])==expected[t],
              'Changed actor, random cursor or source')
    return len(first)


def _guard_hashes(dirs,hero):
    # Every complete memory digest, and a second digest omitting only
    # the stack bytes. Full RAM is available for the title draws.
    samples={}
    chunks=[(d/'masks.bin').read_bytes()for d in dirs]
    expected=137415 if hero=='thomas'else 44550
    check(all(len(c)==192*expected for c in chunks),'Incomplete raw hashes')
    rows=[('field.tsv',0,137415,14)]if hero=='thomas'else [('battle.tsv',30137,19699,1),('field.tsv',51629,24851,12)]
    close={k+n for k,label in placements(hero)if label=='Archanoid'and hero=='khalid' for n in (7,55,56)}
    offset=raw_changed=stack_only=0
    for file,start,count,index in rows:
        first,second=[(d/file).read_text().splitlines()for d in dirs]
        check(len(first)==len(second)==count,'Changed route length')
        for t,(x,y)in enumerate(zip(first,second),start):
            if file=='battle.tsv'and t>=37236:
                t+=1793
            a,b=x.split(),y.split()
            check(a[0]==b[0]==str(t) and a[:index]==b[:index] and a[index+1:]==b[index+1:],
                  'Changed map, controller, party or battle outcome '+str(t))
            left,right=[data[offset:offset+192]for data in chunks]
            offset+=192
            check(left[:32].hex()==a[index]and right[:32].hex()==b[index],'Missing raw memory hash')
            if left==right:
                continue
            raw_changed+=1
            check(left[:32]!=right[:32],'Inconsistent secondary digest')
            if left[32:64]==right[32:64]:
                stack_only+=1
                hi=0x3b if t in close else 0x38
                check(left[64:64+0x1d]==right[64:64+0x1d] and
                      left[64+hi:]==right[64+hi:] and left[64:]!=right[64:],
                      'Changed memory beyond inactive stack '+str(t))
            else:
                samples[t]=(left[:32],right[:32])
    return samples,dict(ram=expected,changed=raw_changed,stack_only=stack_only)


def _memory(dirs,hero):
    from hashlib import sha256
    samples,report=_guard_hashes(dirs,hero)
    stamps=steps(hero)
    streams=[s.z.stream(d/'memory.z',131072,stamps)for d in dirs]
    period={t+i:(label,i)for t,label in placements(hero)for i in range(1,57)}
    digest=sha256()
    for t in stamps:
        (ta,a),(tb,b)=[next(stream)for stream in streams]
        check(t==ta==tb,'Detached target memory')
        if t in samples:
            check(samples.pop(t)==(sha256(a).digest(),sha256(b).digest()),'Wrong memory pointers')
        if a==b:
            continue
        label,j=period.get(t,('',0))
        buf=bytearray(b)
        if label:
            n=224 if label=='Caldawing'else 192
            for addr in (0x8430,0x8630):
                buf[addr:addr+n]=a[addr:addr+n]
            redraw=label=='Archanoid'and hero=='khalid'and t-j>=54995
            if j<=2 or redraw and j==8:
                for p in (0x91d,0x962,0x964,0x966,0x967,0x96a,0x96b,0x96c,0x972,0x974,0x975,0x9a8,
                          0x9a9,0x9aa,0x9ad,*range(0xa77,0xa97)):
                    buf[p]=a[p]
            if j<=3 or redraw and j<=9:
                buf[0x9fa:0x9fd]=a[0x9fa:0x9fd]
        if label and (j<=4 or redraw and 7<=j<=10):
            buf[0x1f18:0x1f51]=a[0x1f18:0x1f51]
        else:
            hi=0x1f3b if label=='Archanoid' and hero=='khalid' else 0x1f38
            buf[0x1f1d:hi]=a[0x1f1d:hi]
        check(buf==a,'Non-presentation RAM change at '+str(t))
        digest.update(sha256(a).digest()+sha256(b).digest())
    check(not samples and all(next(stream,None)is None for stream in streams),'Unverified change outside title draw')
    return report,digest.hexdigest()


ROOT_PROOF=ROOT/'proof'
LEDGERS={
    'thomas':('dc48c558c23951ba332bb34a0aaa3d1c2e6002ec90019749a766bf71e2ac7d96',
              '2a38fb4a4e0f6e78119c9a8bcc020dc0b5158e1c2b4c93a71a3504a3e8a99118'),
    'khalid':('2a02c5bec135fa5ec28fb9dcae8f5531c829b5ae098c75156ca872e428c21a02',
              '6e19b8eb8b4bef706e400df074871194b669d40af03cf434aeb423057e7b9be4')}
FRAMES={'thomas':(2071,'3f1c67c799103452b5c6c9bd8ad5067031e856ffa66a25ba7ec48b60ae732a17'),
        'khalid':(1454,'4a6a8d896c74627f6f1b32609f6a8fc0282fb23af2523e690972ca94acf86e92')}
MEMORY={'thomas':'74601c029870a13aeece2aacf42dbdad2ae41e152b99e4d24618e083464fa843',
        'khalid':'9b6a995e28f140297922a0c91c95a2d93c75cd640865157e32f494fb2a6d2fd0'}
PROBES=('4841fee801ad9c07516e9c221a4cfba3b33c4db057d083067c875d576fe9508e',
        'fd525ac84913b3439672e0cfe58ad2f5410be627bc861e3e2c2c089ff173cc30')


def verify_assisted(root,control,trial):
    dirs=[root/key/'assist' for key in SIDES]
    logs=[]
    for folder,cart,pin in zip(dirs,(control,trial),PROBES):
        check((folder/'sha256.txt').read_text().strip()==r.sha(cart),'Detached Mesen comparison')
        text=(folder/'probe.tsv').read_bytes()
        check(r.sha(text)==pin,'Different assisted clock trace')
        logs.append({int(row[0]):row for line in text.decode().splitlines()
                     if (row:=line.split())[1]=='C244DF'})
    clocks=[]
    for i in range(1,21):
        a,b=(log[i]for log in logs)
        check(a[:-1]==b[:-1],'Changed target return frame, registers, stack or scanline')
        clocks.append(int(b[-1])-int(a[-1]))
        def get(suffix,expected):
            x,y=[(d/f'{i}{suffix}.bin').read_bytes()for d in dirs]
            check(len(x)==len(y)==expected,'Incomplete target buffer')
            return bytearray(x),y
        x,y=get('in',1024)
        check(x==y,'Changed target input')
        x,y=get('dp',256)
        if i<=3:
            irq=(('13b0fe','5e8561'),('77b1fe','74b1fe'),('77b1fe','74b1fe'))[i-1]
            check((x[250:253].hex(),y[250:253].hex())==irq,'Changed interrupted instruction')
            x[250:253]=y[250:253]
        check(x==y,'Changed target direct page')
        x,y=get('out',1024)
        if i<=3:
            mask=tiles(i-1)
            n=len(mask)//2
            for row in (0,1):
                start=48+512*row
                check(x[start+n:start+n+16]==h('fc84')*8,'Different right border')
                x[start:start+n]=mask[n*row:n*(row+1)]
        check(x==y,'Changed target mask or fallback')
    check(clocks==[16,-6,30]+[0]*17,'Unexpected return delay')
    return clocks


def _fixed(dirs,hero):
    from PIL import Image, ImageChops
    expected={f'cpu{t-6}.bin'for t in STARTS[hero]}
    if hero=='khalid':
        expected.update(('address.bin','entry.bin','boss.tsv','trace.tsv','battle.tsv'))
        cedar.target_grove.verify_screen(dirs[1],'Archanoid',6,'guard',border=8)
        with Image.open(dirs[0]/'guard.png')as a,Image.open(dirs[1]/'guard.png')as b:
            diff=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
        diff.paste(0,(30,7,120,23))
        check(diff.getbbox()is None,'Palace guard screen changed outside target')
    else:
        expected.update(f'w{t}.bin'for t in q.n.th.RAM)
    expected.add('core.json')
    expected.update(f.name for f in dirs[0].glob('*.png') if f.stem not in (*LABELS,'guard'))
    for name in sorted(expected):
        x,y=[(d/name).read_bytes()for d in dirs]
        if name in ('w36999.bin','w84802.bin','w84830.bin'):
            diff=[i for i,(u,v)in enumerate(zip(x,y))if u!=v]
            check(len(x)==len(y)==131072 and len(diff)==(15 if name=='w36999.bin'else 2)and
                  all(0x1f23<=k<0x1f36 for k in diff),'Changed stack footprint')
        else:
            check(x==y,'Changed CPU, field or battle result '+name)


def verify(root,control,trial,*,write=False,ledgers=LEDGERS,memory_pins=MEMORY):
    from hashlib import sha256
    import json
    from collections import Counter
    check(apply(control)==trial,'Unrelated name comparison')
    pins=(r.sha(control),r.sha(trial))
    report=dict(control=pins[0],trial=pins[1],assisted=verify_assisted(root,control,trial))
    for hero in HEROES:
        dirs=[root/key/hero for key in SIDES]
        check(len(ledgers[hero])==len(dirs),'Missing target recording')
        for d,pin,ledger in zip(dirs,pins,ledgers[hero]):
            check((d/'sha256.txt').read_text().strip()==pin,'Unrelated cold recording')
            files=('masks.bin','turns.tsv','field.tsv','frames.tsv')
            actual=r.sha(b''.join(sha256((d/name).read_bytes()).digest()for name in files))
            check(actual==ledger,'Changed recorded target evidence '+hero)
        _fixed(dirs,hero)
        turns=_turns(dirs,hero)
        memory,signature=_memory(dirs,hero)
        check(signature==memory_pins[hero],'Changed RAM data')
        count,digest=video(dirs,hero,write=write)
        check((count,digest)==FRAMES[hero],'Changed target video')
        report[hero]=dict(samples=len(steps(hero)),visible=count,selections=dict(Counter(label for t,label in placements(hero))),
                          turns=turns,checkpoints=len(STARTS[hero]),**memory)
    for name,content in [('results.json',json.dumps(report,indent=2)+'\n'),('index.html',gallery(root,report))]:
        if write:
            (root/name).write_text(content)
        check((root/name).read_text()==content,'Stale target report '+name)
    return report


def gallery(root,report):
    from . import coriander_growth as g
    out=[g.STYLE.replace('Thomas · Party growth','Sorrel · Choosing a target'),'''<h1>Choosing a target</h1>
<p>Three enemy names in the upper red selection box. The English names use the same left alignment as
Lobo and Gwayne. Width, height and cursor placement remain as in the Japanese selection. These are paired
controller captures on a private cartridge.</p>''']
    for label in LABELS:
        _,slot,pc,ja,_,examples=s.TARGETS[label]
        n=sum(report[hero]['selections'].get(label,0) for hero in HEROES)
        out.append(f'<h2>{ja} · {label}</h2><p>Steam enemy {slot} · FD:{pc&65535:04X} · {n} selections · '
                   f'{cedar.batch.width(label)} px Bold · {COUNTS[LABELS.index(label)]} original cells</p>')
        for hero,t in examples.items():
            out.append(f'<h3>{hero.title()} · frame {t:,}</h3><section>')
            for key,title in zip(SIDES,('Sorrel' if report['control']==s.SHA else 'Before target names','English target trial')):
                out.append(g._figure(root/key/hero/(label+'.png'),title))
            out.append('</section>')
    out.append('''<h2>What changed</h2>
<p>The two routes show 144 selection windows. Eight of Khalid’s windows redraw the target name a second time.
Only the name area changes on 3,525 of the 17,025 sampled pictures. Menu choices, party results and the
recorded random cursor agree. Inactive stack data differs temporarily after some draws. The final
full-memory samples agree.</p>
<p>Separate assisted checks matched all 17 fallback returns. The three translated returns moved by
+16, −6 and +30 master clocks on their original scanlines. Evil Ogre stays in Japanese in its smaller
window.</p>''')
    out.append(f'<p>Private cartridge <code>{report["trial"]}</code></p></html>')
    return '\n'.join(out)
