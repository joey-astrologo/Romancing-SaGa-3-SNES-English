"""Compact English rendering of the two-line wallet overflow in victory."""
from contextlib import closing
import sqlite3
import struct
from . import batch, latin, name_entry, regression as r, reward_aspen, reward_willow as w, wallet_rowan as baseline
from .remaster import check

REPLACEMENTS={}
CODE=((0x3e38d7,84),(0x3e3e07,68),(0x23ffc1,63),(0x399fc2,62),(0x2e3751,60),
      (0x26afca,54),(0x3ce02a,54),(0x39d7d0,48),(0x26b6cd,51),(0x3e675c,51),(0x2bf4ce,50),(0x2a1fef,49))
STRIPS=((0x2b07d0,39),(0x2a53d4,39),(0x3fee95,39),(0x28c9d7,40),(0x3ffbd8,40),(0x17f5db,37),
        (0x3ff3d8,36),(0x19e17e,34),(0x2a2250,32),(0x18ced4,41),(0x3e9598,41),(0x37ffd6,41),
        (0x2e37e2,40),(0x26e3ba,38),(0x2260db,37),(0x0690de,34),(0x2dc7bf,33),(0x26abe1,31))
ENDINGS=(0x16b8df,0x18d15f,0x24ffdb,0x3d7cdb)
MESSAGE="but could not carry all of them."


def sources(image):
    baseline.check_stock(image)
    check(image[0x2e220:0x2e22d]==bytes.fromhex("c9e803f0059003a9e8038d8714"),
          "Unexpected maximum battle award")
    for start,end,digest in w.ROUTINES:
        check(r.sha(image[start:end])==digest,"Changed payment formatter")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        text,=db.execute("SELECT en FROM strings WHERE category='system' AND id=341").fetchone()
        check(text=="You receive {A_GAINED} aurums,\n"+MESSAGE,"Changed Steam system 341")
    # The shared Rowan reader counts back from the units position at 09D8.
    check(r.sha(image[0x3ff761:0x3ff761+138])=="3ec054c0e653a475572c1c5f4eb2ec081814840c161571bd888433b2c11f8261"
          and r.sha(image[0x2f952d:0x2f956d])=="128329c45e0555822ef99bcc32c087905d7651db614178d511cb42ab85cd154d",
          "Expected right-aligned Rowan amount reader")
    check(r.sha(image[0x3d6174:0x3d6174+75])=="2ffa92e74dac9e6f9501b628aea8e9eff5435d432f42972f2d057592f479102c"
          and image[0x2ddb00:0x2ddd80]==batch.MASKS[44*64:54*64]
          and image[0x2fdef0:0x2fdef5]==bytes((160,176,192,200,216)),"Changed digit tiles or borders")
    check(image[0x23f94c:0x23f95c]==bytes.fromhex("fc85fc86")*4,"Changed left border")
    for addr,strip in zip((0x23f95c,0x2ff85b),w.text_strips("You receive",64,0,speech=False)):
        check(image[addr:addr+128]==strip,"Changed shared receipt text")
    for text in ("aurum,","aurums,"):
        for addr,strip in zip((0x16a660,0x3eef5f),w.text_strips(text,48,2,speech=False)):
            check(image[addr:addr+64]==strip[:64],"Changed shared currency text")


def edits(image):
    sources(image)
    spans=[]
    code=name_entry.assemble("wallet_english")
    check(len(code)<=len(CODE)*256,"Extra wallet code")
    for i,(pos,limit) in enumerate(CODE):
        chunk=code[256*i:256*(i+1)].rstrip(b"\x00")
        check(4<=len(chunk)<=limit and (chunk[-1]==0x6b or chunk[-4]==0x5c),f"Wallet code overflow {i}")
        spans.append((pos,chunk))
    data=b"".join(w.text_strips(MESSAGE,168,0,speech=False))
    for pos,n in STRIPS:
        spans.append((pos,data[:n]))
        data=data[n:]
    check(not data and sum(n for _,n in STRIPS)==672,"Missing lower half")
    for j,text in enumerate(("aurums,","aurum,")):
        for i,raw in enumerate(w.text_strips(text,48,2,speech=False)):
            spans.append((ENDINGS[2*j+i],raw[64:]))
    for pos,raw in spans:
        check(pos+len(raw)<=0x228000 or pos>=0x23f453,"Reserved sprite stream")
        check(image[pos-1:pos+len(raw)]==b"\xff"*(len(raw)+1),f"Wallet bytes occupied at {pos:06X}")
    spans.extend([(0x2cfaa,bytes.fromhex("22d738fe")),(0x2cfbd,bytes.fromhex("22caafe6"))])
    spans.sort()
    check(all(pos+len(raw)<next_pos for (pos,raw),(next_pos,_) in zip(spans,spans[1:])),
          "Overlapping wallet spans or missing terminator")
    return spans


def apply(image):
    result=bytearray(image)
    for pos,data in edits(image):
        result[pos:pos+len(data)]=data
    digest=sum(result)&65535
    struct.pack_into("<HH",result,0xffdc,digest^65535,digest)
    return bytes(result)


CASES={**baseline.CASES,**{f"{label}-{value}":(balance,value)
        for label,balance in (("ordinary",100),("full",10000))
        for value in (1,8,101,1000)}}


def replay(root,control,trial,checkpoint=baseline.CHECKPOINT):
    for key,scenario in CASES.items():
        for side,image in (("control",control),("trial",trial)):
            baseline.run_case(root/side/key,image,key,checkpoint,scenario=scenario,script="wallet_english.lua")


def gallery(root):
    from base64 import b64encode
    rows=['''<!doctype html><html lang="en"><meta charset="utf-8"><title>Victory payments · Rowan</title>
<style>body{margin:2rem auto;padding:0 1rem;max-width:1060px;background:#141c2b;color:#e5ebfa;font:17px/1.45 system-ui}
h1,h2{color:#ffdc9d}h2{margin:2rem 0 0}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0}figcaption{margin:.5rem 0}img{width:100%;image-rendering:pixelated}</style>
<h1>Victory payments</h1><p>The assisted rooftop fight offers 76 aurums. The other amounts are test inputs
set before the game checks the wallet and formats the number. Both cartridges receive the same inputs.
The older display can show incorrect digits even when the amount credited is correct.</p>''']
    for key,title in (("ordinary-1","One aurum"),("ordinary-101","101 aurums"),("ordinary-1000","1,000 aurums"),
                      ("exact","Exactly enough room"),("over","One aurum over the limit"),
                      ("full","Full wallet"),("full-1","Full wallet, one aurum offered"),
                      ("full-1000","Full wallet, 1,000 offered"),("zero","No payment")):
        start,value=CASES[key]
        stop,_=baseline.outcome(start,value)
        tick=12455 if value else 12440
        rows.append(f"<h2>{title}</h2><p>Wallet {start:,} → {stop:,} · Offered {value:,} · Kept {stop-start:,} · Frame {tick}</p><section>")
        for side,label in (("control","Hazel"),("trial","Rowan")):
            encoded=b64encode((root/side/key/f"{tick}.png").read_bytes()).decode()
            rows.append(f'<figure><figcaption>{label}</figcaption><img alt="{title}, {label}" src="data:image/png;base64,{encoded}"></figure>')
        rows.append("</section>")
    output=root/"index.html"
    output.write_text("\n".join(rows)+"</html>")
    return output


# The battle interrupt stores its return PC at 09FA–FC. All four samples
# per side are instructions of the same six-byte wait loop at FE:C16C.
# Order: C2:E1D4, displayed panel, frame 12466, frame 12480.
IRQ={
    "ordinary":("6e6e6e6c","6c6c6c6c"),"exact":("706e6e6c","706e6e6c"),
    "full":("6c6e6e6e","70707070"),"zero":("6e70706e","6e70706e"),
    "ordinary-1":("6e6e6e6c","706e6e6c"),"ordinary-8":("6e6e6e6c","6e6e6e6c"),
    "ordinary-101":("706c6e6c","6c6c6c6c"),"ordinary-1000":("706e6e6c","6c6e7070"),
    "full-1":("70707070","706c7070"),"full-101":("6c6e6e6e","6e6e706c"),
    "full-1000":("70707070","6c6e6e6e"),
}
IRQ["below"]=IRQ["ordinary"]
for _name in ("over","one-left","full-8"):
    IRQ[_name]=IRQ["full"]

# The only other differing work RAM after clearing the panel is below
# the active stack. Pin every byte of that old scratch space by digit count.
STACK={
    1:("41bb0000cfbc0000cfbc800041bb0000cfbc80","41bb00cf00cfbc800041bb00000009dec70b00"),
    2:("41bb0000cfbc0000cfbc800041bb00000009de","cfbc800000cfbc800041bb00000009dec70100"),
    3:("41bb0000cfbc8000cf00cfbc8000cfbc800041","41bb00cfbc800041bb0000cfbc800041bb00cf"),
    4:("41bb0000cfbc0000cfbc800041bb00000009de","41bb00cf00cfbc800041bb00060009dec70f00"),
}


ORDINARY_STACK=("4100cfbc800041bb00780009dec7428c00092f","4100cfbc800041bb000c0009dec7408c00092f")


def rows(amount):
    check(type(amount) is int and 1<=amount<=1000,"Unsupported overflow amount")
    digits=str(amount)
    n=len(digits)
    return ((("You receive",64,0),(digits,8*n,n-1),("aurum," if amount==1 else "aurums,",48,2)),
            ((MESSAGE,168,0),))


def stages(data,amount):
    """Rebuild the first and complete two-line buffers from the approved alphabet."""
    check(len(data)==2048,"Wrong two-line panel size")
    output=bytearray(data)
    results=[]
    for i,fields in enumerate(rows(amount)):
        blocks=[w.text_strips(text,width,left,speech=False) for text,width,left in fields]
        for j in range(2):
            line=b"".join(block[j] for block in blocks)
            start=64+1024*i+512*j
            output[start:start+len(line)]=line
        results.append(bytes(output))
    return results


def overflow_screen(control,trial,amount):
    from PIL import ImageChops
    check(control.size==trial.size==(256,224),"Unexpected overflow resolution")
    ink=set()
    for i,fields in enumerate(rows(amount)):
        pos=32
        for text,width,left in fields:
            points,_=latin.compose(text,batch.FONT)
            ink.update((pos+x+left,31+y+16*i) for x,y in points)
            pos+=width
    outline={(x+i,y+j) for x,y in ink for i,j in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    right=(208,224,232,248)[len(str(amount))-1]
    for value,expected in ((222,ink),(24,outline)):
        seen={(x,y) for x in range(30,right) for y in range(31,63)
              if trial.getpixel((x,y))==(value,)*3}
        check(seen==expected,"Missing or extra overflow pixels")
    diff=ImageChops.difference(control,trial)
    diff.paste(0,(30,31,right,63))
    check(diff.getbbox() is None,"Changed overflow surroundings")
    return len(ink)


def check_frames(a,b,balance,payment):
    final,branch=baseline.outcome(balance,payment)
    def recorded(path):
        lines=[row.split() for row in (path/"wallet.tsv").read_text().splitlines()]
        check(all(len(row)==17 and row[4:6]==["0","0"] for row in lines),"Changed bank or trace")
        samples=[tuple(map(int,(row[0],row[2],row[3]))) for row in lines if row[1]=="frame"]
        check(samples==[(t,100,0) if t<=12432 else (t,final,payment) for t in range(12405,12481)],
              "Unexpected payment or skipped frame")
        return [row[:-1] for row in lines if row[1]!="frame"]
    hooks=recorded(a)
    check(hooks==recorded(b) and len(hooks)>=5,"Wallet hook frames or register values changed")
    expected=[(12404,"start"),(12432,"source"),(12432,"input")]
    if payment:
        n=len(str(payment))
        normal=branch=="ordinary"
        path=("C2E1CE","C2CF11") if normal else ("C2E1C6","C2CF70")
        expected.extend((12432,tag) for tag in ("C2E1B2","C2E1BA",*path))
        if normal:
            t=reward_aspen.TIMES[n-1]
            draws=[(t,"C2CF4B"),(t+2,"C2CF4F")]
        else:
            start,middle,stop=((12439,12441,12443),(12439,12442,12443),
                               (12440,12442,12444),(12440,12442,12444))[n-1]
            draws=[(start,"C2CFAA"),(middle,"C2CFAE"),(middle,"C2CFBD"),(stop,"C2CFC1")]
        expected.extend(draws)
        check(len(hooks)>=7 and int(hooks[4][10],16)==balance+payment and
              hooks[6][12]==f"{0x9d9-n:06X}" and int(hooks[6][15],16)==n,
              "Changed native decimal alignment")
        for folder in (a,b):
            check((folder/"formatted.bin").read_bytes()==bytes(map(int,str(payment))),
                  "Wrong digits before the payment draw")
    else:
        draws=[]
        check(all(not (d/"formatted.bin").exists() for d in (a,b)),"Unexpected zero payment")
    done=12461 if payment else 12432
    expected.extend(((done,"C2E1D4"),(12480,"end")))
    check([(int(row[0]),row[1]) for row in hooks]==expected and
          hooks[1][2:4]==["100","76"] and hooks[2][2:4]==[str(balance),str(payment)] and
          hooks[-2][2:4]==[str(final),str(payment)],"Wrong award path or timing")
    return dict(offered=payment,initial=balance,final=final,retained=final-balance,branch=branch,
                draw_frames=[t for t,_ in draws],returned=done)


def check_memory(a,b,key,stage,*,irq=IRQ):
    balance,payment=CASES[key]
    overflow=baseline.outcome(balance,payment)[1]=="overflow"
    shot=12455 if payment else 12440
    source=baseline.files_match(a,b,"source.bin",131072)
    check(r.sha(source)=="092356f2ec71f6d7e81836bd05d465671ea2e6d9fcf04457c54dc47b7fa52410",
          "Changed pre-payment work RAM")
    baseline.verify_input(source,baseline.files_match(a,b,"input.bin",131072),balance,payment)
    baseline.files_match(a,b,"12423-wram.bin",131072)
    baseline.files_match(a,b,"12423-vram.bin",65536)
    names=("return.bin",f"{shot}-wram.bin","12466-wram.bin","12480-wram.bin")
    for i,name in enumerate(names):
        states=[]
        for j,folder in enumerate((a,b)):
            data=bytearray((folder/name).read_bytes())
            cursor=0xfec100+bytes.fromhex(irq[key][j])[i]
            check(len(data)==131072 and data[0x9fa:0x9fd]==cursor.to_bytes(3,"little"),
                  f"Unexpected interrupt return in {key}/{name}")
            data[0x9fa]=0
            if overflow or payment==76:
                expected=STACK[len(str(payment))] if overflow else ORDINARY_STACK
                if key=="exact":
                    expected=ORDINARY_STACK[0],"4100cfbc800041bb000c0009dec7428c00092f"
                check(data[0x1f33:0x1f46]==bytes.fromhex(expected[j]),"Changed inactive stack")
                data[0x1f33:0x1f46]=bytes(19)
            if i:
                video=(folder/f"{name[:5]}-vram.bin").read_bytes()
                check(len(video)==65536,"Wrong VRAM size")
                if i==1:
                    check(video[0x4800:0x5000]==data[0x8a00:0x9200],"Payment upload mismatch")
                    if payment:
                        video=video[:0x4800]+video[0x4800+len(stage):]
                data.extend(video)
            if i<2 and payment:
                if j:
                    check(data[0x8a00:0x8a00+len(stage)]==stage,"Payment buffer changed after draw")
                data[0x8a00:0x8a00+len(stage)]=bytes(len(stage))
            states.append(data)
        check(states[0]==states[1],"Changed state outside payment panel "+key+"/"+name)


def verify(root,base,trial,*,relocated=False):
    from PIL import Image
    from . import reward_rowan
    check(r.sha(base)==baseline.HAZEL,"Expected Hazel control")
    # Remove just the local edits in memory to verify their complete source
    # dependencies, including the corrected shared Rowan helper.
    if relocated:
        from . import rowan_wallet_relay
        parent=rowan_wallet_relay.prior(trial)
    else:
        parent=bytearray(trial)
    for pos,data in edits(reward_rowan.apply(base)):
        check(parent[pos:pos+len(data)]==data,f"Changed wallet code or graphics at {pos:06X}")
        parent[pos:pos+len(data)]=base[pos:pos+len(data)]
    sources(parent)
    for image in (base,trial):
        check(image[0x3ea03c:0x3ea043]==bytes.fromhex("bf0b00008dfa09") and
              image[0x3ea04c:0x3ea053]==bytes.fromhex("bf0d00008dfc09") and
              image[0x3ec16c:0x3ec172]==bytes.fromhex("a51b8902f0fa"),"Changed battle interrupt sample")
    results={}
    for key,(balance,payment) in CASES.items():
        a,b=(root/side/key for side in ("control","trial"))
        for folder,image in ((a,base),(b,trial)):
            check((folder/"sha256.txt").read_text().splitlines()==[r.sha(image),baseline.STATE_SHA],
                  "Wrong wallet image or checkpoint")
            check((folder/"gain-frame.txt").read_text().strip()=="12423" and
                  (folder/"rewards.tsv").read_text().splitlines()[:2]==[
                      "12412 C2CDDE FD9A5E 0D16 0009 00","12413 C2CDE2 FD9A5E 0D16 0009 00"],
                  "Wrong preceding WP award")
        info=check_frames(a,b,balance,payment)
        gain=baseline.compare_screen(a,b,"gain.png")
        w.verify_transfer(a,b,"gain")
        w.verify_screen(gain,gain,"gain")
        baseline.files_match(a,b,"gain-after.bin",1024)
        tick=12455 if payment else 12440
        with Image.open(a/f"{tick}.png") as before,Image.open(b/f"{tick}.png") as after:
            before,after=before.convert("RGB"),after.convert("RGB")
            if info["branch"]=="ordinary":
                reward_aspen.verify_transfer(a,b,payment)
                stage=(b/"reward-after.bin").read_bytes()
                counts=reward_aspen.verify_screen(before,after,payment)
                info["ink"]=sum(counts.values())
            elif payment:
                data=baseline.files_match(a,b,"C2CFAA.bin",2048)
                first,stage=stages(data,payment)
                check((b/"C2CFAE.bin").read_bytes()==(b/"C2CFBD.bin").read_bytes()==first and
                      (b/"C2CFC1.bin").read_bytes()==stage,"Changed overflow staging bytes")
                info["ink"]=overflow_screen(before,after,payment)
            else:
                stage=b""
                if relocated:
                    rowan_wallet_relay.verify_zero(a,b)
                else:
                    baseline.verify_case(a,b,key)
        check_memory(a,b,key,stage,irq=rowan_wallet_relay.IRQ if relocated else IRQ)
        results[key]=info
    return dict(control=r.sha(base),trial=r.sha(trial),cases=results)
