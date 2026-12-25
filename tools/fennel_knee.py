"""Separate post-Fennel Knee Split mastery trial on Ellen's two opening routes."""
from pathlib import Path
from . import fennel as f, fennel_mastery as m
from .remaster import check

r,h=f.r,m.h
ROOT=r.WORK/'fennel-mastery/knee'
NAMES=('Luna','WWWWWWWW')
START=(25938,26418)
DELAY=109696
BASE='e7474956ecb4d4b57fc16c3175906c1c7c62510bf5c813fc500f00d174563317'


def program():
    # The existing mastery guard has already checked source, position, bank,
    # mode, glyph count and action type. Rejoin the original failure at EE67.
    code=h('c910 d0f4 c220 a580 c90700 d0eb 4c08f8')
    block=h('c2205a8b')
    for j in range(2):
        block+=m.q.transfer(0xeff0+j*304,0x8a30+j*512,208,0x5e)
        block+=m.q.transfer(0xd008+j*224,0x8e30+j*512,224,0x60)
    block+=m.q.s.c.q.wait(DELAY)+h('cad0fd ab7a4c40f8')
    strip=m.rewards.battle_brook.tiles('Knee Split!',7,False)
    check(len(code)<=17 and len(block)<=144,'Mastery extension overlaps neighboring data')
    return [(0x5eee39,h('35')),(0x5eee6f,code),(0x5ef808,h('a96ff84ce0f7')),
            (0x5ef870,block),(0x60d008,strip[:224]+strip[240:464])]


def edits(image):
    import sqlite3
    from contextlib import closing
    check(r.sha(image)==BASE,'Expected fixed Fennel')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        row=db.execute("SELECT offset,decoded,archive_ja,archive_en,raw FROM slots "
                       "WHERE category='skills' AND slot=16").fetchone()
        check(row==(0x3d2860,'なぎ払い','なぎ払い','Knee Split',image[0x3d2860:0x3d286a]),
              'Changed Knee Split source or mapping')
        check(db.execute("SELECT en FROM strings WHERE category='system' AND id=342").fetchone()==
              ('You acquire {ACTION}!',),'Changed victory text')
    check(image[0x60d008:0x60d1c8]==image[0x20d008:0x20d1c8]==r.rom_bytes()[0x20d008:0x20d1c8]
          and image[0x5eee36:0x5eee3a]==h('c928d02d')
          and image[0x5eee67:0x5eee6f]==h('c22068285cdaaafe')
          and image[0x5ef808:0x5ef80e]==bytes(6),'Unexpected mastery storage')
    for addr in (0x5eee6f,0x5ef808,0x5ef870,0x60d008,0x60d0e8):
        check(addr.to_bytes(3,'little') not in image,'Existing reference at '+hex(addr))
    return program()


def apply(image):
    result=m.q.s.anise.join(image,image,edits(image))
    check(r.sha(result)==SHA,'Unexpected follow-on cartridge')
    return result


SHA='e348c66d3e9f0a11b163562b86d13f3f473a5402ecdbefe8f6032d0963e68a3a'
SIDES=('anchor','control','trial')


def worker(digest,name):
    import ctypes
    from unittest.mock import patch
    from . import camp_original as camp, yew_rumors as y
    core=camp.names.core
    original=core.run
    lib=m.q.n.th.loanne_gate.a.library()
    first=START[NAMES.index(name)]

    def inspect(*args,**kwargs):
        button=core.button
        frames=core.natural_shots.return_value
        frames[first+27]='mastery'

        def observe(t,hero):
            if t-1 in (first-6,first+18,first+27):
                buf=ctypes.create_string_buffer(lib.retro_serialize_size())
                check(lib.retro_serialize(buf,len(buf)),'Missing CPU state')
                Path(f'cpu{t-1}.bin').write_bytes(buf.raw)
            return button(t,hero)

        with patch.object(core,'button',observe):
            original(*args,**kwargs)

    with patch.object(core,'run',inspect):
        if name==NAMES[0]:
            y.worker('ellen',name,digest)
        else:
            camp.worker('ellen',name,r.CORES/'snes9x_libretro.dylib',digest)


def replay(root,control,trial):
    from concurrent.futures import ThreadPoolExecutor
    check(apply(control)==trial and r.sha(trial)==SHA,'Different Knee Split pair')

    def record(name):
        for side,image in zip(SIDES,(f.read('no_mastery'),control,trial)):
            m.q.n.th.loanne_gate.h._capture(root/name/side,image,r.sha(image),name,module='tools.fennel_knee')
    with ThreadPoolExecutor(2)as pool:
        list(pool.map(record,NAMES))


def _phase(pair,name,t):
    """Require the pre-mastery execution phase to survive the title draw."""
    first=dict(m.recipe(m.PARAMS))[0x5eeff0]
    second=dict(program())[0x60d008]
    for frame in (t-6,t+18,t+27):
        left,right=[(p/f'cpu{frame}.bin').read_bytes() for p in pair]
        check(len(left)==len(right)==823407,'Truncated Ellen checkpoint')
        if frame==t-6:
            check(left==right,'Changed before mastery')
            continue
        for tag,n in ((b'VRA:065536:',65536),(b'RAM:131072:',131072)):
            pos=left.index(tag)+len(tag)
            check(pos==right.index(tag)+len(tag),'Changed memory block')
            x,y=left[pos:pos+n],right[pos:pos+n]
            if n==65536:
                tiles=m.q.n.z.changes(x,y)
            else:
                check(x[0x942]==y[0x942]==16 and x[0x1f3c:0x1f46]==h('bc800041bb00000009de'),
                      'Different skill or original stack')
                expected=bytearray(x)
                expected[0x1f3c:0x1f46]=h('bc56bc4100cfbc800041' if name=='Luna' else 'bc80004100cfbc800041')
                for j in range(2):
                    i=0x8a30+j*512
                    expected[i:i+208]=first[j*304:j*304+208]
                    expected[i+1024:i+1248]=second[j*224:j*224+224]
                check(expected==y,'Unexpected work RAM or rendered strips')
                check(len(tiles)==540 and tiles=={i-0x4200:ab for i,ab in m.q.n.z.changes(x,y).items()
                      if 0x8a30<=i<0x9200},'Unexpected video memory')
            left=left[:pos]+left[pos+n:]
            right=right[:pos]+right[pos+n:]
        check(left==right and b'SND:066560:'in left,'CPU or audio phase drift')


def _letters(p,q):
    from PIL import Image,ImageChops
    with Image.open(p/'mastery.png')as a, Image.open(q/'mastery.png')as b:
        check(a.size==b.size==(256,224) and ImageChops.difference(a,b).getbbox()==(30,31,127,63),
              'Changed title placement')
        for text,top in (('You acquire',31),('Knee Split!',47)):
            ink,_=m.rewards.latin.compose(text,m.rewards.batch.FONT)
            outline={(x+dx,y+dy) for x,y in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
            for mask,color in ((ink,(148,149,148)),(outline,(16,16,16))):
                check(all(b.getpixel((32+x,top+y))==color for x,y in mask),'Changed Knee Split lettering')


def verify(root,control,trial):
    import json,zlib
    check(apply(control)==trial,'Different Knee Split comparison')
    result={}
    for name,first in zip(NAMES,START):
        wide=name==NAMES[1]
        start=1430 if wide else 1490
        prior=f.d.FINAL/('keyboard/camp/ellen/WWWWWWWW' if wide else 'routes/ellen')
        anchor,parent,target=[root/name/side for side in SIDES]
        for folder,digest in ((prior,f.d.SHA),(anchor,f.DIGESTS['no_mastery']),(parent,BASE),(target,SHA)):
            check((folder/'sha256.txt').read_text().strip()==digest,'Mixed Ellen cartridges')
            meta=json.loads((folder/'core.json').read_text())
            check(meta['frames']==37000 and (folder==prior or meta['captures'][str(first+27)]=='mastery'),
                  'Changed Ellen sampling')
        names={p.name for p in prior.iterdir() if p.suffix in ('.png','.z','.tsv')}
        check(len(names)==(42 if wide else 47),'Incomplete Ellen controls')
        for filename in names:
            m.q.a.SAME((prior,anchor),filename)
            m.q.a.SAME((prior,target),filename)
        m.q.a.SAME((parent,anchor),'mastery.png')
        _letters(parent,target)
        _phase((anchor,target),name,first)
        before,after=[zlib.decompress((p/'states.z').read_bytes()) for p in (parent,target)]
        check(len(before)==len(after)==(37000-start)*1283,'Incomplete controller records')
        mismatch=next((i for i,(a,b) in enumerate(zip(before,after))if a!=b),None)
        check(mismatch is not None and start+mismatch//1283==(29684 if wide else 29323),
              'Different first prior divergence')
        check(all(before[i:i+3]==after[i:i+3] for i in range(1280,len(before),1283)),
              'Different inputs or RNG')
        result[name]=dict(shot=first+27,records=37000-start,previous=start+mismatch//1283,
                          files=len(names),video=r.sha((target/'mastery.png').read_bytes()))
    return result


def gallery(root):
    from base64 import b64encode
    html=['''<!doctype html><html lang=en><meta charset=utf-8>
<title>Ellen · Knee Split</title><style>
body{max-width:1060px;margin:4% auto;background:#11202a;color:#ecf1f2;font:17px/1.5 system-ui;padding:1em}
section{display:grid;grid-template-columns:1fr 1fr;gap:1em}img{display:block;width:100%;image-rendering:pixelated}
h2{color:#9bd1c6}figure{margin:0}figcaption{margin-bottom:.5em}
</style><h1>Ellen learns Knee Split</h1>
<p>Both openings start from power-on. Ellen earns the technique in the forest fight.
The new title uses the Steam wording and the same one-pixel gap before the exclamation mark as other rewards.</p>''']
    for name,t in zip(NAMES,START):
        html.append(f'<h2>{name} · frame {t+27:,}</h2><section>')
        for side,label in (('control','Fennel'),('trial','Knee Split trial')):
            data=b64encode((root/name/side/'mastery.png').read_bytes()).decode()
            html.append(f'<figure><figcaption>{label}</figcaption><img alt="{name} {label}" src="data:image/png;base64,{data}"></figure>')
        html.append('</section>')
    html.append('<p>Both trials restore the earlier Dill controller route through frame 37,000. The comparison checks CPU and sound state on three frames per run.</p></html>')
    (root/'index.html').write_text('\n'.join(html))


if __name__=='__main__':
    import sys
    worker(*sys.argv[1:])
