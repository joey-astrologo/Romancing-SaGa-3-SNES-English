"""Measure camp gaps in Snes9x recordings and illustrate a five-pixel word gap."""
from base64 import b64encode
from html import escape

from . import juniper_names as names
from .remaster import check


# PC, top edge, first column of right word, observed blank columns.
ROWS={
    "4206af":("Escort to Podorui",47,(49,33,81),(4,8,9),"{} further north to"),
    "420549":("Warning about Godwin",47,(49,33,81),(5,5,6),"{}, I do not wish"),
    "420bde":("Guarding Monika",63,(65,65,65),(6,6,6),"of guarding {}."),
    "423167":("Guard order",31,(36,36,36),(5,5,5),"Guard {}"),
}
SAMPLES=(("sarah","Luna","Monika"),("monika","Luna","Luna"),("monika","WWWWWWWW","WWWWWWWW"))


def gap(points,right):
    check(any(x==right for x,y in points),"No ink at right word")
    return right-max(x for x,y in points if x<right)-1


def strip(points,right,width,caption):
    """Draw the two ink runs on a neutral background with a ruler below the gap."""
    left=max(x for x,y in points if x<right)
    shift=left+1+width-right
    dots="".join(f"M{x if x<right else x+shift} {y}h1v1h-1z" for x,y in sorted(points))
    return f'''<svg role="img" aria-label="{escape(caption)}" viewBox="0 0 168 18" shape-rendering="crispEdges">
<rect width="168" height="18" fill="#272537"/><path fill="#fff" d="{dots}"/>
<rect x="{left+1}" y="16" width="{width}" height="1" fill="#ffcb63"/></svg>'''


def generate(root):
    out=['''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Camp name spacing</title><style>
body{max-width:1210px;margin:auto;padding:1rem 3% 3rem;background:#101923;color:#fff8ed;font:17px/1.5 system-ui}
h1,h2,a,summary,b{color:#ffda88}p{max-width:82ch}small{color:#c5ddec}
h2{margin:2rem 0 .3rem;border-top:1px solid #455466;padding-top:1rem}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(390px,100%),1fr));gap:1rem}
figure{margin:0}svg{width:100%;display:block}img{max-width:100%;width:512px;image-rendering:pixelated}
summary{cursor:pointer}nav{display:flex;flex-wrap:wrap;gap:1rem}h3{margin-bottom:.2rem}
</style><h1>Word gaps around Monika’s name</h1>
<p>The gold bar marks the empty columns between the two words. The current row reproduces the white letters from an original Snes9x frame.
The five-pixel illustration moves only the words after the bar. It preserves the spacing inside each word.
The illustrations are previews. The game is unchanged.</p>
<p>Default Monika appears in Sarah’s route. Luna and WWWWWWWW are keyboard edits in Monika’s route. Open any section’s original frames to see the whole scene.</p><nav>''']
    out.extend(f'<a href="#p{pc}">{title}</a>' for pc,(title,*_) in ROWS.items())
    out.append('</nav>')
    for pc,(title,top,starts,gaps,sentence) in ROWS.items():
        event="853" if pc=="423167" else "852"
        out.append(f'<h2 id="p{pc}">{title}</h2><small>Event {event} · {pc.upper()}</small>')
        frames=[]
        for i,(hero,text,name) in enumerate(SAMPLES):
            path=root/hero/text/(pc+".png")
            points=names.line_mask(path,16,top,128 if event=="853" else 208)
            right=starts[i]
            measured=gap(points,right)
            check(measured==gaps[i],"Changed word gap")
            label=name+(" · default" if i==0 else " · edited")
            out.append(f"<h3>{label}</h3><section>")
            for n,kind in ((measured,"Current"),(5,"Illustration" if measured!=5 else "Already matches")):
                out.append(f"<figure><figcaption>{kind} · <b>{n} px</b></figcaption>"+
                           strip(points,right,n,sentence.format(name))+"</figure>")
            out.append("</section>")
            data=b64encode(path.read_bytes()).decode()
            frames.append(f'<figure><figcaption>{label}</figcaption><img loading=lazy alt="{escape(sentence.format(name))}" src="data:image/png;base64,{data}"></figure>')
        out.append('<details><summary>Original frames</summary><section>'+"".join(frames)+"</section></details>")
    return "".join(out)+"</html>"
