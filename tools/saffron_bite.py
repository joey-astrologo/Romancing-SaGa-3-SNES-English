"""Temporary spacing comparison on the two shared Bite strips."""
import ctypes
from pathlib import Path
from unittest.mock import patch
from . import saffron_actions as q
from .remaster import check

ROOT=q.ROOT/"spacing"
OFFSETS=(0x196cb0,0x23fab0)
SHOTS={44845:"older",48251:"new"}


def centered(image):
    check(q.r.sha(image)==q.SHA,"Wrong Saffron cartridge")
    (left,right),ink=q.a.b.layout("Bite",32)
    check((left,right)==(3,10),"Different Bite placement")
    with patch.object(q.a.b,"layout",return_value=((6,7),{(x+3,y)for x,y in ink})):
        data=q.a.pack("Bite",32,(6,7))
    blocks=[]
    for i,(pc,original)in enumerate(zip(OFFSETS,q.a.b.birch.strips("Bite",32))):
        check(image[pc:pc+80]==original,"Changed shared Bite image")
        blocks.append((pc,data[i*80+16:i*80+80]))
    return q.anise.join(image,image,blocks)


def worker(name):
    img=q.apply(q.parent())
    expected=img if name=="current"else centered(img)
    check(Path("test.sfc").read_bytes()==expected,"Wrong test image")
    core=q.n.th.core
    lib=q.n.th.loanne_gate.a.library()
    tape=q.c.buttons()
    start=43089
    saved=(q.ROOT/"control"/"thomas"/f"cpu{start}.bin").read_bytes()
    with open("timing.tsv","w")as timing:
        def press(t,route):
            j=t+start-1
            if t==1:
                check(lib.retro_unserialize(saved,len(saved)),"Bad Snes9x checkpoint")
            buf=ctypes.create_string_buffer(lib.retro_serialize_size())
            check(lib.retro_serialize(buf,len(buf)),"Unable to record CPU timing")
            print(j,tape[j],q.r.sha(buf.raw[:300]),file=timing)
            return None if tape[j]==255 else tape[j]
        with patch.dict(core.NATURAL,{"names":{}}),patch.object(core,"button",press), \
             patch.object(core,"natural_shots",return_value={j-start:k for j,k in SHOTS.items()}):
            core.run(q.r.CORES/"snes9x_libretro.dylib",Path("test.sfc").resolve(),q.r.fills()["FF"],"names")


if __name__=="__main__":
    import sys
    worker(sys.argv[1])


def replay(root=ROOT):
    import os,sys,subprocess
    trial=q.apply(q.parent())
    for name,image in (("current",trial),("center",centered(trial))):
        d=(root/name).resolve()
        d.mkdir(parents=True,exist_ok=True)
        (d/"test.sfc").write_bytes(image)
        subprocess.run([sys.executable,"-B","-m","tools.saffron_bite",name],cwd=d,
                       env=dict(os.environ,HOME=str(d),PYTHONPATH=os.pathsep.join([str(q.r.ROOT),*sys.path]),RS3_CORES=str(q.r.CORES)),check=True)


SHA="46a998b669fdf8f8d13997612398b3b672626a76a38f8a4ebaa8d3024a8fe1c3"


def review(root=ROOT):
    from base64 import b64encode
    from PIL import Image,ImageChops
    dirs=[root/"current",root/"center"]
    trial=q.apply(q.parent())
    check([d.joinpath("test.sfc").read_bytes()for d in dirs]==[trial,centered(trial)]and
          q.r.sha(centered(trial))==SHA,"Changed review cartridges")
    timing=q.a.SAME(dirs,"timing.tsv")
    check(q.r.sha(timing)=="a1899fa0ec98c8311bf543d489dc44516d11a14acc1077189dd21ce2cc42dd90" and
          len(timing.splitlines())==5162,"Changed Snes9x input or CPU phase")
    check((dirs[0]/"new.png").read_bytes()==(q.ROOT/"trial/thomas/48251.png").read_bytes(),
          "Scene differs from the power-on run")
    html="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>Bite · Two placements</title>
<style>body{margin:2rem auto;max-width:1060px;background:#101828;color:#ecf6ff;font:17px/1.5 system-ui}
h1,h2{color:#ffde99}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
figure{margin:0}img{display:block;image-rendering:pixelated;width:100%}
div{overflow:hidden;aspect-ratio:3/1;margin:.5rem 0;background:#060e17}
div img{width:266.6667%}figcaption{font-weight:bold}</style>
<h1>Bite · Two placements</h1>
<p>Both are real Snes9x captures. A uses the original English graphic. B moves the same letters three pixels right.
The two enemy positions share one graphic, so either choice applies to both.</p>"""
    for t,name in reversed(tuple(SHOTS.items())):
        old,new=[Image.open(d/(name+".png")).convert("RGB")for d in dirs]
        check(ImageChops.difference(old,new).getbbox()==(32,7,58,20) and
              all((old.getpixel((x,y))==(color,)*3)==(new.getpixel((x+3,y))==(color,)*3) for x in range(32,55) for y in range(7,23) for color in (24,222)),"Changed Bite artwork")
        title="New position · Archanoid"if name=="new"else"Previously translated position · Archanoid"
        html+=f"<h2>{title}</h2><p>Thomas · frame {t:,}</p><section>"
        for d,label in zip(dirs,("A · Current · 3 px left, 10 right","B · Centered · 6 px left, 7 right")):
            data=b64encode((d/(name+".png")).read_bytes()).decode("ascii")
            img=f'<img alt="{label}" src="data:image/png;base64,{data}">'
            html+=f'<figure><figcaption>{label}</figcaption><div>{img}</div>{img}</figure>'
        html+="</section>"
    html+="<p>The two runs used identical inputs and matched across all 5,162 CPU samples from the checkpoint. Neither changes the width or colors of the panel.</p>"
    (root/"index.html").write_text(html,encoding="utf-8")
