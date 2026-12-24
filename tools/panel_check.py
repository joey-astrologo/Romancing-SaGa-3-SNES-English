"""Compare the six real party switches against Atlas, including every intermediate title."""
from PIL import ImageChops
from . import field_check, party_switch, regression as r, status_panel
from .remaster import check

ACTORS = party_switch.ACTORS
replay = party_switch.replay


def trace(direct):
    lines = []
    for i,(_,title,sex) in enumerate(ACTORS):
        frame = 13440+90*i+(1 if i else 3)
        method = "direct" if i and direct else "title"
        lines.extend([f"{frame} {method} {title}",f"{frame} sex {sex}"])
        if method=="title":
            lines.append(f"{frame+4} overlay {i+1}")
    return lines


def compare_party(control,trial,key):
    left,right = [(folder/f"{key}.bin").read_bytes() for folder in (control,trial)]
    # The play clock runs while input is accepted. Direct switches no
    # longer wait for two extra uploads. All actor data must match.
    check(len(left)==len(right)==1024 and left[:778]==right[:778] and left[782:]==right[782:],
          f"Party changed at {key}")
    a,b = [status_panel.screenshot(folder,key) for folder in (control,trial)]
    diff = ImageChops.difference(a,b)
    # The portrait sprites animate independently of panel rendering.
    for row in range(6):
        top = 30+64*row
        diff.paste(0,(32,top,112,top+68))
    check(diff.getbbox() is None,f"Changed surrounding pixels at {key} {diff.getbbox()}")
    return a,b


def verify(root,base,image):
    control,trial = root/"control",root/"trial"
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong party switch cartridge")
        check((folder/"panel.tsv").read_text().splitlines()==trace(folder==trial),
              "Wrong actor or status timing")
    names = status_panel.titles(image)
    for i,(actor,title,sex) in enumerate(ACTORS):
        start = 13440+90*i
        key = str(start+60)
        regions = status_panel.labels(control,i+1,key,names[title],sex)
        _,current = compare_party(control,trial,key)
        if not i:
            status_panel.labels(trial,1,key,names[title],sex)
        else:
            check((trial/f"header{i+1}.bin").read_bytes()==status_panel.expected_header(names[title],sex),
                  f"Wrong title buffer for {actor}")
            # Only adjacent completed headers are legal. The stat labels
            # must remain intact throughout, even on actor wraparound.
            header = (272,30,496,62)
            old,new = previous.crop(header).tobytes(),current.crop(header).tobytes()
            settled = False
            for tick in range(start,start+17):
                shot = status_panel.screenshot(trial,str(tick))
                row = shot.crop(header).tobytes()
                check(row==new or (row==old and not settled),f"Unexpected title at {tick}")
                settled |= row==new
                for box in regions[:-2]:
                    check(shot.crop(box).tobytes()==current.crop(box).tobytes(),f"Label flash at {tick}")
            check(settled,f"{actor} did not settle")
        previous = current
    for screen in compare_party(control,trial,"14140"):
        field_check.lettering(screen,352,350,"Sinon Woodlands",1,10)
        field_check.lettering(screen,288,46,"Equipment",2,4)
    return dict(members=6,switches=6,frames=102,panels=7,wrap=True,native_title_frames=0)
