"""Compare the first encounter and field return separately from later roaming."""
import hashlib
import json
import zlib
from PIL import Image, ImageChops

from . import item_forest as forest, pine_party
from .remaster import check

r=forest.r
CONTROL=forest.ROOT/"follow"/"control"
S=forest.STRIDE
MAP=forest.SIZE
SNAPSHOTS=(95,1180,1220,1280,1470)
METADATA="8ccb7ba8b5ee17baa519a7f03b650be5e73bc0ef2ed0bf503545c1cb295eec44"
KEYS="74fd0fe539f0220187afd75752389b36b9f5317a7957e87f4d552c390e2f0985"
EARLY="4b225a5858b05cd5ba9568a0a5793c3949816d98032d7349140d040c19fdfc9b"
# Reviewed item dispatcher, command calls and graphics. Keep the other
# C0-C4 bytes fixed even if the caller supplies additional language edits.
ITEMS=((0x2065b,0x20662),(0x2380f,0x23817),(0x2384b,0x2384f),(0x2cbc7,0x2cbcc),
       (0x5d0000,0x5d04a0),(0x5d0800,0x5d0bc0),(0x5d4000,0x5d4660),
       (0x5e6000,0x5e6042),(0x5e6100,0x5e614c))


def check_image(image,candidate,*,party_digits=True,battle_items=False,extra_edits=()):
    """Require the complete byte image, including checksums, from reviewed inputs."""
    check(r.sha(image)==candidate,"Wrong forest candidate")
    control=forest.control()
    if party_digits:
        source=(pine_party.ROOT/"test.sfc").read_bytes()
        check(r.sha(source)==pine_party.SHA,"Unexpected compact party source")
    else:
        source=control
    check(source[:0xffdc]==control[:0xffdc] and source[0xffe0:0x50000]==control[0xffe0:0x50000],
          "Changed control, RNG or combat code")
    expected=bytearray(source)
    if battle_items:
        labels=(r.WORK/"cypress/resume.sfc").read_bytes()
        check(r.sha(labels)==forest.SHA,"Unexpected Cypress item dispatch")
        for start,end in ITEMS:
            check(source[start:end]==control[start:end],"Conflicting item label data")
            expected[start:end]=labels[start:end]
    for start,data in extra_edits:
        end=start+len(data)
        if 0xffdc<=start<end<=0xffe0 or 0x40ffdc<=start<end<=0x40ffe0:
            continue  # Recomputed below.
        check(0x50000<=start<end<=len(expected),"Unexpected control or RNG bank edit")
        expected[start:end]=data
    check(image==pine_party.pine.join.banner.checksum(expected),"Unapproved forest cartridge difference")


def schedule():
    """Check the replay driver's commands. The captures have no separate input log."""
    encoded=bytearray()
    for i,(_,_,end) in enumerate(forest.EVENTS):
        expected=[(0xf047,bytes((i,8,9,255))),(0xf32a,bytes((i,2)))]
        if i>=5:
            expected.append((0xf020,b"\x31"))
        check(forest.setup(i)==expected,"Changed forest fixture")
        for t in range(1,end+2571):
            key=forest.inputs(t,end)
            check(t<end+1084 or key is None,"Input after exiting the menu")
            encoded.append(255 if key is None else key)
    check(r.sha(encoded)==KEYS,"Unexpected forest controller schedule")
    return len(encoded)


def record(folder,digest,item):
    end=forest.EVENTS[item][2]
    check((folder/"image.sha256").read_text().strip()==digest,"Mismatched forest replay image")
    report=json.loads((folder/"core.json").read_text())
    check(report["core"]=="Snes9x" and report["version"]=="1.63 af870e0" and report["route"]=="forest-item"
          and report["frames"]==end+2570 and
          report["captures"]=={str(k):v for k,v in forest.frames(item,True,None).items()},
          "Unexpected forest route")
    data=zlib.decompress((folder/"party.z").read_bytes())
    check(len(data)==(end+2571-forest.FIRST)*S,"Incomplete forest replay")
    for elapsed in SNAPSHOTS:
        snap=(folder/f"{elapsed}.bin").read_bytes()
        sample=b"".join(snap[a:a+n] for a,n in (*forest.SLICES,(0xd000,4096)))
        check(len(snap)==131072 and forest.sample(data,end+elapsed,0,S)==sample,
              "RAM snapshot does not match the recorded frame")
    return data


def next_battle(data,end):
    """Observe a second transition, slot reload and five enemy records separately."""
    stop=end+2570
    first=next((t for t in range(end+1084,stop+1) if forest.sample(data,t,MAP+0x18,1)!=b"\x01"),None)
    load=next((t for t in range(end+1084,stop+1) if forest.sample(data,t,0x847,4)==b"\xff\x08\x09\xff"),None)
    predicted=first+28 if first is not None else None
    check(load==(predicted if predicted is not None and predicted<=stop else None),
          "Mismatched second encounter transition")
    enemies=None
    if load is not None and load+50<=stop:
        check(forest.hp(data,load)==(0,0,0),"Missing second combat initialization")
        points=[int.from_bytes(forest.sample(data,load+50,0x514+128*j,2),"little") for j in range(5)]
        enemies=[value for value in points if value]
        check(enemies and max(enemies)<0xffff,"Empty or invalid second formation")
    return dict(transition=first,load=load,hp=enemies)


def compare(a,b,item,*,allow_early_return=False):
    """Keep the entire first combat, the party, and the absolute input timeline fixed."""
    spent,cleared,end=forest.EVENTS[item]
    stop=end+2570
    check(len(a)==len(b)==(stop+1-forest.FIRST)*S,"Wrong forest record length")
    first=(end+101-forest.FIRST)*S
    early=a[:first]!=b[:first]
    if early:
        check(allow_early_return and item==4 and r.sha(b[:first])==EARLY,
              f"Changed first fight or return for item {item}")
    old,new=(next_battle(data,end) for data in (a,b))
    cutoff=min(x["transition"] or stop+1 for x in (old,new))
    load=min(x["load"] or stop+1 for x in (old,new))
    roam=None
    for t in range(end+101,stop+1):
        p=(t-forest.FIRST)*S
        left,right=a[p:p+S],b[p:p+S]
        if left==right:
            continue
        if roam is None and left[MAP+0xa20:MAP+0xf20]!=right[MAP+0xa20:MAP+0xf20]:
            roam=t
        check(roam is not None and roam<cutoff,f"Changed state before roaming on frame {t}")
        # The play clock pauses seven ticks after the next encounter starts.
        # Until then all party bytes must match, including the timer.
        check(left[:0x30a]==right[:0x30a] and left[0x30e:0x500]==right[0x30e:0x500],
              f"Changed party, equipment or inventory at {t}")
        if t<cutoff+7 or old["transition"]==new["transition"]:
            check(left[0x30a:0x30e]==right[0x30a:0x30e],f"Changed play timer at {t}")
        if t<load:
            check(left[0x500:0xad2]==right[0x500:0xad2],f"Changed actors, commands or random cursor at {t}")
        check(left[0xad2:MAP]==right[0xad2:MAP],f"Changed event or field coordinates at {t}")
        if t<cutoff:
            check(left[MAP:MAP+0x6b0]==right[MAP:MAP+0x6b0] and left[MAP+0xf20:]==right[MAP+0xf20:],
                  f"Changed field or event data at {t}")
    delta=None if None in (old["load"],new["load"]) else new["load"]-old["load"]
    return dict(spent=spent,field_slot=cleared,field_return=end-int(early),return_delta=-int(early),
                frames=len(a)//S,roaming=roam,control=old,trial=new,next_delta=delta)


def roster(old,new,party):
    """Check six 512×224 Snes9x HP and LP rows against their original numeral shapes."""
    check(old.size==new.size==(512,224) and party[0x319]==6,"Unexpected forest party")
    diff=ImageChops.difference(old,new)
    for slot in range(6):
        y=40+32*slot
        def ink(im,x,n):
            return {(col,row) for row in range(7) for col in range(n) if im.getpixel((x+col,y+row))==(8,8,8)}
        check(ink(old,192,16)==ink(new,176,16),"Changed LP lettering")
        hp=int.from_bytes(party[128*slot+22:128*slot+24],"little")
        lp=party[128*slot+24]&127
        for num,right,left in ((hp,176,128),(lp,240,192)):
            width=16*len(str(num))
            expected={(x-4-6*(x//16),j)for x,j in ink(old,right-width,width)}
            check(expected and ink(new,left,48)==expected,"Wrong compact forest digits")
        box=(128,y,240,y+7)
        check(all(a==b or (8,8,8) in (a,b)
                  for a,b in zip(old.crop(box).getdata(),new.crop(box).getdata())),
              "Changed compact party background")
        diff.paste(0,box)
    check(not diff.getbbox(),"Unexpected changes outside compact party numbers")


def check_shift(deltas):
    paired=[n for n in deltas if n is not None]
    check(not(len(paired)>=2 and paired[0] and len(set(paired))==1),"Consistent next battle shift")


def verify(root,image,*,candidate=pine_party.SHA,party_digits=True,battle_items=False,
           extra_edits=(),screen_checks=None,allow_early_return=False):
    """Use a named check for each additional localized screen, never frame searching."""
    check_image(image,candidate,party_digits=party_digits,battle_items=battle_items,extra_edits=extra_edits)
    check(battle_items or not allow_early_return,"Early return requires the reviewed item build")
    inputs=schedule()
    names=forest.item_attack.p.records(image)
    meta,states,pictures=(hashlib.sha256() for _ in range(3))
    cases=[]
    for i,(_,_,end) in enumerate(forest.EVENTS):
        left,right=CONTROL/str(i),root/"forest"/str(i)
        a,b=record(left,forest.BASE,i),record(right,candidate,i)
        for key in ("core.json",*(f"{j}.bin" for j in SNAPSHOTS)):
            meta.update((left/key).read_bytes())
        check((left/"core.json").read_bytes()==(right/"core.json").read_bytes(),"Changed event checkpoints")
        if candidate==pine_party.SHA:
            check((left/"95.bin").read_bytes()==(right/"95.bin").read_bytes(),"Changed return WRAM")
        states.update(a)
        forest.check_route(a,i,"control")
        report=compare(a,b,i,allow_early_return=allow_early_return)
        report.update(item=i,name=names[i]["name"],changed_later=[])
        party=forest.sample(b,end+198,0,1280)
        for name in sorted(forest.frames(i,True,None).values()):
            old,new=(Image.open(d/(name+".png")).convert("RGB") for d in (left,right))
            pictures.update(old.tobytes())
            check(old.size==new.size,"Wrong forest image dimensions")
            if party_digits and name in ("party","bag"):
                roster(old,new,party)
            elif battle_items and name in ("command","action"):
                forest.label(old,new,report["name"],i,name=="action")
            elif screen_checks and name in screen_checks:
                check(screen_checks[name](i,old,new),"Failed localized forest check for "+name)
            elif old.tobytes()!=new.tobytes():
                at={"back":1220,"roaming":1470,"later":2570}.get(name)
                check(at and report["roaming"] and end+at>=report["roaming"],f"Unexpected image change on {i} {name}")
                report["changed_later"].append(name)
        cases.append(report)
    check((states.hexdigest(),pictures.hexdigest())==forest.PINS["control"] and meta.hexdigest()==METADATA,
          "Unrecognized forest control data")
    check_shift(c["next_delta"] for c in cases)
    return dict(sha256=candidate,frames=sum(c["frames"] for c in cases),inputs=inputs,screen_pairs=104,
                different_roaming=sum(c["roaming"] is not None for c in cases),items=cases)
