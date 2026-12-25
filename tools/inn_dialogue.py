"""Keep the inn reply separate from the identical Japanese fare refusal."""
from . import myules_inn as m
from .remaster import check

r,port=m.r,m.fare.port
ROOT=m.ROOT.parent/'dialogue'
SOURCE=m.fare.MATRIX/'test.sfc'
START=0x532280
SLOT=port.g.f.TABLE+0x882*5
MARK=0x540450


def compile_event(base,layout="wide"):
    import re
    source()
    check(not re.search(rb'[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f](?:[\x80-\xff]\x22|.\x23)\x53',base,re.S),
          'Unexpected reference into inn space')
    check(r.sha(base)==m.fare.SHA,'Expected shared fare trial')
    old=base[0x3c4219:0x3c4261]
    check(r.sha(old)=='ff3f830b43705f059b254094697888e25d494988529867b633af349256126ec3'
          and base[START:0x532400]==base[0x132280:0x132400]==r.rom_bytes()[0x132280:0x132400]
          and r.sha(base[START:0x532400])=='09bd2e736c500389eeb0af7213dfa4a5183208bf8bcd4aefbb6ff6ba6bf0e971'
          and not any(base[MARK:MARK+48]) and not any(base[SLOT:SLOT+5]),'Occupied inn area')
    check(layout in ('wide','original'),'Invalid inn layout')
    marks=[]
    script=bytearray()
    def native(lo,hi):
        script.extend(base[0x3c0000+lo:0x3c0000+hi])
    def say(text):
        n=(port.a.batch.width(text)+15)//16
        for block in port.a.cartridge.encode_blocks(text,n,port.a.batch.FONT,limit=14):
            marks.append(START+len(script))
            script.extend(block)
    say("Welcome!")
    script.append(0x24)
    say('Can I offer you a room?')
    native(0x422c,0x422e)
    say("Guests:")
    if layout=="wide":
        script.extend(bytes.fromhex('20002000'))
    native(0x422e,0x4232)
    script.append(0x24)
    say("Aurums:")
    native(0x4239,0x423c)
    native(0x4247,0x424d)
    script.extend(bytes.fromhex("4c4e004e00"))
    branch=len(script)-3
    script.extend(bytes.fromhex('33a9474e00'))
    shift=len(script)-1
    say("My wallet doesn't")
    script.append(0x24)
    say("seem to agree.")
    skip=len(script)
    script.extend(b'\x4e\0')
    script[shift]=len(script)-shift-1
    say("My purse doesn't")
    script.append(0x24)
    say("seem to agree.")
    script[skip+1]=len(script)-skip-2
    script.append(0x43)
    script[branch]=len(script)-branch-1
    native(0x4252,0x4254)
    say("Stay.")
    script.extend(b'\x24\x26')
    say("Leave.")
    native(0x425e,0x4261)
    check(len(script)<384,'Inn overflow')
    return dict(script=script,marks=marks,events={0x882:(START,START+len(script))},
                bits=sorted(port.p.x.markers(base)+marks))


def build(base,layout='wide'):
    info=compile_event(base,layout)
    table=port.a.event_direct.SLOT.pack(START&65535,0x53,info['events'][0x882][1]&65535)
    mask=bytearray(48)
    for pc in info['marks']:
        i,bit=divmod(pc-START,8)
        mask[i]|=1<<bit
    return m.fare.yew.join(base,base,[(START,info['script']+b'\0'),(MARK,mask),(SLOT,table)])


def preview(path,layout='wide'):
    from concurrent.futures import ThreadPoolExecutor
    image=build(SOURCE.read_bytes(),layout)
    path.mkdir(parents=True)
    (path/'test.sfc').write_bytes(image)
    entry=m.ROOT/'trial/cold/entry.bin'
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(m.pub.h._capture,path/k,image,r.sha(image),k,str(entry),module='tools.myules_inn')for k in ('0','1')]
        for job in jobs:
            job.result()


VERSIONS={'original':'cefb5d4e5ed29b106134caa0efccf57d31835cee3f05b53045f5ffc97467dca9',
          'wide':'2df127217d82a33131d734c82c29c78afa27d87bdab2af6ed0ee7534c7e75250'}
MODES=('cold','0','1','male','leave','cancel')
EVIDENCE=ROOT/'paired'


def record(root=EVIDENCE):
    from concurrent.futures import ThreadPoolExecutor
    base=SOURCE.read_bytes()
    def side(layout,image):
        folder=root/layout
        folder.mkdir(parents=True)
        (folder/'test.sfc').write_bytes(image)
        for mode in MODES:
            args=[] if mode=='cold'else[str((folder/'cold/entry.bin').resolve())]
            m.pub.h._capture(folder/mode,image,r.sha(image),mode,*args,module='tools.myules_inn')
        if layout!='base':
            port.p.probes(folder,image)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(side,'base',base),*(pool.submit(side,k,build(base,k))for k in VERSIONS)]
        for job in jobs:
            job.result()


def source():
    from contextlib import closing
    import sqlite3,json
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute('SELECT line,label,ja_cells,en_cells FROM messages WHERE line IN (41002,41022,41024,41080) ORDER BY line').fetchall()
    check([(n,label)for n,label,_,_ in rows]==[(41002,'inncom1'),(41022,'__0495'),(41024,'__0495'),
                                              (41080,'inncom3')],'Wrong inn sources')
    en=[json.loads(e)for _,_,_,e in rows]
    check(en==[["Welcome!", "*newline", "Can I offer you a room?", "*pause", "*newline",
               "Guests: ", "*putNumber $00", "*newline", "Aurums: ", "*putNumber $12", "", "", "", ""],
               ["Stay.", "*newline"],["Leave."],["*male","My wallet doesn't seem to agree.","*pause",
               "*endmale","*female","My purse doesn't seem to agree.","*pause","*endfemale",""]],
          'Changed Steam wording')
    return [n for n,_,_,_ in rows]


def lettering(folder,layout,mode):
    from . import latin
    def row(text,y,red=False):
        return {(96+x,y+v):red for x,v in latin.compose(text,port.a.batch.FONT)[0]}
    question="Can I offer you a room?"
    check(port.fare_ink(folder/'t19840.png')=={**row("Welcome!",23),**row(question,39)},'Broken greeting')
    ink={**row(question,23),**row('Guests:',39),**row('Aurums:',55)}
    for x,y in ((175 if layout=='wide'else 147,39),(175,55)):
        ink.update({(x+i,y+v):False for i in (2,3)for v in range(4,14)})
        ink[x,y+5]=ink[x+1,y+5]=False
    if mode in ('0','male'):
        ink.update(row("My wallet doesn't" if mode=='male'else "My purse doesn't",135))
        ink.update(row("seem to agree.",151))
    else:
        ink.update(row("Stay.",135,mode!='leave'))
        ink.update(row("Leave.",151,mode=='leave'))
    check(port.fare_ink(folder/'t20030.png')==ink,'Changed price, option, cursor or speaker')
    return len(ink)


def read(folder,digest,mode):
    import json
    start=0 if mode=='cold' else m.ENTRY
    stay=mode in ('cold','1')
    end=20720 if stay else 20330
    meta=json.loads((folder/'core.json').read_text())
    check((folder/'sha256.txt').read_text().strip()==digest and meta['core']=='Snes9x'
          and meta['frames']==end-start and meta['route']=='field-katarina'
          and meta['captures']=={str(n-start):f't{n}'for n in (m.SHOTS if stay else (19840,20030,20330))},
          'Wrong inn input')
    rows=[line.split()for line in (folder/'field.tsv').read_text().splitlines()]
    check(len(rows)==end-start and all(len(v)==15 and int(v[0])==i for i,v in enumerate(rows,start)),
          'Incomplete inn recording')
    balance=0 if mode in ('0','male')else 1 if mode=='1' else 2100
    for tick in (19730,19913,20031,20330,20720):
        if tick>end:
            break
        data=(folder/f'w{tick}.bin').read_bytes()
        check(len(data)==131072 and r.sha(data)==rows[tick-1-start][12] and data[0xf000]==7
              and data[0xf319]==1 and data[0xf4be]==(0 if mode=='male'and tick==19913 else 6)
              and int.from_bytes(data[0xf31a:0xf31c],'little')==balance,'Unexpected balance or actor')
    finish=20679 if stay else 20059
    check(all(v[7]==str(int(int(v[0])<finish))for v in rows[19731-start:])
          and rows[-1][2:5]==['062','216','296' if stay else '288'] and
          any(v[2]=='065'for v in rows[19731-start:])==stay,'Wrong inn outcome')
    return rows


def verify(root=EVIDENCE):
    from unittest.mock import patch
    result=dict(lines=source(),layouts={})
    base=SOURCE.read_bytes()
    check((root/'base/test.sfc').read_bytes()==base,'Wrong comparison')
    refs={mode:read(root/'base'/mode,m.fare.SHA,mode)for mode in MODES}
    for layout,digest in VERSIONS.items():
        folder=root/layout
        image=build(base,layout)
        check(r.sha(image)==digest and image==(folder/'test.sfc').read_bytes(),'Wrong inn build')
        info=compile_event(base,layout)
        with patch.object(port.p,'compile_event',return_value=info):
            probes=port.p.verify_probes(folder,base,image)
        cases={}
        for mode in MODES:
            a,b=root/'base'/mode,folder/mode
            old=refs[mode]
            rows=read(b,digest,mode)
            check(all(u[0]==v[0]and u[2:5]==v[2:5] and u[7]==v[7]and u[10:12]==v[10:12]
                      and u[13:]==v[13:]for u,v in zip(old,rows)),'Changed room state')
            start=int(rows[0][0])
            check(rows[:19743-start]==old[:19743-start],'Changed approach')
            for u,v in zip(old[19743-start:],rows[19743-start:]):
                check(u[1]==v[1] or (mode in ('male','0') and u[1]=='884'and v[1]=='882'
                      and int(u[0])>=19895),'Unexpected event override')
            fields=[(v[6],v[9][:4 if v[6]=='D56F'else 12])for v in rows[19743-start:]if v[5]=='7ED56D']
            check(fields[:2]==[('D56F','2301'),('D573','200020002301')],'Wrong live values')
            last='t20720.png' if mode in ('cold','1')else 't20330.png'
            if mode in ('male','0'):
                from PIL import Image
                old_picture,after,enter=(Image.open(path).convert('RGB')for path in
                     (a/last,b/last,root/'base/cold/t19728.png'))
                # Both wall torches are in the earlier animation phase.
                for box in ((76,23,84,30),(156,39,164,46)):
                    old_picture.paste(enter.crop(box),box)
                check(old_picture.tobytes()==after.tobytes(),'Unexpected exit or torch animation')
            else:
                check((a/last).read_bytes()==(b/last).read_bytes(),'Changed inn exit')
            cases[mode]=dict(frames=len(rows),ink=lettering(b,layout,mode))
        result['layouts'][layout]=dict(sha256=digest,routing=probes,cases=cases)
    return result


def write(root=EVIDENCE):
    import json
    v=verify(root)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Traveling Myules · The inn</title>
<style>body{background:#13292c;color:#fff2dc;max-width:1090px;margin:auto;padding:3%;font:17px/1.5 system-ui}
small,figcaption,a{color:#8ae2c9}h1,h2{font:normal 2em Georgia}h1{font-size:clamp(2.5em,5vw,4em);margin:.3em auto}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:1em}
figure{margin:0}img{image-rendering:pixelated;width:100%}p{max-width:74ch}figcaption{margin:.4em auto}</style>
<main><small>TRAVELING MYULES / PRIVATE TRIAL</small><h1>A room for one</h1>
<p>Katarina asks for a room. The original game quotes one aurum. She has full health, so the game requires the money up front and leaves it in her wallet after she sleeps. Both versions of the game do this.</p>
<p><a href="../spacing.html">Compare the two positions for the guest count</a> · <a href="results.json">Verification</a></p>''']
    def panel(mode,frame,label):
        path=f'{mode}/t{frame}.png'
        check((root/path).is_file(),'Missing inn capture')
        return f'<figure><figcaption>{label}</figcaption><a href="{path}"><img loading="lazy" src="{path}" alt="{label}"></a></figure>'
    for heading,mode,tick in [('Welcome','cold',19840),('Stay','cold',20030),('Leave','leave',20030),
                              ('No money','0',20030),('Male speaker test','male',20030)]:
        page.append('<h2>'+heading+'</h2><section>')
        if mode in ('0','male'):
            page.append(panel('base/'+mode,tick,'Earlier trial · shared reply'))
        else:
            page.append(panel('base/'+mode,tick,'Japanese'))
        page.append(panel('wide/'+mode,tick,'English · B, aligned units')+'</section>')
    page.append('''<p>The original Japanese inn and ferry share a refusal. Steam gives the inn two replies. The male test temporarily selects Julian’s dialogue with Katarina still on screen. Both zero-money tests adjust the balance before the conversation.</p>
<h2>Back at the counter</h2><section>''')
    page.append(panel('wide/cold',20720,'After sleeping · full controller run')+
                panel('wide/0',20330,'After the refusal · assisted'))
    page.append('''</section><p>Both room choices return on the original frames. After the refusal, the two wall torches show a different phase of the original flame animation. The rest of the screen matches.</p>
<p><a href="../../../pidona-funds/boundary/index.html">See the ferry refusal</a></p></main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(v,indent=2)+'\n')
    return v
