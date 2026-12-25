"""F03 objective evidence and isolated display-only trial."""
from . import dogwood, creation_cedar, name_entry, shop_prompts, sycamore_events as journal, yew
from .remaster import check
import sqlite3

r=journal.r
ROOT=r.WORK/'dogwood-journal'
PARENT=dogwood.ROOT/'test.sfc'
TABLE=0x3d4c40
HOOK=0x57c6e
LABEL="Baron Godwin's Coup"


def connection():
    return sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)


def lettering():
    data=bytearray(640)
    data[::2]=shop_prompts.cell_data(LABEL,10,1)
    return bytes(data)


def edits(base):
    from contextlib import closing
    check(r.sha(base)==dogwood.SHA,'Expected Dogwood')
    with closing(connection()) as db:
        check(db.execute("SELECT ja,en FROM strings WHERE category='log_titles' AND id=12").fetchone()==
              ('ゴドウィン男爵反乱の報',LABEL),'Unexpected source title')
    check(base[0x5de000:0x5de380]==base[0x1de000:0x1de380],'Occupied mirror')
    check(base[HOOK:HOOK+7].hex()=='a9fd8577202dde' and base[0x52e7f]==0x6b,'Changed journal reader')
    check(base[TABLE:TABLE+26]==bytes.fromhex('cfd984b0ae2116216669227d21cd')+b'P'*12,
          'Changed first objective')
    code=name_entry.assemble('dogwood_journal')
    check(len(code)<256,'Overlapping journal trial')
    return [(HOOK,bytes.fromhex('2200e05deaeaea')),(0x5de000,code),(0x5de100,lettering())]


def apply(base):
    result=yew.join(base,base,edits(base))
    check(r.sha(result)==TRIAL,'Unexpected journal trial')
    return result


TRIAL='c99be607a87a128bbc856a899a4c7b7afe8f10f848e0b060993ca633557e2c99'
# Local visual readings of the four cells absent from the shared glyph list.
READINGS={'227D':('反',8460,1),'22A0':('叩',8460,6),
          '2362':('億',8940,12),'23B5':('青',9240,18)}
# Editorial explanations, not text to inject. A related title may describe a
# different step, actor or outcome. The slot index is the native record ID.
REVIEW=(
    ('Baron Godwin’s rebellion',(12,),'Strong subject match. The Steam Japanese title adds news of the coup.'),
    ('Go to the marquis’s encampment',(9,),'Same trip. Steam English omits the destination.'),
    ('Go to Count Leonid',(15,),'Same trip. Steam English omits Leonid’s name and the vampire reference.'),
    ('Look for Masquerade',(578,),'The Steam title announces success. The SFC still asks the player to search.'),
    ('Fight Baron Godwin',(12,39),'The decisive battle is a separate objective from the initial rebellion.'),
    ('Find Gon in the Archfiend Palace',(302,),'Steam identifies Gon without giving the location.'),
    ('Defeat the monster in the Sacrificial Cave',(),'Keep both the monster and the location.'),
    ('Strike the lair of Bune',(193,213),'The target is the lair. A victory title is premature.'),
    ('Find the entrance beneath Vanguard',(453,454),'One candidate is a hint and another announces the discovery.'),
    ('Find the orichalcum dolphin statue',(455,456,522),'The first two omit the material. The last announces success.'),
    ('Gather Genbu mages',(458,485),'458 describes the search. 485 describes deployment.'),
    ('Talk with the Nefteans',(616,621),'Visiting their home and coexistence are separate steps.'),
    ('Rescue Muse from the Dream Eater',(305,307),'Neither candidate identifies the rescue target.'),
    ('Pursue Maximus',(294,295,310,575),'Multiple destinations are possible. Do not reveal one prematurely.'),
    ('Reach 100 million aurums through trading',(440,),'Keep the financial target.'),
    ('Defeat Dophore through trade',(441,442),'441 is an instruction. 442 already claims victory.'),
    ('Defeat the Abyss League through trade',(443,444),'443 identifies the next opponent. 444 claims victory.'),
    ('Find the abducted Monika',(55,153),'The identity of the abductor is a later revelation.'),
    ('Escort Monika to marry the duke’s son',(),'Keep the escort role distinct from Monika’s own objective.'),
    ('Marry the son of the Duke of Zweig',(),'The adjacent escort objective has a different subject.'),
    *((f'{n} Abyss Gate'+('s' if n>1 else '')+' left',(342,602),'The count distinguishes four separate objectives.') for n in (4,3,2,1)),
    ('Defeat the monster at Arctic Lake',(331,332),'Steam places 18 says Arctic Lake. Log 332 says Ice Lake and announces completion.'),
    ('Retrieve the Holy Grail from Castle Leonid',(224,260),'The quest title omits the castle. The other title is a clue.'),
    ('Strike the Zelnam Haunt',(625,),'The log title describes the source of the aura.'),
    ('Destroy the dragon machine',(625,),'The original text includes an extended name. Verify the term separately.'),
    ('Go to the eastern gate',(645,655),'Neither title gives the eastern destination.'),
    ('Final battle',(666,),'The generic label omits the name of the enemy.'),
    *((f'Follow the {color} butterfly to the Fire Fortress',(535,),'The butterfly color distinguishes six different directions.')
      for color in ('blue','purple','green','red','white','yellow'))
)


def audit(base):
    from contextlib import closing
    import unicodedata
    check(r.sha(base)==dogwood.SHA,'Wrong source for F03')
    with closing(connection()) as db:
        strings=list(db.execute('SELECT category,id,ja,en FROM strings'))
        messages=list(db.execute('SELECT line,ja FROM messages'))
        glyphs=dict(db.execute('SELECT code,glyph FROM glyphs'))
    for key,(glyph,_,_) in READINGS.items():
        check(glyphs.get(key,glyph)==glyph,'Conflicting visual reading')
        glyphs[key]=glyph
    check(base[journal.TABLE:journal.END]==r.rom_bytes()[journal.TABLE:journal.END] and
          base[TABLE:TABLE+936]==r.rom_bytes()[TABLE:TABLE+936],'Changed F03 source')
    logs={n:(jp,en) for category,n,jp,en in strings if category=='log_titles'}
    check(len(logs)==429 and len(REVIEW)==36,'Wrong log/objective count')
    def normalized(text):
        return ''.join(unicodedata.normalize('NFKC',text or '').split()).replace('ヘ','へ')
    def matches(jp):
        query=normalized(jp)
        return ([f'{kind} {i}' for kind,i,text,_ in strings if normalized(text)==query]+
                [f'message {i}' for i,text in messages if normalized(text)==query])
    def decode(raw):
        pos=0
        output=''
        while pos<len(raw):
            size=1+(raw[pos]<0x50)
            code=raw[pos:pos+size].hex().upper()
            check(code in glyphs,f'Unknown F03 glyph {code}')
            output+=glyphs[code]
            pos+=size
        check(pos==len(raw),'Truncated double-byte glyph')
        return output.rstrip(' 　')
    pointer=0x3df976+0x2e*2
    heading=0x3dfa08+int.from_bytes(base[pointer:pointer+2],'little')
    check(heading==0x3dfbea,'Unexpected header address')
    raw=decode(base[heading:heading+14])
    check(raw=='進行しているイベント続く','Changed journal heading')
    ui=[(label,matches(label)) for label in (raw[:10],raw[10:])]
    records=[]
    for slot,(gloss,related,note) in enumerate(REVIEW):
        offset=TABLE+26*slot
        jp=decode(base[offset:offset+26])
        conditions=[base[i:i+2].hex().upper() for i in range(journal.TABLE,journal.COLUMN,3) if base[i+2]==slot]
        check(conditions,'Unreachable text slot')
        records.append(dict(slot=slot,offset=offset,jp=jp,gloss=gloss,conditions=conditions,
                            matches=matches(jp),related=[(n,*logs[n]) for n in related],note=note))
    return dict(strings=len(strings),messages=len(messages),titles=len(logs),ui=ui,records=records)


MODES=('normal','many','blue')


def replay(root,base,*,modes=MODES):
    from concurrent.futures import ThreadPoolExecutor
    trial=apply(base)
    for key in ('control','trial'):
        (root/key).mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(2) as pool:
        jobs=[pool.submit(creation_cedar.capture,root/key/mode,image,int(mode=='many'),
                          driver='dogwood_journal.lua')
              for mode in modes for key,image in [('control',base),('trial',trial)]]
        for job in jobs:
            job.result()


def _check_picture(folder,frame,*,blue):
    image=journal._picture(folder,frame)
    points,width=shop_prompts.latin.compose(LABEL,shop_prompts.batch.FONT)
    check(width==112 and len(points)==526,'Unexpected Bold metrics')
    color=(0,0,255) if blue else (8,8,8)
    expected={(96+x,190+y*2+i) for x,y in points for i in (0,1)}
    actual={(x,y) for x in range(96,256) for y in range(190,222) if image.getpixel((x,y))==color}
    check(expected==actual,'Missing, misplaced or stale title pixels')


def verify(root,base,image):
    from PIL import ImageChops
    check(apply(base)==image and r.sha(image)==TRIAL,'Wrong journal trial')
    check(image[journal.TABLE:journal.END]==base[journal.TABLE:journal.END]
          and image[TABLE:TABLE+936]==base[TABLE:TABLE+936],'Changed objective data')
    result={}
    for mode in MODES:
        before,after=(root/k/mode for k in ('control','trial'))
        end=9840 if mode=='many' else 9160
        a,b=[r.read_trace(p) for p in (before,after)]
        for path,cart in ((before,base),(after,image)):
            check((path/'image.sha256').read_text().strip()==r.sha(cart),'Wrong Mesen image')
            if mode!='blue':
                journal._check(path,cart,many=mode=='many')
            else:
                flags=(path/'input.bin').read_bytes()
                check(journal.select(cart,flags)==(path/'rows.bin').read_bytes()==b'\0\0',
                      'Missing upper-bound selection')
        def normalize(rows):
            out=[]
            for f,k,v in rows:
                if k=='row':
                    v=' '.join(v.split()[:6])
                if k=='beam':
                    y,_,value=v.split()
                    v=(int(y),int(value))
                out.append((f,k,v))
            return out
        check(normalize(a)==normalize(b),'Changed selector, row addresses, waits or blanking')
        states=[f for f,k,_ in a if k=='state']
        check(states==list(range(7830,end+1)) and a[-1]==(end,'done',str(end)),'Incomplete trace')
        calls=[(f,v) for f,k,v in b if k=='row' and v.startswith('C57C75 ')]
        check(len(calls)==(84 if mode=='many' else 6) and
              [(f,v.split()[2]) for f,v in calls if v.split()[1]=='4C40']==[(8376,'0194')],
              'Wrong objective dispatch')
        for f in range(8340,end+1,60):
            x,y=[(p/f'{f}.bin').read_bytes() for p in (before,after)]
            check(len(x)==1280 and x==y,'Changed party, inventory or progress')
            if mode=='blue':
                check(y[0x4aa]&15==2,'Assisted flag was not restored')
        for f in range(8400,9481 if mode=='many' else 9121,60):
            x,y=[journal._picture(p,f) for p in (before,after)]
            bbox=ImageChops.difference(x,y).getbbox()
            if f<=(8520 if mode=='many' else 8820):
                check(bbox==(97,192,253,220),'Changed pixels beyond title')
                _check_picture(after,f,blue=mode=='blue')
                x.paste(y.crop((96,190,256,222)),(96,190))
                check(x.tobytes()==y.tobytes(),'Changed neighboring pixels')
            elif mode!='many' and f in RETURN_POSES:
                check(all(r.sha(pic.tobytes()) in RETURN_POSES[f] for pic in (x,y)),
                      'Unknown palace return frame')
            else:
                check(not bbox,'Changed scrolling or exit pixels')
        for f in ((8520,8760,9240) if mode=='many' else (8520,)):
            x,y=[(p/f'{f}.vram').read_bytes() for p in (before,after)]
            check(len(x)==len(y)==65536,'Incomplete VRAM')
            if f==8520:
                x=x[:0x52c0]+lettering()+x[0x5540:]
            check(x==y,'Changed title map, numbers or other graphics')
        result[mode]=dict(states=len(states),rows=len(calls),beam=sum(k=='beam' for f,k,v in b),
                          title_ready=int(calls[0][1].split()[6]))
    return result


# Complete previously captured palace frames, from sycamore-events/profile-full
# and the established journal verifier. The wall torch changes color.
RETURN_POSES={
    9060:{'15906c8332ef65645906ebedfc755bd4edfbf8cc225d4e277654789481e8df20',
          '9b4fde8fa5a96521132a8b7239062d6ed8f2fbd35912df772045fa483838d0ec'},
    9120:{'220c4e74c79b8192a864d04dda2afc0dd7be1002ed569801dd1bec24a3d99897',
          '608b4bec6a190a1935e8334244448aa1af5d280bd80aeaa90dc550d36f4cea4a'}
}


def report(root=ROOT):
    import html,json
    base=PARENT.read_bytes()
    audit_data=audit(base)
    results=verify(root,base,apply(base))
    shown=(root/'control/many/rows.bin').read_bytes()[::2]
    (root/'results.json').write_text(json.dumps(dict(audit=audit_data,timing=results,
        parent=dogwood.SHA,trial=TRIAL),ensure_ascii=False,indent=2)+'\n')
    out=['''<!doctype html><html lang="en"><meta charset="utf-8">
<title>Events · SFC objectives and the Steam log</title>
<style>
body{background:#16181e;color:#eee9db;font:16px/1.45 system-ui;margin:30px auto;padding:0 18px;max-width:1300px}
h1,h2,a,strong{color:#ffdb90}h2{margin-top:1.8em;font-size:1.25rem}
p{max-width:88ch}figure{margin:0}section{display:grid;grid-template-columns:1fr 1fr;gap:18px}
img{image-rendering:pixelated;width:100%}figcaption{margin-bottom:6px}
table{border-collapse:collapse;text-align:left}td,th{padding:10px;border-bottom:1px solid #3b404d;vertical-align:top}
th{color:#ffdb90;background:#24272d}small{color:#b9bcc9}td:first-child{white-space:nowrap}
</style><h1>Events · Active objectives and the Steam log</h1>
<p>The Super Famicom shows what to do next. The Steam Adventure Log also records what
already happened. None of the 36 objective titles has an exact Japanese match in the local extraction.
A related Steam title can give away a destination, omit a clue or tell the player a task is already done.</p>
<p><a href="#table">Review all 36 objectives</a> · <a href="#glyph">Check the four recovered characters</a>
 · <a href="results.json">Source and timing data</a></p>
<h2>One candidate · Baron Godwin's Coup</h2>
<p>The original says ゴドウィン男爵の反乱, Baron Godwin’s rebellion. Steam log title 12 says
ゴドウィン男爵反乱の報, news of that rebellion. The English Steam title retains the subject.
This private comparison uses the complete English title for this row only.</p>''']
    for mode,frame,label in [('normal',8520,'Katarina · ordinary opening'),
                             ('blue',8520,'Same title in blue · assisted progress value'),
                             ('many',8460,'First six objectives · assisted list'),
                             ('many',9240,'After scrolling · the final six of 18')]:
        out.append(f'<h2>{label}</h2><section>')
        for key,caption in (('control','Dogwood'),('trial','One-row trial')):
            src=f'{key}/{mode}/{frame}.png'
            out.append(f'<figure><figcaption>{caption}</figcaption><a href="{src}"><img src="{src}" alt="{caption} {label}"></a></figure>')
        out.append('</section>')
    out.append('''<h2>Heading and navigation</h2><p>The heading 進行しているイベント means “Events in progress”.
The footer 続く indicates more rows. Steam’s system 690 calls its feature 冒険記, “Adventure Log”.
Both SFC labels remain Japanese here. The numbering, flag conditions and colors use the original code.</p>
<h2 id="table">All SFC objectives</h2>
<p>The glosses explain the Japanese and do not appear in the trial. Related Steam titles are for review.
Their numbers are Steam log IDs. A blank match means no specific candidate was selected.
Slot IDs and ROM addresses are hexadecimal. The assisted row number identifies a position in this test list only.</p>
<table><thead><tr><th>Slot</th><th>SFC wording and meaning</th><th>Related Steam titles</th><th>Review note</th></tr></thead><tbody>''')
    for record in audit_data['records']:
        slot=record['slot']
        where='Ordinary + assisted' if not slot else 'Assisted' if slot in shown else 'Table only'
        if slot in shown:
            i=shown.index(slot)
            f=8460 if i<6 else 8460+60*(i-4)
            where+=f' <a href="control/many/{f}.png">row {i+1}</a>'
        related='<br>'.join(f'{i} · {html.escape(en)} <small lang="ja">{html.escape(jp)}</small>'
                           for i,jp,en in record['related']) or '—'
        out.append(f"""<tr><td>{slot:02X} <small>FD:{record['offset']%65536:04X}</small><br>{where}</td>
        <td><span lang="ja">{html.escape(record['jp'])}</span><br>{html.escape(record['gloss'])}</td>
        <td>{related}</td><td>{html.escape(record['note'])}</td></tr>""")
    out.append('''</tbody></table><h2 id="glyph">Four additional readings</h2>
      <p>These mappings come from the visible characters in the linked Mesen captures.
      They are local to this report. No shared font or translation table changed.</p>''')
    for code,(letter,f,row) in READINGS.items():
        out.append(f'<p><a href="control/many/{f}.png">{code} · {letter} · row {row}</a></p>')
    out.append('''<h2>Playback checks</h2><p>Three paired Mesen runs preserved all 4,673 state samples
and all 5,412 blanking transitions by frame and scanline.
The private copy takes extra time to draw the first line, finishes before the original upload and
returns to the same game state. The scrolling and blue tests supply progress values only while selecting rows.</p>''')
    path=root/'index.html'
    path.write_text('\n'.join(out))
    return path
