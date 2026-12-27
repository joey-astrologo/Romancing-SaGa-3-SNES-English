"""The two victory windows for a winning streak in the Zweig tournament."""
from . import forsythia as base,battle_loot as loot,battle_lines,checkpoint,batch,name_entry,spell_menu
from .remaster import check

r=base.r
ROOT=r.WORK/'battle-streak'
CASES=(1,12,23,34,45,55,64,75,83,133,243,332,1001,1005,2004,2005,3002,4003)


def capture(cart,key='paired'):
    folder=ROOT/r.sha(cart)[:8]
    folder.mkdir(exist_ok=True,parents=True)
    seed=r.WORK/'reward-birch/checkpoints/menus6E6/start.mss'
    (folder/'start.mss').write_bytes(seed.read_bytes())
    (folder/'cases.txt').write_text(' '.join(map(str,CASES)))
    check(cart[0x2ce72:0x2ce76]==bytes.fromhex('2211b9fe'),'Battle fixture site')
    test=cart[:0x2ce72]+bytes.fromhex('4c43d0')+cart[0x2ce75:]
    spell_menu.capture(folder/key,test,script='battle_streak.lua',last=11500)


def labels(cart):
    import sqlite3
    from contextlib import closing
    check(cart[0x3d9ac7:0x3d9ad4]==bytes.fromhex('f021f157ea21a1223a21f157ea'),'Streak sources')
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        rows=db.execute("select ja,en from strings where category='system' and id in (920,921) order by id").fetchall()
    check(rows==[('人抜き','You defeat XX!!!'),('全員抜き','You defeat all foes!!!')],'Streak translation')
    return [rows[0][1].replace('XX',str(i))for i in range(10)]+[rows[1][1]]


def changes(cart):
    check(r.sha(cart)==base.SHA,'Streak parent')
    check(cart[0x60bb0f:0x60bb44]==name_entry.assemble('battle_lines')[0x1af:0x1e4],'Battle glyph entry')
    code=name_entry.assemble('battle_streak')
    check(len(code)<=0xe0 and code[9:12]==bytes.fromhex('08c220'),'Score entry')
    names=base.t.source(cart)[1]
    data=bytearray(0x60aa00-0x60a820)
    data[:len(code)]=code
    seen={}
    def store(i,s):
        check(batch.width(s)<=116,'Streak width '+s)
        if s not in seen:
            seen[s]=0xa820+len(data)
            data.extend(bytes(batch.CODES[k]for k in s)+b'\xff')
        data[0xe0+2*i:0xe2+2*i]=seen[s].to_bytes(2,'little')
    for i in range(96):
        store(i,names[i])
    for i,s in enumerate(labels(cart)):
        store(96+i,s)
    end=0xa820+len(data)
    checkpoint.mirror_gaps(r.rom_bytes(),cart,0x60,0xa820,end,span=(0xa820,end))
    raw=bytes.fromhex
    return [(0x60a820,cart[0x60a820:0x600000+end],bytes(data)),
            (0x2d053,raw('1869058580a902'),raw('a908ea8580a904')),
            (0x2d074,raw('22daaafe'),raw('2220a860')),
            (0x2d09c,raw('22faabfe'),raw('eaeaeaea')),
            (0x2d0af,raw('22daaafe'),raw('2229a860'))]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def compare_state(before,after,delta):
    # Both timers advance while waiting for the next button after printing.
    expected=bytearray(before)
    check(len(expected)==0x906 and abs(delta)<=1,'Result timing')
    for k in (0x80d,0x904):
        expected[k]+=delta
    check(expected==after,'Tournament result changed')


def verify(cart):
    from PIL import Image
    parent=base.read()
    names=base.t.source(parent)[1]
    results=labels(parent)
    custom={100:'JulianA',200:'WWWWWWWW',300:'I',400:'Ju lian'}
    def samples(img):
        folder=ROOT/r.sha(img)[:8]/'paired'
        fixture=img[:0x2ce72]+bytes.fromhex('4c43d0')+img[0x2ce75:]
        check((folder/'sha256.txt').read_text().strip()==r.sha(fixture),'Wrong result recording')
        rows=[line.split()for line in (folder/'streak.tsv').read_text().splitlines()]
        check([(int(row[0]),row[1])for row in rows]==[(i,t)for i in CASES for t in ('in','out','return')],'Result trace')
        return folder,{(int(row[0]),row[1]):row for row in rows}
    left,a=samples(parent)
    right,b=samples(cart)
    shifts={}
    for i in CASES:
        for t in ('in','out','return'):
            u,v=a[i,t],b[i,t]
            check(u[3:5]==v[3:5] and u[9]==v[9] and u[11]==v[11] and v[5]=='0008','Result registers')
            if t!='out':
                check(u[2]==v[2]==('11202'if t=='in'else '11222'),'Result frame')
            if t!='in':
                check((v[3],v[11])==(('9ACC','1B')if i%10==5 else ('9AC7','1A')),'Result branch')
        shifts[i]=int(a[i,'out'][2])-int(b[i,'out'][2])
        def pair(suffix):
            return [(f/f'{i}{suffix}.bin').read_bytes()for f in (left,right)]
        u,v=pair('state')
        check(len(u)==0x902 and u==v,'Displayed state')
        compare_state(*pair('end'),shifts[i])
        old,new=[(right/f'{i}{tag}.bin').read_bytes() for tag in ('in','out')]
        allowed=bytearray(old)
        for k in (0x240,0x440,0x640,0x840):
            allowed[k:k+240]=new[k:k+240]
        check(len(old)==0xc00 and allowed==new,'Write outside tournament rows')
        actor=custom.get(i//10) or names[i//10]
        lines=(actor,results[10 if i%10==5 else i%10])
        with Image.open(right/f'{i}.png')as shot:
            im=shot.convert('RGB')
        got={(x,y)for x in range(30,152)for y in range(31,63)if im.getpixel((x,y))==(222,)*3}
        expected={(x+32,y+31+k*16)for k,line in enumerate(lines)
                  for x,y in loot.w.latin.compose(line,batch.FONT)[0]}
        check(got==expected,'Result ink '+str(i))
    return shifts
