"""Replay the forest action draws and the existing inventory and HP cases."""
from concurrent.futures import ThreadPoolExecutor
from . import action_linden as actions, aspen_cases as prior, brook_storage, regression as r
from .remaster import check


def capture(root,parent,trial,*,expected=brook_storage.ASPEN,script="linden_actions.lua"):
    root=root.resolve()
    root.mkdir()
    check(r.sha(parent[1])==expected,"Wrong control image")
    prior.checkpoints(root,parent)
    (root/"source.sha256").write_text(r.sha(parent[1]))
    with ThreadPoolExecutor(3) as pool:
        jobs=[]
        for case in (*prior.FORMATIONS,*prior.DROPS):
            forest=case in prior.FORMATIONS
            state=root/("forest" if forest else "menus6E6")/"start.mss"
            for side,cart in (("control",parent),("trial",trial)):
                jobs.append(pool.submit(prior.run,root/side/case,cart[1],
                    script if forest else "aspen_cases.lua",RS_TEST=str(r.TEST),
                    RS_CASE=case,RS_STATE=str(state)))
        for job in jobs:
            job.result()


def panel(original,source):
    """Rebuild all four rows from the empty native frame and the Bold ink."""
    from . import action_willow
    label,_,_,old,new,_,_=actions.ACTIONS[source]
    check(len(original)==2048,"Wrong action frame size")
    result=bytearray(original)
    # A single Japanese character still gets a three-tile interior.
    left=64
    edge=left+2*max(24,old*16)
    end=left+32*new
    for row in (0,512,1024,1536):
        result[row+end:row+end+16]=original[row+edge:row+edge+16]
        result[row+edge:row+end]=original[row+edge-16:row+edge]*((end-edge)//16)
    for offset,strip in zip((576,1088),action_willow.strips(label,new)):
        result[offset:offset+len(strip)]=strip
    return bytes(result)


def timing(before,after,sources):
    check(len(before)==len(after)==9,"Missing forest actions")
    deltas=[]
    for i,source in enumerate(sources):
        _,_,slot,old,_,actor,_=actions.ACTIONS[source]
        for j,hook in enumerate(("C2CC78","C2CC7C","C2CCA4")):
            a,b=before[i*3+j],after[i*3+j]
            check(a[1:7]==[hook,f"FD{source:04X}","0105",f"{old:04X}",f"{actor:04X}",f"{slot:02X}"],
                  "Unexpected source, actor or alignment")
            expected=a[:-1]
            if source==0x2cd4 and j==2:
                check(expected[-1]=="FF58","Unexpected Shadow Weave position")
                expected[-1]="FF78"
            diff=int(b[-1])-int(a[-1])
            check(expected==b[:-1] and abs(diff)<(1,256,128)[j],"Changed action timing or anchor")
            deltas.append(diff)
    return deltas


def forest(a,b,case):
    from PIL import Image
    from . import willow_widths
    sources=(0x34cc,0x3260,0x2860 if case in ("2","4") else 0x2cd4)
    def rows(folder,name):
        return [line.split() for line in (folder/name).read_text().splitlines()]
    ticks=timing(rows(a,"actions.tsv"),rows(b,"actions.tsv"),sources)
    old=rows(a,"cases.tsv")
    check(old[1]==["formation","10",case] and old[-1][:2]==["11420","000001"],"Incomplete forest replay")
    if sources[-1]==0x2cd4:
        check(old[-2][1:3]==["C2CCA4","FD2CD4"] and old[-2][-1]=="FF58","Missing right anchor")
        old[-2][-1]="FF78"
        # The sampled battle register retains the last offset until another draw.
        if old[-1][-1]=="FF58":
            old[-1][-1]="FF78"
    check(old==rows(b,"cases.tsv"),"Changed forest calls or party values")
    for tick in (10560,10680):
        for kind,size in (("oam",544),("vram",65536)):
            path=f"{tick}-{kind}.bin"
            data=(a/path).read_bytes()
            check(len(data)==size and data==(b/path).read_bytes(),"Changed menu or formation")
    labels=[]
    for i,(src,frames) in enumerate(zip(sources,((10980,10990),(11112,11120),(11340,11350))),1):
        name,_,_,width,new,owner,_=actions.ACTIONS[src]
        filename=f"{i}-C2CC78.bin"
        blank=(a/filename).read_bytes()
        check(blank==(b/filename).read_bytes(),"Changed incoming frame")
        expected=panel(blank,src)
        original=(a/f"{i}-C2CC7C.bin").read_bytes()
        for path,want in ((a,original),(b,expected)):
            for pc in ("C2CC7C","C2CCA4"):
                check((path/f"{i}-{pc}.bin").read_bytes()==want,"Damaged panel "+name)
        for tick in frames:
            vram=f"{tick}-vram.bin"
            x,y=((d/vram).read_bytes() for d in (a,b))
            check(len(x)==65536 and x[0x4000:0x4800]==original and
                  y==x[:0x4000]+expected+x[0x4800:],"Unexpected video transfer "+name)
        if i!=2:
            oam=f"{frames[0]}-oam.bin"
            check((a/oam).read_bytes()==(b/oam).read_bytes() and (b/oam).stat().st_size==544,
                  "Changed sprites "+name)
        shots=[Image.open(folder/f"{frames[0]}.png").convert("RGB") for folder in (a,b)]
        willow_widths.verify_screen(*shots,name,max(width*16,24),new*16,owner<0x1597)
        labels.append(name)
    return dict(labels=labels,max_clock_delta=max(map(abs,ticks)),uploads=6)


def verify(root,parent,trial,*,expected=brook_storage.ASPEN,check_forest=forest):
    from . import field_menu
    check((root/"source.sha256").read_text()==r.sha(parent[1])==expected,"Wrong reference")
    names=field_menu.formations(trial[1])
    result=dict(formations={},drops={})
    sprites=set()
    for key in (*prior.FORMATIONS,*prior.DROPS):
        a,b=(root/side/key for side in ("control","trial"))
        for path,cart in ((a,parent),(b,trial)):
            check((path/"image.sha256").read_text()==r.sha(cart[1]),"Wrong case cartridge")
        def unchanged(filename):
            data=(a/filename).read_bytes()
            check(data==(b/filename).read_bytes(),"Changed "+key+" "+filename)
            return data
        before,after=(unchanged(name+".bin") for name in ("before","after"))
        if key in prior.FORMATIONS:
            label=names[int(key)]
            check(label==prior.FORMATIONS[key] and before[0x322]==after[0x322]==int(key),"Wrong party formation")
            result["formations"][label]=check_forest(a,b,key)
            sprites.add(r.sha(unchanged("10680-oam.bin")))
        else:
            rows=[line.split() for line in unchanged("cases.tsv").decode().splitlines()]
            check(rows[0][:2]==["11000","000000"] and rows[-1][:2]==["11250","000001"],"Truncated replay")
            result["drops"][key]=prior.inventory(key,before,after,rows)
            if key=="hp":
                unchanged("bubble.bin")
                for tick in range(11190,11195):
                    for kind in ("oam","vram"):
                        unchanged(f"{tick}-{kind}.bin")
                unchanged("11192.png")
            if key not in ("packed","full","stack"):
                unchanged("11212.png")
    check(len(sprites)==5,"Missing distinct party positions")
    return result
