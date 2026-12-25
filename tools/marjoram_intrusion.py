"""Katarina waits for the chancellor, 40D. Separate Fennel study."""
from contextlib import closing
import json
import sqlite3
import struct
from . import fennel as f, fennel_route as route, name_entry, sfc, yew
from .remaster import check

r,a,encode=f.r,f.palace.a,f.palace.encode
ROOT=r.WORK/'marjoram-intrusion'
LO,HI=0x426f82,0x4271b3
START,END=0x53c300,0x53d000
SLOT=0x410000+5*0x40d
MASKS=(0x67cce0,0x67cde0,0x67d100,0x67d280,0x67d380)
OLD=(0x42716a,0x42716e,0x427173,0x427178,0x42717d,0x427183)
PAGES={
 62588:(('What manner of','intrusion is this!?'),),
 62595:(('Stay out of this,','Katarina.'),("We're here to take",'Lady Monika into','our custody.')),
 62617:(('You overstep your bounds, Chancellor.','Remember your station.'),
        ('If Lord Mikhail were to become','aware of this, you would be','severely disciplined.')),
 62630:(('Lord Mikhail? Hah!','From this day forward, this','palace belongs to Baron Godwin.'),
        ('I suggest you reconsider your','allegiances if you wish to keep','that pretty head of yours.')),
 62652:(('So that was the plan all along...', "Though I must say I'm quite offended."),
        ('Do you honestly think the four of you','are a match for me? Surely, this is','some kind of joke.')),
 62673:(('Prepare to defend','yourselves!'),),
 62684:((),),
 62688:(('You may be skilled, but','can you protect the','lady and take us all on'),('at the same time?',)),
 62701:(('Pft. Fine...',),("Swear you won't lay a","finger on Milady and I'll","go quietly.")),
 62715:(('Fine, fine. I will have my men stand',"guard at her doors. There's nowhere",'for her to run anyway.'),
        ('Now, confiscate her weapons!',)),
 62738:(('Mind where your','hands travel!'),),
 62742:(('Apologies, Milady.',),),
 62749:(('Throw her in a cell!',),)
}
WIDE=(62617,62630,62652,62715)
LIVE={'Katarina.':(7,0),'Lady Monika into':(6,2),'If Lord Mikhail were to become':(5,2),
      'Lord Mikhail? Hah!':(5,1),'palace belongs to Baron Godwin.':(0x30,6)}


def source():
    stock=r.rom_bytes()
    lo,hi=0x3b0a35,0x3b0c4b
    check(tuple(sfc.event_ranges(stock))[0x40d][2:]==(lo,hi) and
          r.sha(stock[lo:hi])=='3b684934cebbd45217fb37272461213a31ae4db1d6ea46f53be1b1500ff6cb2c','Wrong arrest script')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("select line,label,ja_cells,en_cells from messages where label='rebell0' order by line").fetchall()
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check(r.sha(json.dumps(rows).encode())=='68e2cf6498aa588df361d199ffd9fd57223f6a2e58e6275e88e0e697190261f7'
          and [n for n,*_ in rows]==list(PAGES),'Changed Steam arrest records')
    rev.update({ch:bytes.fromhex(h) for ch,h in {'悟':'23a7','一':'e5','誓':'23e2','牢':'2371','へ':'9e'}.items()})
    result={}
    for n,_,jp,en in rows:
        raw=b''.join(sfc.control(c) or rev[c] for c in sfc.symbols(json.loads(jp)))
        # The SFC scrolls without one of the line breaks in each of these records.
        for j,word in ((62630,'2420e8'),(62652,'245a69'),(62652,'246081'),(62715,'24c653')):
            if j==n:
                pattern=bytes.fromhex(word)
                check(raw.count(pattern)==1,'Changed line break')
                raw=raw.replace(pattern,pattern[1:])
        if n==62684:
            check(raw==b'\x2c' and stock[0x3b0b70:0x3b0b7d].endswith(bytes.fromhex('40000517202c29')),
                  'Unexpected stand-alone pause')
            at=0x3b0b7b
        else:
            check(stock.count(raw,lo,hi)==1,f'Cannot identify arrest line {n}')
            at=stock.index(raw,lo,hi)
        text=''.join(json.loads(en)).replace('*newline',' ')
        for actor,name in f.palace.NAMES.items():
            text=text.replace(f'*NPCname ${actor:02X}',name)
        parts=text.split('*pause')
        check(parts[-1]=='' if n not in (62588,62673) else len(parts)==1,'Wrong Steam pause')
        if parts[-1]=='':
            parts.pop()
        check([' '.join(x.split()) for x in parts]==[' '.join(x)for x in PAGES[n]],f'Changed words at {n}')
        result[n]=dict(start=at,end=at+len(raw),steam=json.loads(en),japanese=json.loads(jp))
    return result


def guard(base,hook):
    stock=r.rom_bytes()
    check(base[SLOT:SLOT+5]==bytes.fromhex('826f42b371')and
          r.sha(base[LO:HI])=='8de4da514c73d5919911bc1cb57292ff568ec33f507834ff6770373947e482ee'and
          base[LO:0x42716a]==stock[0x3b0a35:0x3b0c1d] and base[0x42718d:HI]==stock[0x3b0c25:0x3b0c4b],
          'Wrong existing arrest')
    check(tuple(p for p in range(LO,HI)if base[0x414000+(p-0x420000)//8]&(1<<(p%8)))==OLD,
          'Wrong existing reply bitmap')
    for start,end,digest in ((START,END,'193ec1d877c0923f3c01d68dd927884f15f7d9f4a142cc92eb97ed8d89c845a4'),
            (0x67cb00,0x67d500,'05589f904f82675eb1037aba679dbb3a720af72dcffec04dece3c3c25f471bf3'),
            (0x67a740,0x67a8e0,'7ce0bf309364c481cff5d5ebdbc5a26ca29bef985be82b51f8f628ad3ac27a27')):
        check(base[start:end]==stock[start-0x400000:end-0x400000] and r.sha(base[start:end])==digest,
              'Intrusion allocation used')
    for i in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,0x410000+5*i)
        check(bank!=0x53 or hi<START&65535 or lo>=END&65535,'Event overlap')
    check(r.sha(base[0x67a200:0x67a206]+b'\x00'+base[0x67a207:0x67a380])==
          '8ff01e8b696fd90dea73a97cc0f9cd5b59fc3a448fce5914df4652b6f4bec61c','Unexpected upper bitmap reader')
    check(base[hook:hook+4]==bytes.fromhex('5c2a2154')and
          base[0x67a205:0x67a209]in (bytes.fromhex('cf00a567'),bytes.fromhex('cf04a567'))and
          base[0x67a506:0x67a508]==bytes.fromhex('205a'),'Changed name hook or marker limit')
    for actor in (7,6,5,0x30):
        at=0x3d1480+actor*8
        check(base[at:at+8]==bytes.fromhex(f.palace.ACTORS[actor]).ljust(8,b'P'),'Changed name')


def event(base,*,hook=0x67a3a9):
    guard(base,hook)
    records=source()
    script,table=bytearray(),bytearray()
    waits,marks,calls,edits,starts=[],[],{},[],{}
    def pc():
        return START+len(script)
    def block(data):
        marks.append(pc())
        script.extend(data)
    def emit(line):
        blocks=encode(line)
        if line not in LIVE:
            for x in blocks:
                block(x)
            return
        actor,first=LIVE[line]
        raw=bytes.fromhex(f.palace.ACTORS[actor])
        if actor==7:
            index=len(script)
            script.extend([0x4f,0x5c,actor,0,0])
        for x in blocks[:first]:
            block(x)
        size=len(raw)
        shape=a.name_window.default_masks(line,a.batch.FONT,max(len(blocks),size+first))
        at=MASKS[len(calls)]
        script.extend([0x4a,actor])
        calls[pc()]=actor
        edits.append((at,shape[first*64:(first+size)*64]))
        table.extend(struct.pack('<HHH2s2s',pc()&65535,at&65535,0xd56d+size,raw[:2],raw[-2:]))
        for x in blocks[first+size:]:
            block(x)
        if actor==7:
            script.extend([0x4e,0])
            branch=len(script)
            script[index+3:index+5]=bytes([branch-index-5])*2
            check(line=='Katarina.','Unexpected live player')
            for i in range((a.batch.width('WWWWWWWW.')+15)//16):
                block(bytes([0x50+i,0xff,0xfe,128+tuple(a.batch.FONT).index('.')]))
            script[branch-1]=len(script)-branch
    cursor=0x3b0a35
    stock=r.rom_bytes()
    for n,parts in PAGES.items():
        record=records[n]
        script.extend(stock[cursor:record['start']])
        starts[n]=pc()
        cursor=record['end']
        if n==62742:
            # Retain the existing six blocks and both timing skips.
            for offset in OLD:
                marks.append(pc()+offset-OLD[0])
            script.extend(base[OLD[0]:0x42718d])
            waits.append((n,0,pc()))
            script.append(0x2c)
        else:
            for i,part in enumerate(parts):
                check(len(part)<=(4 if n in WIDE else 3),'Page overflow')
                for j,line in enumerate(part):
                    if i or j:
                        script.append(0x24)
                    check(a.batch.width(line)<=(208 if n in WIDE else 128),'Wide row '+line)
                    emit(line)
                if n not in (62588,62673):
                    waits.append((n,i,pc()))
                    script.append(0x2c)
    script.extend(stock[cursor:0x3b0c4b])
    end=pc()
    check(end<END and len(table)==50 and len(set(marks))==len(marks),'Arrest overflow')
    old=bytearray(base[0x414e2d:0x414e31])
    for mark in OLD:
        old[(mark-0x427168)//8]&=255^(1<<(mark%8))
    bits=bytearray((END-START)//8)
    for pos in marks:
        i,j=divmod(pos-START,8)
        bits[i]|=1<<j
    edits.extend([(SLOT,a.event_direct.SLOT.pack(START&65535,START>>16,end&65535)),
                  (START,bytes(script)+b'\0'),(0x414e2d,bytes(old)),
                  (0x67a206,b'\x06'),(0x67a506,struct.pack('<H',end&65535)),(0x67a740,bytes(bits)),
                  (hook,bytes.fromhex('5c20cb67')),(0x67cb20,name_entry.assemble('marjoram_intrusion')),
                  (0x67cbb0,bytes(table))])
    # Long-address opcode lookalikes in stock event/graphic data. Require
    # exactly these sources and their existing mirrors, rejecting new calls.
    import re
    candidates={0x15f7f0,0x3a0a6e,0x3a45fa,0x3a46d3}
    hits=set()
    for hit in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67]))',base,re.S):
        address=int.from_bytes(hit[1],'little')
        if any(k<=address<k+len(data)for k,data in edits):
            hits.add(hit.start())
    check(hits==candidates|{k+0x400000 for k in candidates} and
          all(base[k-8:k+12]==stock[(k&0x3fffff)-8:(k&0x3fffff)+12]for k in hits),
          'Unexpected long reference to the arrest allocation')
    return dict(events={0x40d:(START,end)},marks=marks,waits=waits,calls=calls,starts=starts,edits=edits)


def apply(base,**options):
    return yew.join(base,base,event(base,**options)['edits'])


PARENT='e7474956ecb4d4b57fc16c3175906c1c7c62510bf5c813fc500f00d174563317'
SHA='3018e9fe1ee1c98882b5453873dac551b305d9bf741cedff9a3a21c8d39a91f1'
TAPS=(9629,9689,9729,9771,9785,9830,9873,9899,9940,10014,10049,10079,10119,10139,10169,
      10199,10259,10319,10349,10499,10529,10559)
SLOW=tuple(9719+120*i for i in range(len(TAPS)))
IMPLICIT=(4,7,11,14)
AFTER=route.later('katarina')


def presses(taps=TAPS):
    return [(9581,taps[-1]+12,255),*((t,t+4,8)for t in taps)]


def points(taps=TAPS):
    return (9587,)+tuple(t-1 for i,t in enumerate(taps)if i not in IMPLICIT)


# The script cuts away with the last wait still visible. The four other
# speaker changes introduce a second, native wait for the next window.
CASES=('normal','unchanged','slow','I','Li','WWWWWWWW')
ORIGINAL=(9588,9628,9688,9748,9808,9868,9928,9988,10018,10048,10138,10198,10258,10318,
          10348,10498,10528,10558)
RAPID=(9587,9628,9688,9748,9808,9898,9958,10048,10108,10168,10228,10258,10288,10348,10408,10438,
       10588,10618,10648)
BASEKEYS=(62588,62595,62595,62617,62630,62630,62652,62652,62652,62673,62688,62701,62701,
          62715,62715,62738,62742,62749)
PHOTOS=tuple(n for n,parts in PAGES.items()for rows in parts if rows)
NATIVE_PC=(0x6fdc,0x6ff4,0x7027,0x702d,0x7059,0x7063,0x7080,0x7098,0x70c8,0x70de,0x70e3,0x7105,
           0x7135,0x714b,0x7168,0x718d,0x719d)
SPEAKERS=((24,39),(16,111),(16,111),(16,23),(16,39),(16,95),(16,111),(16,23),(16,39),(24,39),
          (16,103),(16,135),(24,39),(24,39),(16,95),(16,143),(24,39),(40,143),(16,111))


def plan(case):
    keys=route.inputs('katarina')
    if case.startswith('prepare'):
        return keys+[(9219,9223,route.core.DOWN)],(9255,9415)
    if case=='control':
        return keys,ORIGINAL+AFTER
    if case=='unchanged':
        return keys,RAPID+AFTER
    if case=='slow':
        shots=tuple(t-1 for i,t in enumerate(SLOW)if i not in (4,7,17,21))
        return keys+presses(SLOW),(9587,*shots,SLOW[-1]+300)
    check(case in CASES,'Unknown arrest trial')
    return keys+presses(),points()+AFTER


def capture(root,image,case='normal'):
    keys,shots=plan(case)
    folder=root/case
    if case in ('I','Li','WWWWWWWW'):
        args=dict(edit='',restore=None,hero='katarina',points=sorted(shots),presses=keys,stop=max(shots))
        route.throne_hair._capture(folder/'katarina',image,r.sha(image),json.dumps(args),case,
                                   module='tools.marjoram_intrusion')
        (folder/'katarina/schedule.json').write_text(json.dumps(args,indent=2)+'\n')
    else:
        route.capture(folder,image,'katarina',points=shots,presses=keys,stop=max(shots))


def worker(digest,args,case):
    """Only the edited-name probes modify memory, and only the name slot."""
    import ctypes
    from unittest.mock import patch
    lib=route.storm.s.t.k.road.a.library()
    core=route.core
    run=core.run

    def observed(*args,**kwargs):
        standard=core.button
        before=bytes.fromhex('8791a99650505050')
        after=name_entry.encode(case.ljust(8))
        def press(frame,hero):
            tick=frame-1
            if tick in (9401,9800):
                ptr=lib.retro_get_memory_data(2)
                src,dst=(before,after)if tick==9401 else (after,before)
                check(ctypes.string_at(ptr+0xf300,8)==src and ctypes.string_at(ptr+0xd51b,2)==b'\x0d\x04',
                      'Wrong player name or event')
                ctypes.memmove(ptr+0xf300,dst,8)
            return standard(frame,hero)
        with patch.object(core,'button',press):
            run(*args,**kwargs)
    with patch.object(core,'run',observed):
        route.worker(digest,args)


def record(root,base,trial,*,workers=2):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(base)==trial,'Unexpected 40D trial')
    def job(case):
        capture(root,base if case in ('control','prepare-base')else trial,case)
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(job,('control',*CASES,'prepare-base','prepare-trial')))


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])


TOWN_TAPS=TAPS[:9]+(10020,10059)+TAPS[11:]
JOIN_PARENT='9d2c6468cc2e8ceb2d633aa72675198c80d8b3634332bed4809942ea5cdfa70e'
JOINED='cbf3b20748964fcebd441393a4f4c78cf79e7bb91211603d0f25d7eb0f619ba7'


def town():
    """Overrides only. Apply after fennel_input.town on the 400 + 40D walk."""
    keys={}
    for start,end,key in presses(TOWN_TAPS)+[(10466,10470,8),(11789,11790,255),(11790,11794,8)]:
        keys.update(dict.fromkeys(range(start,end),None if key==255 else key))
    return keys


def panels(case):
    rows=[part for parts in PAGES.values()for part in parts if part]
    keep={1:[(24,39,rows[0])],2:[(24,39,rows[0])],4:[(16,23,rows[3][-1:])],
          6:[(16,95,rows[5][-1:])],8:[(16,23,rows[7][-1:])],11:[(16,103,rows[10][-2:])],
          15:[(16,95,rows[14])],17:[(24,39,rows[16])]}
    boxes=list(SPEAKERS)
    if case in ('unchanged','slow'):
        # Waiting during the soldiers' move keeps both windows on screen.
        boxes[10:13]=[(16,111),(16,143),(24,71)]
        keep[10]=[(24,39,rows[9])]
        keep[11]=[(24,39,rows[9]),(16,111,rows[10][1:])]
        lower=(16,111,rows[10][1:]+rows[11])
        keep[12]=[(24,39,rows[9]),lower]
        keep[13]=[lower]
    return [[(*xy,row),*keep.get(i,[])]for i,(xy,row) in enumerate(zip(boxes,rows))]


def ink(folder,case):
    """Count fresh speech and still-visible rows, white ink including punctuation."""
    from PIL import Image
    hero=case if case in ('I','Li','WWWWWWWW')else 'Katarina'
    stamps=plan(case)[1][:len(PHOTOS)]
    gaps=[]
    lines=0
    for tick,panel in zip(stamps,panels(case)):
        with Image.open(folder/case/'katarina'/f't{tick}.png')as im:
            im=im.convert('RGB')
        check(im.size==(256,224),'Unexpected screen mode')
        actual={(i%256,i//256)for i,v in enumerate(im.getdata())if v==(255,255,255)}
        expected=set()
        for x,y,rows in panel:
            for j,text in enumerate(rows):
                line=text.replace('Katarina',hero)
                shape,width=a.name_window.latin.compose(line,a.batch.FONT)
                check(width<=256-x,'Clipped speech')
                expected.update((x+i,y+j*16+k)for i,k in shape)
                lines+=1
                if text in LIVE and text!='Katarina.':
                    actor=LIVE[text][0]
                    name=f.palace.NAMES[actor]
                    cut=a.batch.width(line.partition(name)[0].rstrip())
                    gaps.append(min(i for i,k in shape if i>=cut)-max(i for i,k in shape if i<cut)-1)
        check(actual==expected,f'Unexpected white ink at {tick} on {case} '
              f'(missing {len(expected-actual)}, extra {len(actual-expected)})')
    check(gaps and set(gaps)=={5},'Name spacing')
    return lines,len(gaps)


def _read(folder,case,digest):
    rows=route.read(folder/case,'katarina',digest=digest)
    keys,shots=plan(case)
    spec=json.loads((folder/case/'katarina/schedule.json').read_text())
    check(spec['stop']==max(shots) and spec['points']==sorted(shots)
          and spec['presses']==[list(x)for x in keys] and not spec['edit'] and spec['restore']is None,
          f'Wrong controls for {case}')
    return rows


def verify(folder,base,trial):
    info=event(base)
    end=info['events'][0x40d][1]
    check(trial==apply(base) and end==0x53c9b2 and len(info['marks'])==319,'Unexpected arrest edits')
    old,new=r.sha(base),r.sha(trial)
    answer=_read(folder,'prepare-base',old)
    check(answer==_read(folder,'prepare-trial',new) and answer[9414][1:3]==['401','FA58D5']
          and all(x[1]!='40D'for x in answer.values()),'Changed preparation branch')
    def image(case,t):
        return (folder/case/'katarina'/f't{t}.png').read_bytes()
    check(all(image('prepare-base',t)==image('prepare-trial',t) for t in (9255,9415)),'Changed choice')
    control=_read(folder,'control',old)
    checks={}
    for case in ('control',*CASES):
        native=case=='control'
        rows=control if native else _read(folder,case,new)
        custom=case in ('I','Li','WWWWWWWW')
        stamps=plan(case)[1]
        ticks=[t for t,row in rows.items()if row[1]=='40D']
        check(ticks==list(range(9275,12539 if case=='slow'else 11122)) and
              all(rows[t][7:9]==['7','560']for t in ticks),'Changed 40D entry or player')
        waits=[0x420000+n for n in NATIVE_PC] if native else [p for _,_,p in info['waits']]
        indices=[t for t in stamps if t in ticks][1:len(waits)+1]
        check([int(rows[t][2],16) for t in indices]==waits,'Missing manual pause '+case)
        calls=[row for row in rows.values()if row[1]=='40D'and row[2]=='7ED56D']
        ids=(7,6,5,5,0x30,0x30,7,6,7,6,7)if native else (7,6,5,5,0x30)[int(custom):]
        check(len(ids)==len(calls),'Wrong name count')
        cart=base if native else trial
        for x,k in zip(calls,ids):
            caller=int(x[5],16)
            raw=f.palace.ACTORS[k]
            check(x[6].startswith(raw)and int(x[3],16)==0xd56d+len(raw)//2 and
                  cart[caller-2:caller]==bytes([0x4a,k])and(native or info['calls'][caller]==k),
                  f'Wrong name in {case}')
        before='8791a99650505050'
        override=name_entry.encode(case.ljust(8)).hex()if custom else before
        check(all(rows[t][10]==(override if 9401<=t<9800 else before) for t in ticks),'Player not restored')
        arrest={'unchanged':10827,'slow':12297}.get(case,10738)
        address=int(rows[arrest-2][2],16)
        check(cart[address:address+2]==bytes.fromhex('4f26')and
              int(rows[arrest][2],16)==address+2 and rows[arrest][18]==control[10738][18]
              and rows[arrest-1][18]==control[10737][18]!=control[10738][18],
              f'Wrong seizure in {case}')
        if case!='slow':
            check(all(x[1:4]==control[t][1:4]and x[7:9]==control[t][7:9] and x[18]==control[t][18]
                      for t,x in rows.items()if t>=11122),'Changed post-arrest events or party')
            if case!='unchanged':
                check(all(rows[t][11]==control[t][11]for t in range(11122,18070)),
                      'Different party timer')
            changed=[t for t in AFTER if image(case,t)!=image('control',t)]
            check(changed==([11000,11170]if case=='unchanged'else []),'Unexpected later picture '+case)
        lines,gaps=(0,0)if native else ink(folder,case)
        checks[case]=dict(names=len(calls),waits=len(waits),ink=lines,gaps=gaps,arrest=arrest)
    return dict(sha256=new,records=len(PAGES),marks=len(info['marks']),cases=checks,prepare=len(answer))


def gallery(folder=ROOT/'standalone',*,label='Fennel',title='The chancellor returns'):
    from html import escape
    from .fennel_preview import STYLE,pic
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · {escape(title)}</title><style>{STYLE}</style><main>
<small>MARJORAM / PRIVATE STUDY · 40D</small><h1>{escape(title)}</h1>
<p>Katarina chooses to wait in Monika’s room. Both columns show Snes9x captures from
power-on. The right side follows the English Steam pauses, so some replies span a
different number of frames. The left side already translates the guard’s apology.</p>
<nav><a href="#guard">The guards</a><a href="#names">Edited names</a><a href="#jail">The cell</a></nav>''']
    def shot(case,t,caption):
        return pic(folder,folder/case/'katarina'/f't{t}.png',f'{caption} · t{t:,}')
    for n,parts in PAGES.items():
        if n==62684:
            continue
        name='62673 and 62684'if n==62673 else str(n)
        html.append(f'<h2>Steam {name}</h2>')
        if n==62673:
            html.append('<p>The guards move first. The separate pause in 62684 then holds the challenge.</p>')
        text=' '.join(' '.join(lines)for lines in parts)
        html.append('<p>'+escape(text)+'</p><section><div>')
        html.extend(shot('control',t,label) for k,t in zip(BASEKEYS,ORIGINAL)if n==k)
        html.append('</div><div>')
        html.extend(shot('normal',t,'English') for k,t in zip(PHOTOS,points())if n==k)
        html.append('</div></section>')
    html.append('''<h2 id="guard">Two reading speeds</h2>
<p>The original window handling keeps the challenge visible if the guards finish moving
before the next press. Both recordings show the complete reply.</p><section>''')
    for case,caption in (('normal','Fast'),('slow','Two seconds between presses')):
        html.append('<div>')
        html.extend(shot(case,plan(case)[1][i],caption)for i in (10,11,12))
        html.append('</div>')
    html.append('''</section><h2 id="names">Player name</h2>
<p>Katarina uses her default name in the first picture. For each of the other three,
a test temporarily writes a typed name into the player slot during this event.</p><section>''')
    html.extend(shot(case,9628,'Default · Katarina'if case=='normal'else 'Assisted · '+case)
                for case in ('normal','I','Li','WWWWWWWW'))
    html.append('''</section><h2 id="jail">After the arrest</h2><p>The adjusted controller
schedule reaches the original confiscation tick. The two jail frames and the later city
gate are identical.</p>''')
    for t in (11000,11170,18070):
        html.extend(('<section>',shot('control',t,label),shot('normal',t,'English'),'</section>'))
    html.append('''<h2>Choosing to prepare</h2><p>The second option stays in the room.
The new speech never runs.</p><section>''')
    html.extend(shot(case,9415,caption)for case,caption in (('prepare-base',label),('prepare-trial','English')))
    html.append('</section></main></html>')
    (folder/'index.html').write_text(''.join(html))
