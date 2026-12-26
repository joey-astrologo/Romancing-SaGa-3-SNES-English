"""Pixel, CPU and game-state checks for the paired Brunnera trial."""
from itertools import zip_longest
import json
from . import brunnera_run as u, haworthia_check as h, dogrose_check as q
from .remaster import check

b,c,r=u.b,h.c,u.r
SIDES=u.h.SIDES
CLIPS=(*u.CLIPS,('frames',153960,165251))
RED_TIMES=(*u.RED,162382,162502)
LATE=((154211,154440),(156177,156407),(161815,161949),(162383,162436),
      (162503,162556),(162951,163082))
MEMORY=tuple(t+j for t in u.RED for j in range(1,25))+tuple(t for a,z in LATE for t in range(a,z+1))
PHASES=(154211,154212,154213,156177,156178,156179,161815,161817,161818,162951,162953,162954)
# Actor, left edge, right edge excluded, top, left and right clear ink margins.
LAYOUT=((0x1597,22,108,151,15,15),(0x15a6,64,108,199,2,2),(None,30,96,7,3,32),
        (0x15a6,30,152,7,21,22),(0x1597,30,136,7,27,28))
PORTS=q.PORTS
SLOTS=((0x91d,0x91e),(0x962,0x968),(0x96a,0x96d),(0x972,0x975),(0x97e,0x97f),
       (0x9a8,0x9ab),(0x9ad,0x9ae),(0x9fa,0x9fd),(0xa77,0xa97),(0x1f30,0x1f66),
       (0x8430,0x8530),(0x8630,0x8730),(0xa830,0xa8d0),(0xaa30,0xaad0),(0xb480,0xb4e0),(0xb680,0xb6e0))
TRANSFER={t:('fd0e04','1305','fd0e04','1307')for t in (154210,156176)}
TRANSFER.update({t:('fd3866','0105','fd3868','0107')for t in (154212,156178)})
TRANSFER.update({t:('fd1183','190b','fd1183','190d')for t in (161814,162950)})
TRANSFER.update({161816:('fd38c0','0105','fd38c1','0107'),162952:('fd38c0','0105','fd38c2','0107')})
TRANSFER.update({t:('fd38c5','0105','fd38be','0105')for t in (161817,162953)})
GRAPHICS=((154210,154248),(156176,156214),(161816,161853),(162382,162435),
          (162502,162555),(162952,162989))


def digests(root):
    return tuple(r.sha(''.join(c.d.digest(root/tag/key)for key in
                      ('cold','frames','mountain','forest','upper/draw','names/draw')).encode())for tag in SIDES)


def fields(old,new,*,start=0):
    """Only the whole-WRAM checksum may differ, at the specified samples."""
    changes=[]
    for tick,(a,z)in enumerate(zip_longest(old,new),start):
        check(a and z,'Missing controller row')
        if a!=z:
            x,y=a.split(),z.split()
            check(len(x)==len(y)==15 and int(x[0])==tick and x[:13]+x[14:]==y[:13]+y[14:],
                  'Gameplay changed at '+str(tick))
            changes.append(tick)
    check(changes==[t for t in MEMORY if start<=t<start+len(old)],'Unexpected WRAM interval')
    return len(changes)


def journey(root,images,tape,shots):
    paths=h.pair(root,'cold')
    h.linked(paths,images,tape)
    files=[(p/'field.tsv').read_bytes().splitlines()for p in paths]
    check(all(len(rows)==len(tape)and all(line.startswith(str(t).encode()+b' ')for t,line in enumerate(rows))
              for rows in files),'Cold trace length')
    changes=fields(*files)
    for t in (*shots,len(tape)):
        check((paths[0]/f't{t}.png').read_bytes()==(paths[1]/f't{t}.png').read_bytes(),'Unexpected cold picture')
    for t in u.COLD:
        x,y=[(p/f's{t}.bin').read_bytes()[:119]for p in paths]
        check(x==y and x[33:37]==b'CPU:'and x[92:96]==b'REG:','Cold CPU drift '+str(t))
    for key,lo,hi in CLIPS:
        for path,rows in zip(paths,files):
            check(rows[lo:hi]==(path.parent/key/'field.tsv').read_bytes().splitlines(),'Detached clip '+key)
    return dict(frames=len(tape),cpu=len(u.COLD),changed=changes,early=sum(t<153960 for t in MEMORY))


def samples(paths,lo,hi):
    points=u.SAMPLES if lo==153960 else u.samples(lo,hi)
    logs=[c.c.log(p,'field.tsv')for p in paths]
    for t in points:
        x,y=[(p/f's{t}.bin').read_bytes()[:119]for p in paths]
        check(all(z[33:37]==b'CPU:'and z[92:96]==b'REG:'for z in (x,y))and (x!=y)==(t in PHASES),
              'CPU phase '+str(t))
    for t in (*points,hi-1):
        a,z=[(p/f'w{t}.bin').read_bytes()for p in paths]
        check(len(a)==len(z)==131072 and all(r.sha(data)==log[t-lo][13]for data,log in zip((a,z),logs)),
              'Detached work RAM')
        check(all(any(left<=i<right for left,right in SLOTS)
                  for i,(x,y)in enumerate(zip(a,z))if x!=y),'Unrelated WRAM '+str(t))
    return len(points)


def expected(old,row):
    if row not in (*u.UPPER,*u.NAMES):
        return old
    i=next(k for k,entry in enumerate(b.SOURCES)if row[1]==entry[2])
    new=bytearray(old)
    # Self-immolation skips セ. Its leftmost outline at x31 would
    # normally set bit zero of the sixth scanline in the preceding
    # tile. Keep the pre-call border and stipple, verified below.
    if i==3:
        check(old[0x230:0x240]==b.h('fc85fc86'*3+'fd85fc86'),'Unrecognized kana spill')
        new[0x23c]=0xfc
    mask=b.mask(i)
    n=len(mask)//2
    for half in (0,1):
        start=b.DST[i]-0x8200+half*512
        new[start:start+n]=mask[half*n:half*n+n]
    return bytes(new)


RED=tuple((t+1,t+(24 if t<153960 else 54),2,b.d.OWNERS[i%5])for i,t in enumerate(RED_TIMES))
TURNS=(*RED,(154215,154248,4,0x1597),(154217,154248,0,0x1597),
        (156181,156214,4,0x1597),(156183,156214,0,0x1597),
        (161820,161853,3,0x15a6),(161823,161853,1,0x15a6),
        (162956,162989,3,0x15a6),(162959,162989,1,0x15a6))
SHOTS=tuple(t+10 for t in RED_TIMES)+(154220,156200,161832,162977)


def painted(old,raw,visible,actor):
    if not visible:
        return old
    out=bytearray(old)
    for i,slot in visible:
        owner,left,right,top,margin,trailing=LAYOUT[i]
        title=b.SOURCES[i][-1]
        ink,border=b.d.p.oc.c.points(title)
        dx=left+margin-min(x for x,y in ink)
        check((owner is None or owner==slot)and actor==f'{slot:04x}'and
              right-1-max(x for x,y in ink)-dx==trailing,'Margins or owner '+title)
        changed=False
        for y in range(16):
            for x in range(left,right):
                pos=(y+top)*512+x*2
                pt=x-dx,y
                was=old[pos:pos+2]
                now=raw[pos:pos+2]
                check((now==c.c.INK)==(pt in ink)and (pt not in border or now==c.c.EDGE),'Wrong ink '+title)
                # Native panels are translucent. The old kana may hide
                # a moving background pixel that becomes visible again.
                check(now==was or pt in ink or pt in border or was in (c.c.INK,c.c.EDGE),
                      'Unrelated panel background '+title)
                changed|=was!=now
                out[pos:pos+2]=now
        check(changed,'Missing panel '+title)
    return out


def movie(root,key,lo,hi,images,tape,export):
    paths=h.pair(root,key)
    h.linked(paths,images,tape[:hi])
    count=samples(paths,lo,hi)
    logs=[c.c.log(p,'boss.tsv')for p in paths]
    ticks=range(lo+1,hi)
    check(all(len(lines)==len(ticks)for lines in logs),'Missing frames')
    streams=[c.c.STREAM(p/'screens.z',114688,ticks)for p in paths]
    windows={}
    for a,z,i,slot in TURNS:
        for t in range(a,z+1):
            windows.setdefault(t,[]).append((i,slot))
    graphics={t for a,z in GRAPHICS for t in range(a,z+1)}|{t+j for t in u.RED for j in range(24)}
    visible=0
    for row,t in enumerate(ticks):
        (at,old),(bt,new)=[next(stream)for stream in streams]
        x,y=[log[row]for log in logs]
        check(at==bt==t and x[:4]==[str(t),'256','224',r.sha(old)]and y[3]==r.sha(new)and
              x[:3]+x[5:9]+x[11:]==y[:3]+y[5:9]+y[11:]and (x[4]!=y[4])==(t in graphics),
              'Changed actor, video or graphics phase '+str(t))
        if t in TRANSFER:
            check(tuple(x[9:11]+y[9:11])==TRANSFER[t],'Different live draw '+str(t))
        else:
            check(x[9:11]==y[9:11],'Changed cursor '+str(t))
        check(painted(old,new,windows.get(t),x[6])==new,'Pixels outside label '+str(t))
        visible+=int(t in windows)
        if t in SHOTS:
            for side,raw in zip(SIDES,(old,new)):
                c.export_picture(root/f'{t}-{side}.png',raw,export)
    return dict(frames=len(ticks),visible=visible,cpu=count,active=[t for t in PHASES if t in ticks])


CLOCKS={'upper':(18,18,-6)+(0,)*16+(146,0,206,482,302,368,296,446,652,530,0),
        'names':(0,0,0)+(-22,)*15+(0,)*41+(8,62,152,404,242,36,102,180,364,276,576,0,36,234,98)}
LINES={'upper':{24,25,26,27,28},'names':{69}}
PINS=('5cbb29dd470e6d2727f9f5d8e80524fb671cd9dfdcfd53237f76e761835fcbfe',
      '851dcf251bb12b94b9f879ecfaefe9928cfbf9d0e6c91bbb8deb74962d99f90b')


def assisted(root,images):
    summary={}
    for group,clocks in CLOCKS.items():
        upper=group=='upper'
        rows=u.cases(upper)
        paths=h.pair(root,group)
        text=''.join(' '.join(f'{v:X}'for v in row)+'\n'for row in rows)
        h.g.requests(paths,text)
        draws=[p/'draw'for p in paths]
        logs=[]
        for path,digest in zip(draws,images):
            h.g.linked(path,digest)
            logs.append(c.c.log(path,'draw.tsv'))
            check(len(logs[-1])==2*len(rows)==2*len(clocks),'Missing calls')
        for i,row in enumerate(rows):
            kind,ptr,bank,owner,origin,width,event,length=row
            call,end=PORTS[kind]
            (a,x),(z,y)=[log[2*i:2*i+2]for log in logs]
            if not width:
                width={0x3864:7,0x38be:8}.get(ptr)
            check(a==z and a[:2]==[str(i+1),call]and a[3:6]==[f'{ptr:04X}',f'{bank:02X}',f'{origin:04X}']
                  and (not width or int(a[6],16)==width)and a[7:9]==[f'{owner:04X}',f'{length:02X}']
                  and a[17]==f'{event:04X}',f'Bad request {group} {i+1}')
            check(x[:2]==[str(i+1),end]and len(x)==len(y)==19 and x[:14]+x[16:]==y[:14]+y[16:]
                  and int(y[14])-int(x[14])==clocks[i]and int(y[15])-int(x[15])==int(i in LINES[group]),
                  f'Different return {group} {i+1}')
            for site in (call,end):
                old,new=[(p/f'{i+1}-{site}.bin').read_bytes()for p in draws]
                check(len(old)==14336 and new==(old if site==call else expected(old,row)),
                      f'Unexpected VRAM transfer {group} {i+1}')
                if row==u.UPPER[2]and site==call:
                    check(old[0x230:0x240]==b.h('fc85fc86')*4,'Pre-existing rail damage')
        summary[group]=dict(calls=len(rows),accepted=len(u.UPPER if upper else u.NAMES),
                            earlier=len(u.prior(upper)),clocks=list(clocks),next_line=[i+1 for i in sorted(LINES[group])])
    return summary


def verify(root,base,trial,tape=None,shots=None,*,pins=PINS,export=False):
    if tape is None:
        tape,shots=b.parent.f.cold_inputs()
    check(b.apply(base)==trial==(root/'test.sfc').read_bytes(),'Wrong overlay')
    check(pins==digests(root),'Unrecognized evidence')
    images=r.sha(base),r.sha(trial)
    result=dict(base=images[0],trial=images[1],controls=r.sha(tape),assisted=assisted(root,images),
                field=journey(root,images,tape,shots))
    result['battle']={key:movie(root,key,lo,hi,images,tape,export)for key,lo,hi in CLIPS}
    return result


def gallery(root):
    review=c.d.review
    page=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<title>Thomas and Charl · Five enemy labels</title><style>{review.STYLE}</style><main>
<small>BRUNNERA / CONTROLLER REPLAY</small><h1>Five enemy labels</h1>
<p>Both sides use the same controller inputs from power-on. Each pair shows the same frame.
Select a picture to see it at its original resolution.</p>
<p>The blue title and attacker name share the original window dimensions. The Goblin target
keeps the three-pixel left inset of other red target labels. All measurements count clear
pixels before and after the white lettering.</p>''']
    later=[(154220,'Wind Dart · 27 / 28 · Kamaitachi · 15 / 15'),
           (156200,'Wind Dart · 27 / 28 · Kamaitachi · 15 / 15'),
           (161832,'Self-immolation · 21 / 22 · Firespit · 2 / 2'),
           (162977,'Self-immolation · 21 / 22 · Firespit · 2 / 2')]
    def row(tick,title):
        page.append(f'<h3>{title} · frame {tick:,}</h3><section>')
        for s,caption in zip(SIDES,('Before','After')):
            page.append(review.pic(root,root/f'{tick}-{s}.png',caption))
        page.append('</section>')
    page.append('<h2>Inside the Archfiend Palace</h2>')
    for tick,title in later:
        row(tick,title)
    page.append('<h2>Goblin · 3 / 32</h2>')
    for n,first in enumerate((162382,*u.EARLY)):
        within=first==162382
        if within:
            page.append('<h3>Thomas and Charl</h3>')
        else:
            page.append(f'<details><summary>Earlier turn {n} · five party positions</summary>')
        for j in range(2 if within else 5):
            tick=first+(120 if within else 90)*j+10
            row(tick,f'Position {j+1}')
        if not within:
            page.append('</details>')
    return ''.join(page)+'</main></html>\n'


def publish(root,base,trial,tape=None,shots=None,*,pins=PINS):
    result=verify(root,base,trial,tape,shots,pins=pins,export=True)
    (root/'index.html').write_text(gallery(root))
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    return result
