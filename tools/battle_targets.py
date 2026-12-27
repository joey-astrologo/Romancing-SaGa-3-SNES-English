"""Shared enemy names for target selection and attacks, starting from Cyclamen."""
from contextlib import closing
import sqlite3
import struct
from . import batch, battle_brook, checkpoint, cyclamen as base, latin, name_entry, sorrel_targets
from .remaster import check

r=base.r
ROOT=r.WORK/'battle-targets'
PRIOR={31:'Evil Ogre',32:'Lobo',143:'Gwayne',192:'Archanoid',208:'Helldiver',
       223:'Caldawing',240:'Faye',262:'Abyssal Naga'}
PLACEHOLDERS={186,187,188,189,190,191,203,204,222,290,291,308,309}
CASES=(0,13,16,17,31,32,80,143,186,192,208,223,240,253,262,265,277,288,300,301,302,303,319)


def capture(cart,ids=CASES,*,lower=False):
    folder=ROOT/r.sha(cart)[:8]/('lower' if lower else 'upper')
    folder.mkdir(parents=True)
    shortcuts=sorrel_targets.wait.a.b.shortcuts
    (folder/'start.mss').write_bytes((shortcuts.center.CONTROL/'start.mss').read_bytes())
    (folder/'cases.txt').write_text(' '.join(map(str,ids)))
    shortcuts.spell_menu.capture(folder/'assist',cart,script='battle_targets.lua',last=13210,tavern_hold=5850)


def names(cart):
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        rows=db.execute("SELECT slot,offset,raw,decoded,archive_ja,archive_en FROM slots "
                        "WHERE category='enemies' ORDER BY slot").fetchall()
    labels={}
    check(len(rows)==320,'Enemy directory length')
    for n,(i,pc,raw,jp,ja,en) in enumerate(rows):
        check(i==n and pc==0x3d0a80+8*i and cart[pc:pc+8]==raw,'Enemy record drift')
        if i in PLACEHOLDERS:
            check(not en and jp.startswith('モンスタ'),'Unexpected enemy placeholder')
            # The kana spell the low byte of the hexadecimal ID.
            readings={'0':'ぜろ','1':'いち','2':'にい','3':'さん','4':'よん','5':'ご',
                      'A':'ええ','B':'びい','C':'しい','D':'でい','E':'いい','F':'えふ'}
            digits=f'{i%256:02X}'
            check(jp=='モンスタ'+''.join(readings[ch] for ch in digits),'Wrong placeholder '+jp)
            labels[i]='Foe '+digits
            continue
        if i in range(300,304):
            check(ja is None and en is None,'Changed boss reference')
            ja,en=rows[i+4][-2:]
        check(jp==ja and en and PRIOR.get(i,en)==en,'Unresolved enemy '+str(i))
        labels[i]=en.replace('{e}','é')
    return labels


def mask(name):
    width=latin.compose(name,batch.FONT)[1]
    count=(width+7)//8
    cells=(count+2)//2
    check(2<=cells<=8 and 16*cells-8>=width,'Target overflow '+name)
    raw=battle_brook.tiles(name,cells,False)
    return cells,tuple(raw[start:start+16*count] for start in (16,16+len(raw)//2))


def lower_size(name):
    # The native border advances by 14 pixels. Graphics advance by 8.
    # Pick a width which keeps each complete tile off both borders on
    # all four possible alignments. Round the start to the nearest tile.
    w=latin.compose(name,batch.FONT)[1]
    for n in range(3,10):
        bias=7*n-1-w//2
        for k in range(1,5):
            left=14*k-6
            start=(14*k+bias)//8*8
            if start<left or start+(w+7)//8*8>left+14*n+2:
                break
        else:
            return n,bias
    raise ValueError('No lower panel for '+name)


def changes(cart):
    stock=r.rom_bytes()
    bank=0x7b0000
    gaps=checkpoint.mirror_gaps(stock,cart,0x7b,0x6099,0x60a0)
    # Share the Events bank only in a gap clear of original pointers,
    # acquired data and long references, including ones added since.
    from . import menu_objectives
    import re
    first,last=0x761400,0x7620e0
    check(cart[first:last]==stock[first-0x400000:last-0x400000] and
          all(pc>=last or pc+len(data)<=first for pc,_,data in menu_objectives.changes(menu_objectives.base.read())),
          'Occupied enemy directory')
    for image in (stock,cart):
        check(not any(0x13f8<=int.from_bytes(m[1],'little')<0x20e8 for m in
                      re.finditer(rb'(?=[\x22\x5c\x8f\x9f\xaf\xbf\xcf\xdf](..)\x76)',image,re.S)),
              'Reference to enemy directory')
    labels=names(cart)
    data={name:mask(name) for name in set(labels.values())}
    pieces=sorted({row for cells,rows in data.values() for row in rows},key=lambda row:(-len(row),row))
    address={row:checkpoint.fit(gaps,len(row)) for row in pieces}
    directory=bytearray(2560)
    for i,name in labels.items():
        cells,(a,b)=data[name]
        n,bias=lower_size(name)
        struct.pack_into('<BBHHBB',directory,8*i,0 if i in PRIOR else cells,n,
                         address[a],address[b],len(a)-1,bias)
    code=name_entry.assemble('battle_targets')
    check(0x200<len(code)<=0x2e0,'Target reader overflow')
    payload=[(0x761e00,code),(first,bytes(directory))]
    payload.extend((bank+pos,row) for row,pos in address.items())
    h=bytes.fromhex
    return [(0x244c1,h('2285b5fe'),h('22001e76')),(0x244db,h('22804dea'),h('22401e76')),
            (0x2c972,h('2285b5fe'),h('22001f76')),(0x2c9d8,h('22d0a4fe'),h('22601f76')),
            (0x2c9e2,h('2204fbff'),h('22002076'))]+[
        (pc,cart[pc:pc+len(body)],body) for pc,body in payload]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def round_capture(cart,assisted):
    from . import cinnamon_actions
    cinnamon_actions._mesen(ROOT/r.sha(cart)[:8]/('round' if assisted else 'native'),cart,
                            'battle_enemy_round.lua' if assisted else 'redwood_caldawing.lua')


def audit(cart):
    """Check all stored tile rows, independent of the representative replays."""
    labels=names(cart)
    for i,name in labels.items():
        at=0x761400+8*i
        upper,n,a,b,last,bias=struct.unpack_from('<BBHHBB',cart,at)
        cells,rows=mask(name)
        check(upper==(0 if i in PRIOR else cells) and last<224,'Wrong target width')
        for src,row in zip((a,b),rows):
            check(src+last<65536 and cart[0x7b0000+src:0x7b0001+src+last]==row,'Bad target '+name)
        check(3<=n<=9 and (n,bias)==lower_size(name),'Bad lower width')
        for k in range(1,19-n):
            left=14*k-6
            x=(14*k+bias)//8*8
            check(8<=left<=x and x+(last+1)//2<=left+14*n+2<=248,'Lower border '+name)
    return dict(slots=len(labels),distinct=len(set(labels.values())),direct=303,repeated_boss=4,
                placeholders={i:labels[i] for i in sorted(PLACEHOLDERS)})


def folders(sha,key):
    return tuple(ROOT/h[:8]/key/('assist' if key in ('upper','lower') else 'defend')
                 for h in (base.SHA,sha))


def panel(cart,key):
    from PIL import Image
    labels=names(cart)
    sha=r.sha(cart)
    a,b=folders(sha,key)
    upper=key=='upper'
    for folder,h in zip((a,b),(base.SHA,sha)):
        lines=[s.split() for s in (folder/'probe.tsv').read_text().splitlines()]
        check((folder/'sha256.txt').read_text().strip()==h and
              [(int(v[0]),v[1]) for v in lines]==[(i,k) for i in CASES for k in ('in','out')],
              'Wrong panel evidence')
    for start,end in zip(lines[::2],lines[1::2]):
        i=int(start[0])
        check(start[3:6]==end[3:6] and start[9]==end[9] and int(start[3],16)==0xa80+i*8,
              'Panel return state')
        pos,n=(int(v,16) for v in start[4:6])
        name=labels[i]
        cells,rows=mask(name)
        before=bytearray((b/f'{i}in.bin').read_bytes())
        after=(b/f'{i}out.bin').read_bytes()
        check(len(before)==len(after)==(2048 if upper else 14336),'Truncated battle video')
        if upper and i in PRIOR or not upper and i==32:
            check(after==(a/f'{i}out.bin').read_bytes(),'Different established label '+name)
            x=35 if upper and i==31 else 32 if upper else 88
        else:
            if upper:
                check(pos==0x105 and n==cells,'Target position')
                x=32
            else:
                width,bias=lower_size(name)
                check(n==width,'Attacker width')
                x=(14*((pos&255)//2)+bias)//8*8
            for j,row in enumerate(rows):
                k=((pos>>8)+j)*512+2*x
                check(before[k:k+len(row)]==bytes.fromhex('005500aa')*(len(row)//4),
                      'Writing past border '+name)
                before[k:k+len(row)]=row
            check(before==after,'Incorrect name or unrelated writes '+name)
        img=Image.open(b/f'{i}.png').convert('RGB')
        ink=latin.compose(name,batch.FONT)[0]
        y=(pos>>8)*8-1
        check(all(img.getpixel((u+x,v+y))==(222,222,222) for u,v in ink),'Missing letters '+name)
    return len(CASES)


def combat(sha):
    def logs(key,frames):
        paths=folders(sha,key)
        for p,h in zip(paths,(base.SHA,sha)):
            check((p/'sha256.txt').read_text().strip()==h,'Wrong round')
        data=[(p/'state.bin').read_bytes()for p in paths]
        check(all(len(buf)==2308*frames for buf in data),'Missing combat frames')
        return paths,data
    paths,(a,b)=logs('native',2800)
    from . import redwood_caldawing
    check(a==b and all(r.sha((p/'end.png').read_bytes()) in redwood_caldawing.NATIVE_END.values()
                       for p in paths),'Changed forest fight')
    paths,(l,rhs)=logs('round',1500)
    for p in paths:
        calls=[row.split()[:3] for row in (p/'labels.tsv').read_text().splitlines()]
        check(calls==[['C244C1','0B80','0AE8'],['C2C972','0B80','0AE8'],['C2C972','1200','1328']],
              'Unexpected round substitutions')
    def transitions(buf):
        out=[]
        for i in range(1500):
            row=buf[2308*i:2308*i+1280]
            if not out or row!=out[-1][1]:
                out.append((10401+i,row))
        return out
    original,control,new=map(transitions,(a,l,rhs))
    check(len(new)==10 and [x for t,x in original]==[x for t,x in control]==[x for t,x in new]
          and l[-2308:]==rhs[-2308:],'Combat result changed')
    return dict(native_frames=2800,assisted_frames=1500,states=len(new),
                vs_original=[b[0]-a[0] for a,b in zip(original,new)],
                vs_same_fixture=[b[0]-a[0] for a,b in zip(control,new)])
