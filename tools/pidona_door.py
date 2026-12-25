"""Find the inn's locked door after earning the third stage of the jewel quest."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch
from . import pidona_stay as path
from .remaster import check

q,n,r=path.q,path.n,path.r
ROOT=r.WORK/'pidona-door/search'
ENTRY=35900


APPROACH='5=l95,102=u110,215=r90,310=u75'
ADVANCE=(480,700,920,1140,1510,1730,1950)
ROUTE=APPROACH+''.join(f',{t}=a3' for t in ADVANCE)
PICTURES=tuple(t-20 for t in ADVANCE)+(2280,2520,)


def worker(digest,mode,checkpoint):
    lib=q.a.library()
    def save():
        state=ctypes.create_string_buffer(lib.retro_serialize_size())
        check(lib.retro_serialize(state,len(state)),'Cannot save the upstairs position')
        Path('room.bin').write_bytes(state.raw)
    if mode=='entry':
        with patch.object(path,'EXTRA',(*path.EXTRA,ENTRY+2)):
            path.worker(digest,checkpoint,lambda tick:save() if tick==ENTRY+1 else None)
        return
    raw=Path(checkpoint).read_bytes()
    presses=[]
    for pair in mode.split(','):
        t,word=pair.split('=')
        presses.append((int(t),int(word[1:]),q.street.port.ferry.PAD[word[0]]))
    def move(t,old):
        if t==1:
            check(lib.retro_unserialize(raw,len(raw)),'Wrong room save')
        if t%60==0:
            Path(f'w{t}.bin').write_bytes(ctypes.string_at(lib.retro_get_memory_data(2),0x20000))
        return next((button for start,size,button in presses if start<=t<start+size),None)
    end=max(t+length for t,length,_ in presses)+142
    shots=PICTURES if mode==ROUTE else (end,)
    with patch.object(q.p,'keys',move),patch.object(q.p,'KATARINA',{t:f't{t}' for t in shots}):
        q.p.cold(digest)


def capture(label,mode,root=ROOT):
    checkpoint=n.ROOT/'clue/edit/cold/entry.bin' if mode=='entry' else root/'entry/room.bin'
    q.g.h._capture(root/label,n.read(),n.SHA,mode,str(checkpoint.resolve()),module='tools.pidona_door')


if __name__=='__main__':
    worker(*sys.argv[1:])


LINES=(65575,65586,65600,65624)
GATE=("What in the...?", "The door won't budge.")
QUESTION=("Who sent you to find Lady Muse?", "Was it Ludwig?")
THREAT=("If you aren't straight with me,", "I'll spill your guts here and now.")
REPLY=("I came here from Loanne.","I've nothing to do with what occurred in","Messina.")
APOLOGY="My sincerest apologies,"
DUTY=("We serve the House of Claudius,","and it is our sworn duty to defend","Lady Muse from any potential harm.")
HIDE=("Milady lives in secret in","Pidona's Old Town.")


def source():
    from contextlib import closing
    import sqlite3,json
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rev=q.a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')})
        rev.update({'直':bytes.fromhex('21d2'),'暮':bytes.fromhex('23ab'),'*member $00':bytes.fromhex('3900')})
        rows=db.execute('SELECT line,ja_cells,en_cells FROM messages WHERE line BETWEEN 65575 AND 65640 ORDER BY line').fetchall()
    expected=[[GATE[0],'*newline',GATE[1],'*pause'],
              [' '.join(QUESTION),'*pause','*newline',' '.join(THREAT),'*pause'],
              [REPLY[0],'*newline',' '.join(REPLY[1:]),'*pause'],
              [APOLOGY,'*newline','*member $00','.','*pause','*newline',' '.join(DUTY),'*pause',' '+' '.join(HIDE),'*pause']]
    check(tuple(row[0] for row in rows)==LINES and [[t for t in json.loads(en) if t] for _,_,en in rows]==expected,
          'Wrong Steam door scene')
    raw=[b''.join(q.a.sfc.control(s) or rev[s] for s in q.a.sfc.symbols(json.loads(j))) for _,j,_ in rows]
    # The stock window wraps after 14 characters and does not encode the two redundant newlines.
    raw[1]=raw[1].replace(bytes.fromhex('78 eb 24 aa'),bytes.fromhex('78 eb aa'))
    raw[3]=raw[3].replace(bytes.fromhex('c5 5d 24 2c'),bytes.fromhex('c5 5d 2c'))
    rom=r.rom_bytes()
    _,_,lo,hi=tuple(q.a.sfc.event_ranges(rom))[0x531]
    check((lo,hi)==(0x3b67a5,0x3b68d1) and all(rom[lo:hi].count(block)==1 for block in raw),
          'Changed Japanese door scene')
    old=n.read()
    check(old[0x4119f5:0x4119fa]==bytes.fromhex('9876446f78') and
          r.sha(old[0x447698:0x44786f])=='a0b40d9b988ed673687ac89ae118f9c42eb3220967564a83dc021a66c92ff9a4' and
          [old[0x447698:0x44786f].count(block) for block in raw]==[0,1,0,1],
          'Different partial translation')
    return raw


def verify(root=ROOT):
    source()
    prior=root/'entry'
    d=root/'base'
    check((prior/'sha256.txt').read_text()==(d/'sha256.txt').read_text()==n.SHA and
          (prior/'field.tsv').read_bytes().startswith((n.ROOT/'through/edit/field.tsv').read_bytes()) and
          r.sha((prior/'room.bin').read_bytes())=='e2aba569f889e43d39fc8f0892b4a2c59ad6568af2186821fea86722c557dc42',
          'Changed approach to the locked door')
    rows=[row.split() for row in (d/'field.tsv').read_text().splitlines()]
    check(len(rows)==2520 and all(int(v[0])==i and int(v[7])==int(288<=i<2114) for i,v in enumerate(rows))
          and rows[-1][1:5]==['531','000','216','168'],'Unexpected inn outcome')
    for tick in range(60,2521,60):
        mem=(d/f'w{tick}.bin').read_bytes()
        check(len(mem)==131072 and r.sha(mem)==rows[tick-1][12] and mem[0xf4c5]==(67 if tick<=1920 else 68)
              and int.from_bytes(mem[0xf31a:0xf31c],'little')==1600,'Progress or wallet changed')
    waits=[]
    for stop,pc in zip(ADVANCE,('4476FF','44772A','447746','4477D7','44781B','447846','447869')):
        times=[int(v[0]) for v in rows if v[5]==pc]
        check(times==list(range(min(times),stop+1)) and len(times)>150,'Unexpected door pause')
        waits.append([min(times),stop])
    check([v[5] for v in rows if v[5].startswith('7E')]==[f'{i:06X}' for i in range(0x7ed56d,0x7ed572)]
          and all(v[9][:8]==v[13][:8]=='8791a996' for v in rows[1281:1286]),'Lost live party name')
    return dict(sha256=n.SHA,lines=LINES,waits=waits,release=2114,flag=4,frames=len(rows))


def gallery(root=ROOT):
    import json
    v=verify(root)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The locked door · Pidona</title><style>
body{background:#142934;color:#fff3d7;font:17px/1.5 system-ui;max-width:1100px;margin:auto;padding:4%}
figure{margin:0}a,figcaption,small{color:#99dfd0}h1{font:normal 3em Georgia}p{max-width:78ch}
section{display:grid;gap:1em;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr))}img{width:100%;image-rendering:pixelated}</style>
<main><small>NUTMEG / ORIGINAL CARTRIDGE RECORDING</small><h1>The locked door</h1>
<p>After the jewel purchase and free stay, take the stairs from the left side of the table. This recording uses Katarina with Thomas’s prerequisite supplied earlier. Of four Steam records in script 531, two already have English. The others cover the threat and the apology.</p><section>''']
    for tick,caption in zip(PICTURES,('65575 · The door sticks','65586 · The question','65586 · The threat',
            '65600 · The answer','65624 · Apology with the player’s name','65624 · Protecting Lady Muse',
            '65624 · Pidona’s Old Town','After the transfer','Control restored outside')):
        path='base/t'+str(tick)+'.png'
        check((root/path).is_file(),'Missing door view')
        page.append(f'<figure><figcaption>{caption}</figcaption><a href="{path}"><img src="{path}" alt="{caption}"></a></figure>')
    page.append('''</section><p>The game advances the Pidona quest from stage three to four. All seven pauses use the A button. The party keeps 1,600 aurums.</p>
<a href="results.json">Timing checks</a></main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(v,indent=2)+'\n')
