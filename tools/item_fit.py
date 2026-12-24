"""Measure English item names without assigning a menu capacity from ROM slot size."""
import argparse
from collections import Counter
from contextlib import closing
import json
from pathlib import Path
import sqlite3

from . import ability, batch, latin, regression as r, sfc
from .remaster import check


def measure(slot,offset,status,archive,unity):
    row = dict(slot=slot,offset=f"{offset:06X}",status=status,archive=archive,unity=unity)
    if status!="consistent" or (archive and unity and archive!=unity):
        return dict(row,source="review")
    text = archive or unity
    if not text or not text.strip():
        return dict(row,source="missing")
    missing = sorted(set(text)-batch.FONT.keys())
    if missing:
        return dict(row,source="unsupported",missing=missing)
    check(text==text.strip(),"Review name padding before measuring")
    ink,outlined = latin.compose(text,batch.FONT)
    check(outlined==batch.width(text) and min(x for x,y in ink)==1,"Bold spacing mismatch")
    source = "both" if archive and unity else "archive" if archive else "unity"
    return dict(row,source=source,name=text,ink_px=outlined-2,outlined_px=outlined,
                single_byte_length=len(text))


def scan(db,rom):
    _,base,size,count,_ = next(row for row in sfc.FIXED if row[0]=="items")
    rows = db.execute("""SELECT slot,offset,raw,status,archive_en,unity_en FROM slots
                         WHERE category='items' ORDER BY slot""").fetchall()
    check(len(rows)==count,"Incomplete item table")
    items = []
    for i,(slot,offset,raw,status,archive,unity) in enumerate(rows):
        check(slot==i and offset==base+i*size and raw==rom[offset:offset+size],
              f"Stale item slot {i}")
        items.append(measure(slot,offset,status,archive,unity))
    measured = [item for item in items if "ink_px" in item]
    check(measured,"No measurable item names")
    stats = dict(slots=len(items),sources=Counter(item["source"] for item in items),
                 measured=len(measured),distinct=len({item["name"] for item in measured}),
                 longest_ink_px=max(item["ink_px"] for item in measured),
                 beyond_slot_if_single_byte=sum(item["single_byte_length"]>size for item in measured))
    return dict(summary=stats,slot_bytes=size,inventory_limit_px=None,equipment_limit_px=None,items=items)


def interior(image):
    # Read the dark edges immediately inside both four-pixel light bars.
    edge = [(24,24,24)]+[(222,222,222)]*4+[(24,24,24)]
    for x in (24,112):
        for y in range(33,45):
            check([image.getpixel((x+i,y)) for i in range(6)]==edge,"Battle frame changed")
    return 24+len(edge),112


def hand_axe(report,path):
    """Bound one command by the inside of its frame in the existing Japanese capture."""
    from PIL import Image
    ref = json.loads((r.TEST/"tomahawk.json").read_text())["hand_axe"]
    check(path.name=="hand_axe.png" and r.screenshot(path)==ref,"Wrong Hand Axe reference")
    with Image.open(path) as image:
        image = image.convert("RGB")
    left,right = interior(image)
    slot = int(ability.COMBAT[10680].split()[3],16)
    item = report["items"][slot]
    check(item.get("name")=="Hand Axe","Wrong weapon association")
    return dict(frame=10680,slot=slot,left=left,right_exclusive=right,interior_px=right-left,
                ink_px=item["ink_px"],outlined_px=item["outlined_px"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--battle",type=Path,help="Optional Japanese hand_axe.png from a Tomahawk replay")
    args = parser.parse_args()
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        report = scan(db,r.rom_bytes())
    if args.battle:
        report["battle_command"] = hand_axe(report,args.battle)
    path = r.WORK/"item-fit.json"
    path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report["summary"]))
    print(path)


if __name__=="__main__":
    main()
