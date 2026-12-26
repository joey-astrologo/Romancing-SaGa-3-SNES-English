"""Check the original dream room, its animated display and Muse's recruitment."""
from . import foxglove_muse_run as u,foxglove_pool as pool,foxglove_craft_check as c
from .fennel_preview import STYLE,pic
from .remaster import check
t,r,ROOT=u.t,u.r,u.ROOT


def probes(root=ROOT,*,record=False):
    def previous():
        d=t.d
        prev=d.parent.parent.parent
        return [*prev.f.layers(),prev.o.event(prev.f.read()),*d.parent.parent.layers(),*d.parent.layers(),*d.layers()]
    return pool.probes(root,t,t.d,previous,u.SHA,record=record)


def panels(key):
    p=t.PAGES
    if key in u.DREAM:
        first=p[67682][0]
        second=first+p[67686][0]
        third=second[1:]+p[67688][0]
        pages=[(48,87,b,False)for b in (first,second,third)]
        pages.append((48,111,p[67693][0],False))
        pages.extend((16,71,b,False)for b in p[67705])
        pages.append((16,79,p[67715][u.DREAM[key]],False))
        end=p[67760]
        pages.extend((16,71,b,False)for b in (end[0],end[1][:1],*end[1:]))
        return {tick:[b]for tick,b in zip(u.SLEEP,pages)}
    name={'sarah':'Sarah','thomas':'Thomas','I':'I','WWWWWWWW':'WWWWWWWW'}.get(key,'Luna')
    out={tick:[(16,15,tuple(row.replace('@',name)for row in rows),False)]
         for tick,rows in zip(u.HOME,p[68077])}
    if key!='full':
        out[u.HOME[3]]=[(16,15,p[68101][0],False)]
        out[u.HOME[4]]=out[u.HOME[3]]+[(72,135,p[68110][0],key!='decline'),(72,151,p[68112][0],key=='decline')]
    return out


def pixels(path,tick,items,dream):
    from PIL import Image
    want=set()
    scale=2 if dream else 1
    for x,y,rows,red in items:
        for i,row in enumerate(rows):
            bits=c.latin.compose(row,t.f.batch.FONT)[0]
            want.update((scale*(x+dx)+z,y+16*i+dy,red)for dx,dy in bits for z in range(scale))
    white=(255,255,255)
    with Image.open(path/f't{tick}.png')as im:
        check(im.format=='PNG'and im.size==(scale*256,224),'Unexpected display mode')
        got={(i%im.width,i//im.width,v!=white)for i,v in enumerate(im.convert('RGB').getdata())
             if v in (white,(255,89,90),(255,64,65))}
    return want-got,got-want


def checks(folder,key,digest,en,info):
    tape,shots=u.inputs(key)
    rows=c.wc.kc.read(folder,digest,tape,shots,u.START)
    dream=key in u.DREAM
    def at(tick):
        return rows[tick-u.START]
    def mem(tick):
        data=(folder/f'w{tick}.bin').read_bytes()
        check(at(tick)[13]==r.sha(data),'Unexpected RAM')
        return data
    initial=bytearray((u.SEED/f'w{u.START}.bin').read_bytes())
    for address,(old,new)in u.setup(key,u.START).items():
        check(initial[address:address+len(old)]==old,'Different door setup')
        initial[address:address+len(old)]=new
    check(initial==mem(u.START),'Wrong initial state')
    for tick in (u.WARP,u.TALK):
        now=mem(tick)
        for addr,(_,v)in u.setup(key,tick).items():
            check(now[addr:addr+len(v)]==v,'Changed fixture')
    check(at(u.WARP+(10 if dream else 0))[5]=='753C84','Changed entrance instruction')
    entry,back,n=(139985,143135,0x569)if dream else(139913,{'full':140466,'decline':140836}.get(key,140887),0x573)
    check(at(entry)[1]==f'{n:03X}'and at(entry-1)[7]==at(back)[7]=='0'and
          all(at(i)[7]=='1'for i in range(entry,back)),'Changed conversation time '+key)
    end=mem(len(tape)-1)
    check(rows[-1][2:5]==(['008','280','184']if dream else['301','128','184'])and
          rows[-1][9]=='177'and rows[-1][11]=='2620','Wrong exit or funds')
    if key in ('full','decline'):
        check(end[0xf319]==(6 if key=='full'else 1)and end[0xf489]==0 and
              end[0xf000:0xf300]==mem(u.TALK)[0xf000:0xf300],'Unexpected party change')
    else:
        check(end[0xf319]==2 and end[0xf080:0xf082]==b'\x0f\x0f'and end[0xf489]==10,
              'Muse did not join')
    if dream:
        timers=(140003,140139,140277,140463,140717)
        expected=(0x75e830,0x75e844,0x75e85b,0x75e85c,0x75e880)if en else(
            0xfb7e95,0xfb7e9d,0xfb7ea4,0xfb7ea5,0xfb7eae)
        for tick,pc in zip(timers,expected):
            check(int(at(tick-1)[5],16)!=pc and all(int(at(i)[5],16)==pc for i in range(tick,tick+21)),
                  'Different scripted timing at '+str(tick))
    if en:
        paths=info['paths']
        want={m for (line,idx),data in paths.items()if line in t.LINES[n]
              and (line!=67715 or idx==u.DREAM[key])and (key!='full'or line==68077)for m in data}
        seen={int(row[5],16)for row in rows}&set(info['marks'])
        check(seen==want,'Wrong speaker or recruitment branch')
        for tick,items in panels(key).items():
            lost,extra=pixels(folder,tick,items,dream)
            check(not lost and not extra,f'Wrong ink {key} {tick} missing {len(lost)}, extra {len(extra)}')
    else:
        seen=set()
    return rows,seen


def verify(root=ROOT,*,control=None,image=None):
    base=t.d.read()
    info=t.event(base)
    if control is None:
        control=base
    if image is None:
        image=t.build(base)
        check(r.sha(image)==u.SHA,'Wrong Muse trial')
    check(all(image[p:p+len(d)]==d and control[p:p+len(d)]==base[p:p+len(d)]for p,d in info['edits']),
          'Changed Muse layer')
    check(r.sha((u.SEED/f's{u.START}.bin').read_bytes())=='b017919a5ad46c84a0f1ce23f3566167efd1d91047fd4476e0841c054c3f3ea3',
          'Changed Thomas checkpoint')
    seen=set()
    ticks=images=0
    for key in u.ALL:
        folder=root/key
        old,_=checks(folder/'base',key,r.sha(control),False,info)
        new,hits=checks(folder/'trial',key,r.sha(image),True,info)
        c.wc.gameplay(old,new)
        entry=139985 if key in u.DREAM else 139913
        check(old[:entry-u.START]==new[:entry-u.START],'Changed approach')
        for tick in (u.inputs(key)[1][0],len(u.inputs(key)[0])):
            file=f't{tick}.png'
            check((folder/'base'/file).read_bytes()==(folder/'trial'/file).read_bytes(),'Changed handoff '+key)
        seen.update(hits)
        ticks+=len(new)
        images+=len(panels(key))
    check(seen==set(info['marks']),'Incomplete remap coverage')
    return dict(pairs=len(u.ALL),ticks=ticks,panels=images,marks=len(seen))


def gallery(root=ROOT):
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Muse · Pidona and the dream world</title><style>{STYLE}</style><main>
<small>PIDONA / MUSE / Snes9x</small><h1>Muse and the Dream Eater</h1>
<p>Both scenes use an assisted return to Thomas’s doorway checkpoint. The game loads each original room, places Muse and handles movement and choices. The left and right pictures use identical controller inputs.</p>
<nav><a href="#dream">The dream</a> · <a href="#voices">Eight replies</a> · <a href="#home">The invitation</a></nav>
<h2 id="dream">The dream · 569</h2>
<p>A destination pointer and quest flags select the dream room. The original 512 × 224 display mode doubles each letter horizontally. The pictures below follow the original timed opening and the same button presses through Muse joining the party.</p>''']
    def pair(key,tick,title):
        out.append(f'<h3>{title}</h3><section>')
        for side,name in (('base','Before'),('trial','After')):
            out.append(pic(root,root/key/side/f't{tick}.png',f'{name} · {tick:,}'))
        out.append('</section>')
    for tick,line in zip(u.SLEEP,(67682,67686,67688,67693,67705,67705,67715,67760,67760,67760,67760,67760)):
        pair('dream1',tick,f'Steam {line}')
    out.append('''<h2 id="voices">Eight replies · 67715</h2>
<p>Each comparison below sets the voice flag. Thomas remains on screen. Different heroes explain the serum in their own words.</p>''')
    for key,role in u.DREAM.items():
        pair(key,141560,('Julian','Thomas','Mikhail','Khalid','Sarah','Ellen','Katarina','Monika')[role])
    out.append('''<h2 id="home">The invitation · 573</h2>
<p>Post-quest flags bring Muse home. The first conversation keeps Thomas’s edited name Luna. Separate checks cover the original name, a narrow edit, the widest edit, another lead and a full party.</p>''')
    for tick,title in zip(u.HOME,('68077 · Thanks','68077 · Recovery','68077 · The Dream Eater',
                                 '68101 · An offer to help','68110 and 68112 · Add to party')):
        pair('join',tick,title)
    for key,title in (('I','One letter'),('WWWWWWWW','Eight wide letters'),('thomas','Thomas'),('sarah','Sarah')):
        pair(key,u.HOME[0],title)
    pair('decline',140800,'Never mind')
    pair('full',140990,'The full party returns to the field without an invitation')
    return ''.join(out)+'</main></html>'
