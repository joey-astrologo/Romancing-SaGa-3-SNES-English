"""Verify and export the Commands preview. Keep the keyboard experiment separate."""
import argparse
import json
import os
from pathlib import Path
import tempfile

from PIL import Image

from . import battle_techniques, camp_trial, compatibility, item_stats, item_stats_check, latest
from . import map_windows, multibank_check, popup_english, popup_status, post_combat
from . import regression as r, shop_prompts
from .remaster import check

GEAR = {
    "snes9x":"d17c81031742f564014648b6afbd50d46c7e406e623f5098d314e749986f72f9",
    "bsnes":"c823460477777709f37c888318185fbccc91facfe0733a6b9fd19087e8c4f619",
    "bsnes2014_accuracy":"2a17a6aec4a7e6fd23358c104d70d85907142ec59f1f0b09eb0d69a8dca6a838",
}


def builds():
    parent = shop_prompts.build(weapons=True)
    trial = camp_trial.build(item_stats.build(parent))
    return parent,trial


def capture(root,parent,trial,jobs):
    roms = compatibility.images(trial)
    (root/"images.json").write_text(json.dumps({k:r.sha(v) for k,v in roms.items()}))
    item_stats_check.capture(root,parent,trial)
    battle_techniques.run(root/"battle",parent[1],trial[1])
    camp_trial.run_variant(root/"camp",parent,trial)
    for name in ("boss","dialogue","status","pops","maps"):
        (root/name).mkdir()
    post_combat.capture(root/"boss",trial,("jp","menus"))
    (root/"boss/rom.sha256").write_text(r.sha(trial[1]))
    for i,name in enumerate(("jp","en")):
        path = root/"pops"/name
        path.mkdir()
        popup_english.oam.capture(path,trial[i],"popup_assignment.lua",sync_opening=bool(i),checkpoint=True)
        for case in (("english",) if i else ("blind","confuse","alternate")):
            popup_status.capture(root/"status",case,trial[i],checkpoint=path/"12400.mss")
    map_windows.capture(root/"maps",*trial[:2],map_windows.CASES)
    multibank_check.capture(root/"dialogue",trial,jobs)
    for core in GEAR:
        path = root/(core+"-gear")
        path.mkdir()
        r.launch_core(path,trial[1],core,r.fills()["FF"],"equipment")
    compatibility.capture_mesen(root,roms,jobs,inventory=True)
    compatibility.capture_cores(root,roms,jobs)
    compatibility.saves(root,roms,jobs)


def check_gear(root):
    for key,expected in GEAR.items():
        path = root/(key+"-gear")
        data = json.loads((path/"core.json").read_text())
        check(data["route"]=="equipment" and data["frames"]==8160 and
              data["captures"]=={"8160":"equipped"},"Wrong equipment core case")
        if key!="bsnes":
            check(data["state"]["8160"]==dict(event="B3A",pc="FCC7B4",active=0,row=0,count=0,story=2),
                  "Wrong equipment state")
        with Image.open(path/"equipped.png") as im:
            check(im.size==(512,224) and r.sha(im.convert("RGB").tobytes())==expected,
                  "Changed equipment screen on "+key)
    return sorted(GEAR)


def check_dialogue(root,trial):
    ref = json.loads((r.TEST/"multibank.json").read_text())
    check(ref["image"]==trial[2]["dialogue"],"Changed 52-event source")
    result = multibank_check.verify(root/"dialogue",trial)
    expected = dict(ref["scenes"])
    expected["61099"] = dict(event="852",route="deep852",start=13308,jp=13346,en=13346,
                             close=13482,retained="852")
    check(result["scenes"]==expected and result["screen_checks"]==ref["screen_checks"]
          and result["visited"]==len(trial[5]),"Changed dialogue dispatches or timing")
    return dict(passages=len(expected),markers=result["visited"],screens=result["screen_checks"])


def check_popups(root,trial,*,baseline=None):
    path = root/"pops"
    effects = popup_english.verify(path,trial[0],relocated=trial[4],blind=True,baseline=baseline)
    def events(side):
        return [(f,v.split()[0]) for f,k,v in r.read_trace(path/side) if k=="event"]
    check(events("jp")==events("en"),"Changed opening battle timeline")
    popup_status.verify(root/"status",trial[0])
    counts = {key:len(data["oam"]) for key,data in effects.items()}
    counts["blind"] = sum(bool(popup_status.state("english",t,(root/"status/english"/f"{t}.bin").read_bytes()))
                          for t in range(12959,12990))
    check(counts==dict(stun=31,miss=31,blind=31),"Incomplete battle feedback")
    return counts


def verify(root,parent,trial):
    roms = compatibility.images(trial)
    check(json.loads((root/"images.json").read_text())=={k:r.sha(v) for k,v in roms.items()},
          "Trial does not match captures")
    stats = item_stats_check.verify(root,parent,trial)
    battle = battle_techniques.verify(root/"battle",trial[1])
    camp = camp_trial.verify(root/"camp",parent,trial)
    victories = post_combat.verify_menus(root/"boss",trial)
    maps = map_windows.verify(root/"maps",*trial[:4])
    windows = sum(len(v) for k,v in maps.items() if k.startswith("en"))
    check(windows==14,"Missing map windows")
    report = dict(stats=stats,battle=battle,camp=camp,victories=victories,windows=windows,
                  equipment=check_gear(root),effects=check_popups(root,trial),dialogue=check_dialogue(root,trial),
                  ips=trial[2]["ips"])
    report.update(compatibility.compare(root,trial,roms))
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    item_stats_check.gallery(root,trial[0])
    battle_techniques.gallery(root/"battle")
    camp_trial.gallery(root/"camp")
    return report


def export(root,parent,trial):
    report = verify(root,parent,trial)
    check(report["passed"] and report["images"]["multibank"]==r.sha(trial[1])
          and report["saves"]==dict(writes=9,reloads=27,screens=171)
          and report["battle"]["rows"]==18 and report["stats"]["inventory"]==216
          and report["dialogue"]["passages"]==99,"Incomplete Commands checks")
    dest = latest.DEST
    dest.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        latest.export(*trial[:3],tmp)
        for path,name in ((latest.ROM,"RS3-English-Commands.sfc"),(latest.PATCH,"RS3-JP-v1.1-to-English-Commands.ips")):
            os.replace(Path(tmp)/path,dest/name)
    print(dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs",type=int,default=6)
    parser.add_argument("--recheck",type=Path)
    parser.add_argument("--preview",action="store_true")
    args = parser.parse_args()
    check(args.jobs>0,"Expected a positive number of workers")
    parent,trial = builds()
    root = args.recheck or Path(tempfile.mkdtemp(dir=r.WORK,prefix="commands-"))
    print(root,flush=True)
    if not args.recheck:
        capture(root,parent,trial,args.jobs)
    (export if args.preview else verify)(root,parent,trial)
    print("PASS. Open work/item-stats.html")


if __name__=="__main__":
    main()
