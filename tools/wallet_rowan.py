"""Exercise both wallet branches and the zero-payment exit without changing game code."""
import os
from pathlib import Path
import subprocess
import tempfile

from . import regression as r, reward_aspen, reward_willow
from .remaster import check

CHECKPOINT=r.WORK/"alder1/rewards/menusA16/amount.mss"
STATE_SHA="d9887fd65a689cb977affc02daa7ba839d519d731dfda16e65e204185e031da3"
ALDER="feeed773ae7de6553f39729eea4918d5e27b98368147c8cf29d4fe2503157541"
HAZEL="7f8519160b46c53e261a2330c3ee82c51740fded3985702172083ea6f76ad705"
CASES={"ordinary":(100,76),"below":(9923,76),"exact":(9924,76),"over":(9925,76),
       "one-left":(9999,76),"full":(10000,76),"zero":(10000,0)}


def run_case(folder,image,key,checkpoint=CHECKPOINT,*,scenario=None,script="wallet_rowan.lua"):
    balance,payment=CASES[key] if scenario is None else scenario
    check(r.sha(checkpoint.read_bytes())==STATE_SHA,"Wrong pre-payment state")
    folder=folder.resolve()
    folder.mkdir(parents=True)
    env={k:v for k,v in os.environ.items() if not k.startswith("RS_")}
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        target=Path(tmp)/"amount.sfc"
        target.write_bytes(image)
        env.update(HOME=tmp,RS_OUT=str(folder),RS_TEST=str(r.TEST),RS_SCENE="A16",
                   RS_STATE=str(checkpoint.resolve()),RS_WALLET=str(balance),RS_PAYOUT=str(payment))
        with (folder/"run.log").open("w") as log:
            subprocess.run([r.MESEN,"--testrunner","--timeout=40",target,r.TEST/script],
                           cwd=tmp,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=60,check=True)
        check(target.read_bytes()==image,"Changed wallet test image")
    (folder/"sha256.txt").write_text(r.sha(image)+"\n"+STATE_SHA+"\n")


def replay(root,base,trial,checkpoint=CHECKPOINT):
    check(r.sha(base)==ALDER,"Expected Alder control")
    for image in (base,trial):
        check_stock(image)
    for key in CASES:
        for side,image in (("control",base),("trial",trial)):
            run_case(root/side/key,image,key,checkpoint)


STOCK={
    # The award cap, the two-row renderer, text and message offsets.
    (0x2E1A2,0x2E1D5):"55bdd3a7cc9c431e8a123a8dd1efdb8fa1cd9ffb593215b16ec64f44938c30e7",
    (0x2CF70,0x2CFDA):"fcda91b5bd2a0e7dd6cc282f60d76ecf8ea52ff1d7ea4bcf748f7ec1752bdb0c",
    (0x3D9AB0,0x3D9AC7):"4b99f16213b8597628f1131b210b5304ce5cb65a470b8119a5b02f93ae9cdf3d",
    (0x3D982E,0x3D9834):"871c9bd0e36031200f55dc48eb85ab8be8278b5c080827799bf6277b5bfedb93",
}


def check_stock(image):
    for (a,b),digest in STOCK.items():
        check(r.sha(image[a:b])==digest,f"Wallet path changed at {a:06X}")


def outcome(balance,payment):
    """Expected amount actually retained and the corresponding display path."""
    check(type(balance) is int and 0<=balance<=10000 and type(payment) is int and 0<=payment<=1000,
          "Out-of-range battle wallet")
    if payment==0:
        return balance,"none"
    total=balance+payment
    return min(10000,total),"ordinary" if total<=10000 else "overflow"


def verify_input(before,after,balance,payment):
    """The snapshot at C2:E1A2 may change only the two fixture words."""
    import struct
    check(len(before)==131072 and struct.unpack_from("<HHH",before,0xF31A)==(100,0,0)
          and struct.unpack_from("<H",before,0x1487)==(76,),"Wrong rooftop reward state")
    expected=bytearray(before)
    struct.pack_into("<H",expected,0xF31A,balance)
    struct.pack_into("<H",expected,0x1487,payment)
    check(after==expected,"Fixture changed other work RAM")


def files_match(a,b,name,size):
    data=(a/name).read_bytes()
    check(len(data)==size and data==(b/name).read_bytes(),"Changed wallet data "+name)
    return data


def compare_screen(a,b,name):
    from PIL import Image
    with Image.open(a/name) as old,Image.open(b/name) as new:
        old,new=old.convert("RGB"),new.convert("RGB")
        check(old.size==new.size==(256,224) and old.tobytes()==new.tobytes(),"Changed screen "+name)
        return new


# Timing anchors cover the compact ordinary draw and both lines of the original overflow message.
PANELS={
    "ordinary":((12439,"C2CF4B","FD9AA4","0409","000C"),(12441,"C2CF4F","FD9AA4","0409","000C")),
    "overflow":((12439,"C2CFAA","FD9AB0","0409","000D"),(12442,"C2CFAE","FD9AB0","0409","000D"),
                (12442,"C2CFBD","FD9ABD","0604","000D"),(12443,"C2CFC1","FD9ABD","0604","000D")),
    "none":(),
}
OVERFLOW={
    "C2CFAA":"e7ffd6a12c8bfe73448a2f0ed8cbfed8cab3946e9f2d746492b7fa76bfb90cd3",
    "C2CFAE":"393af39ff5fecc69c0109f428c9564d8bb8e07c4d17c9f04f9be4b8ca64dbca6",
    "C2CFBD":"393af39ff5fecc69c0109f428c9564d8bb8e07c4d17c9f04f9be4b8ca64dbca6",
    "C2CFC1":"ba352929046aea69467b4d63e5450301329a691dad845c5f2895bdd856cd55a7",
}
SCREENS={
    "overflow":"ea56e5bca47515d98161864255f3653aedcc86cd424b98adf3a9b1480083fa19",
    "ordinary":"bf2c35fa2565db58af78df7047bf0bf96e52dd9b476db75d79263c4bf2c4cc36",
    "none":"fac5fe5e6e2c5046f8d7eb1a1bc1e1ac2ef5c7759a378808fe9c75ca0df7eeb7",
}


def verify_trace(data,balance,payment):
    final,branch=outcome(balance,payment)
    records=[line.split() for line in data.splitlines()]
    check(all(len(row)==17 and row[4:6]==["0","0"] for row in records),"Changed bank or CPU trace")
    samples=[(int(row[0]),int(row[2]),int(row[3])) for row in records if row[1]=="frame"]
    check(samples==[(t,100,0) if t<=12432 else (t,final,payment) for t in range(12405,12481)],
          "Wallet or award changed between hooks")
    hooks=[row for row in records if row[1]!="frame"]
    expected=[(12404,"start"),(12432,"source"),(12432,"input")]
    if payment:
        path=("C2E1CE","C2CF11") if branch=="ordinary" else ("C2E1C6","C2CF70")
        expected.extend((12432,tag) for tag in ("C2E1B2","C2E1BA",*path))
        expected.extend((t,tag) for t,tag,*_ in PANELS[branch])
    done=12461 if payment else 12432
    expected.extend(((done,"C2E1D4"),(12480,"end")))
    check([(int(row[0]),row[1]) for row in hooks]==expected,"Wrong wallet direction or draw timing")
    calls={row[1]:row for row in hooks}
    check(calls["source"][2:4]==["100","76"] and calls["input"][2:4]==[str(balance),str(payment)] and
          calls["source"][6:]==calls["input"][6:] and calls["C2E1D4"][2:4]==[str(final),str(payment)],
          "Wrong wallet intervention or return")
    if payment:
        check(int(calls["C2E1BA"][10],16)==balance+payment,"Unexpected amount before clamping")
        for _,tag,text,pos,cols in PANELS[branch]:
            check(calls[tag][12:16]==[text,pos,cols,"02"] and calls[tag][2:4]==[str(final),"76"],
                  "Changed payment text address or window")
    return done


def verify_overflow(a,b,screen):
    """Compare each row of the Japanese buffer and its two ink planes in the screenshot."""
    for tag,digest in OVERFLOW.items():
        data=files_match(a,b,tag+".bin",2048)
        check(r.sha(data)==digest,"Changed overflow stage "+tag)
    for y in range(32):
        for x in range(24,232):
            p=(y//8)*512+(x//8)*16+2*(y%8)
            shift=7-x%8
            value=((data[p]>>shift)&1)+2*((data[p+1]>>shift)&1)
            pixel=screen.getpixel((x,31+y))
            check((pixel==(222,)*3)==(value==1) and (pixel==(24,)*3)==(value==3),
                  "Wrong overflow ink or outline")
    return data


def verify_case(a,b,key):
    balance,payment=CASES[key]
    final,branch=outcome(balance,payment)
    trace=(a/"wallet.tsv").read_text()
    check(trace==(b/"wallet.tsv").read_text(),"Changed frame, master clock or CPU state")
    done=verify_trace(trace,balance,payment)
    source=files_match(a,b,"source.bin",131072)
    check(r.sha(source)=="092356f2ec71f6d7e81836bd05d465671ea2e6d9fcf04457c54dc47b7fa52410",
          "Changed pre-payment work RAM")
    verify_input(source,files_match(a,b,"input.bin",131072),balance,payment)
    returned=files_match(a,b,"return.bin",131072)
    check(returned[0xf31a:0xf320]==final.to_bytes(2,"little")+bytes(4),"Wrong balance on return")

    shot=12455 if payment else 12440
    for t in (12423,shot,12466,12480):
        files_match(a,b,f"{t}-wram.bin",131072)
        files_match(a,b,f"{t}-vram.bin",65536)
    # Check the previous WP award, including its entire bubble and the outside area.
    calls=["12412 C2CDDE FD9A5E 0D16 0009 00","12413 C2CDE2 FD9A5E 0D16 0009 00"]
    if branch=="ordinary":
        calls.extend(f"{t} {tag} {text} {pos} {cols} 02" for t,tag,text,pos,cols in PANELS[branch])
    for folder in (a,b):
        check((folder/"rewards.tsv").read_text().splitlines()==calls and
              (folder/"gain-frame.txt").read_text().strip()=="12423","Wrong preceding award or payment calls")
        check((folder/"digits.bin").exists()==bool(payment) and
              (not payment or (folder/"digits.bin").read_bytes()==bytes([7,6])),"Wrong formatted amount")
    gain=compare_screen(a,b,"gain.png")
    reward_willow.verify_transfer(a,b,"gain")
    reward_willow.verify_screen(gain,gain,"gain")
    files_match(a,b,"gain-after.bin",1024)

    screen=compare_screen(a,b,f"{shot}.png")
    check(r.sha(screen.tobytes())==SCREENS[branch],"Unexpected payment screen")
    wram=(b/f"{shot}-wram.bin").read_bytes()
    vram=(b/f"{shot}-vram.bin").read_bytes()
    if branch=="ordinary":
        reward_aspen.verify_boss(a,b,76)
        compare_screen(a,b,"reward.png")
        panel=files_match(a,b,"reward-after.bin",1024)
    elif branch=="overflow":
        panel=verify_overflow(a,b,screen)
    else:
        panel=source[0x8a00:0x9200]
        check((b/"12423-vram.bin").read_bytes()[0x4800:0x5000]==panel,"Unexpected payment before zero")
    check(panel==wram[0x8a00:0x8a00+len(panel)]==vram[0x4800:0x4800+len(panel)],"Wrong payment upload")
    return dict(start=balance,offered=payment,retained=final-balance,final=final,branch=branch,
                screen=shot,returned=done,clock_trace=r.sha(trace.encode()))


def verify(root,base,trial):
    hashes=[r.sha(image) for image in (base,trial)]
    check(hashes[0]==ALDER,"Expected Alder control")
    for image in (base,trial):
        check_stock(image)
    results={}
    for key in CASES:
        a,b=(root/side/key for side in ("control","trial"))
        for folder,digest in zip((a,b),hashes):
            check((folder/"sha256.txt").read_text().splitlines()==[digest,STATE_SHA],"Wrong wallet capture")
        results[key]=verify_case(a,b,key)
    return dict(control=hashes[0],trial=hashes[1],checkpoint=STATE_SHA,cases=results)


if __name__=="__main__":
    import argparse
    import json

    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture",type=Path,help="fresh output folder for the 14 serial checkpoint runs")
    mode.add_argument("--recheck",type=Path,help="existing capture folder")
    args=parser.parse_args()
    base=(r.WORK/"alder1/test.sfc").read_bytes()
    trial=(r.WORK/"hazel2/test.sfc").read_bytes()
    check(r.sha(trial)==HAZEL,"Expected Hazel trial")
    if args.capture:
        replay(args.capture,base,trial)
    print(json.dumps(verify(args.capture or args.recheck,base,trial),indent=2))
