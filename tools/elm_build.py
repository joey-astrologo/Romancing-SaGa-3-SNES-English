"""Private 8 MiB integration of the centered cheer, keyboard and live-name joins."""
from concurrent.futures import ThreadPoolExecutor
import json
from . import camp_elm as camp, creation_back, creation_delete, juniper_names as names
from . import juniper_tavern as tavern, regression as r, rowan_audit
from .remaster import check

SHA="9b7f63453fe1b4bc30a4f31257b3d6e92a2225adb48e88fc674594ce2cd7029e"


def combine(source):
    original=camp.build(source,center=True)
    keyboard=creation_back.apply(creation_delete.apply(original))
    image=names.install(keyboard,align=True)
    check(r.sha(image)==SHA and len(image)==0x800000,"Unexpected Elm cartridge")
    check(image==creation_back.apply(creation_delete.apply(names.install(original,align=True))),
          "Order-dependent creation and dialogue patches")
    rowan_audit.audit(image[:0x400000])
    return image


def capture(root,parent):
    source=tavern.expanded(parent)
    image=combine(source)
    capture_pair(root,image)


def capture_pair(root,image):
    def run(hero):
        camp.record(root/"field"/hero,hero,image,camp.shots(hero,True,True),alt=True)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(run,camp.jun.HEROES))
    camp.capture_transfers(root,image,jobs=2)


def verify(root,parent,reference):
    source=tavern.expanded(parent)
    return verify_pair(root,source,combine(source),reference)


def verify_pair(root,source,image,reference):
    original=camp.build(source)
    digest=r.sha(image)
    programs=camp.compile_events(source)
    result=dict(sha256=digest,center=True,gap=5,heroes={})
    for hero in camp.jun.HEROES:
        shots=camp.shots(hero,True,True)
        folder=root/"field"/hero
        known=reference/"field"/hero
        check(camp.read(folder,image,hero,shots)==camp.read(known,original,hero,shots),
              "Changed default camp route "+hero)
        check(json.loads((known/"core.json").read_text())==json.loads((folder/"core.json").read_text()),"Wrong route metadata")
        pictures={f.name for f in known.glob("*.png")}
        check(pictures and pictures=={f.name for f in folder.glob("*.png")} and
              all((known/name).read_bytes()==(folder/name).read_bytes() for name in pictures),
              "Changed pixels on "+hero)
        result["heroes"][hero]=camp.pixels(folder,hero,True)
    result["transfers"]={k:camp.verify_transfer(root/"items"/k,k,programs,digest,center=True)
                         for k in ("passages859","fifth","sixth")}
    (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result
