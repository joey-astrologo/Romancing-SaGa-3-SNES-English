"""Check the shared equipment and creation graphics against a known-good cartridge."""
from PIL import ImageChops

from . import creation_grove, creation_labels, creation_stats, regression as r, status_panel as panel
from .remaster import check


def sources(image):
    # The confirmation routine copies eleven unpacked cells, separately from
    # the equipment renderer. A change to both sides of an age-only test can
    # leave that comparison equal even when both profiles are unreadable.
    data=image[panel.DATA:panel.DATA+352]
    check(r.sha(data)=="03ea382ea2e48a80cbaaf2ea28b192c820811df9f35a9e26de29b8040364eba0",
          "Changed shared defense and sex graphics")
    start=creation_stats.LAYOUT
    check(image[start:start+32]==bytes.fromhex(
          "11040428022c023002340218040438023c02400244021a020348024c025002ff"),
          "Changed profile label map")
    start=creation_stats.CODE
    check(image[start:start+114].count(bytes.fromhex("bf9072fd"))==2,
          "Changed shared confirmation graphics reader")


def frame(before,after,actor,shot):
    check(before.size==after.size==(512,448),"Wrong profile resolution")
    diff=ImageChops.difference(before,after)
    # Only the original actor's verified walking animation can change.
    creation_grove.check_pose(before,after,diff,actor,shot)
    check(diff.getbbox() is None,f"Changed confirmation panel at {diff.getbbox()} on {shot}")


def compare(reference,root,parent,image):
    sources(parent)
    sources(image)
    total=0
    for i,key in enumerate((*creation_labels.ROUTES,"wide")):
        a,b=reference/"trial"/key,root/"trial"/key
        for path,cart in ((a,parent),(b,image)):
            check((path/"image.sha256").read_text().strip()==r.sha(cart),"Wrong profile control")
        check(r.read_trace(a)==r.read_trace(b),"Changed input or seed for "+key)
        if key=="wide":
            actor=2
            shots=("1280","1340","1370")
        else:
            actor=creation_labels.ACTORS[i]
            shots=("profile","no") if key=="decline" else ("profile",)
        for shot in shots:
            if key!="wide":
                name=shot+".bin"
                check((a/name).read_bytes()==(b/name).read_bytes() and (b/name).stat().st_size==256,
                      "Changed actor data for "+key)
            frame(panel.screenshot(a,shot),panel.screenshot(b,shot),actor,key+"/"+shot)
            total+=1
    return dict(frames=total,heroes=8,declined=True,wide=True)
