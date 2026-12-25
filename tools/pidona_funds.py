"""Isolated 884 English refusal on the private Pidona ticket build."""
from contextlib import closing
import json
import re
import sqlite3
from . import pidona_port as port, yew
from .remaster import check

r=port.r
ROOT=r.WORK/'pidona-funds'
SOURCE=port.ROOT/'paired/test.sfc'
SLOT=port.g.f.TABLE+5*0x884
START=0x531fd8
MARK=0x5403fb
TEXT="I don't have that much."
NATIVE=bytes.fromhex('20d2b8214477655265e743')
AREAS=((SLOT,SLOT+5),(START,START+40),(MARK,MARK+5))


def source():
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("SELECT line,label,ja_cells,en_cells FROM messages WHERE line IN (18441,41080) ORDER BY line").fetchall()
        reverse=port.a.sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
    check([(n,label) for n,label,_,_ in rows]==[(18441,'circs06'),(41080,'inncom3')]
          and json.loads(rows[0][3])==[TEXT] and json.loads(rows[0][2])==[json.loads(rows[1][2])[0]]
          and all(b''.join(reverse[ch] for ch in json.loads(ja)[0])==NATIVE[:-1]for _,_,ja,_ in rows),
          'Unexpected shared refusal')


def compile_event(base):
    check(r.sha(base)==port.SHA,'Expected Pidona')
    source()
    org=r.rom_bytes()
    check(base[0x3c427f:0x3c428a]==NATIVE and not any(base[SLOT:SLOT+5])
          and base[START:START+40]==base[0x131fd8:0x132000]==org[0x131fd8:0x132000]
          and not any(base[MARK:MARK+5]),'Occupied fare slot')
    check(not re.search(rb'[\x22\x5c\xaf\xbf\xcf\xdf\x8f\x9f][\xd8-\xff]\x1f\x53',base),
          'Possible long reference to refusal mirror')
    bits=port.p.x.markers(base)
    script=bytearray()
    marks=[]
    mask=bytearray(5)
    for block in port.a.cartridge.encode_blocks(TEXT,8,port.a.batch.FONT,limit=14):
        marks.append(START+len(script))
        i,j=divmod(len(script),8)
        mask[i]|=1<<j
        script.extend(block)
    script.extend(NATIVE[-1:])
    check(len(bits)==2488 and len(marks)==8 and len(script)==39,'Unexpected refusal size')
    return dict(events={0x884:(START,START+len(script))},script=bytes(script)+b'\0',
                marks=marks,bits=sorted(bits+marks),mask=bytes(mask))


def build(base):
    info=compile_event(base)
    entry=port.a.event_direct.SLOT.pack(START&65535,0x53,(START+39)&65535)
    return yew.join(base,base,[(START,info['script']),(MARK,info['mask']),(SLOT,entry)])


SHA='65425a1d9c9c177e62b58a87dd6cd6e315063e0f628c66a29bb97862eeb8aa42'
MATRIX=ROOT/'boundary'


def worker(digest,mode,checkpoint,short):
    import ctypes
    from unittest.mock import patch
    lib=port.a.library()
    payment=port.FARES[int(mode)]-int(short)
    original=port.keys
    def keys(tick,old,selection):
        if tick==25790:
            ptr=lib.retro_get_memory_data(2)+0xf31a
            check(ctypes.string_at(ptr,2)==bytes.fromhex('3408'),'Unexpected starting funds')
            ctypes.memmove(ptr,payment.to_bytes(2,'little'),2)
        if short=='1' and 25960<=tick<25963:
            return port.a.CORE.A
        return original(tick,old,selection)
    frames=[25270,25430,25785]+([25935,26120] if short=='1' else [26260,27800])
    with patch.object(port,'keys',keys),patch.object(port,'shots',lambda _:frames):
        port.worker(digest,mode,checkpoint)


def capture(root,image,slot,short,entry):
    check(slot in range(8) and short in (0,1),'Wrong ticket test')
    port.g.h._capture(root,image,r.sha(image),str(slot),str(entry.resolve()),str(short),
                      module='tools.pidona_funds')


def record(root=MATRIX):
    from concurrent.futures import ThreadPoolExecutor
    base=SOURCE.read_bytes()
    image=build(base)
    check(r.sha(image)==SHA,'Wrong trial')
    root.mkdir(parents=True)
    (root/'test.sfc').write_bytes(image)
    def side(key,rom):
        folder=root/key
        port.capture(folder/'cold',rom,'0')
        entry=folder/'cold/entry.bin'
        for slot in range(8):
            for short in (0,1):
                capture(folder/f'{slot}-{short}',rom,slot,short,entry)
    with ThreadPoolExecutor(3)as pool:
        jobs=[pool.submit(side,'base',base),pool.submit(side,'trial',image),pool.submit(port.p.probes,root,image)]
        for job in jobs:
            job.result()


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])


def read(path,sha,i,short):
    end=26120 if short else 27800
    frames=[25270,25430,25785]+([25935,26120] if short else [26260,27800])
    captures={str(t-port.ENTRY):'t'+str(t)for t in frames}
    report=json.loads((path/'core.json').read_text())
    check((path/'sha256.txt').read_text().strip()==sha and report['core']=='Snes9x' and
          report['captures']==captures and report['route']=='field-katarina' and
          report['frames']==end-port.ENTRY,'Wrong fare recording')
    rows=[s.split()for s in (path/'field.tsv').read_text().splitlines()]
    def button(t):
        return port.a.CORE.A if short and 25960<=t<25963 else port.keys(t,port.a.CORE.button,str(i))
    check(len(rows)==end-port.ENTRY and all(len(row)==15 and int(row[0])==t and row[14]==str(button(t+1))
          for t,row in enumerate(rows,port.ENTRY)),'Changed ticket input')
    amount=port.FARES[i]-short
    for tick,balance in ((25201,2100),(25800,amount),(25935,amount if short else 0),(end,amount if short else 0)):
        data=(path/f'w{tick}.bin').read_bytes()
        departed=not short and i==0 and tick==end
        check(len(data)==131072 and r.sha(data)==rows[tick-1-port.ENTRY][12]
              and int.from_bytes(data[0xf31a:0xf31c],'little')==balance
              and data[0xf319]==(1 if departed else 2)
              and data[0xf080:0xf082]==(bytes(2) if departed else bytes.fromhex('2512')),
              'Changed fare, refund or party')
    check(data[0xf30e]==(0 if short else port.SLOTS[i]),'Wrong saved destination')
    expected=(25965,'004',600,296)if short else (port.ROUTES[i][5],port.ROUTES[i][4],*port.ROUTES[i][6:])
    stop,area,x,y=expected
    check(rows[-1][2:5]==[area,str(x),str(y)] and
          all(row[7]==str(int(int(row[0])<stop))for row in rows[25276-port.ENTRY:]),'Changed arrival')
    return rows


def pair(root,i,short,marks):
    from . import grant_check,latin
    a,b=(root/side/f'{i}-{short}'for side in ('base','trial'))
    left,right=read(a,port.SHA,i,short),read(b,SHA,i,short)
    start=25834-3*i
    if short:
        check(left[:start-port.ENTRY]==right[:start-port.ENTRY] and
              all(x[:5]+x[7:12]+x[13:]==y[:5]+y[7:12]+y[13:]for x,y in zip(left,right)),
              'Changed flags, RNG or refusal timing')
        ticks=right[start-port.ENTRY:]
        check([int(row[5],16) for row in ticks[:10]]==marks[:1]*2+marks
              and all(row[1]=='884'and row[6]=='1FFF'for row in ticks)
              and all(row[5]=='531FFE'for row in ticks[10:]) and
              left[25935-port.ENTRY][5]=='FC4289','Unexpected refusal dispatch')
        ink={(p%256,p//256)for p,v in enumerate(grant_check.foreground(b/'t25935.png'))if v}
        check(ink=={(64+x,143+y)for x,y in latin.compose(TEXT,port.a.batch.FONT)[0]},'Broken refusal')
    else:
        check(left==right and all(row[1]!='884'for row in right),'Changed paid trip')
    for name in json.loads((a/'core.json').read_text())['captures'].values():
        if short and name=='t25935':
            continue
        check((a/(name+'.png')).read_bytes()==(b/(name+'.png')).read_bytes(),'Unexpected picture '+name)
    return dict(frames=len(right),map=right[-1][2],party=1 if not short and i==0 else 2,
                final=port.FARES[i]-1 if short else 0)


def verify(root=MATRIX):
    from unittest.mock import patch
    base=SOURCE.read_bytes()
    image=build(base)
    check(r.sha(image)==SHA and (root/'test.sfc').read_bytes()==image,'Wrong 884 image')
    info=compile_event(base)
    with patch.object(port.p,'compile_event',return_value=info):
        probes=port.p.verify_probes(root,base,image)
    control=port.ROOT/'paired/edit/0'
    original=port.read(control,port.SHA,'0')
    for side,digest in (('base',port.SHA),('trial',SHA)):
        folder=root/side/'cold'
        check(port.read(folder,digest,'0')==original and
              r.sha((folder/'entry.bin').read_bytes())==port.CHECKPOINT,'Changed controller trip')
        for name in control.glob('*.png'):
            check(name.read_bytes()==(folder/name.name).read_bytes(),'Changed power-on capture')
    routes={name:{key:pair(root,i,j,info['marks'])for j,key in enumerate(('paid','short'))}
            for i,name in enumerate(port.DEST)}
    return dict(sha256=SHA,parent=port.SHA,routing=probes,routes=routes,
                frames=len(original)+sum(row[key]['frames']for row in routes.values()for key in row))


def gallery(root=MATRIX):
    result=verify(root)
    parts=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Pidona · One aurum short</title><style>body{background:#132830;color:#fff4df;max-width:1060px;margin:auto;padding:4%;font:17px/1.5 system-ui}
h1,h2{font:normal 2.1em Georgia}h1{font-size:clamp(2em,6vw,4em);margin:.25em auto}small,a,figcaption{color:#94ddca}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:1em}
figure{margin:0}img{image-rendering:pixelated;width:100%}table{width:100%;border-collapse:collapse}
td,th{padding:.6em;text-align:right;border-bottom:1px solid #537172}td:first-child,th:first-child{text-align:left}
p{max-width:74ch}details{margin:1em auto}summary{cursor:pointer}</style>
<main><small>PIDONA / SEPARATE TRIAL / SNES9X</small><h1>One aurum short</h1>
<p>Katarina wants a ticket to Ryblov. It costs 100 aurums. With only 99, she stays in Pidona with Souffle and keeps all her money. The same button dismisses both replies.</p>
<section><figure><figcaption>Before · Original refusal</figcaption><img alt="Japanese refusal" src="base/0-1/t25935.png"></figure>
<figure><figcaption>After · Steam 18441</figcaption><img alt="I don't have that much." src="trial/0-1/t25935.png"></figure></section>
<p>The SFC shares this line with inns. Steam uses a different wallet or purse reply for the inn. This experiment uses the short line while we check the other callers.</p>
<h2>The fare boundary</h2><p>The test sets the balance just before buying. The game accepts every exact payment, leaving zero. At one aurum short it refuses every sale and keeps both characters. Choose a destination to see the actual arrival.</p>
<table><tr><th>Destination</th><th>Refused at</th><th>Paid</th><th>Party on arrival</th></tr>''']
    for i,name in enumerate(port.DEST):
        row=result['routes'][name]
        parts.append(f'<tr><td><a href="trial/{i}-0/t27800.png">{name}</a></td><td><a href="trial/{i}-1/t25935.png">{row["short"]["final"]}</a></td><td>{port.FARES[i]}</td><td>{row["paid"]["party"]}</td></tr>')
    parts.append('''</table><h2>Exactly 100 aurums</h2><section>
<figure><figcaption>Ryblov · After the purchase</figcaption><img src="trial/0-0/t27800.png" alt="Ryblov dock"></figure>
<figure><figcaption>Pidona · After the refusal</figcaption><img src="trial/0-1/t26120.png" alt="Pidona dock"></figure></section>
<p>Ryblov alone makes Tatyana leave. The unassisted run from power on reaches the same destination with 2,000 aurums left from the original 2,100.</p>
<a href="../../pidona-port/paired/index.html">Full voyages</a> · <a href="results.json">Measurements</a></main></html>''')
    (root/'index.html').write_text(''.join(parts))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
