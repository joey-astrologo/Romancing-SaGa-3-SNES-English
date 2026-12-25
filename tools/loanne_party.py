"""Private companion conversation. Neither released Dogwood nor the gate candidate includes this."""
import ctypes
import json
from pathlib import Path
import sys
from unittest.mock import patch

from . import loanne_gate as gate
from .remaster import check

p,a,r,h=gate.p,gate.a,gate.r,gate.h
PARENT=gate.SHA
SOURCE=gate.ROOT/"evidence/test.sfc"
ROOT=gate.ROOT/"party"
SLOT=gate.SLOT-10
START=0x536430
SPEECH=("I am not to enter Loanne.","Let us part ways here.")
CHOICES=("Part ways with Katarina.","Do not enter Loanne.")


def compile_event(base):
    _,en=gate.source()
    check(en[50728]==[SPEECH[0],"*newline",SPEECH[1],"*pause",""]
          and en[50735]==[CHOICES[0],"*newline"]and en[50737]==[CHOICES[1]],"Wrong companion text")
    orig=r.rom_bytes()
    check(base[0x3b33d3:0x3b34a9]==orig[0x3b33d3:0x3b34a9]and base[SLOT:SLOT+10]==bytes(10),
          "Changed 494/495")
    check(base[0x536426:0x536800]==orig[0x136426:0x136800]==base[0x136426:0x136800] and
          a.event_direct.SLOT.unpack_from(base,gate.SLOT)==(0x63c0,0x53,0x6426),"Occupied companion storage")
    bits=p.x.markers(base)
    check(len(bits)==1832 and not any(base[0x540c86:0x540d00]),"Changed companion bitmap")
    script=bytearray(base[0x3b33d3:0x3b340b])
    marks=[]
    def pc():
        return START+len(script)
    def add(line,n):
        check((a.batch.width(line)+15)//16==n,"Changed line wrap")
        for block in a.cartridge.encode_blocks(line,n,a.batch.FONT,limit=14):
            marks.append(pc())
            script.extend(block)
    # Both first rows reach the nine-cell automatic wrap. A second
    # newline would leave a blank row in the middle of the menu.
    add(SPEECH[0],9)
    add(SPEECH[1],8)
    script.extend(bytes.fromhex("4e0150")*9)
    stop=pc()
    script.extend(base[0x3b3427:0x3b342b])
    add(CHOICES[0],9)
    script.append(0x26)
    add(CHOICES[1],7)
    script.extend(bytes.fromhex("4e0150")*2)
    menu=pc()
    script.extend(base[0x3b3440:0x3b3460])
    check(pc()==0x536547 and len(marks)==33,"Changed 494 size")
    return dict(script=bytes(script),bits=sorted(bits+marks),marks=marks,stop=stop,menu=menu,
                events={0x494:(START,pc())})


def build(base):
    check(r.sha(base)==PARENT,"Expected gate trial")
    info=compile_event(base)
    out=bytearray(base)
    end=info["events"][0x494][1]
    out[START:end]=info["script"]
    a.event_direct.SLOT.pack_into(out,SLOT,START&65535,0x53,end&65535)
    for pc in info["marks"]:
        idx,bit=divmod(pc-0x530000,8)
        check(0x50<=out[pc]<=0x5f and not out[0x540000+idx]&(1<<bit),"Duplicate marker")
        out[0x540000+idx]|=1<<bit
    return a.army.prev.inventory_heading.checksum(out)


SHA="dcdf4240bff3fe22edd6fae9fa0ea14988f26a30e7f0670ebd073d79ceb5fbf0"
AREAS=((SLOT,SLOT+5),(START,0x536547),(0x540c8d,0x540ca4))
ENTRY=18600
FLAGS={"first":11,"second":11,"reverse":11,"ten":10,"absent":0}
SHOTS={18894:"talk",19030:"options",19045:"down",19080:"selected",19140:"exit",19200:"end"}


def buttons(frame,mode):
    if mode=="absent":
        return None
    if mode in ("second","reverse") and frame==19032:
        return a.CORE.DOWN
    if mode=="reverse"and frame==19060:
        return a.CORE.UP
    return a.CORE.A if frame in (18900,18940,19090)else None


def worker(digest,mode="cold",checkpoint=None):
    if mode=="cold":
        with patch.object(gate,"ENTRY",ENTRY):
            gate.worker(digest,mode)
        return
    lib=a.library()
    run=a.CORE.run
    raw=Path(checkpoint).read_bytes()
    def record(*args,**kwargs):
        button=a.CORE.button
        def step(frame,hero):
            if frame==1:
                check(lib.retro_unserialize(raw,len(raw)),"Bad checkpoint")
            tick=ENTRY+frame
            if tick in (18604,18779):
                pos=lib.retro_get_memory_data(2)+0xf485
                check(ctypes.string_at(pos,1)==bytes([12 if tick==18604 else FLAGS[mode]]),"Changed role")
                ctypes.memmove(pos,bytes([FLAGS[mode]if tick==18604 else 12]),1)
            return button(tick,hero)
        with patch.object(a.CORE,"button",step):
            run(*args,**kwargs)
    shots={19200:"end"}if mode=="absent"else SHOTS
    with patch.object(p,"keys",lambda frame,old:buttons(frame,mode)),patch.object(a.CORE,"run",record),\
         patch.object(p,"KATARINA",{i-ENTRY:v for i,v in shots.items()}):
        p.cold(digest)


def capture(folder,image,mode="cold",checkpoint=None):
    h._capture(folder,image,r.sha(image),mode,*([str(checkpoint.resolve())]if checkpoint else []),
               module="tools.loanne_party")


def record(root):
    base=SOURCE.read_bytes()
    image=build(base)
    check(r.sha(image)==SHA,"Changed party trial")
    root.mkdir(parents=True)
    (root/"test.sfc").write_bytes(image)
    for side,data in (("control",base),("trial",image)):
        folder=root/("Katarina-"+side)
        capture(folder,data)
        for mode in FLAGS:
            capture(root/(mode+"-"+side),data,mode,folder/"entry.bin")
    p.probes(root,image)


def read(folder,digest,mode):
    if mode=="Katarina":
        return gate.read(folder,digest,mode)
    shots={19200:"end"}if mode=="absent"else SHOTS
    core=json.loads((folder/"core.json").read_text())
    check((folder/"sha256.txt").read_text()==digest and core["core"]=="Snes9x" and
          core["route"]=="field-katarina" and core["frames"]==600 and
          core["captures"]=={str(k-ENTRY):v for k,v in shots.items()},"Wrong menu replay")
    rows=[v.split()for v in (folder/"field.tsv").read_text().splitlines()]
    check(len(rows)==600 and all(len(v)==15 and int(v[0])==i and v[14]==str(buttons(i+1,mode))
                                for i,v in enumerate(rows,ENTRY)),"Changed menu input")
    return rows


def menu_pixels(folder,mode):
    from PIL import Image
    from . import latin
    counts={}
    for key,selected in (("talk",None),("options",0),("down",int(mode in ("second","reverse"))),
                         ("selected",int(mode=="second"))):
        lines=SPEECH if key=="talk"else CHOICES
        with Image.open(folder/(key+".png"))as image:
            check(image.size==(256,224)and image.format=="PNG","Wrong screenshot")
            # The selected row flashes through different shades of red.
            expected={(48+x,119+16*j+y):j==selected for j,line in enumerate(lines)
                      for x,y in latin.compose(line,a.batch.FONT)[0]}
            actual={(i%256,i//256):g!=255 for i,(r,g,b)in enumerate(image.convert("RGB").getdata())
                    if r==255 and abs(b-g)<=2 and (g==b==255 or g<180)}
        check(expected==actual,"Changed label or highlight "+key)
        counts[key]=[len(actual),sum(actual.values())]
    return counts


def scene(left,right,mode,info):
    origin=int(left[0][0])
    check(len(left)==len(right)and left[:18611-origin]==right[:18611-origin]and
          all(x[:5]==y[:5]and x[7:12]==y[7:12]and x[13:]==y[13:]for x,y in zip(left,right)),
          "Changed route, input, activity, party or RNG")
    for v,w in zip(left[18611-origin:18777-origin],right[18611-origin:18777-origin]):
        check(v[1]=="494"and v[6:9]==["3460","1","2"]and w[6:9]==["6547","1","2"]
              and int(w[5],16)-START==int(v[5],16)-0xfb33d3,"Changed prelude")
    def at(rows,tick):
        return rows[tick-origin]
    if mode=="Katarina":
        check(at(right,18778)[5]=="5363C0" and at(right,18869)[1]=="43D"and
              all(x[:12]==y[:12]for x,y in zip(left[18778:],right[18778:])),"Changed refusal")
        return dict(next="496",frame=18778)
    if mode=="absent":
        for rows,pc in ((left,"FB0E28"),(right,"530E28")):
            check(all(v[5:9]==[pc,"0E28","0","0"]for v in rows[18777-origin:]),"Bypass entered menu")
        return dict(next="inactive",frame=18777)
    for rows,stop,menu in ((left,0xfb3427,0xfb3440),(right,info["stop"],info["menu"])):
        for pc,start,end in ((stop,18814,18900),(stop+1,18901,18944),(menu,18966,19090)):
            check([int(v[0])for v in rows if int(v[5],16)==pc]==list(range(start,end+1)),
                  "Changed wait or menu timing")
    marks=info["marks"]
    check([int(v[5],16)for v in right if int(v[5],16)in marks]==marks,"Unknown companion dispatch")
    if mode=="second":
        next_event,tick="43D",19113
        check(not any(v[1]=="495"for v in right)and at(right,tick)[5]=="FB1C40","Wrong second choice")
    else:
        next_event,tick="495",19096
        check(at(right,tick)[5]=="FB3460"and at(right,19102)[1]=="B35"and at(right,19105)[1]=="B3A",
              "Wrong first choice")
    check(at(right,tick)[1]==next_event and all(x[:12]==y[:12]for x,y in
          zip(left[tick-origin:],right[tick-origin:])),"Changed following scene")
    return dict(next=next_event,frame=tick)


def verify(root=ROOT):
    base=SOURCE.read_bytes()
    image=build(base)
    info=compile_event(base)
    check(r.sha(image)==SHA and (root/"test.sfc").read_bytes()==image,"Wrong party trial")
    with patch.object(p,"compile_event",return_value=info):
        routing=p.verify_probes(root,base,image)
    records={}
    for mode in ("Katarina",*FLAGS):
        old,new=root/(mode+"-control"),root/(mode+"-trial")
        left,right=read(old,PARENT,mode),read(new,SHA,mode)
        if mode=="Katarina":
            check((old/"entry.bin").read_bytes()==(new/"entry.bin").read_bytes() and
                  (old/"field.tsv").read_bytes()==(SOURCE.parent/"Katarina-trial/field.tsv").read_bytes(),
                  "Wrong cold reference")
            keys=gate.SHOTS.values()
        else:
            keys=("end",)if mode=="absent"else("exit","end")
        for key in keys:
            check((old/(key+".png")).read_bytes()==(new/(key+".png")).read_bytes(),"Changed shot "+key)
        detail=scene(left,right,mode,info)
        detail.update(field=len(left),role=FLAGS.get(mode,12))
        if mode in FLAGS and mode!="absent":
            detail["ink"]=menu_pixels(new,mode)
        records[mode]=detail
    return dict(parent=PARENT,sha256=SHA,routing=routing,records=records)


def gallery(root,report):
    from base64 import b64encode
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Loanne · The companion choice</title>
<style>body{margin:auto;padding:3vw;max-width:1100px;background:#121c23;color:#f4f0e8;font:17px/1.5 system-ui}
small,h1,h2,a{color:#ffd795}h1{font:clamp(2em,6vw,3.5em) Georgia;margin:.4em 0}
p{max-width:76ch}section{display:grid;gap:1rem;grid-template-columns:repeat(auto-fit,minmax(min(100%,380px),1fr))}
figure{margin:0}figcaption{color:#afe5d8;margin:.45rem 0}img{width:100%;display:block;image-rendering:pixelated}
code{overflow-wrap:anywhere}</style><small>LOANNE · EVENT 494 · SEPARATE EXPERIMENT</small>
<h1>The companion choice</h1><p>This experiment uses a temporary character flag to reach the dialogue when Katarina is a companion. The player still controls Katarina in this fixture. It cannot demonstrate that a real party loses a member correctly.</p>''']
    def shot(folder,key,label):
        data=b64encode((root/folder/(key+".png")).read_bytes()).decode()
        page.append(f'<figure><img src="data:image/png;base64,{data}" alt="{label}"><figcaption>{label}</figcaption></figure>')
    for mode,key,caption in (("first","talk","The farewell · Steam 50728"),("first","options","The choice · Steam 50735 and 50737"),
                             ("second","down","Down selects the second row"),("reverse","selected","Up returns to the first row")):
        page.append(f'<h2>{caption}</h2><section>')
        for side,label in (("control","Japanese"),("trial","English")):
            shot(mode+"-"+side,key,label+" · frame "+format(next(i for i,v in SHOTS.items()if v==key),","))
        page.append("</section>")
    page.append('''<h2>After confirmation</h2><p>With the same inputs, both languages dispatch the original event for each option. These two English captures show the different outcomes.</p><section>''')
    shot("first-trial","end","First choice · event 495 then B35 and B3A")
    shot("second-trial","end","Second choice · event 43D")
    page.append('''</section><h2>Controller only · Katarina as protagonist</h2><p>From a cold start the player takes event 496. All 17 screenshots match the earlier trial.</p><section>''')
    shot("Katarina-trial","warning","The unchanged player warning")
    shot("Katarina-trial","exit","Returning to the world map")
    return "".join(page)+'</section><p><a href="results.json">Measurements</a></p><code>'+report["sha256"]+'</code></html>'


def write(root=ROOT):
    report=verify(root)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"index.html").write_text(gallery(root,report))
    return report


if __name__=="__main__":
    worker(*sys.argv[1:])
