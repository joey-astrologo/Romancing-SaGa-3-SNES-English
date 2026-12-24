"""Verify every sampled frame of a fast controller deletion sequence."""
from . import creation_cedar,creation_labels as labels,maple_names,name_entry,regression as r,status_panel
from .remaster import check


def replay(root,image):
    root.mkdir(parents=True,exist_ok=True)
    for i in (0,7):
        creation_cedar.capture(root/labels.ROUTES[i],image,i,driver="creation_fast.lua")


FRAMES=range(560,671)
DELETES=range(600,636,4)


def stages(name):
    # WRAM updates on the first frame after input. VRAM follows one frame later.
    return [(560,name,"")]+[(601+4*n,name[:-n-1],"A") for n in range(len(name))]+[
        (649,"A","A"),(653,"AA","A")]


def stage(seq,t):
    return max(i for i,(start,_,_) in enumerate(seq) if t>=start)


def check_vram(data,text,preview):
    """Validate both planes of every displayed tile, including blank cells."""
    from .shop_prompts import cell_data
    cells=range(0xde,0xfe,4) if preview else (0xce,0xd2,0xd6,0xda,0xfa,0xfa,0xfa,0xfa)
    tilemap=bytes(v for row in (0,2) for col in cells for v in (col+row,0x23))
    check(len(data)==800 and data[768:]==tilemap,"Unexpected keyboard tilemap")
    black=cell_data(text,8,0) if text else bytes(256)
    all_ink=cell_data(text+preview,8,0)
    # The active map hides the original kana while the default is intact.
    visible=b"".join(data[(col-0xce)*16:(col-0xce+4)*16] for col in cells)
    check(visible[::2]==all_ink and visible[1::2]==bytes(x^y for x,y in zip(black,all_ink)),
          f"Incorrect VRAM name or preview {text!r} + {preview!r}")


def verify(root,image):
    summary={}
    for actor in (0,7):
        name=labels.ROUTES[actor]
        d=root/name
        seq=stages(name)
        stock=image[0x3d1480+8*actor:0x3d1488+8*actor]
        check((d/"image.sha256").read_text().strip()==r.sha(image)
              and (d/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong fast deletion inputs")
        trace=r.read_trace(d)
        expected=[(0,"sram","8192")]
        shown={}
        for t in FRAMES:
            i=stage(seq,t)
            raw=name_entry.encode(seq[i][1].ljust(8)) if i else stock
            count=len(raw.rstrip(b"P"))
            expected.append((t,"frame",f"{actor:02X} {count:02X} {raw.hex().upper()}"))
            if t in DELETES:
                expected.append((t,"delete",str(count)))
            check_vram((d/f"{t}.bin").read_bytes(),*seq[stage(seq,max(560,t-1))][1:])
            # Mesen's GUI screenshots lag the end-of-frame VRAM callback.
            pic=status_panel.screenshot(d,str(t))
            for candidate in range(stage(seq,max(560,t-4)),stage(seq,max(560,t-2))+1):
                try:
                    maple_names.field(pic,112,46,*seq[candidate][1:])
                except ValueError:
                    continue
                check(candidate in (len(shown)-1,len(shown)),"Missing or reversed name stage")
                shown.setdefault(candidate,t)
                break
            else:
                raise ValueError(f"Unexpected name pixels on {name} frame {t}")
        check(trace==expected+[(670,"done","670")],"Wrong keyboard writes or delete count")
        check(len(shown)==len(seq),"Missing edited name screenshot")
        summary[name]=list(shown.values())
    return summary


def gallery(root,image):
    verified=verify(root,image)
    html="""<!doctype html><html lang="en"><meta charset="utf-8"><title>Fast name deletion</title>
<style>body{background:#142434;color:white;font:17px system-ui;max-width:980px;margin:auto;padding:2em}
section{display:grid;gap:1em;grid-template-columns:repeat(auto-fit,minmax(242px,1fr))}
a{display:block;position:relative;aspect-ratio:144/40;overflow:hidden;margin-top:.35em}
img{position:absolute;width:355.5556%;left:-72.2222%;top:-105%;image-rendering:pixelated}</style>
<h1>Fast name deletion</h1>
<p>Nine presses of B at four-frame intervals, then two presses of A. Blue shows the next letter.
The checker verified 222 consecutive frame samples across two runs.
Select a crop to open its full Mesen screenshot.</p>"""
    for name,frames in verified.items():
        html+=f"<h2>{name}</h2><section>"
        for t,(_,text,preview) in zip(frames,stages(name)):
            link=f"{name}/{t}.png"
            desc=text or "Empty"
            html+=f'<div>{t} · {desc}<a href="{link}"><img alt="{desc}" src="{link}"></a></div>'
        html+="</section>"
    (root/"index.html").write_text(html+"</html>")
