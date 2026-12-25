"""Oregano study. The rescue in 412 and the dungeon key branch in 413."""
from contextlib import closing
import json
import re
import sqlite3
import struct
from . import oregano as o, sfc, yew, name_entry
from .remaster import check

r,m=o.r,o.palace.scene
a,encode,route=m.a,m.encode,m.route
ROOT=r.WORK/'oregano-escape'
SLOT=0x410000+5*0x412
START,END=0x53d000,0x53d700
NATIVE=(0x3b0ce5,0x3b0e28,0x3b0e78)
PAGES={
    62844:(('I suppose all I','can do is wait.'),),
    62864:(('Lady Katarina,','praise the heavens',"you're all right!"),),
    62874:(("Yes, I'm fine.",'Has Lord Mikhail','returned?'),),
    62887:(('He has!',),("Godwin's main forces were",'successfully routed in the grasslands,'),
           ('and the traitors who occupied','the palace have been dealt with.')),
    62914:(('Please, tell me that','Lady Monika is safe!'),),
    62928:(('She is unharmed.',),),
    62932:(('Oh thank the seven','stars... What of Godwin','and the chancellor?'),
           ('Have they been','apprehended?')),
    62942:(('The weasels','slinked away'),('before we could','capture them.')),
    62949:(('How unfortunate.',),('We must bring this','news to Lord Mikhail.')),
    62972:(("I'll need to save my",'escape for when','the time is right.'),
           ('I should wait for','Lord Mikhail to','get here first.')),
}
LIVE={'Lady Katarina,':(7,2),'Has Lord Mikhail':(5,2),"Godwin's main forces were":(0x30,0),
      'Lady Monika is safe!':(6,2),'stars... What of Godwin':(0x30,3),'news to Lord Mikhail.':(5,4)}


def source():
    b=r.rom_bytes()
    check([tuple(sfc.event_ranges(b))[n][2:] for n in (0x412,0x413)]==[NATIVE[:2],NATIVE[1:]],
          'Different rescue scripts')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("select line,ja_cells,en_cells from messages where label='primes1' or line=62972 order by line").fetchall()
        rev=sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('select code,glyph from glyphs')})
    check([n for n,*_ in rows]==list(PAGES) and
          r.sha(json.dumps(rows[:-1]).encode())=='c666466ce06287daf16f1478031b2a3fce9176c7151caa81ba7a979102fa46c8'
          and r.sha(json.dumps(rows[-1:]).encode())=='e12603e4e9438e35564c305f3621fc86244c7157de85d74ecb78a65a2e32a01b',
          'Different prison records')
    rev.update({'*place $08':b'\x3b\x08','べ':b'\xdd','討':b'\x23\x72','へ':b'\x9e'})
    matches={}
    for n,j,e in rows:
        scene=0x413 if n==62972 else 0x412
        lo,hi=NATIVE[1:] if scene==0x413 else NATIVE[:2]
        raw=b''.join(sfc.control(c) or rev[c]for c in sfc.symbols(json.loads(j)))
        if n in (62942,62949):
            check(raw[0]==0x24,'Expected Japanese line break')
            raw=raw[1:]
        check(b.count(raw,lo,hi)==1,f'Missing Japanese line {n}')
        at=b.index(raw,lo,hi)
        text=''.join(json.loads(e)).replace('*newline',' ').strip()
        for k,value in m.f.palace.NAMES.items():
            text=text.replace(f'*NPCname ${k:02X}',value)
        check(text.endswith('*pause') and [' '.join(c.split()) for c in text[:-6].split('*pause')]==
              [' '.join(lines) for lines in PAGES[n]],f'Steam wording differs at {n}')
        matches[n]=dict(start=at,end=at+len(raw),scene=scene,en=json.loads(e),jp=json.loads(j))
    return matches


def guard(base,hook):
    stock=r.rom_bytes()
    check(base[SLOT:SLOT+10]==bytes(10) and
          r.sha(base[NATIVE[0]:NATIVE[-1]])=='70e3cec33555d686bbcd18696db751cd0e6f13b6c7ca6748a4c56c7217555a23',
          'Different rescue entry')
    check(base[hook:hook+4]==bytes.fromhex('5c2a2154')and
          base[0x67a205:0x67a209]in (bytes.fromhex('cf06a567'),bytes.fromhex('cf08a567')) and
          base[0x67a506:0x67a508]==bytes.fromhex('b2c9') and
          base[0x67a50a:0x67a50e]==bytes.fromhex('3f77ee59'),'Different upper range or name hook')
    for lo,hi,digest in ((START,END,'f706ccb2f35c4da6a9f22d2adb23c7b717856153df72a73cbbd6f8ba4799514a'),
             (0x67e000,0x67f000,'39e51849f5ffa90a213df6e7f8a1c32b951090c4a880716cfa72abe86b2b448b'),
             (0x67a8e0,0x67a9c0,'455ae43f917afaaa06c65613a1eacc41b2fb232d064f63c5afbf7fc6678a1a87')):
        check(base[lo:hi]==stock[lo-0x400000:hi-0x400000] and r.sha(base[lo:hi])==digest,
              'Allocation claimed')
    for i in range(3072):
        lo,bank,hi=a.event_direct.SLOT.unpack_from(base,0x410000+i*5)
        check(bank!=0x53 or hi<0xd000 or lo>=0xd700,'Event overlap')
    check(all(not base[0x67a600+(p-0xb900)//8]&(1<<(p%8))for p in range(0xc9b2,0xd000)),
          'Stray markers after arrest')
    for k in (5,6,7,0x30):
        at=0x3d1480+8*k
        check(base[at:at+8]==bytes.fromhex(m.f.palace.ACTORS[k]).ljust(8,b'P'),'Different actor name')


def event(base,*,hook=0x67cb48):
    guard(base,hook)
    src=source()
    data,table,masks=bytearray(),bytearray(),bytearray()
    starts,limits,waits,marks,calls={},{},[],[],{}
    def pc():
        return START+len(data)
    def block(v):
        marks.append(pc())
        data.extend(v)
    def emit(line):
        blocks=encode(line)
        if line not in LIVE:
            for v in blocks:
                block(v)
            return
        k,first=LIVE[line]
        raw=bytes.fromhex(m.f.palace.ACTORS[k])
        n=len(raw)
        shape=a.name_window.default_masks(line,a.batch.FONT,max(first+n,len(blocks)))
        if k==7:
            index=len(data)
            data.extend([0x4f,0x5c,k,0,0])
        for v in blocks[:first]:
            block(v)
        data.extend([0x4a,k])
        calls[pc()]=k
        table.extend(struct.pack('<HHH2s2s',pc()&65535,0xe820+len(masks),0xd56d+n,raw[:2],raw[-2:]))
        masks.extend(shape[64*first:64*(first+n)])
        for v in blocks[first+n:]:
            block(v)
        if k==7:
            data.extend([0x4e,0])
            branch=len(data)
            data[index+3:index+5]=bytes([branch-index-5])*2
            template=bytes(0xfe if c=='@' else 128+tuple(a.batch.FONT).index(c) for c in line.replace('Katarina','@'))
            for j in range((a.batch.width(line.replace('Katarina','WWWWWWWW'))+15)//16):
                block(bytes([0x50+j,0xff])+template)
            data[branch-1]=len(data)-branch
    slots=bytearray()
    for i,scene in enumerate((0x412,0x413)):
        begin=pc()
        cursor=NATIVE[i]
        for n,row in src.items():
            if row['scene']!=scene:
                continue
            data.extend(base[cursor:row['start']])
            starts[n]=pc()
            for j,lines in enumerate(PAGES[n]):
                for x,line in enumerate(lines):
                    if j or x:
                        data.append(0x24)
                    check(a.batch.width(line.replace('Katarina','WWWWWWWW'))<=(208 if n==62887 else 128),
                          'Too wide '+line)
                    emit(line)
                waits.append((n,j,pc()))
                data.append(0x2c)
            cursor=row['end']
        data.extend(base[cursor:NATIVE[i+1]])
        limits[scene]=(begin,pc())
        slots.extend(a.event_direct.SLOT.pack(begin&65535,0x53,pc()&65535))
        data.append(0)
    bits=bytearray(224)
    check(pc()<=END and len(table)==60 and len(masks)==1600 and len(marks)==len(set(marks)),'Rescue overflow')
    for pos in marks:
        i,j=divmod(pos-START,8)
        bits[i]|=1<<j
    edits=[(SLOT,bytes(slots)),(START,bytes(data)),(hook,bytes.fromhex('5c80e067')),
           (0x67a8e0,bytes(bits)),(0x67a50a,struct.pack('<HH',limits[0x413][1]&65535,limits[0x412][1]&65535)),
           (0x67e080,name_entry.assemble('oregano_escape')),(0x67e100,bytes(table)),(0x67e820,bytes(masks))]
    if base[0x67a206]==6:
        edits.append((0x67a206,b'\x0a'))
    else:
        check(0xd700<int.from_bytes(base[0x67a508:0x67a50a],'little')<=0xdf00,
              'Unexpected end of neighbouring bitmap')
    check(len(edits[5][1])<=128,'Rescue reader crosses name table')
    # Long opcode patterns in the Japanese data, and their surviving mirrors.
    hits={h.start()for h in re.finditer(rb'(?=[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](..[\x53\x67]))',base,re.S)
          if any(k<=int.from_bytes(h[1],'little')<k+len(blob)for k,blob in edits)}
    stock=r.rom_bytes()
    check(hits=={0x7b678,0xba718,0x181c96,0x18bf74,0x47b678,0x581c96,0x58bf74} and
          all(base[k-8:k+12]==(bytes.fromhex('fee737ffc15cffd0afffd053ffc1baffd03fb7fa')
              if k&0x3fffff==0x18bf74 else stock[(k&0x3fffff)-8:(k&0x3fffff)+12])for k in hits),
          'Unexpected long reference to rescue allocation')
    return dict(events=limits,waits=waits,starts=starts,marks=marks,calls=calls,edits=edits)


def apply(base,**kwargs):
    return yew.join(base,base,event(base,**kwargs)['edits'])


def worker(digest,args,case):
    """Only the name and key probes edit memory, at entry to event 412."""
    import ctypes
    from unittest.mock import patch
    lib=route.storm.s.t.k.road.a.library()
    core=route.core
    run=core.run
    def observed(*args,**kwargs):
        standard=core.button
        def press(frame,hero):
            tick=frame-1
            ptr=lib.retro_get_memory_data(2)
            if tick==11122:
                check(ctypes.string_at(ptr+0xd51b,2)==bytes.fromhex('1204') and
                      ctypes.string_at(ptr+0xf4bd,1)==b'\0','Wrong prison entry')
                if case.startswith('key'):
                    ctypes.memmove(ptr+0xf4bd,bytes([int(case[3])]),1)
            if case in CUSTOM and tick in (11122,11500):
                before=bytes.fromhex('8791a99650505050')
                after=name_entry.encode(case.ljust(8))
                src,dst=(before,after) if tick==11122 else (after,before)
                check(ctypes.string_at(ptr+0xf300,8)==src,'Wrong name')
                ctypes.memmove(ptr+0xf300,dst,8)
            if tick in (11122,11125,11400,11500,11820,11824):
                print(tick,ctypes.string_at(ptr+0xf4bd,1).hex(),ctypes.string_at(ptr+0xf300,8).hex(),file=log)
            return standard(frame,hero)
        with patch.object(core,'button',press):
            run(*args,**kwargs)
    with open('setup.tsv','w')as log,patch.object(core,'run',observed):
        route.worker(digest,args)


CUSTOM=('I','Li','WWWWWWWW')
FAST=(11158,11428,11458,11488,11518,11548,11578,11608,11668,11698,11728,11758,11788,11818)
JP=(11158,11428,11488,11518,11578,11638,11668,11728,11758,11788,11818)
LABELS=(62844,62864,62874,62887,62887,62887,62914,62932,62942,62949,62949)
CASES=('control','trial','slow',*CUSTOM,'key1-base','key1','key2-base','key2')


def plan(case):
    check(case in CASES,'Unknown rescue trial')
    keys=m.plan('normal')[0]
    if case.startswith('key'):
        return keys+[(11125,11600,255),(11209,11213,8),(11309,11313,8)],(11208,11308,11600)
    if case=='slow':
        later=tuple(range(11499,13000,120))
        return keys+[(11400,13100,255),*((t,t+4,8)for t in later)],(11158,*(t-1 for t in later),13100)
    return keys,(JP if case=='control' else FAST)+m.AFTER[2:]


def capture(folder,image,case):
    keys,shots=plan(case)
    root=folder/case
    if case.startswith('key') or case in CUSTOM:
        args=dict(edit='',restore=None,hero='katarina',points=sorted(shots),presses=keys,stop=max(shots))
        route.throne_hair._capture(root/'katarina',image,r.sha(image),json.dumps(args),case,
                                   module='tools.oregano_escape')
        (root/'katarina/schedule.json').write_text(json.dumps(args,indent=2)+'\n')
    else:
        route.capture(root,image,'katarina',points=shots,presses=keys,stop=max(shots))


def record(folder,base,trial,*,workers=2,cases=CASES):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(base)==trial,'Unexpected prison edits')
    def job(case):
        capture(folder,base if case=='control' or case.endswith('-base') else trial,case)
    with ThreadPoolExecutor(workers)as pool:
        list(pool.map(job,cases))


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])


def panels():
    """For each photo, include the lines retained by the other speaker."""
    q=[page for n,parts in PAGES.items()if n!=62972 for page in parts]
    upper=lambda rows:(96,39,rows)
    lower=lambda rows:(96,135,rows)
    wide=lambda rows:(16,23,rows)
    report=wide(q[4]+q[5])
    question=lower(q[8][-1:]+q[9])
    answer=upper(q[10][-1:]+q[11])
    return [(lower(q[0]),),(upper(q[1]),),(upper(q[1]),lower(q[2])),(wide(q[3]),),
            (wide(q[3]+q[4]),),(report,),(report,lower(q[6])),(lower(q[6]),upper(q[7])),
            (upper(q[7]),lower(q[8])),(upper(q[7]),question),(upper(q[7]+q[10]),question),
            (answer,question),(answer,lower(q[9]+q[12])),(answer,lower(q[12]+q[13]))]


def ink(folder,case):
    """Match every white pixel, including punctuation and retained text."""
    from PIL import Image
    blocks=[((96,135,rows),) for rows in PAGES[62972]] if case.startswith('key') else panels()
    name=case if case in CUSTOM else 'Katarina'
    count=gaps=0
    for t,boxes in zip(plan(case)[1],blocks):
        with Image.open(folder/case/'katarina'/f't{t}.png') as im:
            im=im.convert('RGB')
        check(im.size==(256,224),'Unexpected prison screen mode')
        actual={(i%256,i//256)for i,v in enumerate(im.getdata()) if v==(255,255,255)}
        expected=set()
        for x,y,lines in boxes:
            for j,text in enumerate(lines):
                line=text.replace('Katarina',name)
                shape,width=a.name_window.latin.compose(line,a.batch.FONT)
                expected.update((x+i,y+j*16+k)for i,k in shape)
                count+=1
                if text in LIVE and LIVE[text][1]>0:
                    actor=LIVE[text][0]
                    label=name if actor==7 else m.f.palace.NAMES[actor]
                    cut=a.batch.width(line.partition(label)[0].rstrip())
                    check(min(i for i,k in shape if i>=cut)-max(i for i,k in shape if i<cut)==6,
                          f'Unexpected spacing before {label}')
                    gaps+=1
        check(actual==expected,f'Unexpected ink {case} t{t} (missing {len(expected-actual)}, '
              f'extra {len(actual-expected)})')
    return count,gaps


def _read(folder,case,digest):
    rows=route.read(folder/case,'katarina',digest=digest)
    keys,shots=plan(case)
    home=folder/case/'katarina'
    spec=json.loads((home/'schedule.json').read_text())
    check(spec['stop']==max(shots) and spec['points']==sorted(shots) and not spec['edit']
          and spec['restore']is None and spec['presses']==[list(x)for x in keys],
          f'Wrong controls for {case}')
    default='8791a99650505050'
    edited=name_entry.encode(case.ljust(8)).hex()if case in CUSTOM else default
    check(all(row[10]==(edited if 11122<=t<11500 else default)for t,row in rows.items()if t>=11120),
          'Player slot or name restoration')
    if case in CUSTOM or case.startswith('key'):
        flag='0'+case[3] if case.startswith('key') else '00'
        times=(11122,11125,11400,11500,11820,11824)
        check((home/'setup.tsv').read_text().splitlines()==
              [f'{t} {flag} {rows[t][10]}'for t in times if t in rows],'Assisted input missing')
    return rows


def verify(folder,base,trial):
    info=event(base)
    check(apply(base)==trial and info['events']=={0x412:(START,0x53d396),0x413:(0x53d397,0x53d463)}
          and len(info['marks'])==202,'Unexpected prison layout')
    def image(case,t):
        return (folder/case/'katarina'/f't{t}.png').read_bytes()
    controls={}
    cases={}
    for case in CASES:
        key=case.startswith('key')
        native=case.endswith('-base') or case=='control'
        slow=case=='slow'
        adhoc=case in CUSTOM
        cart=base if native else trial
        rows=_read(folder,case,r.sha(cart))
        control=case[:4]+'-base' if key else 'control'
        if native:
            controls[case]=rows
        stamps=plan(case)[1]
        end=11122+int(case[3]) if key else 12944 if slow else 11824
        check(rows[11122][2:4]==(['FB0CE5','0E28']if native else ['53D000','D396']) and
              [t for t,x in rows.items() if x[1]=='412']==list(range(11122,end)) and
              all(x[7:9]==['7','560'] for t,x in rows.items()if 11122<=t<=end),'Wrong 412 entry')
        if key:
            stop='FB0E78' if native else '53D463'
            check(all(x[1]=='413' and x[15]==str(int(t<11497))for t,x in rows.items()if t>=end)
                  and rows[11497][2]==stop,'Key branch did not restore control')
        else:
            check(rows[end][1:3]==['B59','555200'],'Missing palace handoff')
            pc=int(rows[end-3][2],16)
            if native:
                pc-=0xc00000
            check(cart[pc:pc+7]==bytes.fromhex('4f2736b20f0b59'),'Changed gear recovery')
        if native:
            pauses=(0xfb0e40,0xfb0e5e)if key else (
                0xfb0d00,0xfb0d2f,0xfb0d54,0xfb0d5f,0xfb0d83,0xfb0db9,0xfb0dce,0xfb0df2,0xfb0e07,0xfb0e0f,0xfb0e20)
        else:
            pauses=tuple(p for n,j,p in info['waits']if key==(n==62972))
        check(tuple(int(rows[t][2],16)for t in stamps[:len(pauses)])==pauses,'Missed wait '+case)
        if not native:
            before=controls[control]
            if not slow:
                for t,row in rows.items():
                    original=before[t]
                    check(row[1]==original[1]and row[7:10]==original[7:10] and row[12:18]==original[12:18]
                          and (adhoc and 11122<=t<11500 or row[11]==original[11]),
                          f'Different party, event or position {case} at {t}')
                for t in (11600,)if key else m.AFTER[2:]:
                    check(image(control,t)==image(case,t),f'Different subsequent picture at {t}')
            else:
                check(rows[end][18]==before[11824][18],'Changed slow party')
        calls=[x for x in rows.values()if x[1]=='412' and x[2]=='7ED56D']
        if not native:
            slots=list(info['calls'].items())[int(adhoc):] if not key else []
            check(len(calls)==len(slots),'Different name count')
            for x,(p,k)in zip(calls,slots):
                raw=m.f.palace.ACTORS[k]
                check(int(x[5],16)==p and cart[p-2:p]==bytes([0x4a,k])and x[6].startswith(raw)
                      and int(x[3],16)==0xd56d+len(raw)//2,'Wrong live name')
        lines,gaps=(0,0)if native else ink(folder,case)
        cases[case]=dict(names=len(calls),ink=lines,gaps=gaps,waits=len(pauses),handoff=end)
    return dict(sha256=r.sha(trial),records=len(PAGES),marks=len(info['marks']),cases=cases,
                pictures=sum(len(plan(n)[1])for n in CASES))


def gallery(folder=ROOT/'paired',*,label='Oregano'):
    from html import escape
    from .fennel_preview import STYLE,pic
    def shot(case,t,caption):
        return pic(folder,folder/case/'katarina'/f't{t}.png',f'{caption} · t{t:,}')
    html=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · Katarina’s rescue</title><style>{STYLE}</style><main>
<small>LOANNE / PRIVATE STUDY · 412 + 413</small><h1>Katarina’s rescue</h1>
<p>Katarina waits in Monika’s room and is taken to a cell. The left column shows
the earlier Japanese dialogue, the right shows the Steam wording. Both recordings
start at power-on and use the same controller inputs. Click a picture to enlarge it.</p>
<nav><a href="#names">Typed names</a><a href="#key">Hidden key</a>
<a href="#return">After the rescue</a></nav>''']
    photos=[n for n,parts in PAGES.items() if n!=62972 for _ in parts]
    for n in PAGES:
        if n in (62932,62972):
            continue
        group=(62928,62932) if n==62928 else (n,)
        title=' and '.join(str(k)for k in group)
        text=' '.join(' '.join(part) for k in group for part in PAGES[k])
        html.append(f'<h2>Steam {title}</h2><p>{escape(text)}</p><section><div>')
        html.extend(shot('control',t,label)for k,t in zip(LABELS,JP)if k in group)
        html.append('</div><div>')
        html.extend(shot('trial',t,'English')for k,t in zip(photos,FAST)if k in group)
        html.append('</div></section>')
    html.append('''<h2 id="names">Lady Katarina</h2>
<p>The greeting keeps a five-pixel gap before the name. The three assisted tests
temporarily change the player’s name in memory. The comma moves with the last letter.</p><section>''')
    html.extend(shot(case,11428,'Default · Katarina'if case=='trial'else 'Assisted · '+case)
                for case in ('trial',*CUSTOM))
    html.append('''</section><h2 id="key">Hidden key · Steam 62972</h2>
<p>Both comparisons below are assisted. The test sets the key flag when event
412 starts. Both values select 413 and return control inside the cell. These
pictures do not show a player obtaining or hiding the key.</p>''')
    for flag in (1,2):
        html.append(f'<h3>A7 = {flag}</h3><section>')
        for suffix,title in (('-base',label),('','English')):
            html.append('<div>')
            html.extend(shot(f'key{flag}'+suffix,t,title+' · assisted')for t in (11208,11308,11600))
            html.append('</div>')
        html.append('</section>')
    html.append('''<h2 id="return">After the rescue</h2><p>On the ordinary route, the original
inventory command runs at the same time. The palace and gate pictures match.</p>''')
    for t in (14000,17605,18070):
        html.extend(('<section>',shot('control',t,label),shot('trial',t,'English'),'</section>'))
    html.append('</main></html>')
    (folder/'index.html').write_text(''.join(html))
