"""Private verification for castle, siege and diversion messages."""
from . import army_banner as banner,cleome,checkpoint
from .remaster import check

base,r,t,c,w,a=banner.base,banner.r,banner.t,banner.c,banner.w,banner.a
ROOT=r.WORK/'lantana'
SHA='3e6dcc73141ae7c188978022c2dd777e749bb06ff830d070694f4701f74109cd'
HASHES=base.SHA,SHA
JP=r.sha(r.rom_bytes())
CUSTOM={0:'Luna',9:'WWWWWWWW',10:'I',11:'Jo',12:'Iiiii',13:'Khalid',14:'WHIJKLA'}


def read():
    return checkpoint.staged('Lantana',SHA)


def expected(ident,key,j,players):
    h,i=divmod(ident,256)
    siege=i in banner.SIEGE
    left=65 if siege else 9
    caption='archers' if i==79 else 'trebuchets'
    out=set()
    def put(points,y):
        out.update((x,y*8-1+v) for x,v in points)
    def line(title,y,tight=False):
        put(w.lettering(title,left if siege else 10,tight),y)
    if key=='beats':
        if j<4:
            line(['Battle','Battle re','Battle repo','Battle report!'][j],3)
        else:
            line('Battle report!',3)
            if i==79:
                line('The archers are',5)
                line('ready to fire!',7)
            else:
                top='The trebuchets are'
                line(top[:[2,5,7,9,11,13,14,16,18][min(j-4,8)]],5)
                if j>=13:
                    line('ready to fire!'[:[2,3,5,7,8,10,12,13,14,14][j-13]],7)
        return out
    if h in CUSTOM:
        name=w.lettering(CUSTOM[h],left)
    else:
        name={(x+left-1,y)for x,y in t.m.title(*players[h-1])}
    put(name,3 if siege else 20 if i==51 else 18)
    if siege:
        line('can now deploy',5)
        line(caption+'!',7)
    elif i==51:
        line('succeeds in storming the castle gate!',22)
    elif i==122:
        line('succeeded in maintaining the diversion for',20)
        line('20 hours! The mission is a resounding success!',22,True)
    else:
        line('succeeded in maintaining',20,i==115)
        line('the diversion for '+str(banner.HOURS[i])+' hours!',22,True)
    return out


def check_letters(old,new,area,points,label):
    from PIL import Image,ImageChops
    old,new=[Image.open(path).convert('RGB')for path in (old,new)]
    delta=ImageChops.difference(old,new)
    delta.paste((0,0,0),area)
    check(delta.getbbox()is None,'Changed surrounding graphics '+label)
    x0,y0,x1,y1=area
    white={(x,y)for x in range(x0,x1)for y in range(y0,y1)if new.getpixel((x,y))==(255,255,255)}
    check(points==white,f'{label} lost {len(points-white)} extra {len(white-points)}')


def verify(cart):
    check(r.sha(cart)==SHA,'Lantana hash')
    players=t.m.names(cart)
    counts={}
    pictures=0
    for key,n in [('beats',335),('display',1235),('names',9880),('three',1235)]:
        before,after=cleome.folders(key,a.ROOT,(JP,SHA))
        data=(before/'samples.tsv').read_bytes()
        check(len(data.splitlines())==n and data==(after/'samples.tsv').read_bytes(),'Different battle '+key)
        counts[key]=n
        for ident,times in a.samples(key).items():
            siege=ident%256 in banner.SIEGE
            area=(56,23,200,71)if siege else (8,143,248,191)
            for j,_ in enumerate(times):
                path=f'{ident}-{j}.png'
                check_letters(before/path,after/path,area,expected(ident,key,j,players),f'{key} {ident}/{j}')
                pictures+=1
    return counts,pictures


def previous(hashes=None,match_check=None,extra=()):
    totals={}
    for module,key,n,shots in [(t.m,'matrix',5979,74),(a.s.learn,'matrix',6760,80),
                              (t,'direct',2451,87),(w,'long',2782,99),(c.base.beats,'beats',3053,105),*extra]:
        pair=hashes or (HASHES if key=='matrix' else (c.base.SHA,SHA))
        left,right=cleome.folders(key,module.ROOT,pair)
        log='trace.tsv' if module==t.m else 'samples.tsv'
        data=(left/log).read_bytes()
        current=(right/log).read_bytes()
        check(len(data.splitlines())==n,'Missing battle samples '+key)
        if module==t.m and match_check:
            match_check(data,current)
        else:
            check(data==current,'Earlier battle '+key)
        files=list(left.glob('*.png'))
        check(len(files)==shots and all((right/f.name).read_bytes()==f.read_bytes()for f in files),'Earlier picture '+key)
        name=module.ROOT.name
        if name in totals:
            name+='-'+key
        check(name not in totals,'Repeated recording '+name)
        totals[name]=n
    return totals


def review(cart):
    counts,pictures=verify(cart)
    proof=dict(samples=counts,pictures=pictures,earlier=previous())
    def pair(key,i,j,label):
        return label,*(p/f'{i}-{j}.png' for p in cleome.folders(key,a.ROOT,HASHES))
    items=[pair('display',51,0,'Storming the gate')]
    for i,unit,j in [(79,'Archers',4),(188,'Trebuchets',22)]:
        items.append(pair('beats',i,j,unit+' ready'))
        items.append(pair('display',i,0,unit+' available to Luna'))
    for i,h in banner.HOURS.items():
        items.append(pair('display',i,0,f'Diversion · {h} hours'))
    body="""<p>The army directory now has 139 of 153 messages complete.
    The gate and three diversions use Steam wording. The archer and trebuchet reports
    use drafts for entries without English. The SFC still times the individual sound cues.</p>
    <p>These are assisted Snes9x captures. We compared 12,685 samples with the Japanese
    v1.1 cartridge, checked every white letter in 88 pictures and repeated 21,025 earlier
    samples. The gallery compares Myrtle and Lantana.</p>
    <h2>Shortest and widest names</h2><section>"""
    from .fennel_preview import pic
    for h,label in [(10,'I · one letter'),(9,'Eight Ws'),(12,'Iiiii · five letters'),(14,'WHIJKLA · seven letters')]:
        body+=pic(ROOT,a.ROOT/SHA[:8]/'names'/f'{256*h+51}-0.png',label)
    body+='</section>'
    return 'Siege and diversion reports',body,items,[('Technical notes',r.ROOT/'docs/lantana.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Lantana',ROOT,base,banner.changes,SHA,review))
