"""Check complete frame graphics, timing and unchanged battle state against Willow."""
from PIL import Image
from . import action_birch as actions, action_willow, enemy_willow, regression as r, willow_widths
from .remaster import check


def expected_panel(data,src):
    """Construct from the original border and corners, independent of ROM tile locations."""
    _,_,_,old,pixels,_,_=actions.ACTIONS[src]
    expected=bytearray(data)
    check(len(data)==2048,"Wrong frame size")
    old_edge=64+32*old
    new_edge=64+2*pixels
    for row in (0,1536):
        # Duplicate an actual horizontal edge tile and move the corner.
        a,b=row+old_edge,row+new_edge
        expected[b:b+16]=data[a:a+16]
        expected[a:b]=data[a-16:a]*((b-a)//16)
    for j,strip in enumerate(action_willow.strips(actions.ACTIONS[src][0],(pixels+15)//16)):
        start=512*(j+1)
        border=start+old_edge
        expected[start+64:start+new_edge]=bytes.fromhex("005500aa")*(pixels//2)
        expected[start+64:start+64+len(strip)]=strip
        expected[start+new_edge:start+new_edge+16]=data[border:border+16]
    return bytes(expected)


def verify(control,trial,key):
    a,b=(path/("menus"+key) for path in (control,trial))
    check((a/"actions.tsv").read_bytes()==(b/"actions.tsv").read_bytes(),"Changed command timing")
    check((a/"enemy.tsv").read_text().splitlines()==(b/"enemy.tsv").read_text().splitlines()
          ==enemy_willow.trace(key),"Changed actor timing")
    logs=[[(line.split()[:-1]) for line in (side/"panels.tsv").read_text().splitlines()] for side in (a,b)]
    calls=(b/"actions.tsv").read_text().splitlines()
    check(len(logs[0])==len(logs[1])==len(calls)==2*len(action_willow.EXPECTED[key]),"Missing draws")
    result=[]
    for i,(_,src) in enumerate(action_willow.EXPECTED[key],1):
        pos=2*i-2
        initial,final=logs[0][pos:pos+2]
        want=final.copy()
        if src==0x28b0:
            check(want[-1]=="FF58","Wrong original right alignment")
            want[-1]="FF78"
        check(logs[1][pos:pos+2]==[initial,want] and initial[1]=="C2CC78" and final[1]=="C2CCA4"
              and initial[2]==final[2]==f"{src:04X}","Changed position or timing")
        before=(a/f"panel-{i}-in.bin").read_bytes()
        check(before==(b/f"panel-{i}-in.bin").read_bytes(),"Different incoming frame")
        expected=(a/f"panel-{i}-out.bin").read_bytes()
        shots=[]
        for side in (a,b):
            with Image.open(side/f"action-{i}.png")as im:
                shots.append(im.convert("RGB"))
        if src in actions.ACTIONS:
            label,_,slot,old,pixels,owner,_=actions.ACTIONS[src]
            check(calls[pos].split()[2:]==[f"FD{src:04X}","0105",f"{old:04X}",f"{owner:04X}",f"{slot:02X}"],
                  "Unexpected action owner "+label)
            expected=expected_panel(before,src)
            willow_widths.verify_screen(*shots,label,old*16,pixels,owner==0x153D)
            result.append(dict(label=label,old=old*16,pixels=pixels,frame=int(initial[0]),shot=i))
        else:
            check(shots[0].tobytes()==shots[1].tobytes(),"Changed earlier action")
        check((b/f"panel-{i}-out.bin").read_bytes()==expected and
              (b/f"action-{i}-output.bin").read_bytes()==expected[512:1536],"Incorrect action graphics "+str(i))
    for i in range(1,len(enemy_willow.TURNS[key])+1):
        for suffix in ("input","output"):
            file=f"enemy-{i}-{suffix}.bin"
            check((a/file).read_bytes()==(b/file).read_bytes(),"Changed enemy strip")
        old,new=(Image.open(side/f"enemy-{i}.png").convert("RGB") for side in (a,b))
        if i<=len(action_willow.EXPECTED[key]) and action_willow.EXPECTED[key][i-1][1] in actions.ACTIONS:
            # The corresponding action screenshot has already been checked above.
            for side,im in ((a,old),(b,new)):
                with Image.open(side/f"action-{i}.png") as shot:
                    check(im.crop((24,2,160,28)).tobytes()==shot.convert("RGB").crop((24,2,160,28)).tobytes(),
                          "Action changed between paired screenshots")
            old.paste(new.crop((24,2,160,28)),(24,2))
        enemy_willow.verify_screen(old,new,key,i)
    return result


def video(root,parent,trial):
    from concurrent.futures import ThreadPoolExecutor
    from . import post_combat
    def replay(pair):
        side,build=pair
        dest=root/side
        dest.mkdir(parents=True)
        for key,fixture,digest in (("6E6","willow-windup.lua","sha256.txt"),
                                   ("A16","birch-video.lua","roof.sha256")):
            post_combat.replay(dest,build,key,"menus",wrapper=r.TEST/fixture)
            (dest/digest).write_text(r.sha(build[1]))
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(replay,(("control",parent),("trial",trial))))


def frame_check(left,right,old,new,tick,upload):
    """One contiguous 2 KiB action panel changes in the complete VRAM snapshot."""
    part=slice(0x4000,0x4800)
    check(len(left)==len(right)==65536 and len(old)==len(new)==2048 and old!=new,"Wrong VRAM sample")
    active=tick>=upload
    check((left[part]==old)==active and (right[part]==new)==active,"Wrong upload at "+str(tick))
    expected=bytearray(left)
    if active:
        expected[part]=new
    check(expected==right,f"Changed adjacent graphics at {tick}")


def verify_video(root,parent,trial):
    result=action_willow.verify_transition(root,parent,trial)
    video=root/"video"
    captures=[video/"control",video/"trial"]
    original=[root/"boss/control",root/"boss"]
    for dest,source,build in zip(captures,original,(parent,trial)):
        check((dest/"roof.sha256").read_text()==r.sha(build[1]),"Wrong rooftop cartridge")
        for name in ("trace.tsv","actions.tsv","enemy.tsv"):
            check((dest/"menusA16"/name).read_bytes()==(source/"menusA16"/name).read_bytes(),
                  "Rooftop probe changed "+name)
    uploads=[]
    for key,index,upload in (("6E6",1,8718),("A16",2,9809),("A16",3,10180),
                             ("A16",4,10635),("A16",6,11505),("A16",8,12028)):
        tick,src=action_willow.EXPECTED[key][index-1]
        folder="menus"+key
        action=actions.ACTIONS[src][0]
        panels=[(path/folder/f"panel-{index}-out.bin").read_bytes() for path in original]
        for path,frame in zip(captures,panels):
            check((path/folder/f"action-{index}-output.bin").read_bytes()==frame[512:1536],
                  "Unexpected action staging "+action)
        times=range(8710,8731) if key=="6E6" else range(tick-1,tick+11)
        for t in times:
            left,right=((path/folder/f"{t}.bin").read_bytes() for path in captures)
            frame_check(left,right,*panels,t,upload)
        uploads.append(dict(action=action,frame=upload))
        result["frames"]+=len(times)
    # The third Gwayne turn has no action panel. The actor must still arrive
    # on the same frame and the entire memory image must match.
    name=(root/"boss/menus6E6/enemy-3-output.bin").read_bytes()
    for t in range(9893,9915):
        left,right=((path/"menus6E6"/f"{t}.bin").read_bytes() for path in captures)
        check(left==right and len(left)==65536 and (left[0x6a00:0x6e00]==name)==(t>=9903),
              "Changed final Gwayne upload")
        result["frames"]+=1
    result["uploads"]=uploads
    return result
