"""In-emulator comparison of both panel widths and their two placements."""
from . import dahlia as d
from .fennel_preview import STYLE,pic
from .remaster import check

ROOT=d.ROOT
TAGS=('control','slim','roomy')
TITLES=('Original · Azalea','A · 52 px inside · 2 left, 3 right','B · 60 px inside · 6 left, 7 right')


def screen(path,wide,top):
    from PIL import Image
    x0,y0=(30,7) if top else (36,151)
    width,gaps,ink,edge=d.n.pixels(wide)
    with Image.open(path)as image:
        check(image.size==(256,224),'Wrong screen size')
        view=image.convert('RGB')
        for rgb,want in ((222,ink),(24,edge)):
            seen={(i+4,j)for i in range(width)for j in range(16)
                  if view.getpixel((x0+i,y0+j))==(rgb,)*3}
            check(seen==want,'Different label or outline')
        for y in range(y0,y0+16):
            for x in (x0-1,x0+width):
                check(view.getpixel((x,y))==(24,)*3,'Broken panel edge')
    return gaps


def render():
    out=[f'''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RS3 · Evil Ogre widths</title>
<style>{STYLE}main{{max-width:1300px}}body{{max-width:1300px}}section{{grid-template-columns:repeat(auto-fit,minmax(min(340px,100%),1fr))}}
.zoom{{aspect-ratio:104/32;overflow:hidden;margin:.6em 0;position:relative}}
.zoom img{{width:246.15385%;position:absolute;margin:0;left:-15.38462%}}
.low img{{top:-443.75%}}</style>
<main><small>ROMANCING SAGA 3 / DAHLIA / PRIVATE EMULATOR PREVIEW</small>
<h1>How much room for Evil Ogre?</h1>
<p>Both versions use the same 47 pixels of white lettering and the same dark outline. The margins below count the space from the inside of the frame to the white letters. B moves the right border eight pixels farther out than A.</p>
<aside>Each column shows an enlarged detail above the original emulator capture. Select an image for the full screen.</aside>''']
    for n,title in [(22435,'Selecting a target'),(23100,'The enemy attacks')]:
        out.append(f'<h2>{title} · {n:,}</h2><section>')
        for i,(tag,label)in enumerate(zip(TAGS,TITLES)):
            path=ROOT/'adjust'/tag/'walk'/f't{n}.png'
            if i:
                screen(path,i==2,n==22435)
            card=pic(ROOT,path,label)
            link=card[card.index('<a '):card.index('</figure>')]
            zoom='<div class="zoom'+(' low' if n==23100 else '')+'">'+link+'</div>'
            out.append(card.replace('</figcaption>','</figcaption>'+zoom))
        out.append('</section>')
    return ''.join(out)+'</main></html>'


if __name__=='__main__':
    (ROOT/'widths.html').write_text(render())
