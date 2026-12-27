"""Private Battle Prep checkpoint and assisted coverage."""
from . import tactics as t,tactics_run as run,checkpoint
from .remaster import check
r,base=t.r,t.base
ROOT=r.WORK/'forsythia'
SHA='0ac3981bbfda008d8ed59e50fe28a1b1912d9375c4da8bc07baa3b05f2833901'
HASHES=base.SHA,SHA


def read():
    return checkpoint.staged('Forsythia',SHA)


def trace(before,after,key):
    left,right=[(folder/'trace.tsv').read_text().splitlines()for folder in (before,after)]
    n=len(run.PLANS[key])*run.STEP
    check(len(left)==len(right)==n*(8 if key=='matrix' else 1),'Run length')
    if key=='preset':
        # This fixture changes the player ID. Compare both sides of the
        # stat refresh, including the one partially completed frame.
        frames={}
        for d,rows in [(before,left),(after,right)]:
            for j in (89,90,91):
                data=(d/f'copy-{j}.bin').read_bytes()
                check(len(data)==4096 and r.sha(data)==rows[j].split()[-1],'Preset frame')
                frames[d,j]=data
        a,b=frames[before,90],frames[after,90]
        check([k for k in range(len(a)) if a[k]!=b[k]]==[30,31,32],'Preset bytes')
        check(a[30:33]==frames[before,91][30:33] and b[30:33]==frames[after,89][30:33],'Partial stat update')
        check(left[90].split()[:-1]==right[90].split()[:-1],'Preset control')
        check(left[:90]+left[91:]==right[:90]+right[91:],'Preset result')
    else:
        check(left==right,'Different state '+key)
    if key in ('swap','ordinary'):
        check(right[-1].split()[3]==('0a060c100204052c' if key=='swap' else '00060c060204052c'),'Formation and tactic')
    if key!='matrix':
        check((before/'end.png').read_bytes()==(after/'end.png').read_bytes(),'Return from Battle Prep')
    return len(left)


def verify(cart):
    from PIL import Image,ImageChops
    check(r.sha(cart)==SHA,'Battle Prep image')
    text,names,labels,ranks,suffix=t.source(cart)
    lists=t.calls.names(cart)
    samples={}
    pictures=0
    seen=set()
    for key,steps in run.CAPTURE.items():
        before,after=base.prior.cleome.folders(key,t.ROOT,HASHES)
        samples[key]=trace(before,after,key)
        for group in range(8 if key=='matrix' else 1):
            for j in steps:
                path=f'{group}-{j}.png'
                im=Image.open(after/path).convert('RGB')
                delta=ImageChops.difference(im,Image.open(before/path).convert('RGB'))
                pictures+=1
                if im.size!=(512,224):
                    check(delta.getbbox()is None,'Field change '+path)
                    continue
                def area(x,y,w,height=16):
                    delta.paste((0,0,0),(x,y,x+w,y+height))
                def ink(s,x,y,n,middle=False,offset=0):
                    actual={(u,v)for u in range(n*16)for v in range(16)
                            if im.getpixel((x+u,y+v))in ((8,8,8),(8,8,131),(255,0,0))}
                    target={(u+offset,v)for u,v in t.pixels(s,n,middle)}
                    check(actual==target,f'{key} {path} {s} lost {len(target-actual)} extra {len(actual-target)}')
                area(128,15,272,17)
                area(144,39,224,32)
                hero=run.CUSTOM.get(group,names[4])
                ink(f'{ranks[group]} {hero}’s {suffix}',160,15,12,True)
                if key=='matrix':
                    orders=[k if k<=44 else 1 for k in range(group*6,group*6+6)]
                    form=group*2%12
                    idx=1 if j==3 else form+j-1 if j in (4,5) else 19+orders[j-8]
                    if j==3:
                        for pos,k in enumerate(orders):
                            ink(lists[67][k],336,79+16*pos,6,True)
                        for pos in range(2):
                            ink(lists[6][form+pos],128,79+16*pos,6,True)
                elif key=='ordinary':
                    idx={3:1,4:3,5:9,7:2,8:31,13:63}[j]
                elif key=='preset':
                    idx=0
                else:
                    idx={5:4,6:13,8:13,15:19,16:35,18:2}[j]
                if idx is not None:
                    seen.add(idx)
                    for k,s in enumerate(t.wrap(text[idx])):
                        ink(s,144,39+k*16,14)
                if j==3:
                    for x,label in zip((64,272),labels):
                        ink(label,x,79,4)
                if key=='swap' and j in (5,6,8,15,16):
                    x=256 if j<10 else 0
                    area(x,79,112)
                    ink('Page',x,79,3,offset=20)
                    area(384 if j<10 else 128,79,96,128)
                if key=='matrix' and j in (4,5):
                    area(384,79,96,32)
                formation=j in (4,5) if key!='swap' else j in (5,6,8)
                tactic=j>=8 if key!='swap' else j in (15,16)
                if key=='preset' or j in (3,7,18):
                    formation=tactic=False
                if not tactic:
                    area(32 if formation else 64,79,80 if formation else 64)
                    area(128,79,96,32)
                if not formation:
                    area(256 if tactic else 272,79,64)
                    area(336,79,96,96)
                if tactic:
                    area(128,79,96,96)
                check(delta.getbbox()is None,f'{path} outside labels {delta.getbbox()}')
    check(seen==set(range(15))|set(range(19,64)),'Missed help '+str(set(text)-seen))
    return dict(samples=samples,pictures=pictures,help_ids=sorted(seen))


def review(cart):
    from .fennel_preview import pic
    proof=verify(cart)
    pairs=[]
    for key,group,j,title in [
        ('ordinary',0,3,'Khalid · Battle Prep'),
        ('ordinary',0,5,'Echo Ctr · formation help'),
        ('ordinary',0,13,'Command Charge · tactic help'),
        ('swap',0,5,'Change a formation · page one'),
        ('swap',0,16,'Change a tactic · page two'),
        ('swap',0,18,'Full Force and Bottom Attack equipped'),
        ('preset',0,3,'Another commander’s preset'),
        ('matrix',5,5,'Human Shield · SFC description and eight W’s'),
        ('matrix',1,10,'Bottom Focus · two lines of help')]:
        pairs.append((title,*(t.ROOT/h[:8]/key/f'{group}-{j}.png'for h in HASHES)))
    body="""<p>Choose Battle Prep at the soldier in Khalid’s camp. The banner follows
    the commander’s title and the name you entered. The heading moves left when the
    cursor enters a list. Counters retain the game’s small digits.</p>
    <p>Both columns use the same controller inputs. The first three pairs use
    the starting roster. Later pairs use assisted setups to reach extra pages,
    swap options and test custom names. Order 00 and Test are reserved slots.</p>
    <p>89 picture comparisons cover 60 help records. Across 7,200 samples,
    the preset test showed one frame with three stat bytes updating later.
    They matched again at the next frame. The other three runs matched throughout.</p>
    <details><summary>All 45 tactics and 12 formation descriptions</summary>"""
    text=t.source(cart)[0]
    lists=t.calls.names(cart)
    for heading,rows,start in [('Formations',lists[6],3),('Tactics',lists[67],19)]:
        body+='<h2>'+heading+'</h2><section>'
        for i in (range(12)if start==3 else range(45)):
            group,j=divmod(i,2 if start==3 else 6)
            shot=t.ROOT/SHA[:8]/'matrix'/f'{group}-{j+(4 if start==3 else 8)}.png'
            body+=pic(ROOT,shot,rows[i]+' · '+text[i+start])
        body+='</section>'
    return 'Battle Prep',body+'</details>',pairs,[('Notes',r.ROOT/'docs/forsythia.md')],proof


if __name__=='__main__':
    print(checkpoint.publish('Forsythia',ROOT,base,t.changes,SHA,review))
