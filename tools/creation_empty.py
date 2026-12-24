"""Submit empty names by both paths, back out, edit and re-enter."""
from . import creation_back,creation_cedar,creation_labels as labels
from . import maple_names,name_entry,regression as r,status_panel
from .remaster import check


def replay(root,image,indices=range(8)):
    root.mkdir(parents=True,exist_ok=True)
    for i in indices:
        creation_cedar.capture(root/labels.ROUTES[i],image,i,driver="creation_empty.lua")


def expected(t,name):
    # Display text, whether the name remains the actor's native default, and preview.
    if t==560 or 1190<=t<=1400 or 1760<=t<=1820:
        return name,True,""
    if t<1190:
        return "",False,"A" if t<=860 else ""
    if t<1760:
        return name[:-1],False,"A" if t==1430 else ""
    if t<=2090:
        return name[:-((t-1820)//30)],False,"A"
    return ("Aa" if t>=2240 else "A" if t==2210 else ""),False,"a" if 2180<=t<=2240 else ""


def verify_one(folder,image,i):
    check((folder/"image.sha256").read_text().strip()==r.sha(image) and
          (folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong empty-name replay cartridge")
    rows=r.read_trace(folder)
    check(rows[0]==(0,"sram","8192") and rows[-1]==(2420,"done","2420"),"Incomplete replay")
    expected_ticks=[560,*range(830,2421,30)]
    check([f for f,k,v in rows if k=="state"]==expected_ticks,"Changed frame sequence")
    def calls(addr):
        return [(t,v.split()[1:]) for t,k,v in rows if k=="call" and v.startswith(addr)]
    check(calls("C59011")==[(t,["01","00"]) for t in range(840,844)]+[(930,["0A","00"])],
          "Empty Start or OK escaped the rejection branch")
    check([t for t,_ in calls("C5905A")]==[1260,1440,2310],"Unexpected accepted name")
    check([t for t,_ in calls("C58B39")]==[543,1173,1743] and
          [t for t,_ in calls("C587FE")]==[1001,1571],"Changed re-entry or cancellation")
    actor=labels.ACTORS[i]
    native=image[0x3d1480+8*actor:0x3d1488+8*actor]
    for t,kind,value in rows:
        if kind!="state":
            continue
        who,_,count,raw=value.split()
        text,original,preview=expected(t,labels.ROUTES[i])
        wanted=native if original else name_entry.encode(text.ljust(8))
        check(bytes.fromhex(raw)==wanted and int(count,16)==len(wanted.rstrip(b"P")),f"Wrong name at {t}")
        pic=status_panel.screenshot(folder,str(t))
        if 1010<=t<=1160 or 1580<=t<=1730:
            creation_back.labels(pic,i>=4,2)
            continue
        check(int(who,16)==actor,"Wrong re-entry actor")
        profile=t in (1280,1310,1460,1490,2330,2360)
        maple_names.field(pic,368 if profile else 112,46,text,preview)
    return len(expected_ticks)


def verify(root,image):
    return sum(verify_one(root/name,image,i) for i,name in enumerate(labels.ROUTES[:8]))


def gallery(root):
    text="""<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Empty name tests</title>
<meta name="viewport" content="width=device-width"><style>body{background:#101820;color:#f6efe1;
font:17px/1.5 system-ui;max-width:1090px;margin:3em auto;padding:0 1em}h2{color:#ffdf96;margin-bottom:.25em}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,410px),1fr));gap:1em}
figure{margin:0}img{image-rendering:pixelated;width:100%}</style>
<h1>Empty name, return and re-entry</h1>
<p>Blank names stay on the keyboard. The blue letter is a preview. Pressing B on the heading
returns to character selection. Selecting the same character again restores the full English name.</p>"""
    for t,title in ((860,"Start with an empty name"),(950,"OK with an empty name"),(1040,"Back on the roster"),
                    (1220,"Re-enter the keyboard"),(1310,"Accept the restored name"),(1430,"Delete one letter"),
                    (1490,"Accept the shorter name"),(1550,"Back to the keyboard"),(1790,"Re-enter again"),
                    (2240,"Type two letters on the lowercase page"),(2360,"Accept with OK"),(2420,"Back from stars")):
        text+=f"<h2>{title}</h2><section>"
        for name in ("Julian","Katarina"):
            path=f"{name}/{t}.png"
            text+=f'<figure><figcaption>{name} · frame {t}</figcaption><a href="{path}"><img src="{path}" alt="{title} as {name}"></a></figure>'
        text+="</section>"
    (root/"index.html").write_text(text+"</html>")
