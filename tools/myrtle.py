"""Verify the strategy awards against Japanese v1.1 and the earlier name panels."""
from . import army_strategy as strategy, checkpoint, cleome, arnica
from .remaster import check

base,r,t,learn=strategy.base,strategy.r,strategy.t,strategy.learn
ROOT=r.WORK/'myrtle'
SHA='ade7d075c104983ed0fb67d04970e72704556955d2273a6c4c3433fd120fd9ce'
HASHES=base.SHA,SHA
JP=r.sha(r.rom_bytes())


def read():
    return checkpoint.staged('Myrtle',SHA)


def earlier(cart):
    counts={}
    for module,key,trace,n,num,prior in [
            (strategy.c.live,'names','samples.tsv',5265,171,base.SHA),
            (t.f,'matrix','trace.tsv',2551,14,base.SHA),
            (t.m,'battle','trace.tsv',1869,3,base.SHA),
            (t.m,'matrix','trace.tsv',5979,74,arnica.SHA)]:
        a,b=cleome.folders(key,module.ROOT,(prior,SHA))
        pics=list(a.glob('*.png'))
        check(len(pics)==num and all(p.read_bytes()==(b/p.name).read_bytes()for p in pics),'Regression '+key)
        x,y=[(p/trace).read_text().splitlines()for p in (a,b)]
        check(len(x)==len(y)==n,'Missing records')
        if module==t.m:
            # $0409 is name scratch. It is now cleared before DMA.
            for left,right in zip(x,y):
                u,v=left.split(),right.split()
                check(len(u)==len(v)==8 and u[:5]+u[6:]==v[:5]+v[6:],'Matchup state')
        else:
            check(x==y,'Earlier states '+key)
        counts[module.ROOT.name+'-'+key]=n
    dirs=[t.f.ROOT/h[:8]/'awards'for h in HASHES]
    for p,h in zip(dirs,HASHES):
        check(r.sha((p/'test.sfc').read_bytes())==h,'Award playback image')
    a,b=[(p/'samples.tsv').read_text().splitlines()for p in dirs]
    check(len(a)==len(b)==10910,'Earlier award length')
    cpu=0
    for x,y in zip(a,b):
        left,right=x.split(),y.split()
        check(left[:4]+left[6:]==right[:4]+right[6:],'Learned strategy or party changed')
        if int(left[1])>=171:
            check(x==y,'Different state at pause')
        cpu+=left[6]!='-'
    check(cpu==3080,'Missing CPU samples')
    counts['award']=len(a)
    return counts


def lettering(cart,ident,j,names,captains):
    i,k=divmod(ident%65536,256)
    h=ident//65536
    lines=strategy.lines(i)
    if j:
        masks=[strategy.w.lettering(lines[-3],66),strategy.c.label(192,names[k]),strategy.w.lettering(lines[-1],66)]
    elif i%2:
        if 1<=h<=8:
            title=t.m.title(*captains[h-1])
        else:
            title=strategy.w.lettering({0:'Luna',9:'WWWWWWWW',10:'I'}[h],1)
        masks=[{(x+64,y)for x,y in title}]+[strategy.w.lettering(text,66)for text in lines[1:3]]
    else:
        masks=[set(),strategy.w.lettering(lines[0],(257-strategy.w.flow.width(lines[0]))//2)]
    return {(x,23+16*row+y)for row,mask in enumerate(masks)for x,y in mask}


def verify(cart):
    from PIL import Image
    check(r.sha(cart)==SHA,'Wrong award cart')
    names=learn.names(cart)
    captains=t.m.names(cart)
    counts={}
    shots=0
    for key,n in [('leaders',5070),('matrix',6760),('buttons',1290)]:
        a,b=cleome.folders(key,learn.ROOT,(JP,SHA))
        # Some labels draw the third pair of tiles at X=13 during the
        # transfer. On the next sample the cursor must have returned.
        shifts={int(s,16):-1 for s in ('fd576a','fd575e','fd5753','fd5319','fd57be')}
        data=cleome.samples(key,n,shifts,(JP,SHA),learn.ROOT)
        counts[key]=len(data)
        for ident,times in learn.samples(key).items():
            for j,tick in enumerate(times):
                before,after=[Image.open(d/f'{ident}-{j}.png').convert('RGB')for d in (a,b)]
                if key=='buttons':
                    if j:
                        check(before.tobytes()==after.tobytes(),'Did not clear')
                        continue
                    check(data[ident,176][2]!=data[ident,189][2]=='fdc2fb','Lost button')
                base.base.base.same_art(before,after)
                expected=lettering(cart,ident,j or key=='buttons',names,captains)
                seen={(x,y)for y in range(23,71)for x in range(56,200)
                      if (x<192 or y<63)and after.getpixel((x,y))==(255,255,255)}
                check(expected==seen,f'Ink {key} {ident}/{j} lost {len(expected-seen)} extra {len(seen-expected)}')
                arrow=(192,63,200,71)
                check(before.crop(arrow).tobytes()==after.crop(arrow).tobytes(),'Input marker')
                shots+=1
    return dict(awards=6,labels=len(names),pairs=40,samples=counts,art=shots,previous=earlier(cart))


def review(cart):
    proof=verify(cart)
    def pair(text,key,ident,j=0):
        return (text,*(learn.ROOT/h[:8]/key/f'{ident}-{j}.png'for h in HASHES))
    pairs=[pair('Mikhail learns a strategy','leaders',6*65536+11021),
           pair('All eight letters','leaders',9*65536+11521),
           pair('One letter','leaders',10*65536+12062),
           pair('A second strategy','matrix',44*256+44)]
    for i,k in [(43,104),(44,44),(45,26),(46,21),(47,33),(48,106)]:
        pairs.append(pair(str(i)+' · '+strategy.TITLES[i-43]+' strategy','matrix',i*256+k,1))
    pairs.append(pair('After pressing A','buttons',43*256+99,1))
    panels=t.m.ROOT
    pairs.extend(('Matchup · '+name,*(panels/h[:8]/'matrix'/f'panel-{k}.png' for h in HASHES))
                 for name,k in [('Iiiii',60),('WHIJKLA',62)])
    body="""<p>All six strategy awards now use the Steam wording and the live name.
    We checked 40 reward combinations, all eight default commanders, two extreme custom
    names and six button presses against Japanese v1.1. These are assisted Snes9x checks.
    The screenshots compare Scilla and Myrtle. The army directory now has 133 of 153 entries complete.</p>
    <p><strong>Use Myrtle for army playtesting.</strong> In the last two comparisons the earlier black
    screens show a crash. Two typed names could trigger the wide text transfer. All 74
    matchup captures now match the working Arnica build, including 17 custom spellings.</p>"""
    return 'Army strategy awards',body,pairs,[('Technical notes',r.ROOT/'docs/myrtle.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Myrtle',ROOT,base,strategy.changes,SHA,review))
