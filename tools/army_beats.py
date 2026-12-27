"""Character cues, army reports, scrolling and manual pauses."""
from . import cowslip as base
from .remaster import check

w,r=base.w,base.r
t,src=w.t,w.src
ROOT=r.WORK/'army-beats'
PAUSES=(66,180,236)


def survey():
    cart=base.read()
    rows=src.roster(cart)
    cases={}
    for i,pc,data in src.directory(cart):
        if rows[i]['group']!='Speech and waits':
            continue
        steps=list(src.commands(data))
        waits=sum(s[1]for j,s in steps if s[0]in(0x25,0x3a))
        delay=sum({0x3b:8,0x2d:16,0x37:64}.get(s[0],0)for j,s in steps)
        cases[i]=[waits+delay+len(steps)+75]
    check(len(cases)==16,'Army speech inventory')
    cases[36]=[13,15,17,19,22,25,31,45]
    return cases


def capture(cart,key):
    t.f.capture(cart,key,root=ROOT,module='tools.army_beats')


def advance(i,tick):
    return i in PAUSES and tick>=48 and tick%48<5


def inspect(cart):
    from PIL import Image
    folder=ROOT/base.SHA[:8]/'survey'
    check((folder/'sha256.txt').read_text()==r.sha(cart)==base.SHA,'Army speech build')
    lines=(folder/'samples.tsv').read_text().splitlines()
    times={}
    frames={}
    for line in lines:
        ident,tick,cursor,block,*_=line.split()
        i=int(ident)
        times.setdefault((i,int(cursor,16)-0xc00000),int(tick))
        frames[i,int(tick)]=cursor
    cases=survey()
    check(len(frames)==len(lines)==sum(t[-1]+1 for t in cases.values())==6082,'Missing frame')
    found={}
    for i,pc,data in src.directory(cart):
        if i in cases:
            ends=[times[i,p] for run in src.runs(pc,data)for p in run]
            check(ends==sorted(set(ends)) and ends[-1]<cases[i][-1],'Unseen text')
            found[i]=ends
    check(set(found)==set(cases) and frames[36,14]=='7f009b','Value cursor')
    # $41 reads a live byte, increments it, and enters the existing number printer.
    check(cart[0x30d7c:0x30d9c]==bytes.fromhex(
        '5a20ca09 a5ac8901d005 adf9818003 adfb81 1a853a643b 20283120a01720d51f'),'Value reader')
    img=Image.open(folder/'36-1.png').convert('RGB')
    ink=[(x,y)for y in range(39,55)for x in range(64,192)if img.getpixel((x,y))==(255,255,255)]
    check(ink and max(x for x,y in ink)-min(x for x,y in ink)<8,'Expected one digit')
    return found


def schedule():
    times=inspect(base.read())
    cases={}
    for i,ticks in times.items():
        if i==36:
            cases[i]=[15]
            continue
        cases[i]=[n+1 for j,n in enumerate(ticks)if j+1==len(ticks)or ticks[j+1]>n+1]
    for i,extras in {66:[93],180:[330,376,464],236:[44,95]}.items():
        cases[i]=sorted(cases[i]+extras)
    return cases


if __name__=='__main__':
    key=t.v.sys.argv[1]
    t.play(key,samples=survey()if key=='survey' else schedule(),advance=advance)
