"""Check title and defense redraws while switching a real six-member party."""
from concurrent.futures import ThreadPoolExecutor
from . import regression as r, spell_menu, status_panel
from .remaster import check


def replay(root,base,image):
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(spell_menu.capture,root/key,cart,script="party_switch.lua",last=14150)
                for key,cart in (("control",base),("trial",image))]
        for job in jobs:
            job.result()


ACTORS = (("Julian",0,0),("Ellen",0,1),("Sarah",0,1),("Thomas",0,0),
          ("Khalid",1,0),("Monika",3,1),("Julian",0,0))


def verify(root,base,image):
    from . import field_check
    control,trial = root/"control",root/"trial"
    names = status_panel.titles(image)
    for folder,cart in ((control,base),(trial,image)):
        check((folder/"sha256.txt").read_text().strip()==r.sha(cart),"Wrong switch image")
        expected = []
        for i,(_,title,sex) in enumerate(ACTORS):
            frame = 13440+90*i+(1 if i else 3)
            expected.extend([f"{frame} title {title}",f"{frame} sex {sex}"])
            if folder==trial:
                expected.append(f"{frame+4} overlay {i+1}")
        check((folder/"panel.tsv").read_text().splitlines()==expected,"Changed character selection")
        screen = status_panel.screenshot(folder,"14140")
        field_check.lettering(screen,352,350,"Sinon Woodlands",1,10)
        field_check.lettering(screen,288,46,"Equipment",2,4)

    # Compare each intermediate title against the corresponding native
    # title and the two adjacent English states. Record the flash so a
    # later change can remove it without losing settled-screen coverage.
    box = (272,30,400,62)
    flashes = []
    for i,(actor,title,sex) in enumerate(ACTORS):
        start = 13440+90*i
        key = str(start+60)
        status_panel.labels(trial,i+1,key,names[title],sex)
        native = status_panel.screenshot(control,key).crop(box).tobytes()
        current = status_panel.screenshot(trial,key).crop(box).tobytes()
        frames = [status_panel.screenshot(trial,str(start+t)).crop(box).tobytes() for t in range(17)]
        check(frames[-1]==current and current!=native,f"{actor} did not settle in English")
        if i:
            check(all(row in (previous,native,current) for row in frames),"Torn title during switch")
            flashes.append(frames.count(native))
        previous = current
    return dict(members=6,panels=7,wrap=True,native_title_frames=flashes)
