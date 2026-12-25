"""Expand the army menu lookup. Keep strategy messages on their native renderer."""
from contextlib import closing
from struct import pack
import sqlite3
from . import oregano_menu as m, oregano_menu_formation as f
from .remaster import check

r=m.r
ROOT=r.WORK/'rosemary'/'orders'
TABLE=0x68d100
ART=0x68e000
END=0x68fe00
# Steam army_orders IDs by SFC position. Zero is a reserved slot.
IDS=(0,17,15,20,3,13,14,29,30,24,32,21,2,6,7,11,12,47,10,31,9,45,33,46,
     None,18,16,22,23,19,25,26,27,28,38,39,40,41,42,35,36,37,4,5,8,0,0,0,34)
CODES={'21a3':'列','21e0':'却','21f5':'官','2225':'混','2398':'裂','2297':'統',
       '21c7':'弱','238c':'偽','2336':'旗','23bf':'煙'}
SOURCE='9f5160a36bf08c552344fc3d96d5bead7a3845d589ae927648c6e8df171741c7'


def labels(base):
    src=base[m.SOURCE:m.SOURCE+12*len(IDS)]
    check(r.sha(src)==SOURCE,'Changed order list')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows={i:(ja.replace('　',''),en) for i,ja,en in db.execute(
            "SELECT id,ja,en FROM strings WHERE category='army_orders'")}
        glyphs={bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')}
        glyphs.update({bytes.fromhex(k):v for k,v in CODES.items()})
        unit=db.execute("SELECT ja,en FROM strings WHERE category='battle' AND id=84").fetchone()
        check('投石部隊' in unit[0] and 'Trebuchet unit' in unit[1],'Changed siege dialogue')
        rows[None]=('投石部隊','Trebuchet Unit')
    result={}
    for slot,idx in enumerate(IDS):
        if idx==0:
            continue
        raw=src[slot*12:slot*12+12]
        kana=[]
        pos=0
        for _ in range(6):
            n=1+(raw[pos]<0x24)
            kana.append(glyphs[raw[pos:pos+n]])
            pos+=n
        name=''.join(kana).replace('　','').replace(' ','')
        ja,en=rows[idx]
        check(name==ja or (slot,name,ja)==(39,'煙りぜめ','煙ぜめ'),'Mismatched name '+name)
        result[slot]=(slot,idx,name,en,raw.hex())
    check(len(result)==45 and all(result[v[0]]==v for v in m.LABELS),'Changed command matches')
    return result


def lettering(text):
    # Take the plus from the approved plus-minus glyph.
    y,bits=m.batch.FONT['±']
    check(bits=='0c0c3f0c0c00003f','Changed plus sign')
    ink,width=m.latin.compose(text,{**m.batch.FONT,'+':(y,bits[:10])})
    left=(96-width)//2-1
    out={(x+left,y) for x,y in ink}
    check(all(1<=x<=94 and 1<=y<=14 for x,y in out),'Oversize label '+text)
    return out


def edits(base):
    check(base[f.HIT:f.HIT+4]==bytes.fromhex('5c00d068') and
          base[m.CODE:m.CODE+25]==m.dispatch()[1][:25],'Order list guard missing')
    for lo,hi in ((TABLE,TABLE+2048),(ART,END)):
        check(base[lo:hi]==base[lo-0x400000:hi-0x400000]==r.rom_bytes()[lo-0x400000:hi-0x400000],
              'Occupied command region')
    check(TABLE.to_bytes(3,'little') not in base and (TABLE-0xa400).to_bytes(3,'little') not in base,
          'Unexpected order lookup reference')
    select,masks=m.graphics()
    check(select==base[m.SELECT:m.CODE] and masks==base[m.MASKS:m.END],'Original six commands missing')
    table=bytearray(select+bytes(512))
    art=bytearray(END-ART)
    existing={v[0] for v in m.LABELS}
    extra=[v for k,v in labels(base).items() if k not in existing]
    for i,(slot,_,_,name,data) in enumerate(extra):
        pos=0
        raw=bytes.fromhex(data)
        for j in range(6):
            pos+=1+(raw[pos]<0x24)
            offset=2*(m.SOURCE+12*slot+pos-0x3d5200)
            check(0<=offset<len(table) and not any(table[offset:offset+2]),'Order collision')
            table[offset:offset+2]=pack('<H',(ART&65535)+m.glyph(6*i+j))
        for x,y in lettering(name):
            y-=1
            address=m.glyph(i*6+x//16)+8*(x//8%2)+128*(y//8)+y%8
            art[address]|=128>>(x%8)
    # Slot 48 starts at FD:5500, one page beyond the initial menu lookup.
    return [(m.CODE+9,b'\x04'),(m.CODE+20,(TABLE-0xa400).to_bytes(3,'little')),
            (TABLE,bytes(table)),(ART,bytes(art))]


def apply(base):
    return m.marjoram.yew.join(base,base,edits(base))


NATURAL=tuple(v[0] for v in m.LABELS)
SLOTS=NATURAL+tuple(i for i,v in enumerate(IDS) if v!=0 and i not in NATURAL)+NATURAL[:3]
GROUPS=[SLOTS[i:i+6] for i in range(0,len(SLOTS),6)]
CHECKPOINT='b4dd208beabd6d1407a5195cc14d43ddead8a6cf79a45521189c27066ec16167'


def worker():
    import ctypes
    from pathlib import Path
    from unittest.mock import patch
    state=(ROOT.parent/'checkpoint'/'32550.state').read_bytes()
    check(r.sha(state)==CHECKPOINT,'Wrong checkpoint')
    lib=ctypes.CDLL(str(r.CORES/'snes9x_libretro.dylib'))
    lib.retro_get_memory_data.restype=ctypes.c_void_p
    lib.retro_unserialize.argtypes=(ctypes.c_void_p,ctypes.c_size_t)
    lib.retro_unserialize.restype=ctypes.c_bool
    def command(t,hero):
        if t==1:
            return None
        group,step=divmod(t-2,150)
        if not step:
            check(lib.retro_unserialize(state,len(state)),'Checkpoint failed')
            ptr=lib.retro_get_memory_data(2)+0x16f17
            check(ctypes.string_at(ptr,6)==bytes(NATURAL),'Wrong tactics')
            ctypes.memmove(ptr,bytes(GROUPS[group]),6)
        frame=32550+step
        for at,key in m.route.prev.STEPS:
            if at<=frame-m.route.prev.FIRST<at+5:
                return key
        return None
    shots={1+150*(i+1):str(i) for i in range(len(GROUPS))}
    with patch.dict(m.ROUTE.NATURAL,{'khalid':shots}),patch.object(m.ROUTE,'button',command),patch.object(m.ROUTE,'natural_shots',return_value=shots):
        m.ROUTE.run(r.CORES/'snes9x_libretro.dylib',Path.cwd()/'test.sfc',r.fills()['FF'],'khalid')


def capture(folder,image):
    import os,subprocess,sys
    folder.mkdir(parents=True)
    (folder/'test.sfc').write_bytes(image)
    with (folder/'log').open('w') as log:
        subprocess.run([sys.executable,'-B','-m','tools.rosemary_orders'],cwd=folder,
            stdout=log,stderr=subprocess.STDOUT,check=True,timeout=90,
            env=dict(os.environ,HOME=str(folder),RS3_CORES=str(r.CORES),PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))


if __name__=='__main__':
    worker()


def verify(folder,base,guarded,trial,write=False):
    from PIL import Image,ImageChops
    from .fennel_preview import STYLE,pic
    from html import escape
    import json
    check(apply(guarded)==trial,'Wrong order image')
    before,after=folder/'control',folder/'trial'
    left,right=folder/'guarded',folder/'ordinary'
    for path,image in [(before,base),(after,trial),(left,guarded),(right,trial)]:
        check((path/'test.sfc').read_bytes()==image,'Incorrect cartridge')
    natural=json.loads((left/'core.json').read_text())
    check(natural['frames']==51630 and len(natural['captures'])==20 and
          natural['state']['51630']['event']=='B49','Incomplete natural playthrough')
    for path in ('trace.tsv','battle.tsv','tiles.z','core.json',*(k+'.png' for k in natural['captures'].values())):
        check((left/path).read_bytes()==(right/path).read_bytes(),'Changed natural replay '+path)
    check(len((left/'trace.tsv').read_text().splitlines())==49130 and
          len((left/'battle.tsv').read_text().splitlines())==len(m.samples(left))==19700,'Incomplete samples')
    check((before/'core.json').read_bytes()==(after/'core.json').read_bytes(),'Changed checkpoint path')
    check((after/'0.png').read_bytes()==(right/'goblins.png').read_bytes(),'Natural menu mismatch')
    records=labels(base)
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rosemary · Army orders</title><style>{STYLE}</style><main>
<small>ROMANCING SAGA 3 / ROSEMARY / PRIVATE EMULATOR STUDY</small>
<h1>45 army orders</h1><aside>The first six appear on Khalid’s regular route. To see the other 39 we restored the same battle and changed only the six menu IDs in test memory. The final three rows repeat familiar commands. These checks cover display only.</aside>
<p>All 44 Steam order names are here. The extra SFC command uses “Trebuchet Unit” from battle dialogue. Steam calls two distinct defensive orders “Front Guard”. We kept both for editorial review.</p>
<p>All 20 campaign pictures, 19,700 battle samples and 49,130 field samples match the version with the first six commands and the formation prompt. The victory messages still use their original text.</p>''']
    seen=set()
    for i,slots in enumerate(GROUPS):
        paths=[d/(str(i)+'.png') for d in (before,after)]
        a,b=[Image.open(file).convert('RGB') for file in paths]
        diff=ImageChops.difference(a,b)
        diff.paste((0,0,0),(64,23,160,119))
        check(a.size==b.size==(256,224) and not diff.getbbox(),'Changed counts or battlefield')
        for j,slot in enumerate(slots):
            _,_,_,name,raw=records[slot]
            seen.add(slot)
            rect=(64,23+16*j,160,39+16*j)
            color=m.PALETTES['goblins'] if j==(0 if i==7 else 3) else (255,255,255)
            for frame,want in ((a,m.original(base,raw)),(b,lettering(name))):
                got={(k%96,k//96) for k,c in enumerate(frame.crop(rect).getdata()) if c==color}
                check(got==want,f'Incorrect pixels for {slot} {name}, group {i}, {len(got^want)}')
        title='Khalid’s commands' if not i else f'Assisted menu {i}'
        page.append(f'<h2>{title}</h2><section>'+pic(folder,paths[0],'Original names')+
                    pic(folder,paths[1],'English trial')+'</section><p>'+
                    ' · '.join(escape(records[v][3]) for v in slots)+'</p>')
    check(seen==set(records),'Incomplete assisted gallery')
    result=dict(sha256=r.sha(trial),slots=len(seen),natural=6,assisted=39,pairs=len(GROUPS),
                pictures=20,battle=19700,field=49130)
    if write:
        (folder/'index.html').write_text(''.join(page)+'</main></html>')
        (folder/'results.json').write_text(json.dumps(result,indent=2))
    return result
