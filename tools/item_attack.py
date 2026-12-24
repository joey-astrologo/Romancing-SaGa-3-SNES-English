"""Private battle attack-item names for the 8 MiB prototype."""
import struct
from . import item_wide_potions as w
from .remaster import check

r=w.r
p=w.p
ROOT=r.WORK/"item-attack"
CODE=0x5d4000
HOOKS=((0x2384b,0x00,0x5d0800),(0x2cc41,0x10,0x5d0810),(0x23813,0x60,0x5d0840),(0x2cc78,0x80,0x5d0860))
# Row, SFC width, native frame request, graphical strip width, local offset.
NAMES={5:("Faerie Stone",3,5,5,0x200),6:("Celestial Dust",4,5,5,0x360),7:("Everfrost Crystal",4,7,6,0x4c0)}
CASES={5:"stone",6:"dust",7:"crystal"}


def parent():
    return w.apply(w.parent())


def edits(image):
    check(r.sha(image)==w.TRIAL,"Expected f1e1457c")
    check(image[CODE:CODE+0x700]==image[0x1d4000:0x1d4700],"Occupied attack item mirror")
    code=p.battle_brook.name_entry.assemble("item_attack")
    check(len(code)<=512,"Attack item code overflow")
    result=[(CODE,code)]
    for pos,index,target in HOOKS:
        link=0x5d4180 if index==0x80 else target
        check(code[index:index+4]==b"\x22"+link.to_bytes(3,"little") and image[pos:pos+4]==b'\x22'+target.to_bytes(3,"little"),"Unexpected panel call")
        result.append((pos,b'\x22'+(CODE+index).to_bytes(3,"little")))
    check(code[0x180:].count(bytes.fromhex("2260085d"))==1 and code.endswith(bytes.fromhex("5c60085d")),
          "Changed action fallback")
    check(image[0x2380f:0x23813]==bytes.fromhex("22e00eea"),"Unexpected native underlay")
    result.append((0x2380f,bytes.fromhex("2200415d")))
    rows=p.records(image)
    for item,(name,original,cells,span,off) in NAMES.items():
        row=rows[item]
        check(row["name"]==name and row["cells"]==original and 16*original<row["width"]<=16*span,
              "Changed attack item")
        result.append((CODE+off,p.battle_brook.tiles(name,span,False)))
    return sorted(result)


def apply(image):
    out=bytearray(image)
    for pos,data in edits(image):
        out[pos:pos+len(data)]=data
    total=sum(out)&65535
    for pos in (0xffdc,0x40ffdc):
        struct.pack_into("<HH",out,pos,total^65535,total)
    check(r.sha(out)==TRIAL and sum(out)&65535==total,"Unexpected battle item trial")
    return bytes(out)


TRIAL="f90ff4376dae2c4f1d6050bfc3e956c07534a7b154fdec05a94caf139236794c"
TRACES={5:"d636066e846ee6febee1fafb43374c73692831f12bbce50295c214a25cc826e1",
        6:"a9df6f7c6f8dd169237be31bfede3dcfad74868b063dbdc813dff601a9d6145d",
        7:"bcd8e72d920aa9e27f4fafc1f94274b5b15549debe49a74430085bd73eb7f2a1"}
# Equipped slot clears, damage is applied, observed enemy HP.
DAMAGE={5:[(8577,8621,15736)],6:[(8852,8897,15603),(9512,9557,15206)],
        7:[(8852,8897,15716),(9737,9782,15436)]}
COMMON=[(8290,8297,240),(8464,8471,420),(8853,8857,"action8868"),(9278,9285,1230)]
PANELS={5:[(8290,8296,240),(8578,8581,"action8593")],
        6:COMMON+[(9513,9517,"action9528")],7:COMMON+[(9738,9742,"action9753")]}


def replay(root,image):
    with p.ThreadPoolExecutor(2) as pool:
        jobs=[]
        cart=apply(image)
        for sub,rom in (("control",image),("trial",cart)):
            folder=root.resolve()/sub
            folder.mkdir(parents=True,exist_ok=True)
            for item,case in CASES.items():
                jobs.append(pool.submit(p.weapon.creation_cedar.capture,folder/case,rom,item,driver="item_attack.lua"))
        d=root.resolve()/"trial"/"retained"
        d.mkdir(exist_ok=True)
        for case,index in {**p.CASES,"quality":1,"supreme":2}.items():
            driver="item_potions.lua" if case in p.CASES else "item_wide_potions.lua"
            jobs.append(pool.submit(p.weapon.creation_cedar.capture,d/case,cart,index,driver=driver))
        for case,index in (("balm",1),("panacea",2),("supreme",2)):
            d=root.resolve()/"punch"/case
            d.mkdir(parents=True,exist_ok=True)
            for tag,rom in (("control",image),("trial",cart)):
                jobs.append(pool.submit(p.weapon.creation_cedar.capture,d/tag,rom,index,driver="item_attack_punch.lua"))
        for job in jobs:
            job.result()


def trace(folder,item,digest):
    check((folder/"image.sha256").read_text().strip()==digest and (folder/"initial.srm").read_bytes()==r.fills()["FF"],
          "Unexpected starting cartridge or save")
    check(r.sha((folder/"trace.tsv").read_bytes())==TRACES[item],"Changed damage, input fixture or combat timing")
    rows=r.read_trace(folder)
    combat=p.use.samples(rows,"combat",8099,10147,10)
    target=p.use.samples(rows,"target",8099,10147,8)
    hp=p.use.changes(combat,0)
    check(hp==p.use.changes(target,3)==[(8099,16000)]+[(f,h) for _,f,h in DAMAGE[item]],
          "Changed Gwayne HP")
    check(all(v[4:]==(0,0,0,0) for _,v in target),"Extra targets")
    targets=dict(target)
    for j,(use,frame,health) in enumerate(DAMAGE[item]):
        check(targets[use][:3]==(item+5,128,255) and targets[frame][:4]==(item+5,128,0,health),
              "Incorrect attack target")
        check(p.use.changes(combat,7+2*j)==[(8099,item),(use,255)],"Wrong item consumption")
    if item==5:
        check(p.use.changes(combat,9)==[(8099,item)],"Consumed extra stone")
    return [hp[j][1]-hp[j+1][1] for j in range(len(hp)-1)]


def vram(old,new,item):
    name,original,cells,span,_=NAMES[item]
    data=p.battle_brook.tiles(name,span,False)
    half=len(data)//2
    pad=bytes.fromhex("005500aa")*4 if cells==7 else b""
    rail=bytes.fromhex("ffffff00ff00ffff")
    edge=bytes.fromhex("fc84")*8
    count=0
    for start,upload,key in PANELS[item]:
        base=0x4200 if isinstance(key,str) else 0x4800
        for frame in range(start+1,start+13):
            a,b=[(d/f"{frame}.vram").read_bytes() for d in (old,new)]
            check(len(a)==len(b)==65536,"Missing VRAM snapshot")
            expected=bytearray(a)
            if frame>=upload:
                stop=base+64+32*original
                extra=half+len(pad)-16-32*original
                for j in (0,1):
                    pos=base+512*j+48
                    check(a[stop+512*j:stop+512*j+16]==edge,"Wrong native edge")
                    line=data[j*half:(j+1)*half]+pad+edge
                    expected[pos:pos+len(line)]=line
                for y in (-504,1024):
                    end=stop+y
                    for offset in range(0,extra,16):
                        expected[end+offset:end+offset+8]=rail
                    expected[end+extra:end+extra+8]=a[end:end+8]
            check(expected==b,f"Changed upload or adjacent tiles on {frame}")
            count+=1
    return count


def screen(old,new,item,key):
    a,b=[p.use.shot(folder,key) for folder in (old,new)]
    name,_,cells,span,_=NAMES[item]
    action=isinstance(key,str)
    x,y=(248-16*cells,7) if action else (32,31)
    width=104 if cells==7 else 80
    ink,_=p.battle_brook.latin.compose(name,p.battle_brook.batch.FONT)
    outline={(i+dx,j+dy) for i,j in ink for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))}-ink
    for color,wanted in (((222,222,222),ink),((24,24,24),outline)):
        got={(i,j) for i in range(-2,width) for j in range(16) if b.getpixel((x+i,y+j))==color}
        check(got==wanted,"Wrong "+name+" outline or ink")
    if key!=1230:  # A spell effect continues behind the second command.
        diff=p.ImageChops.difference(a,b)
        diff.paste(0,(x-8,3,254,27) if action else (30,27,32+width+6,51))
        check(not diff.getbbox(),"Changed surrounding pixels on "+str(key))
    return len(ink)


def calls(old,new,item):
    target=f"FD{640+8*item:04X}"
    _,orig,cells,_,_=NAMES[item]
    a,b=([s.split() for s in (d/"draw.tsv").read_text().splitlines()] for d in (old,new))
    check(len(a)==len(b)==(95 if item==5 else 99),"Unexpected number of text reads")
    measure=draw=0
    for prev,now in zip(a,b):
        f,pc,source=prev[:3]
        if prev[4]!=now[4]:
            check((int(prev[4],16),int(now[4],16))==(orig,cells),"Unexpected width state")
            prev[4]=now[4]
        if source==target:
            if pc in ("C2384F","C2CC45"):
                check(int(prev[8],16)==0x200+orig,"Unexpected source width")
                prev[8]=f"{512+cells:04X}"
                measure+=1
            if pc in ("C23817","C2CC7C"):
                check(int(now[4],16)==cells and now[6]=="08","Incorrect restored record length")
                draw+=1
            if pc in ("FEAADA","FEB585") and (item==5 or (item==7 and prev[3]=="0404")) and prev[4]==f"{cells:04X}":
                if prev[6]!=now[6]:
                    check((prev[6],now[6])==("08","02"),"Unexpected temporary underlay")
                    prev[6]="02"
            if item==7 and pc in ("C2CC78","FEAADA") and prev[8]=="84FD":
                prev[8]="85FD"  # native frame builder reaches the next staging page
            if item==7 and pc=="C23813" and f=="8292":
                prev[0]="8291"  # intermediate draw only, C23817 must still match
        if item==6 and source=="7EF301" and pc in ("FEAADA","FEB585") and f=="9282":
            prev[0]="9283"  # actor name staging, checked in video RAM
        check(prev==now,"Changed draw, actor or timing on "+f+" "+pc)
    check(measure==draw==len(PANELS[item]),"Missing attack label")
    return len(a)


def punch(root,case):
    start=10009 if case=="supreme" else 9919
    old,new=(root/"punch"/case/tag for tag in ("control","trial"))
    tiles=p.battle_brook.tiles("Punch",3,False)
    for d,digest in ((old,w.TRIAL),(new,TRIAL)):
        if case=="supreme":
            w.trace(d,2,digest)
        else:
            p.trace(d,case,digest)
    for offset in range(18):
        a,b=[(folder/f"{start+offset}.vram").read_bytes() for folder in (old,new)]
        check(len(a)==65536 and a==b,"Changed Punch transfer on "+case)
        for j,base in enumerate((0x4830,0x4a30)):
            check((a[base:base+112]==tiles[j*112:(j+1)*112])==(offset>=9),"Unexpected Punch appearance")
    return start+9


def verify(root=ROOT,prior=w.ROOT):
    check(r.sha(apply(parent()))==TRIAL,"Stale item build")
    report={}
    for item,case in CASES.items():
        old,new=(root/tag/case for tag in ("control","trial"))
        damage=trace(old,item,w.TRIAL)
        check(trace(new,item,TRIAL)==damage,"Changed damage")
        count=calls(old,new,item)
        frames=vram(old,new,item)
        shots=[screen(old,new,item,k) for _,_,k in PANELS[item]]
        samples=p.use.snapshots(old,new,case)
        if item!=5:
            for f in (330,510):
                check(p.use.shot(old,f).tobytes()==p.use.shot(new,f).tobytes(),"Changed Gwayne targeting")
        report[case]=dict(damage=damage,draws=count,vram=frames,ink=shots,snapshots=samples)
    for key in (*p.CASES,"quality","supreme"):
        old=prior/("retained" if key in p.CASES else "trial")/key
        new=root/"trial/retained"/key
        if key in p.CASES:
            hp=p.trace(new,key,TRIAL)
        else:
            hp=w.trace(new,1 if key=="quality" else 2,TRIAL)
        expected=(old/"draw.tsv").read_text()
        if key in ("supreme","balm","panacea"):
            f=10012 if key=="supreme" else 9922
            prefix=f"{f} C23817 FD9A0D "
            check(expected.count(prefix)==1,"Missing Punch draw")
            expected=expected.replace(prefix,f"{f+1} C23817 FD9A0D ")
        check(expected==(new/"draw.tsv").read_text(),"Changed prior potion text calls")
        for f in (240,330,420,510,("action580" if key in ("balm","panacea") else 780)):
            check(p.use.shot(old,f).tobytes()==p.use.shot(new,f).tobytes(),"Changed earlier potion pixels")
        samples=p.use.snapshots(old,new,key)
        report[key]=dict(hp=hp,snapshots=samples)
        if key in ("supreme","balm","panacea"):
            report[key]["punch_frame"]=punch(root,key)
    return report


def gallery(root,report):
    html=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width"><title>Attack items · battle trial</title>
<style>body{max-width:1100px;margin:2rem auto;padding:0 1.25rem;background:#121926;color:#f6f3ee;font:17px/1.55 system-ui}
h1,h2{color:#ffe1a8;margin-bottom:.4rem}p{max-width:76ch}
section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0}figcaption{color:#d7e2ec;margin-bottom:.5rem}img{image-rendering:pixelated;width:100%;height:auto}
@media(max-width:660px){section{grid-template-columns:1fr}}</style>
<h1>Attack items in battle</h1><p>Private Mesen captures. The before and after views use the same controller sequence
and the same equipment against Gwayne. Open any image to view the original.</p>''']
    for item,case in CASES.items():
        label=NAMES[item][0]
        hits=" and ".join(str(x) for x in report[case]["damage"])
        timing=("The attack begins directly on this route." if item==5 else
                "The player cancels targeting, selects the item again and confirms.")
        html.append(f"<h2>{label}</h2><p>{timing} Gwayne takes {hits} damage in both runs.</p>")
        for title,key in (("Command",240),("Action",PANELS[item][1 if item==5 else 2][2])):
            html.append("<section>")
            for sub,text in (("control","Before"),("trial","After")):
                path=f"{sub}/{case}/{key}.png"
                html.append(f'<figure><figcaption>{title} · {text}</figcaption><a href="{path}">'
                            f'<img src="{path}" alt="{label} {title} {text}"></a></figure>')
            html.append("</section>")
    html.append('''<h2>Target and damage</h2><section>
<figure><figcaption>Gwayne selected · Everfrost Crystal</figcaption>
<img src="trial/crystal/330.png" alt="Gwayne targeted"></figure>
<figure><figcaption>397 damage · Celestial Dust</figcaption>
<img src="trial/dust/960.png" alt="Gwayne takes 397 damage"></figure></section>
<p>The encounter and equipped slots use a test setup. HP, turn order and item consumption run in game.
The numbers here describe one fight. Other enemies and formations remain untested.</p></html>''')
    (root/"index.html").write_text("".join(html))
    (root/"report.json").write_text(p.json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    gallery(ROOT,verify())
