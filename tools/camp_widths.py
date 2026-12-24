"""Assisted checks of four English camp joins from a single keyboard entry."""
from itertools import groupby
import ctypes
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

from . import camp_original as camp, camp_original_spacing as spacing
from .remaster import check

r=camp.r
names=camp.names
core=names.core
ROOT=r.WORK/"camp-widths"
CART=r.WORK/"camp-spaces/local/test.sfc"
SHA="bba4e1af7059288e117c6c5837563703fcb2fe64b606a6f016baf481624b98f1"
CASES=("Ori","Ed","Eri","I","WWWWWWWW","Zz","Luna","Ian","Mia","Iris","Monika",
       "Amy","Felicity","Li","Al","Clara")
START=28391
LENGTH=2400
ROWS=tuple(spacing.ROWS)


def encoded(text):
    check(1<=len(text)<=8 and text.isascii() and text.isalpha() and text[0].isupper(),"Invalid keyboard name")
    return names.name_entry.encode(text.ljust(8))


def width(text):
    return names.batch.width(text)-1


def worker(library,digest):
    image=Path("test.sfc").read_bytes()
    check(r.sha(image)==digest,"Wrong camp cartridge")
    lib=ctypes.CDLL(str(library))
    lib.retro_serialize_size.restype=ctypes.c_size_t
    for function in (lib.retro_serialize,lib.retro_unserialize):
        function.argtypes=(ctypes.c_void_p,ctypes.c_size_t)
        function.restype=ctypes.c_bool
    run=core.run
    def route(*args,**kwargs):
        original=core.button
        shots={1190:"keyboard",START-1:"checkpoint",START+len(CASES)*LENGTH:"end"}
        mem=None
        state=None
        restored={}
        seen={}
        def button(frame,hero):
            nonlocal state
            if frame<START:
                return original(frame,hero)
            idx,elapsed=divmod(frame-START,LENGTH)
            if idx==len(CASES):
                return None
            text=CASES[idx]
            raw=encoded(text)
            def read(addr,n=1):
                return int.from_bytes(ctypes.string_at(mem+addr,n),"little")
            if elapsed==0:
                if idx==0:
                    state=ctypes.create_string_buffer(lib.retro_serialize_size())
                    check(lib.retro_serialize(state,len(state)),"Could not checkpoint")
                else:
                    check(lib.retro_unserialize(state,len(state)),"Could not restore")
                seen.clear()
                before=ctypes.string_at(mem,0x20000)
                check(before[0xf300:0xf308]==encoded("Luna") and read(0xf000)==6 and
                      read(0xd51b,2)==0x850 and read(0xd0a7,2)==0x24e,"Wrong checkpoint")
                ctypes.memmove(mem+0xf300,raw,8)
                check(ctypes.string_at(mem,0x20000)==before[:0xf300]+raw+before[0xf308:],"Altered extra WRAM")
                restored[text]=[r.sha(before),raw.hex(),r.sha(ctypes.string_at(mem,0x20000))]
                check(restored[text][0]==restored[CASES[0]][0],"Checkpoint WRAM changed")
                print(text,width(text),r.sha(before),flush=True)
            pc=read(0x78,3)
            event=read(0xd51b,2)
            if event in (0x852,0x853,0x857) and 0x420000<=pc<0x425700 and image[pc]==0x2c and pc not in seen:
                seen[pc]=frame
                number=f"{pc:06x}"
                if number in ROWS:
                    shots[frame+11]=text+"-"+number
            check(ctypes.string_at(mem+0xf300,8)==raw and read(0xf000)==6,"Name lost")
            trace.write(f"{text} {frame} {event:03x} {read(0xd0a7,2):03x} {pc:06x} {read(0x77)} "
                        f"{ctypes.string_at(mem+0xd56d,8).hex()}\n")
            if pc in seen and frame-seen[pc]<14:
                return None
            return core.A if (START+elapsed)%30<4 else None
        reader=core.opening_state
        def capture(ptr):
            nonlocal mem
            mem=ptr
            return dict(reader(ptr),name=ctypes.string_at(ptr+0xf300,8).hex())
        with open("assisted.tsv","w") as trace,patch.object(core,"natural_shots",return_value=shots), \
             patch.object(core,"opening_state",capture),patch.object(core,"button",button):
            run(*args,**kwargs)
        Path("restored.json").write_text(json.dumps(restored,indent=2)+"\n")
    with patch.object(core,"run",route):
        camp.worker("monika","Luna",library,digest)


def capture(root,image,*,candidate=SHA):
    check(r.sha(image)==candidate,"Unknown camp ROM")
    folder=root.resolve()
    folder.mkdir(parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        path=Path(tmp)/"test.sfc"
        path.write_bytes(image)
        with (folder/"log").open("w") as log:
            subprocess.run([sys.executable,"-B","-m","tools.camp_widths",r.CORES/"snes9x_libretro.dylib",candidate],
                           stdout=log,stderr=subprocess.STDOUT,timeout=230,cwd=tmp,check=True,
                           env=dict(os.environ,HOME=tmp,PYTHONPATH=os.pathsep.join([str(r.ROOT),*sys.path])))
        check(path.read_bytes()==image,"Changed test image")
        for f in path.parent.iterdir():
            if f.suffix in (".png",".tsv",".z",".json"):
                f.rename(folder/f.name)
    (folder/"sha256.txt").write_text(candidate)


# Source operand, return to caller, and expected parent depth.
CALLS={"420549":("4204f5","4204f7",0),"4206af":("42061d","42061f",0),
       "420bde":("420bdb","420bde",0),"423167":("423103","423105",1)}


def ink(folder,text,pc):
    _,top,_,_,sentence=spacing.ROWS[pc]
    left={"420549":text+",","4206af":text,"420bde":"of guarding","423167":"Guard"}[pc]
    path=folder/(text+"-"+pc+".png")
    points=names.line_mask(path,16,top,128 if pc=="423167" else 208)
    check(points==names.glyphs(sentence.format(text)),f"Wrong row, spacing or punctuation at {text} {pc}")
    right=width(left)+5
    gap=spacing.gap(points,right)
    check(gap==5,f"Wrong ink gap at {text} {pc}")
    return dict(pixels=len(points),gap=gap,right=right)


def verify(folder,image,*,candidate=SHA,controls=None):
    check(r.sha(image)==candidate==(folder/"sha256.txt").read_text(),"Wrong assisted image")
    data=json.loads((folder/"core.json").read_text())
    restored=json.loads((folder/"restored.json").read_text())
    before=restored[CASES[0]][0]
    check(data["core"]=="Snes9x" and data["frames"]==START+LENGTH*len(CASES) and
          len(data["captures"])==3+4*len(CASES) and list(restored)==list(CASES) and
          data["state"][str(START-1)]["event"]=="850" and
          data["state"][str(START-1)]["player"]==encoded("Luna").hex(),"Missing Luna checkpoint")
    check(len(set(row[2] for row in restored.values()))==len(CASES) and
          {text for text,row in restored.items() if row[2]==before}=={"Luna"},"Bad name edits")
    rows=[s.split() for s in (folder/"assisted.tsv").read_text().splitlines()]
    check([int(v[1]) for v in rows]==list(range(START,START+LENGTH*len(CASES))),"Incomplete frames")
    result={}
    compared=0
    if controls:
        luna=controls/"monika/Luna"
        check((luna/"trace.tsv").read_bytes().startswith((folder/"trace.tsv").read_bytes()) and
              (luna/"typed.png").read_bytes()==(folder/"keyboard.png").read_bytes(),"Wrong unassisted keyboard")
    for n,text in enumerate(CASES):
        check(restored[text][:2]==[before,encoded(text).hex()],"Changed checkpoint or substitute")
        route=rows[n*LENGTH:(n+1)*LENGTH]
        check(all(v[0]==text for v in route) and
              [k for k,g in groupby(tuple(v[2:4])for v in route)]==[
                  ("850","24e"),("852","24e"),("852","24f"),("853","24f"),("857","24f")],
              "Unexpected camp path")
        pcs=[v[4] for v in route]
        reports={}
        for pc,(address,ret,depth) in CALLS.items():
            if image[0x415812:0x415814]==bytes.fromhex("305c") and pc in ("420549","4206af"):
                ret=f"{int(ret,16)+0x8000:06x}"
            start=pcs.index(address)+1
            end=start+len(text)+1
            check(pcs[start:end]==[f"{0x7ed56d+i:06x}" for i in range(len(text)+1)] and
                  all(int(v[5])==depth+1 and v[6].startswith(names.name_entry.encode(text).hex())
                      for v in route[start:end]) and pcs[end]==ret and int(route[end][5])==depth,
                  f"Wrong live name or return {pc} {text}")
            stop=pcs.index(pc)
            tick=int(route[stop][1])+11
            tag=text+"-"+pc
            check(stop>=end and pcs[stop:stop+14]==[pc]*14 and data["captures"][str(tick)]==tag,
                  "Unsettled frame")
            reports[pc]=dict(ink(folder,text,pc),frame=tick)
            if controls and text in ("Luna",camp.WIDE):
                natural=controls/"monika"/text
                check((natural/"sha256.txt").read_text()==candidate and
                      (natural/(pc+".png")).read_bytes()==(folder/(tag+".png")).read_bytes(),
                      f"Different natural frame {text} {pc}")
                compared+=1
        result[text]=dict(width=width(text),residue=width(text)%16,rows=reports)
    residues=sorted(row["residue"] for row in result.values())
    check(residues==list(range(16)),"Missing width residue")
    return dict(sha256=candidate,assisted=True,checkpoint=START-1,before=before,natural_frames=compared,
                cases=result,gaps=sum(len(row["rows"]) for row in result.values()))


def gallery(folder,result):
    from base64 import b64encode
    pages=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Camp names · Assisted width tests</title><style>
body{max-width:1060px;margin:auto;background:#101923;color:#fff8ed;font:17px/1.5 system-ui;padding:1rem 3% 3rem}
h1,b,a,summary{color:#ffd98f}p{max-width:80ch}summary{cursor:pointer;padding:.65rem}
details{border-top:1px solid #455466}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(360px,100%),1fr));gap:1rem}
figure{margin:0}figcaption{color:#c5ddec}img{image-rendering:pixelated;width:100%}
</style><h1>Camp names · assisted width tests</h1>
<p>The keyboard entry was Luna. Each replay starts from the same frame just before the council scene, with only the eight name bytes replaced. The test uses an English name for each possible position inside a 16-pixel block, from a single I to eight Ws.</p>
<p>All 64 rows match the expected lettering, punctuation and five blank pixels between words. The position below is the width remaining after subtracting complete 16-pixel blocks.</p>''']
    if result["natural_frames"]:
        pages.append("<p>The eight frames for Luna and WWWWWWWW also match separate controller runs that entered those names at the keyboard.</p>")
    for text,record in sorted(result["cases"].items(),key=lambda pair:pair[1]["residue"]):
        flag=" open" if text in ("I",camp.WIDE) else ""
        pages.append(f'<details{flag}><summary>{text} · {record["width"]} px · position {record["residue"]}</summary><section>')
        for pc,item in record["rows"].items():
            title=spacing.ROWS[pc][0]
            src=b64encode((folder/(text+"-"+pc+".png")).read_bytes()).decode()
            pages.append(f'<figure><figcaption>{title} · {item["gap"]} px</figcaption><img loading=lazy alt="{title} · {text}" src="data:image/png;base64,{src}"></figure>')
        pages.append('</section></details>')
    return "".join(pages)+'<p><a href="results.json">All measurements</a></p></html>'


def write(folder,image,*,candidate=SHA,controls=None):
    result=verify(folder,image,candidate=candidate,controls=controls)
    (folder/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    (folder/"index.html").write_text(gallery(folder,result))
    return result


if __name__=="__main__":
    worker(*sys.argv[1:])
