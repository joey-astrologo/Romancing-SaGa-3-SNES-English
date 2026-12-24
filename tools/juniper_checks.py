"""Verify the expanded war council separately from the standard preview."""
import json
from . import camp_juniper, directory_trial, juniper_bank as bank, juniper_build
from . import multibank_check as mc, regression as r, rowan_audit, rowan_expansion as rowan
from .remaster import check


def english(parent,*,mp):
    control,spans,moving=rowan.relocate(parent)
    if mp:
        trial=juniper_build.build(parent)
        control=juniper_build.expand(parent,trial)
    blob,bits,_,live=camp_juniper.compile_event(parent[0])
    check(len(live)==5 and len(camp_juniper.SPEECH)==13,"Missing dialogue or live names")
    cart=bank.insert(control,blob,bits,edits=camp_juniper.edits(blob,live))
    check(cart[bank.DEST:bank.DEST+len(blob)]==blob and cart.count(blob)==1,"Wrong script placement")
    rowan_audit.audit(cart[:0x400000])
    return cart,spans,moving,bits,len(blob)


def capture(root,trial,*,mp=True):
    cart=english(trial,mp=mp)[0]
    root=root.resolve()
    root.mkdir(parents=True)
    directory_trial.sweep(root,cart,trial[4],direct=True)
    mc.marker_probe(root/"markers",cart,None,expanded=True)
    (root/"markers/sha256.txt").write_text(r.sha(cart))
    rowan.exp.base.marker_probe(root/"markers43",cart)
    rowan.exp.marker_probe(root/"markers44",cart,overflow=True)


def verify(root,trial,*,mp=True):
    cart,spans,moving,bits,length=english(trial,mp=mp)
    digest=r.sha(cart)
    for name in ("markers","markers43","markers44","selector"):
        check((root/name/"sha256.txt").read_text().strip()==digest,"Wrong Juniper probe image")
    moved={rowan.exp.address(pc) for pc in moving}
    overflow={p for p in trial[5] if 0xef8800<p<=0xef8e00}
    check(moved.isdisjoint(bits) and len(moved)==1592 and len(overflow)==117,
          "Overlapping or missing markers")
    count=bank.directory(trial[0],trial[4],spans,(root/"selector/lookups.tsv").read_text(),length)
    cases=rowan.exp.verify_markers(root,moved|bits,overflow=overflow)
    check(cases==244226,"Incomplete routing sweep")
    result=dict(sha256=digest,mp=mp,slots=count,events=len(trial[4])+1,probes=cases,
                passages=trial[2]["passages"]+len(camp_juniper.SPEECH),bytes=length,
                added=len(bits),markers=len(trial[5])+len(bits))
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


def capture_play(root,trial):
    """Long enough to see the post-85A dialogue, plus independent MP controls."""
    from . import digits_juniper, linked_check
    image=english(trial,mp=True)[0]
    root=root.resolve()
    linked_check.replay(root,"complete",image,fixture="plan",return_event=bank.EVENT,grant_last=18000)
    (root/"complete/sha256.txt").write_text(r.sha(image))
    digits_juniper.capture(root/"expanded",juniper_build.expand(trial,juniper_build.build(trial)))
    digits_juniper.capture(root/"menu",image)


def check_draws(lines,compiled):
    blob,bits,_,live=compiled
    draws=[]
    names=[]
    for row in lines:
        fields=row.split()
        pc=int(fields[3],16)
        if not bank.DEST<=pc<bank.DEST+len(blob):
            continue
        value=int(fields[4],16)
        if fields[2]=="glyph":
            draws.append(pc)
            check(blob[pc-bank.DEST]==value,"Changed glyph operand")
        elif fields[2]=="step" and value in (0x4a,0x3b):
            check(blob[pc-bank.DEST]==value,"Changed name command")
            names.append(pc+2)
    check(draws==sorted(bits) and names==sorted(live),"Missing or repeated dialogue draws")
    return len(draws),len(names)


def verify_direct(folder,trial,image):
    check((folder/"sha256.txt").read_text().strip()==r.sha(image),"Wrong assisted image")
    compiled=camp_juniper.compile_event(trial[0])
    camp_juniper.verify_literal(compiled)
    draws,names=check_draws((folder/"windows.tsv").read_text().splitlines(),compiled)
    check(r.read_trace(folder)[-7:]==[
        (7861,"fixture","406 858 06 06"),(7861,"event","858 42 4000 4850"),
        (11071,"event","85A 44 749F 7698"),(15103,"event","B39 FC C77F C784"),
        (15105,"event","B3A FC C784 C7B4"),(15112,"event","B3B FC C7B4 C7C3"),
        (18000,"done","7")],"Changed council route")
    calls=[line.split() for line in (folder/"calls.tsv").read_text().splitlines()]
    for head in ("7861 step 858 424000 4850 00","11071 step 858 424680 4850 00",
                 "11088 step 85A 44749F 7698 01 424682 4850",
                 "13661 pop 85A 447698 7698 01 424682 4850",
                 "13662 step 85A 424682 4850 00","15220 pop B3B 424850 4850 00",
                 "15221 done B3B 424850 4850 00"):
        values=head.split()
        check(sum(row[:len(values)]==values for row in calls)==1,"Bad return path "+head)
    pages={f"page{i}.bin" for i in range(1,38)}
    check({p.name for p in folder.glob("page*.bin")}==pages and
          all((folder/f"page{i}.bin").stat().st_size==(4034 if 5<=i<=13 or 22<=i<=24 or i==29 else 1946)
              for i in range(1,38)),"Incomplete page capture")
    return dict(draws=draws,live=names,pages=len(pages),return_pc="424682",end="424850")


def verify_menu(root,trial,image):
    from . import digits_juniper as mp
    left,right=root/"expanded",root/"menu"
    baseline=juniper_build.expand(trial,juniper_build.build(trial))
    for folder,cart in ((left,baseline),(right,image)):
        mp._records(folder,cart,direct=True)
    def files(path):
        return {f.name for ext in ("*.bin","*.tsv","*.srm") for f in path.glob(ext)}
    keys=files(left)
    check(keys==files(right) and len(keys)>1000,"Missing MP recordings")
    for key in keys:
        check((left/key).read_bytes()==(right/key).read_bytes(),"Changed expanded MP evidence "+key)
    for i in range(7):
        key=str(13500+90*i)
        old,now=[mp.panel.screenshot(f,key) for f in (left,right)]
        check(old.crop((112,0,512,448)).tobytes()==now.crop((112,0,512,448)).tobytes(),
              "Different settled MP panel")
        if i:
            mp._transition(right,i,previous,now)
        previous=now
    return dict(same_files=len(keys),switch_frames=102,panels=7)


def verify_play(root,trial):
    image=english(trial,mp=True)[0]
    result=dict(sha256=r.sha(image),direct=verify_direct(root/"complete",trial,image),
                menu=verify_menu(root,trial,image))
    (root/"play.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
