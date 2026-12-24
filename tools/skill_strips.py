"""Share eight-pixel columns in Skills and check them against Ridge."""
from concurrent.futures import ThreadPoolExecutor
import json
import struct

from . import name_entry, regression as r, spell_list, spell_menu, tech_list, tech_more, tech_next
from .remaster import check

RIDGE = "2e9a7ff73490431111af48443bb2162258f148595a970a56b94e6aa726cb88ba"
LISTS = (("skills",tech_next,"tech_next.lua",15990),("spells",spell_list,"spell_list.lua",15840),
         ("previous",tech_list,"tech_list.lua",16950),("clubs",tech_more,"tech_more.lua",15990))
START,END = 0x2bf363,0x2bf452


def records(image):
    for _,module,_,_ in LISTS:
        if module==spell_list:
            parts = module.chunks(image)[1:]
        else:
            parts = module.pack(image)
        for pos,data in parts:
            check(image[pos:pos+len(data)]==data,"Changed source table or mask")
        pos,rows = parts[0]
        fields = {}
        for i in range(0,len(rows),8):
            a = int.from_bytes(rows[i+3:i+6],"little")-0xc00000
            count,height = rows[i+6:i+8]
            check(0<count<=2*rows[i+2] and 11<=height<=14,"Invalid strip dimensions")
            fields[pos+i] = tuple(image[p:p+height].ljust(14,b"\0") for p in range(a,a+height*count,height))
        yield fields,parts[1:]


def layout(image,*,avoid=()):
    check(r.sha(image)==RIDGE,"Expected Ridge")
    out = bytearray(image)
    fields,regions = {},{}
    for rows,areas in records(image):
        fields.update(rows)
        for pos,data in areas:
            check(out[pos:pos+len(data)]==data,"Overlapping source masks")
            regions[pos] = len(data)
            out[pos:pos+len(data)] = b"\xff"*len(data)
    # Leave the biggest runs intact. First place whole lists, then single strips.
    remaining = regions.copy()
    for pos in avoid:
        check(pos in regions,"Unknown graphics reserve")
        del remaining[pos]
    def allocate(size):
        length,base = min((n,a) for a,n in remaining.items() if n>=size)
        pos = base+regions[base]-length
        remaining[base] -= size
        return pos
    streams = {row:allocate(len(row)*3) for row in sorted(set(fields.values()),key=lambda s:(-len(s),s))}
    masks = {}
    for row,addr in streams.items():
        for data in row:
            if data not in masks:
                p = masks[data] = allocate(14)
                out[p:p+14] = data
            out[addr:addr+3] = (0xc00000+masks[data]).to_bytes(3,"little")
            addr += 3
    for pos,row in fields.items():
        out[pos+3:pos+6] = (0xc00000+streams[row]).to_bytes(3,"little")
    code = name_entry.assemble("skill_strips")
    check(len(code)==END-START,"Wrong reader size")
    out[START:END] = code
    crc = sum(out)&65535
    struct.pack_into("<HH",out,0xffdc,crc^65535,crc)
    report = dict(sha256=r.sha(out),fields=len(fields),lists=len(streams),unique=len(masks),
                  original=sum(regions.values()),free=sum(remaining.values()),largest=max(remaining.values()))
    if avoid:
        report["reserved"] = sum(regions[p] for p in avoid)
    return bytes(out),report,{p:size-remaining[p] if p in remaining else 0 for p,size in regions.items()}


def build(image):
    cart,report,_ = layout(image)
    return cart,report


def replay(root,image):
    root.mkdir()
    cart,_ = build(image)
    def capture(item):
        key,_,script,last = item
        spell_menu.capture(root/key,cart,script=script,last=last)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(capture,LISTS))


def verify(root,reference):
    base = (reference/"test.sfc").read_bytes()
    cart,report = build(base)
    report["pages"] = compare(root,reference,cart)
    (root/"results.json").write_text(json.dumps(report,indent=2)+"\n")
    return report


def compare(root,reference,cart):
    base = (reference/"test.sfc").read_bytes()
    check(r.sha(base)==RIDGE,"Expected verified Ridge menu recordings")
    return compare_lists(root,cart,base,LISTS,{key:reference/key/"trial" for key,*_ in LISTS})


def compare_lists(root,cart,base,lists,controls,*,normalize=None,prior_panel=None):
    """Match every selected entry to a recorded cartridge and to its expected lettering."""
    from PIL import Image, ImageChops
    pages = {}
    for key,module,_,last in lists:
        control,trial = controls[key],root/key
        for folder,image in ((control,base),(trial,cart)):
            check((folder/"sha256.txt").read_text().strip()==r.sha(image),"Wrong menu cartridge")
            check((folder/"trace.tsv").read_text().splitlines()[-1]==f"{last}\tdone\t0","Truncated menu test")
        trace = "spells.tsv" if module==spell_list else "skills.tsv"
        check((trial/trace).read_bytes()==(control/trace).read_bytes(),"Changed draw timing "+key)
        fields = module.fields(base)
        rows,calls,shots = module.expected(fields)
        check([s.split(" ",1)[1] for s in (trial/trace).read_text().splitlines()]==rows,
              "Wrong menu selections "+key)
        spell_list.verify_buffers(trial,calls)
        files = {f.name for f in control.glob("*.bin")}
        check(files=={f.name for f in trial.glob("*.bin")},"Incomplete "+key)
        actor = "Thomas" if module==spell_list else "Khalid"
        if prior_panel:
            from . import menu_residue
            spell_list.verify_buffers(control,calls)
            panels=prior_panel(base,cart,actor)
            suffixes=menu_residue.suffixes(rows,calls)
            check(suffixes.keys()<=files,"Missing staged menu draws")
        for name in sorted(files):
            before,after = (side.joinpath(name).read_bytes() for side in (control,trial))
            if prior_panel and name in suffixes:
                menu_residue.compare(before,after,suffixes[name],panels,key+"/"+name)
                continue
            if normalize and before!=after and name.endswith("-before.bin"):
                # The first draw on each page reuses the actor name buffer.
                # Require both complete renderings before comparing the tail.
                from . import party_names, shop_prompts
                expected = bytearray(512)
                expected[::2] = shop_prompts.cell_data(actor,4,0).ljust(256,b"\x00")
                check(before[:512]==party_names.tiles(actor) and after[:512]==expected,
                      "Unexpected prior name in "+key+"/"+name)
                before = after[:512]+before[512:]
            check(before==after,"Changed "+key+"/"+name)
        # The harness also records the route to the menu. Compare only the
        # named menu captures, including the full cursor wrap on each page.
        poses = 0
        box = (36,22,92,88) if module==spell_list else (40,22,88,88)
        for name,page,selected in shots:
            a,b = [Image.open(folder/f"{name}.png").convert("RGB") for folder in (control,trial)]
            if normalize:
                a = normalize(a,b,actor)
            module.verify_screen(a,b,fields,name,page,selected)
            diff = ImageChops.difference(a,b)
            if diff.getbbox():
                poses += 1
                diff.paste(0,box)
                check(diff.getbbox() is None,"Changed menu pixels "+key+"/"+name)
        pages[key] = dict(draws=len(calls),screens=len(shots),poses=poses)
    return pages


def main():
    import argparse
    from pathlib import Path
    import tempfile
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference",type=Path,default=r.WORK/"ridge2")
    parser.add_argument("--recheck",type=Path)
    args = parser.parse_args()
    root = args.recheck or Path(tempfile.mkdtemp(dir=r.WORK,prefix="strips-"))/"screens"
    if not args.recheck:
        replay(root,(args.reference/"test.sfc").read_bytes())
    print(root,verify(root,args.reference))


if __name__=="__main__":
    main()
