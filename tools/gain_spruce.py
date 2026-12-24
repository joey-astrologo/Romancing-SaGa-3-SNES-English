"""Follow the party member position for HP, WP and MP victory messages."""
import struct
from . import aspen_hp, batch, latin, name_entry, party_names, regression as r, reward_birch, reward_willow
from .remaster import check

REPLACEMENTS = {
    0x18DB70:"bfa09a3b8124e8e7f64aa32233c6a697655a78662593ed277760a89d7b0571da",
    0x3DA88C:"c1cd9e591037545721508ff2eec73257c241c349b0782f30a95ca1a469c0c2ae",
}
GUARDS = (
    (0x2CD0F,107,"c98a3c334cbe7c3e434e060574eee11e18621ac967d3f33fed2c7038621f8e05"),
    (0x2CD7A,125,"e1bd9042be8c8e09cbe9b49e9105159564644432e4027bcbc807b14e676f7901"),
    (0x17E5E3,36,"5e223244ecd7199ece2566e7b54a9f6941bbbb5ac5d592cb512a37351c1859f2"),
    (0x3EC1FF,139,"5f8d3368d0bafcd4721beadd2ee1aa19c942ea17b4d4392ef0b5975945e2c3e3"),
)


def edits(image):
    for pos,n,sha in GUARDS:
        check(r.sha(image[pos:pos+n])==sha,"Changed native gain layout")
    check(image[0x3D9A5E:0x3D9A63]==bytes.fromhex("b882b7e1ea"),"Changed gain suffix")
    for row,pos in enumerate((0x2F5F00,0x2F5C0A)):
        wp = image[pos:pos+240]
        hp = 0x2FDFC0+32*row
        mp = 0x2F2862+32*row
        check(wp==reward_willow.strips()[row] and
              wp[16:32]+image[hp:hp+32]+wp[64:224]==aspen_hp.strips()[row] and
              wp[:32]+image[mp:mp+32]+wp[64:]==reward_birch.strips()[row],
              "Changed shared gain tiles")
    blob = name_entry.assemble("gain_spruce")
    code = blob[0x400c:]
    check(not any(blob[71:0x400c]),"Gain helper overflow")
    check(len(code)<=0x32E4+144 and not any(code[90:0x32E4]),"Gain renderer overflow")
    spans = [(0x18DB70,code[0x32E4:].ljust(144,b"\x00")),(0x3DA88C,code[:90])]
    for pos,data in spans:
        check(r.sha(image[pos:pos+len(data)])==REPLACEMENTS[pos],"Changed prior gain handler")
    helper = blob[:71].rstrip(b"\0")
    check(image[0x236880:0x236880+len(helper)]==b"\xff"*len(helper),"Occupied helper")
    return sorted(spans+[(0x236880,helper)])


def apply(image):
    out = bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)] = data
    total = sum(out)&65535
    struct.pack_into("<HH",out,0xFFDC,total^65535,total)
    return bytes(out)


def replay(root,parent,trial_image,checkpoint=None):
    from concurrent.futures import ThreadPoolExecutor
    from . import aspen_cases
    root = root.resolve()
    root.mkdir(parents=True,exist_ok=True)
    if checkpoint is None:
        aspen_cases.checkpoints(root,parent)
        checkpoint = root/"forest/start.mss"
    with ThreadPoolExecutor(2) as pool:
        jobs = []
        for case in CASES:
            for side,image in (("control",parent[1]),("trial",trial_image)):
                jobs.append(pool.submit(aspen_cases.run,root/side/case,image,"gain_spruce.lua",
                                        RS_CASE=case,RS_STATE=str(checkpoint.resolve())))
        for job in jobs:
            job.result()
    return verify(root,parent[1],trial_image)


# Native call frame, return frame, battle actor address, stat, window, old, new.
CASES = {
    "10": ((13114,13114,0x2480,"WP",0x1312,11,12),),
    "1": ((12976,12977,0x2400,"HP",0x0714,70,71),),
    "2": ((12232,12232,0x2380,"WP",0x110C,10,11),
          (12278,12279,0x2480,"HP",0x1313,75,84)),
    "mp": ((12232,12232,0x2380,"MP",0x110C,0,1),
           (12278,12279,0x2480,"HP",0x1313,75,84)),
    "3": ((13229,13230,0x2400,"HP",0x0714,70,71),),
    "4": ((13249,13250,0x2380,"HP",0x110D,85,92),),
}
ACTORS = party_names.NAMES[:5]


def events(d,case):
    party = (d/"party.bin").read_bytes()
    before,after = ((d/file).read_bytes() for file in ("players.bin","end.bin"))
    check(len(party)==640 and party[::128]==bytes((4,0,1,2,3)),"Wrong battle party")
    for data in (before,after):
        check(len(data)==0x46A and data[:640:128]==bytes(range(5))
              and data[0x322]==(2 if case=="mp" else int(case)),"Wrong field party")
    if case=="mp":
        for file,setup,offset in (("pre.bin",party,256),("field.bin",before,128)):
            original = bytearray((d/file).read_bytes())
            check(len(original)==128 and original[0]==1,"Wrong MP actor")
            original[0x2A],original[0x1B],original[0x1D] = 1,250,0
            if file=="pre.bin":
                original[0x34:0x36] = b"\x00\x04"
            check(original==setup[offset:offset+128],"Wrong assisted MP setup")
        check(r.sha((d/"rng.tsv").read_bytes())==
              "8378c623dc651d1dcd99dea84cfb206cee97c7d3e050b51b38eb3831bdc4ee1f",
              "Different growth rolls after MP")
    rows = [row.split() for row in (d/"trace.tsv").read_text().splitlines()]
    check(rows[0][:2]==["9800","000000"] and rows[-1][1]=="000001" and
          [row[11:13] for row in rows if row[1]=="C2DB7C"]==[["0","0"]],"Incomplete fight")
    gains = [row for row in rows if row[1] in ("C2CD9E","C2CDA2","C2CDDE","C2CDE2","C2CE3B","C2CE3F")]
    check(len(gains)==2*len(CASES[case]),"Unexpected growth count")
    changed = []
    for i,(start,end,actor,stat,window,old,new) in enumerate(CASES[case]):
        hp = stat=="HP"
        pc = 0xC2CD9E if hp else 0xC2CDDE
        suffix = window+(4 if hp else 6)
        for j,tick in enumerate((start,end)):
            row = gains[2*i+j]
            check(row[:7]==[str(tick),f"{pc+4*j:06X}",f"{actor:04X}","FD9A5E",
                            f"{window:04X}",f"{suffix:04X}","0008" if hp else "0009"]
                  and (hp or row[7]==("01" if stat=="MP" else "00")),"Wrong party gain timing or position")
        who = party[actor-0x2280]
        changed.append((who,stat,old,new))
    actual = []
    for who in range(5):
        for stat,field,n in (("HP",0x16,2),("WP",0x1B,1),("MP",0x1D,1)):
            p = who*128+field
            a,b = (int.from_bytes(record[p:p+n],"little") for record in (before,after))
            if a!=b:
                actual.append((who,stat,a,b))
    check(actual==changed,"Changed committed growth")
    return changed


def frame(control,trial,image,case,i,change):
    from PIL import Image, ImageChops
    who,stat,before,after = change
    _,end,_,_,window,_,_ = CASES[case][i]
    tick = end+7
    row,col = divmod(window,256)
    tile = struct.unpack_from("<H",image,0x17E5E3+(col&0xFE))[0]
    span = 104 if stat=="HP" else 120
    label = stat+" Increased!"
    ink,width = latin.compose(label,batch.FONT)
    left = (span-width)//2
    strips = reward_willow.text_strips(label,span,left,speech=True)
    for kind,n,base in (("gain",16384,0x200),("vram",65536,0x4000),("oam",544,None)):
        a,b = ((d/f"{tick}-{kind}.bin").read_bytes() for d in (control,trial))
        check(len(a)==len(b)==n,"Incomplete party "+kind)
        expected = bytearray(a)
        if base is not None:
            for j,strip in enumerate(strips):
                pos = base+512*(row+j)+tile
                expected[pos:pos+len(strip)] = strip
        check(b==expected,"Changed party "+kind+" at "+str(tick))
    with Image.open(control/f"{tick}.png") as a, Image.open(trial/f"{tick}.png") as b:
        old,new = a.convert("RGB"),b.convert("RGB")
    check(old.size==new.size==(256,224),"Wrong frame size")
    x0,y0 = tile//2,row*8-1
    for y in range(16):
        for x in range(span):
            expected = (24,)*3 if (x-left,y) in ink else (123,107,90)
            check(new.getpixel((x+x0,y+y0))==expected,"Wrong party gain pixels at "+str(tick))
    diff = ImageChops.difference(old,new)
    check(diff.getbbox() is not None,"Untranslated party gain")
    diff.paste(0,(x0,y0,x0+span,y0+16))
    check(diff.getbbox() is None,"Changed scene outside party gain")
    return dict(frame=tick,actor=ACTORS[who],label=label,before=before,after=after,
                x=x0,y=y0,width=width,available=span)


def verify(root,base_image,trial_image):
    results = {}
    for case in CASES:
        a,b = (root/side/case for side in ("control","trial"))
        for d,image in ((a,base_image),(b,trial_image)):
            check((d/"image.sha256").read_text().strip()==r.sha(image),"Wrong party cartridge")
        files = ("trace.tsv","positions.bin","party.bin","players.bin","end.bin","rng.tsv")
        if case=="mp":
            files += ("pre.bin","field.bin")
        for name in files:
            check((a/name).read_bytes()==(b/name).read_bytes(),"Changed formation "+case+" "+name)
        check((b/"positions.bin").stat().st_size==54,"Truncated battle positions")
        rolls = [row.split() for row in (b/"rng.tsv").read_text().splitlines()]
        check([row[2] for row in rolls if row[1]=="C2DBE6"]==["2280","2300","2380","2400","2480"]
              and rolls[-1][1]=="C2E09C","Incomplete party growth rolls")
        if case=="mp":
            for name,plain,offset in (("pre.bin","party.bin",256),("field.bin","players.bin",128)):
                check((b/name).read_bytes()==(b.parent/"2"/plain).read_bytes()[offset:offset+128],
                      "Different Ellen before MP setup")
        results[case] = [frame(a,b,trial_image,case,i,change)
                         for i,change in enumerate(events(b,case))]
    return results
