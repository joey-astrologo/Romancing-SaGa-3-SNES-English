"""Shared top action labels from the original ten-byte move records."""
from contextlib import closing
import sqlite3
import struct
from . import batch, redwood_actions, checkpoint, cornflower as base, latin, name_entry
from .remaster import check

r=base.r
ROOT=r.WORK/'battle-moves'
GROUPS=(('skills',0x27c0,256,0xc800),('enemy_skills',0x31c0,256,0x8100),
        ('formation_skills',0x3bc0,64,0xd200))
WEAPONS=('Punch','Sword','Greatsword','Axe','Club','Shortsword','Spear','Bow')
ENEMY_ALT={82:'Screwdriver',84:'Sweep',93:'Id Break',115:'Windup',116:'Windup',161:'Spit Venom',
           209:'Lunar Mirror',233:'Fireball'}
INTERIOR={2:32,3:48,4:64,5:80,6:88,7:104,8:120}


def records(cart):
    result={}
    with closing(sqlite3.connect((r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        def steam(group,key):
            return db.execute('SELECT ja,en FROM strings WHERE category=? AND id=?',(group,key)).fetchone()
        for group,first,count,table in GROUPS:
            rows=db.execute('SELECT slot,offset,raw,decoded,archive_ja,archive_en FROM slots '
                            'WHERE category=? ORDER BY slot',(group,)).fetchall()
            check(len(rows)==count,'Incomplete '+group)
            for i,(slot,pc,raw,jp,ja,en) in enumerate(rows):
                check(slot==i and pc==0x3d0000+first+10*i and cart[pc:pc+10]==raw,'Move source changed')
                reason='Steam'
                if group=='skills':
                    if i==87:
                        check(steam('skills',106)==(jp,"Hunter's Fury"),'Changed Hunter')
                        en,reason="Hunter's Fury",'Steam 106'
                    elif i in (71,72,108,109,129,147,166,169):
                        check(jp=='みてい','Changed unused move')
                        en,reason='Unused','SFC placeholder'
                    elif 216<=i<=219 or i>=249:
                        check(jp.startswith(('わざ','みきり')),'Changed numbered skill')
                        en,reason=('Tech ' if i<220 else 'Evade ')+f'{i:02X}','SFC placeholder'
                    elif i<13:
                        en,reason=WEAPONS[i] if i<8 else 'None','SFC base command'
                    elif jp!=ja:
                        check(i in (39,89,110,148,159),'Unexpected skill spelling')
                        reason='Steam variant'
                elif group=='enemy_skills':
                    if i<13:
                        en,reason=WEAPONS[i] if i<8 else 'Balm','SFC base command'
                    elif i in (132,242,243):
                        key=242 if i==132 else 245
                        ja,en=steam(group,key)
                        check(ja==jp,'Japanese name mismatch')
                        reason=f'Steam {key}'
                    elif i==218:
                        check(jp=='ディスエンチャント','Changed Disenchant')
                        en,reason='Disenchant','SFC'
                    elif i in (224,225,237,255):
                        check(jp=='だみー','Changed dummy')
                        en,reason='Dummy','SFC placeholder'
                    elif jp!=ja:
                        check(en==ENEMY_ALT[i],'Unexpected enemy skill')
                        reason='Steam variant'
                elif jp!=ja:
                    en={26:'Formation 3A',27:'Formation 3B',45:'Three Only',47:'Formation 4F'}[i]
                    reason='SFC placeholder'
                if reason.startswith('Steam'):
                    check(en and (reason.startswith('Steam ') and reason!='Steam variant'
                                  or steam(group,i+1)==(ja,en)),'Unverified Steam name '+str(i))
                result[first+10*i]=(table+10*i,en,reason,jp)
    return result


def tiles(name):
    width=latin.compose(name,batch.FONT)[1]
    cells=next((n for n,w in INTERIOR.items() if width<=w),None)
    check(cells is not None,'Wide action '+name)
    span=INTERIOR[cells]
    # Keep the established ten-pixel threshold for centering.
    margins,_=redwood_actions.b.layout(name,span)
    raw=redwood_actions.pack(name,span,margins)
    return cells,tuple(raw[p:p+2*span] for p in (16,16+len(raw)//2))


def layout(cart):
    stock=r.rom_bytes()
    free={0x4e:checkpoint.mirror_gaps(stock,cart,0x4e,0x8100,0x8f00),
          0x77:checkpoint.mirror_gaps(stock,cart,0x77,0xcfd0,0xcfe0),
          0x78:checkpoint.mirror_gaps(stock,cart,0x78,0x8f10,0x8f20)}
    gaps=free[0x4e]
    run=next(p for p in gaps if p[0]<=0xc800 and p[1]>=0xd480)
    gaps.remove(run)
    gaps.extend([(run[0],0xc800),(0xd480,run[1])])
    names=records(cart)
    shapes={name:tiles(name) for _,name,_,_ in names.values()}
    rows={}
    packets={}
    for name,(cells,(a,b)) in sorted(shapes.items(),key=lambda item:(-item[1][0],item[0])):
        for bank in (0x77,0x78,0x4e):
            possible=free[bank].copy()
            if not any(y-x>=len(a) for x,y in possible):
                continue
            lo=checkpoint.fit(possible,len(a))
            if not any(y-x>=len(b) for x,y in possible):
                continue
            hi=checkpoint.fit(possible,len(b))
            free[bank]=possible
            rows[bank<<16|lo]=a
            rows[bank<<16|hi]=b
            packets[name]=struct.pack('<BBHHB3s',cells,len(a)-1,lo,hi,bank,b'RS3')
            break
        check(name in packets,'Out of move storage')
    for _,(dest,name,_,_) in names.items():
        rows[0x4e0000+dest]=packets[name]
    return rows


def changes(cart):
    data=layout(cart)
    check({pc>>16 for pc,row in data.items() if len(row)!=10}=={0x77,0x78},'Move bitmap banks')
    code=name_entry.assemble('battle_moves')
    check(160<len(code)<=0x400,'Action renderer too long')
    data[0x4e8b00]=code
    h=bytes.fromhex
    return [(0x2cc41,h('2285b5fe'),h('22008b4e')),(0x2cc78,h('22205efa'),h('22a08b4e'))]+[
        (pc,cart[pc:pc+len(d)],d) for pc,d in data.items()]


def trial():
    cart=base.read()
    return checkpoint.compose(cart,base.SHA,changes(cart))


def forest(cart):
    from . import cinnamon_actions
    cinnamon_actions._mesen(ROOT/r.sha(cart)[:8]/'native',cart,'redwood_caldawing.lua')


CASES=(0x28b0,0x2b26,0x2cd4,0x301c,0x31c0,0x3260,0x3350,0x36e8,0x3788,0x3792,
       0x3864,0x39ea,0x3a44,0x3b34,0x3bc0,0x3c92,0x3e18,0x3e36)


RIGHT=(0x28b0,0x2cd4,0x301c,0x3c92,0x3e18)


def panels(cart,right=False):
    from . import sorrel_targets
    folder=ROOT/r.sha(cart)[:8]/('right' if right else 'moves')
    folder.mkdir(parents=True)
    shortcuts=sorrel_targets.wait.a.b.shortcuts
    (folder/'start.mss').write_bytes((shortcuts.center.CONTROL/'start.mss').read_bytes())
    (folder/'cases.txt').write_text(' '.join(map(str,RIGHT if right else CASES)))
    shortcuts.spell_menu.capture(folder/'assist',cart,script='battle_targets.lua',last=13210,tavern_hold=5850)


def audit(cart):
    from collections import Counter
    names=records(cart)
    seen=set()
    for src,(offset,name,reason,jp) in names.items():
        pc=0x4e0000+offset
        n,last,top,bottom,bank,magic=struct.unpack_from('<BBHHB3s',cart,pc)
        cells,rows=tiles(name)
        check(magic==b'RS3' and n==cells and bank in (0x77,0x78) and last+1==2*INTERIOR[n],
              'Bad move descriptor '+name)
        for pos,row in zip((top,bottom),rows):
            addr=bank<<16|pos
            check(pos+last<65536 and cart[addr:addr+last+1]==row,'Bad move tiles '+name)
        seen.add(name)
    return dict(slots=len(names),distinct=len(seen),sources=dict(Counter(v[2] for v in names.values())))


def verify_panels(cart,right=False):
    from PIL import Image
    key='right' if right else 'moves'
    ids=RIGHT if right else CASES
    for h in (base.SHA,r.sha(cart)):
        p=ROOT/h[:8]/key/'assist'
        log=[s.split() for s in (p/'probe.tsv').read_text().splitlines()]
        check((p/'sha256.txt').read_text().strip()==h and [(int(s[0]),s[1])for s in log]==
              [(i,k) for i in ids for k in ('in','out')],'Incomplete action captures')
    moves=records(cart)
    for start,end in zip(log[::2],log[1::2]):
        src=int(start[0])
        name=moves[src][1]
        n,rows=tiles(name)
        check(start[3:6]==end[3:6]==[f'{src:04X}','0105',f'{n:04X}'] and start[9]==end[9],
              'Action return state')
        buf=bytearray((p/f'{src}in.bin').read_bytes())
        check(len(buf)==2048,'Incomplete action buffer')
        for j,row in enumerate(rows):
            off=0x240+512*j
            check(buf[off:off+len(row)]==bytes.fromhex('005500aa')*(len(row)//4),
                  'Action past border '+name)
            buf[off:off+len(row)]=row
        check(buf==(p/f'{src}out.bin').read_bytes(),'Action buffer mismatch '+name)
        _,ink=redwood_actions.b.layout(name,INTERIOR[n])
        img=Image.open(p/f'{src}.png').convert('RGB')
        x0=32+(216-16*n if right else 0)
        check(all(img.getpixel((x0+x,7+y))==(222,)*3 for x,y in ink),'Missing pixels '+name)
    return len(ids)


def combat(cart):
    dirs=(base.targets.ROOT/base.SHA[:8]/'native/defend',ROOT/r.sha(cart)[:8]/'native/defend')
    def first_round(folder,h):
        buf=(folder/'state.bin').read_bytes()
        check((folder/'sha256.txt').read_text().strip()==h and len(buf)==2308*2800,'Wrong forest replay')
        out=[]
        for i in range(1500):
            row=buf[i*2308:(i+1)*2308]
            if not out or out[-1][1]!=row[:1280]:
                out.append((10401+i,row[:1280]))
        calls=[line.split()[2:4] for line in (folder/'draw.tsv').read_text().splitlines()
               if ' C2CC78 ' in line and int(line.split()[0])<=11900]
        check(calls==[['FD3792','0105'],['FD3864','0105'],['FD2CDE','0105']],'Changed combat actions')
        return out,row
    a,x=first_round(dirs[0],base.SHA)
    b,y=first_round(dirs[1],r.sha(cart))
    check(len(a)==10 and [r for f,r in a]==[r for f,r in b],'Changed battle outcome')
    delta=a[-1][0]-b[-1][0]
    # 7E:F30D and 7E:0914 advance while accepting the next input.
    diff=[(i,k-j) for i,(j,k) in enumerate(zip(x,y)) if j!=k]
    check(diff==[(1280+0x30d,delta),(2304,delta)],'Party or timer mismatch')
    return dict(frames=1500,states=len(a),shifts=[u-t for (t,_),(u,_) in zip(a,b)],ticks=delta)
