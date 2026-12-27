"""Check setup, destination tiles, eastern map boundaries and ordinary travel."""
from PIL import Image,ImageChops
from . import world_map_run as m
from .remaster import check
w,r=m.w,m.r
REF='ba772c9cdb60e89fc6f05cfa320cf8a336ae47cb63d70a108df306ec0df9f660'


def control():
    c=w.base.read()
    b=w.checkpoint.compose(c,w.base.SHA,w.boundary(c))
    check(r.sha(b)==REF,'Map reference')
    return b


def pair(before,after,key):
    paths=[]
    for cart in (before,after):
        p=m.folder(cart,key)
        check((p/'sha256.txt').read_text().strip()==r.sha(cart),'Map evidence')
        paths.append(p)
    check(paths[0].with_suffix('.keys').read_bytes()==paths[1].with_suffix('.keys').read_bytes(),'Map inputs')
    a,b=[(p/'field.tsv').read_text().splitlines()for p in paths]
    tape=paths[0].with_suffix('.keys').read_bytes()
    start=18540 if key=='sweep' else 18145
    count={'sweep':1024,'travel':1255,'xuan':370,'huang':370}[key]
    check(len(a)==len(b)==count==len(tape)-start,'Map trace length')
    for tick,(left,right) in enumerate(zip(a,b),start):
        x,y=left.split(),right.split()
        check(len(x)==len(y)==15 and int(x[0])==tick and int(x[14])==tape[tick] and
              x[:13]+x[14:]==y[:13]+y[14:],'Map clock, party or controls '+str(tick))
    return paths


def pixels(paths,file,name,x,y,original):
    old,new=[Image.open(p/file).convert('RGB') for p in paths]
    check(old.size==new.size==(256,224),'Region map dimensions')
    ink,width=w.latin.compose(name,w.batch.FONT)
    u=max(16,min(x//8*8,240-16*((width+15)//16)))
    v=min(y//8+1,23)*8-1
    outline={(i+a,j+b) for i,j in ink for a in (-1,0,1) for b in (-1,0,1)}-ink
    for shape,col in ((ink,255),(outline,0)):
        check(all(new.getpixel((u+i,v+j))==(col,)*3 for i,j in shape),'Map pixels '+name)
    diff=ImageChops.difference(old,new)
    diff.paste((0,0,0),(u,v,u+width,v+16))
    left,top,n=original
    diff.paste((0,0,0),(left,top,left+n*16,top+16))
    check(not diff.getbbox(),'Outside map text '+name)


def sweep(paths,names):
    for i,(_,_,_,slot,x,y,_)in enumerate(m.STOPS):
        old,new=[(p/f'{i}.bin').read_bytes()for p in paths]
        name=names[slot]
        data=w.tiles(name)
        n=len(data)//64
        check(len(old)==len(new)==530 and old[17]==new[17]==0 and new[61]==new[66]==n
              and new[70]==max(2,min(x//8,30-n*2)) and new[67]==min(y//8+1,23),'Label position '+name)
        actual=b''.join(new[82+j*32:114+j*32]+new[306+j*32:338+j*32]for j in range(n))
        check(actual==data,'Transfer data '+name)
        pixels(paths,f'{i}.png',name,x,y,(old[70]*8,old[67]*8-1,old[61]))


def east(paths,k,name):
    before,after=[(p/'w18514.bin').read_bytes()for p in paths]
    check(before[0x16a65:0x16a91]==after[0x16a65:0x16a91] and before[0xf000:0xf500]==after[0xf000:0xf500],
          'Eastern destinations or party')
    check(after[0x3a6:0x3a8]==bytes([18,k]) and after[0x3ae:0x3b0]==bytes([4,k]) and
          after[0x16a6a:0x16a91:11]==bytes([43,46,255,255]),'Eastern map end')
    x,y=after[0x16a65+11*k:0x16a67+11*k]
    pixels(paths,'t18515.png',name,x,y,(x,y+7,2))


def travel(paths):
    a,b=[(p/'party.bin').read_bytes()for p in paths]
    check(a==b and len(a)==1255*32,'Party outside play clock')
    for tick in (18540,18960,19010,19060,19120,19399):
        left,right=[(p/f'w{tick}.bin').read_bytes()for p in paths]
        check(left[0x3a0:0x3b0]==right[0x3a0:0x3b0] and
              left[0x13e25:0x13e29]==right[0x13e25:0x13e29],'Cursor '+str(tick))
    check((paths[1]/'field.tsv').read_text().splitlines()[-1].split()[2]=='05F','Myules arrival')
    for tick in (18845,19200,19400):
        check(len({(p/f't{tick}.png').read_bytes()for p in paths})==1,'Map exit')
    pixels(paths,'t18540.png','Loanne',128,88,(128,95,4))
    pixels(paths,'t19099.png','Myules',88,96,(88,103,4))
    return len(a)//32


def stars(cart):
    p=w.ROOT/'stars-parent'
    q=w.ROOT/r.sha(cart)[:8]/'stars'
    for folder,digest in ((p,w.base.SHA),(q,r.sha(cart))):
        check((folder/'image.sha256').read_text().strip()==digest,'Setup evidence')
    log=r.read_trace(p)
    check(r.read_trace(q)==log and log[-1]==(1315,'done','1315') and
          [int(v.split()[0])for _,k,v in log if k in [f'stars{i}'for i in range(5)]]==list(range(5)),
          'Star selection')
    for _,k,_ in log[1:-1]:
        check((p/(k+'.png')).read_bytes()==(q/(k+'.png')).read_bytes(),'Setup '+k)
    return len(log)-2


def verify(cart):
    original=w.base.read()
    ref=control()
    for p,_,d in w.changes(original):
        check(cart[p:p+len(d)]==d,'Map patch')
    check(w.routes(cart)==m.STOPS and len(m.STOPS)==64,'Destination records')
    names=w.places.names(cart)
    sweep(pair(ref,cart,'sweep'),names)
    for i,k in enumerate(('xuan','huang')):
        east(pair(ref,cart,k),i,names[(43,46)[i]])
    ticks=travel(pair(original,cart,'travel'))
    return dict(destinations=len(set(row[3] for row in m.STOPS)),locations=len(m.STOPS),
                setup_screens=stars(cart),travel_ticks=ticks,max_clock_ticks=0,east_entries=4)
