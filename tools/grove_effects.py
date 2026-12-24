"""Compare the ordinary Miss and Stun route with Brook and the original cartridge."""
from . import command_preview, popup_english, popup_status, regression as r
from .remaster import check


def capture(root,parent,trial):
    (root/"pops").mkdir()
    (root/"status").mkdir()
    for name,image,cases in (("jp",trial[0],("blind","confuse","alternate")),
                             ("brook",parent[1],()),("en",trial[1],("english",))):
        path = root/"pops"/name
        path.mkdir()
        popup_english.oam.capture(path,image,"popup_assignment.lua",sync_opening=name!="jp",checkpoint=True)
        for case in cases:
            popup_status.capture(root/"status",case,image,checkpoint=path/"12400.mss")
        (path/"image.sha256").write_text(r.sha(image))


def reference(frame,japanese,brook):
    """Check every palette entry, including the field flash after Stun."""
    expected = bytearray(japanese)
    if 11095<=frame<=11097:
        # CGRAM colors 12..15, well outside OBJ palette 5 used by the words.
        check(expected[568:576]==bytes.fromhex("ff7f"*4),"Changed Japanese field palette")
        expected[568:576] = bytes.fromhex("00 00 00 1e b0 30 b8 0e")
    popup_english.compare(brook,expected,frame,blind=True)
    return expected


def verify(root,parent,trial):
    path = root/"pops"
    for name,cart in (("jp",trial[0]),("brook",parent[1]),("en",trial[1])):
        check((path/name/"image.sha256").read_text()==r.sha(cart),"Wrong popup cartridge")
    def baseline(frame,japanese):
        source = (path/"brook/popup"/f"{frame}.bin").read_bytes()
        check(source==(path/"en/popup"/f"{frame}.bin").read_bytes(),f"Changed Brook sprite state at {frame}")
        return reference(frame,japanese,source)
    return command_preview.check_popups(root,trial,baseline=baseline)
