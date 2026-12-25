"""Predict the complete Equipment picture for each of the eight imported aliases."""
from functools import lru_cache
from . import digits_alder as digits, myules_persistence as p, redwood
from .remaster import check

# The bsnes high-resolution core averages adjacent 5-bit columns and then
# converts them to display colors. These are all levels required by the
# two original 2s over the parchment. Derive them from the old image.
BLACK=(8,8,8)
CHANGES={'snes9x':91,'bsnes2014_accuracy':91,'bsnes':124}


@lru_cache(maxsize=2)
def glyph(n):
    return frozenset(digits.glyph(p.r.rom_bytes(),n))


def ink(n,x,y):
    return {(x+u,y+v) for u,v in glyph(n)}


def reference(old,i,lib):
    check(i in range(8) and lib in p.CORES and old==p.ROOT/'aliases'/lib/str(i),'Wrong alias source')
    seed=(p.ROOT/f'roll{i}/battery.bin').read_bytes()
    p.inspect(old,p.names.SHA,lib,i,seed)
    before=p.picture(old,'status')
    p.validate_name(before,'status',i,lib)
    backdrop=p.picture(old,'party')
    blended=lib=='bsnes'
    levels={}
    if blended:
        # The low-res background is duplicated in each pair of bsnes
        # columns. The 2014 core supplies the separate, unfiltered sample.
        raw=p.ROOT/'aliases/bsnes2014_accuracy'/str(i)
        p.inspect(raw,p.names.SHA,'bsnes2014_accuracy',i,seed)
        plain=p.picture(raw,'party')

    def render(compact):
        out=before.copy()
        twos=ink(2,146 if compact else 147,175)|ink(2,146 if compact else 147,191)
        seven=ink(7,370 if compact else 372,167)
        # Reconstruct the two original paper backgrounds from the party
        # screen. Require this to reproduce the old frame before shifting.
        for x in range(144,160):
            for y in range(176,206):
                on=(x,y)in twos
                prev=(x-1,y)in twos
                color=backdrop.getpixel((x,y))
                if blended and (on or prev):
                    background=plain.getpixel(((x-1 if on else x)&~1,y))
                    rgb=(1,1,1) if on and prev else tuple(((v>>3)+1)//2 for v in background)
                    if not compact:
                        for level,c in zip(rgb,before.getpixel((x,y))):
                            check(levels.setdefault(level,c)==c,'Inconsistent bsnes mix')
                    check(all(k in levels for k in rgb),'Unknown bsnes level')
                    color=tuple(levels[k]for k in rgb)
                elif on:
                    color=BLACK
                out.putpixel((x,y),color)
        # The right-hand field has a flat tinted background. On the raw
        # cores, odd ink clears the next even pixel's blue addition.
        for x in range(368,384):
            for y in range(170,180):
                on=(x,y)in seven
                prev=(x-1,y)in seven
                paper=(180,174,148) if lib=='snes9x' else (181,173,148)
                blue=(*paper[:2],255)
                if blended:
                    color=(blue,(75,75,132),(2,2,2))[int(on)+int(prev)]
                elif not x%2 and prev:
                    color=BLACK if on else paper
                elif on:
                    color=BLACK if x%2 else (8,8,131 if lib=='snes9x' else 132)
                else:
                    color=blue
                out.putpixel((x,y),color)
        return out

    check(render(False).tobytes()==before.tobytes(),'Original does not show 2, 2, 7')
    check(not blended or levels=={1:2,4:16,5:23,7:38,8:47,9:56,10:66,11:75},'Wrong bsnes levels')
    expected=render(True)
    from PIL import ImageChops
    difference=ImageChops.difference(before,expected)
    check(sum(n for n,color in difference.getcolors()if any(color))==CHANGES[lib],'Unexpected number of changes')
    return expected


def status(old,path,i,lib):
    expected=reference(old,i,lib)
    check(p.picture(path,'status').tobytes()==expected.tobytes(),f'Wrong Equipment pixels for {lib} alias {i}')
    return True


def verify(root,candidate):
    return redwood.batteries(root,candidate=candidate,status_check=status)
