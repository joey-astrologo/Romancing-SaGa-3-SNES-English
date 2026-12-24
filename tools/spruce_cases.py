"""Compare enemy turns against Linden, including the lower name and upper action."""
from . import batch, battle_brook, brook_storage, latin, linden_cases
from .remaster import check

# Source, text, origin, cell count, actor, WRAM, screen ink origin, settled frames
ATTACKERS=(("1200","Faye","190B","0004","15A6",0xb490,80,199,(10980,10990)),
           ("0B80","Lobo","120C","0003","1597",0xa6a0,88,143,(11112,11120)))


def capture(root,parent,trial):
    linden_cases.capture(root,parent,trial,expected=brook_storage.LINDEN,script="enemy_spruce.lua")


def translated(buffer,origin,addr,name):
    """Erase one tile at left and insert four tiles per row from Bold."""
    result=bytearray(buffer)
    ink=battle_brook.tiles(name,2,False)
    for row in range(2):
        pos=addr-origin+row*512
        check(0<=pos<=len(buffer)-80,"Truncated actor buffer")
        start=len(ink)//2*row+16
        result[pos:pos+80]=bytes.fromhex("005500aa")*4+ink[start:start+64]
    return bytes(result)


def screen(old,new,name,x,y):
    from PIL import Image,ImageChops
    with Image.open(old) as a,Image.open(new) as b:
        control,trial=a.convert("RGB"),b.convert("RGB")
    check(control.size==trial.size==(256,224),"Unexpected actor resolution")
    ink,_=latin.compose(name,batch.FONT)
    edge={(u+i,v+j) for u,v in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for color,points in ((222,ink),(24,edge)):
        shown={(u,v) for u in range(32) for v in range(16) if trial.getpixel((x+u,y+v))==(color,)*3}
        check(shown==points,"Changed actor name or outline "+name)
    diff=ImageChops.difference(control,trial)
    check(diff.getbbox() is not None,"Missing translated actor")
    diff.paste(0,(x-8,y,x+32,y+16))
    check(diff.getbbox() is None,"Changed scene outside "+name)


def clocks(a,b,log,n,limit):
    old,new=([(line.split()) for line in (folder/log).read_text().splitlines()] for folder in (a,b))
    check(len(old)==len(new)==n,"Missing records in "+log)
    delta=[]
    for before,after in zip(old,new):
        diff=int(after[-1])-int(before[-1])
        check(before[:-1]==after[:-1] and abs(diff)<limit,"Changed draw state or timing in "+log)
        delta.append(diff)
    return old,delta


def forest(a,b,case):
    def same(path,size=None):
        data=(a/path).read_bytes()
        check(data==(b/path).read_bytes() and (size is None or len(data)==size),"Changed "+path)
        return data
    trace=[line.split() for line in same("cases.tsv").decode().splitlines()]
    check(trace[1]==["formation","10",case] and trace[-1][:2]==["11420","000001"],"Wrong formation")
    for frame in (10560,10680,10980,11340):
        same(f"{frame}-oam.bin",544)
    for frame in (10560,10680,11340,11350):
        same(f"{frame}-vram.bin",65536)
    names,deltas=clocks(a,b,"lower.tsv",4,32)
    actions,ticks=clocks(a,b,"actions.tsv",9,32)
    sources=("FD34CC","FD3260","FD2860" if case in ("2","4") else "FD2CD4")
    for i,src in enumerate(sources,1):
        for j,hook in enumerate(("C2CC78","C2CC7C","C2CCA4")):
            check(actions[3*(i-1)+j][1:3]==[hook,src],"Unexpected forest action")
            same(f"{i}-{hook}.bin",2048)
    for i,(source,name,origin,cells,actor,addr,x,y,frames) in enumerate(ATTACKERS):
        start,end=source+"-C2C9E2",source+"-C2C9E6"
        for j,key in enumerate((start,end)):
            check(names[i*2+j][1:6]==[key,"FD",origin,cells,actor],"Wrong actor or coordinates")
        check(deltas[2*i]==0,"Different actor entry clock")
        same(start+".bin",0x3800)
        same(start+"-dp.bin",256)
        # The interrupt crosses the Lobo draw. Pin both samples of 09FA–09FB.
        old,new=((path/(end+"-dp.bin")).read_bytes() for path in (a,b))
        if name=="Lobo":
            samples={"10":("a5b3","87b3"),"1":("a5b3","8ab3"),"2":("a8b3","8ab3"),
                     "3":("02b4","e5b3"),"4":("a5b3","87b3")}
            check(len(old)==len(new)==256 and (old[250:252].hex(),new[250:252].hex())==samples[case],
                  "Unexpected Lobo return sample")
            old=old[:250]+new[250:252]+old[252:]
        check(old==new,"Changed direct page on return")
        before,after=((path/(end+".bin")).read_bytes() for path in (a,b))
        check(len(before)==0x3800 and translated(before,0x8200,addr,name)==after,"Wrong attacker staging")
        for frame in frames:
            old,new=((path/f"{frame}-vram.bin").read_bytes() for path in (a,b))
            check(len(old)==65536 and translated(old,0x4200,addr,name)==new,"Changed actor transfer")
            screen(a/f"{frame}.png",b/f"{frame}.png",name,x,y)
    return dict(actors=["Faye","Lobo"],uploads=4,max_clock_delta=max(map(abs,deltas+ticks)))


def verify(root,parent,trial):
    return linden_cases.verify(root,parent,trial,expected=brook_storage.LINDEN,check_forest=forest)
