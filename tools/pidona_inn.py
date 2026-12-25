"""Reach Pidona's regular room and isolate the quest-specific free room."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch
from . import cinnamon as c
from .remaster import check

r,street,pub=c.r,c.street,c.s.party.pub
ROOT=r.WORK/'pidona-inn/quest-check'
ENTRY=28768
MODES=('cold','free','short','leave')
EXTRA=('paid','gift','back','quote','ordinary')
STEPS=((27792,340,'d'),(28250,106,'d'),(28356,62,'l'),(28418,65,'u'),
       (28600,170,'u'),(28770,3,'a'),(28920,3,'a'),(29220,4,'a'))


def shots(mode):
    frames={28910:'welcome',29200:'choice',30360:'end'}
    if mode=='cold':
        frames.update({27240:'palace',28355:'town',28600:'inn'})
    if mode in ('free','gift'):
        frames.update({29350:'reply',29800:'night'})
    return frames


def keys(t,mode,old):
    if t<=27240:
        return street.keys(t,old,True)
    if mode in ('free','leave','gift') and 29140<=t<29144:
        return pub.a.CORE.DOWN
    if mode=='leave' and 29175<=t<29179:
        return pub.a.CORE.DOWN
    if mode in ('back','quote') and 29220<=t<29224:
        return 0
    if mode in ('free','gift') and 29430<=t<29434:
        return pub.a.CORE.A
    return next((street.port.ferry.PAD[k]for start,n,k in STEPS if start<=t<start+n),None)


def worker(digest,mode,checkpoint=None,translated=None):
    lib=pub.a.library()
    check(mode in MODES+EXTRA and (mode=='cold')==(checkpoint is None),'Wrong inn state')
    def buttons(t,_,old):
        if t>=ENTRY:
            ram=lib.retro_get_memory_data(2)
            if mode=='short' and t==28770:
                check(ctypes.string_at(ram+0xf31a,2)==bytes.fromhex('3408'),'Wrong balance')
                ctypes.memmove(ram+0xf31a,b'\x01\x00',2)
            if mode in ('ordinary','paid','gift') and t==28770:
                check(ctypes.string_at(ram+0xf01a,2)==bytes([26,26]),'Unexpected WP')
                ctypes.memmove(ram+0xf01a,b'\x01',1)
            if mode not in ('cold','ordinary') and t in range(28783,28787):
                offset,value,pc=[(0xf483,12,0x3959),(0xf483,12,0x395c),
                                 (0xf4c5,2,0x3960),(0xf4c5,2,0x396d)][t-28783]
                entering=t%2==1
                english=(digest!=c.REPAIR if translated is None else translated=='edit')
                address=0x533000 if pc==0x396d and english else 0xfc0000+pc
                check(ctypes.string_at(ram+0x78,3)==address.to_bytes(3,'little') and
                      ctypes.string_at(ram+offset,1)==bytes([0 if entering else value]),'Wrong quest gate')
                ctypes.memmove(ram+offset,bytes([value if entering else 0]),1)
            if mode=='quote' and t==28786:
                check(ctypes.string_at(ram+0xef00,1)==b'\x02' and
                      ctypes.string_at(ram+0xef11,2)==bytes.fromhex('2302'),'Unexpected quote')
                ctypes.memmove(ram+0xef00,b'\x06',1)
                ctypes.memmove(ram+0xef12,b'\x04',1)
            if t in (28771,29201,30360):
                Path(f'w{t}.bin').write_bytes(ctypes.string_at(ram,131072))
        return keys(t,mode,old)
    with patch.object(pub,'ENTRY',ENTRY),patch.object(pub,'shots',shots),patch.object(pub,'buttons',buttons):
        pub.worker(digest,mode,checkpoint)


def record(root=ROOT):
    image=(c.FIXED/'test.sfc').read_bytes()
    check(r.sha(image)==c.REPAIR,'Wrong Cinnamon trial')
    for mode in MODES:
        args=[] if mode=='cold' else [str((root/'cold/entry.bin').resolve())]
        pub.h._capture(root/mode,image,c.REPAIR,mode,*args,module='tools.pidona_inn')


if __name__=='__main__':
    worker(*sys.argv[1:])


def records():
    import sqlite3
    from contextlib import closing
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute('SELECT line,label,ja_cells,en_cells FROM messages WHERE line IN '
                        '(40257,40275,40277,40279,40928) ORDER BY line').fetchall()
    check([x[1] for x in rows]==['pidinn1','__0478','__0478','__0478','pidinn2']
          and json.loads(rows[2][2])==['タダで泊めろ','*newline']
          and [json.loads(x[3]) for x in rows[1:]]==[["Let's stay the night.",'*newline'],
              ['Make it free.','*newline'],['Leave.'],['Okay.','*newline','Come this way.','*pause']]
          and json.loads(rows[0][3])[:8]==['Welcome! Care to kick off your boots at our fine establishment?',
              '*pause','*newline',"It'll be ",'*putNumber $00',' aurums for the ','*putNumber $12',' of you.'],
          'Changed Steam offer')
    return [x[0] for x in rows]


def verify(root=ROOT):
    result={}
    for mode in MODES:
        d=root/mode
        start=0 if mode=='cold' else ENTRY
        core=json.loads((d/'core.json').read_text())
        check((d/'sha256.txt').read_text().strip()==c.REPAIR and core['core']=='Snes9x'
              and core['route']=='field-katarina' and core['frames']==30360-start and
              core['captures']=={str(t-start):k for t,k in shots(mode).items()},'Unexpected Pidona movie')
        rows=[s.split() for s in (d/'field.tsv').read_text().splitlines()]
        check(len(rows)==30360-start and all(len(v)==15 and int(v[0])==i and
              v[14]==str(keys(i+1,mode,pub.a.CORE.button)) for i,v in enumerate(rows,start)),'Wrong controls')
        if mode=='cold':
            check((d/'field.tsv').read_bytes().startswith((c.FIXED/'street/edit/field.tsv').read_bytes()),
                  'Changed path to the palace')
        for tick in (28771,29201,30360):
            buf=(d/f'w{tick}.bin').read_bytes()
            check(len(buf)==131072 and r.sha(buf)==rows[tick-start-1][12] and buf[0xf483]==0 and
                  buf[0xf4c5]==int(mode=='free' and tick==30360) and buf[0xf000]==7 and buf[0xf080]==37
                  and buf[0xf319]==2 and int.from_bytes(buf[0xf31a:0xf31c],'little')==(1 if mode=='short' else 2100),
                  'Changed party or quest flags')
        route=[v[1] for i,v in enumerate(rows) if int(v[0])>=28771 and v[1]!=rows[i-1][1]]
        end={'cold':29849,'free':29991,'short':29229,'leave':29229}[mode]
        final={'cold':['006','208','176'],'free':['305','104','168']}.get(mode,['006','208','168'])
        check(route==['86B','881']+dict(cold=['882','87F','885','883','8F9'],
              free=['86C','87E','885','880'],short=['86C','884'],leave=['86C'])[mode] and
              rows[-1][2:5]==final and all(int(v[7])==(int(v[0])<end) for v in rows[28771-start:]),
              'Unexpected room or quest outcome')
        result[mode]=dict(assisted=mode!='cold',events=route,release=end,final=final,frames=len(rows))
    return dict(sha256=c.REPAIR,lines=records(),cases=result)


def gallery(root=ROOT):
    result=verify(root)
    page=['''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pidona · The inn quest</title><style>body{max-width:1080px;margin:auto;padding:3%;background:#142632;color:#f6ebcc;font:17px/1.5 system-ui}
a,small,figcaption{color:#8ce2c8}h1,h2{font:normal 2.1em Georgia}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:18px}
img{width:100%;image-rendering:pixelated}figure{margin:0}p{max-width:76ch}</style><main><small>PIDONA / ROUTE STUDY</small>
<h1>Two conversations at one counter</h1><p>Katarina arrives with Souffle. Normal play reaches the standard room menu. The other three recordings temporarily set two quest flags at the counter. The special offer still needs its English text. Steam calls its middle choice “Make it free.”</p><section>''']
    for key,label in [('cold/choice','Controller only · ordinary offer'),('free/choice','Quest flags · third choice available'),
                      ('free/reply','Middle choice · innkeeper’s reply'),('short/choice','One aurum short · shared refusal'),
                      ('cold/end','Ordinary stay · back at the desk'),('free/end','Free stay · control returns upstairs')]:
        check((root/(key+'.png')).is_file(),'Missing quest picture')
        page.append(f'<figure><figcaption>{label}</figcaption><a href="{key}.png"><img src="{key}.png" alt="{label}"></a></figure>')
    page.append('''</section><p>Both choices lead to the same room during the night. Only the free option leaves Katarina upstairs and changes a quest flag. The short-balance test sets money to one aurum. It never reaches the choices. A translation must retain that check.</p><a href="results.json">Routes and exit frames</a></main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
