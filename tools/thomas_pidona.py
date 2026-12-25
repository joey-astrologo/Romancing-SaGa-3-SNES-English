"""Thomas from power-on to the Pidona jewel and locked door."""
import ctypes
from pathlib import Path
import sys
from unittest.mock import patch

from . import cinnamon, juniper_names, loanne_gate
from .remaster import check

r = loanne_gate.r
core = loanne_gate.a.CORE
ROOT = r.WORK / "thomas-pidona" / "complete"
IMAGE = cinnamon.FIXED / "test.sfc"
SHA = cinnamon.REPAIR
PREFIX = "7405915ee173994ac1d96d8352be9d47a0d50002938911705547209a1e2cd727"
IMAGES = {
    "snow": ("5fa6fbe6aa90d89deaf1886a35cc7a4c8117e09ee0fa81d529c68fe33bee4e1b",r.WORK/"clove-forest/snow/test.sfc"),
    "matched": ("a2ad8904af0aa32683b70ef5b1b079c145e412ea90a6d22931fc977d573ad64f",r.WORK/"clove-forest/matched/test.sfc"),
    "scratch": ("5568f2f4440088df074ef9558892b44a4a5855f9f30bd40bfc0cac240eb8dfe4",r.WORK/"clove-forest/scratch/test.sfc"),
    "cinnamon": (SHA,IMAGE),
    "nutmeg": ("29177d3b9a8d536f281cc149c95b8f63bf1a64194089a5bad0903467d98932a6",r.WORK/"nutmeg/trial/test.sfc"),
    "door": ("cc44f2b665e842b083d0ee312ea1d2f988bc1cd65ba68ffad76c13417cb1a900",r.WORK/"pidona-door/muse/aligned/test.sfc"),
    "clove": ("d2172844cc1d7f73d056bee4b4124fe6b2eaeea78a82ce50f8576feb831e6052",r.WORK/"clove/trial/test.sfc"),
}
STOP = 137415
# Timing of the existing Cinnamon Thomas/Luna camp route, including partial releases.
RELEASE = ((25860,4),(25920,4),(26220,1),(26311,3),(26371,3),(26550,4),
           (26730,4),(26820,4),(27150,4),(27210,4),(27270,4),(27330,4),
           (27480,4),(27540,4),(27660,4),(27720,4),(27780,4),(27840,4),
           (27900,4),(27960,4),(28320,3),(28560,4),(28621,3),(28680,4),
           (28740,4),(28800,4),(28860,4),(28920,3),(29011,3),(29070,4))
MOVES = (
    # North through forest 253, fight four groups at the exit.
    (37000,221,'u'),(37221,40,'r'),(37261,40,'u'),(37301,104,'r'),(37405,122,'u'),
    (37561,24,'r'),(37585,52,'u'),(37637,75,'r'),(37712,241,'u'),(37961,10,'r'),
    (37971,210,'u'),(38181,27,'l'),(38208,238,'u'),(38446,40,'l'),(38486,216,'u'),
    (53500,165,'u'),
    # River 2A3, around the western bank and over the logs to the eastern exit.
    (54361,132,'u'),(54493,129,'l'),(54651,70,'d'),(54721,43,'l'),(54764,1,'d'),
    (54765,24,'r'),(54789,48,'d'),(54837,103,'l'),(54940,202,'u'),(55142,91,'r'),
    (55233,167,'u'),(55400,49,'l'),(55449,107,'u'),(55556,19,'l'),(55575,142,'u'),
    (55761,16,'d'),(55777,63,'r'),(55840,24,'d'),(55864,302,'r'),(62496,16,'r'),
    (62512,59,'d'),(62571,79,'l'),(62650,147,'d'),(62797,187,'r'),(63026,372,'d'),
    (68221,86,'d'),(68307,28,'l'),(68335,18,'d'),(68353,154,'r'),(68526,440,'u'),
    (68986,28,'u'),(69014,100,'r'),
    # Podorui to Castle Leonid via the east stairs in the snow.
    (69641,219,'r'),(69860,270,'u'),(70176,217,'l'),(70393,100,'u'),(70591,29,'r'),
    (70620,186,'u'),(71041,99,'u'),(71140,55,'l'),(71195,1,'u'),(71263,12,'d'),
    (71275,349,'r'),(71641,18,'r'),(71707,208,'u'),(71915,260,'l'),(72175,371,'u'),
    (72546,110,'r'),(72656,215,'u'),(72871,75,'r'),(72946,261,'u'),(75177,176,'u'),
    # Return through the snow, select the cave and leave immediately.
    (75670,544,'d'),(76214,74,'l'),(76288,157,'d'),(76445,107,'l'),(76552,160,'d'),
    (76954,57,'d'),(77011,48,'l'),(77059,36,'d'),(77095,78,'l'),(77173,264,'d'),
    (77437,47,'r'),(77484,180,'d'),(77830,3,'x'),(83991,33,'u'),(84024,41,'r'),
    (84065,178,'d'),(84455,4,'x'),(84631,13,'u'),(84644,11,'l'),(84988,85,'d'),
    (85295,11,'r'),(85306,13,'d'),
    # Back to Podorui and the castle.
    (85689,9,'u'),(85701,219,'r'),(85920,270,'u'),(86236,217,'l'),(86453,100,'u'),
    (86651,29,'r'),(86680,186,'u'),(87137,100,'u'),(87237,5,'r'),(87338,312,'r'),
    (87650,200,'u'),(100016,18,'r'),(100082,208,'u'),(100290,260,'l'),(100550,371,'u'),
    (100921,110,'r'),(101031,215,'u'),(101246,75,'r'),(101321,25,'u'),
    # Report of victory, then the audience in Loanne.
    (107719,18,'l'),(107737,375,'u'),(108112,110,'r'),(108222,215,'u'),(108437,75,'r'),
    (108512,658,'u'),
    # Grandfather's house to Myules, then the Pidona ferry.
    (114003,75,'l'),(114078,120,'d'),(114406,45,'d'),(114451,60,'l'),(114511,76,'d'),
    (114862,5,'x'),(115063,19,'l'),(115496,70,'l'),(115566,183,'d'),(115749,120,'l'),
    (115869,185,'d'),(116126,125,'l'),(116251,124,'d'),(116375,120,'l'),(116495,185,'d'),
    (116746,93,'d'),(116881,81,'l'),(116974,17,'u'),(117004,8,'l'),(117027,22,'d'),
    (119350,222,'l'),(119580,108,'d'),
    # Leave the family's room. Re-enter the house as the servant walks past.
    (123496,60,'r'),(123556,134,'d'),(123921,45,'l'),(123966,92,'d'),(124251,19,'d'),
    (124270,301,'r'),(124571,24,'u'),(124595,80,'r'),(124675,130,'d'),(124991,101,'d'),
    (125092,9,'l'),(125101,45,'u'),(125346,82,'d'),(125641,123,'u'),(126426,39,'u'),
    (126666,90,'d'),
    # Follow the clue to the pub, shop and inn.
    (126990,58,'d'),(127048,56,'r'),(127104,120,'d'),(127405,91,'d'),(127496,62,'r'),
    (127558,65,'u'),(127756,152,'u'),(127908,100,'r'),(128026,76,'d'),(128102,135,'r'),
    (128237,85,'u'),(128351,24,'d'),(128375,36,'l'),(128835,40,'r'),(128875,56,'d'),
    (128931,152,'l'),(129083,105,'d'),(129332,11,'d'),(129343,224,'l'),(129567,90,'u'),
    (129797,109,'u'),(130081,3,'u'),(130326,3,'b'),(130385,3,'b'),(130855,97,'d'),
    (131105,54,'d'),(131159,88,'r'),(131247,65,'u'),(131465,170,'u'),
    # Take the free room. Walk around the table and up the stairs.
    (132080,3,'d'),(133358,37,'u'),(133395,50,'l'),(133445,68,'u'),(133750,120,'r'),
)
PULSES = ((38730,54360),(56210,62495),(63450,68220),(71200,71202),(73207,73209),
          (73650,75176),(75360,75669),(78030,83990),(84750,84752),(85400,85402),
          (87870,100015),(101460,107718),(109310,109312),(109500,109502),(110130,114002),
          (120030,123495),(126465,126467),(126468,126468))
TAPS = (115189,117060,117220,117450,119165,125159,126636,128415,128585,128785,
        129914,130037,130136,130221,130615,130815,131635,131785,132146,132320,
        *range(134260,136061,300))
SHOTS = (36999,37560,39112,53560,54360,55990,68525,69072,69650,70620,71050,71640,
         72140,72420,72870,73140,73755,73879,73962,74125,74230,74391,74519,74605,
         75176,75352,75482,75669,77300,84000,84386,84750,84987,85388,87641,100301,
         109295,109481,110810,112610,112890,113215,114810,115142,115500,117210,117435,
         118440,119975,121829,122920,123047,123309,126601,128570,128770,130206,130318,
         130790,131775,132138,132301,133357,134212,134514,134810,135140,135415,135722,
         136036,STOP)
RAM = (36999,73140,75669,84802,84830,109295,114810,117435,123309,126601,128770,
       130206,130318,130790,131775,132138,132301,133357,136036,STOP-1)


def tape():
    keys, at = juniper_names.keys("thomas", "Luna", creation_delete=True)

    def lead(t):
        if t < 300:
            return 3 if t >= 120 and t % 30 < 4 else 255
        if t < at:
            return next((v for k,v in keys.items() if k <= t < k+4), 255)
        if t >= 10206:
            n = t - 10206 - 168
            if n < 0 or 520 <= n < 608:
                return 255
            if n >= 608:
                n -= 88
            for length, button in juniper_names.field.PATH:
                if n < length:
                    return button
                n -= length
        if t % 30 < 4:
            return 3 if t < at+90 else core.A
        return 255

    data = bytearray(lead(t) for t in range(1,37001))
    for t,length in RELEASE:
        data[t-1:t-1+length] = b"\xff"*length
    check(r.sha(data) == PREFIX, "Thomas opening inputs changed")
    data.extend(b"\xff" * (STOP-len(data)))
    for start,last in PULSES:
        for t in range(start,last+1,30):
            data[t-1:min(last,t+2)] = bytes([core.A])*min(3,last-t+1)
    for t in TAPS:
        data[t-1:t+2] = bytes([core.A])*3
    directions = dict(u=core.UP, d=core.DOWN, l=core.LEFT, r=core.RIGHT, x=9, b=0)
    for t,length,direction in MOVES:
        data[t-1:t-1+length] = bytes([directions[direction]])*length
    return bytes(data)


def worker(digest):
    cart = Path.cwd() / "test.sfc"
    check(r.sha(cart.read_bytes()) == digest and digest in {pair[0] for pair in IMAGES.values()}, "Unexpected Thomas image")
    lib = loanne_gate.a.library()
    keys = tape()

    def press(frame, hero):
        raw = lib.retro_get_memory_data(2)
        def read(addr,size=2):
            return int.from_bytes(ctypes.string_at(raw+addr,size), "little")
        if frame-1 in RAM:
            Path(f"w{frame-1}.bin").write_bytes(ctypes.string_at(raw,0x20000))
        log.write(f"{frame-1} {read(0xd51b):03X} {read(0xd0a7):03X} {read(0xd9aa)} {read(0xd9ac)} "
                  f"{read(0x78,3):06X} {read(0x7b):04X} {read(0x76,1)} {read(0x77,1)} "
                  f"{read(0xf000,1)} {ctypes.string_at(raw+0xf300,8).hex()} {read(0xf31a)} "
                  f"{read(0xf483,1)&15:X} {read(0xf4c5,1)&15:X} "
                  f"{r.sha(ctypes.string_at(raw,0x20000))} {keys[frame-1]}\n")
        return None if keys[frame-1] == 255 else keys[frame-1]

    with open("field.tsv","w") as log, patch.dict(core.NATURAL,{"field-thomas":{f:f"t{f}" for f in SHOTS}}), \
            patch.object(core,"button",press):
        core.run(r.CORES/"snes9x_libretro.dylib",cart,r.fills()["FF"],"field-thomas")


def record(label,root=ROOT):
    digest, path = IMAGES[label]
    loanne_gate.h._capture(root/label,path.read_bytes(),digest,module="tools.thomas_pidona")



# The range and native event digest protect commands on either side of the speech.
SCRIPTS = {
    0xb5e:(0x3cd11d,0x3cd2eb,"008222576c8a524a550eeaee98cebeaeda11432d7517f0e51c289410f1ad3d8a"),
    0x4c9:(0x3b46f1,0x3b4804,"a20b5e2651949ebbed74e4f33921299b63668721db132de9f112b50119de3e0e"),
    0x4cc:(0x3b4859,0x3b48b3,"31dc7d9bf165b71407f037def58df931f2360bb044fdadda6b93c5424eb9e2cb"),
    0x4d8:(0x3b4ac1,0x3b4afd,"6790959996141ffddefba3891e8178a272989a273dc7c48a77ce220ff49a65c1"),
    0x4d9:(0x3b4afd,0x3b4d44,"cf3374f26df769ca057410452d801fdcd37bb65f0e2051ecee9b2783ad0b6088"),
    0x4df:(0x3b4f92,0x3b4fbe,"f545faecd814d8c56ad39399cb64e518a450b44c05ff3dc22e70fc796ef5c005"),
    0x4e1:(0x3b4fc8,0x3b5043,"5cd9d6ef992c88dddf0010833170a95f308c85dc157dd125992e0f4ab68b7616"),
    0x4e9:(0x3b5259,0x3b5265,"3a3b6dccda764d91130c42c69f34740427d783b43d2f0a1c3f194ed008860460"),
    0x4e2:(0x3b5043,0x3b50aa,"e136e1cd5860aa30c4d80f56f6d09c34215056aef621d091ed9a47c8cb3dbdce"),
}
MATCHES = {45561:0x3b4ae6,45591:0x3b4b2a,45617:0x3b4b8a,45640:0x3b4bcc,
           45655:0x3b4c10,45658:0x3b4c19,45670:0x3b4c5d,45708:0x3b4d1f,
           46082:0x3b4fc8,46106:0x3b5043,46119:0x3b5071,
           72290:0x3cd146,72317:0x3cd1bf,72324:0x3cd1d4,72358:0x3cd261,
           72365:0x3cd277,72385:0x3cd2b0,58118:0x3b475a,58167:0x3b47d3,
           58178:0x3b47f1,58223:0x3b485c}


def source():
    """Check Steam and SFC text at the individual windows, including named substitutions."""
    import sqlite3
    import json
    from contextlib import closing
    sfc = loanne_gate.a.sfc
    org = r.rom_bytes()
    routes = tuple(sfc.event_ranges(org))
    for ev,(lo,hi,digest) in SCRIPTS.items():
        check(routes[ev][2:] == (lo,hi) and r.sha(org[lo:hi]) == digest, f"Changed event {ev:X}")
    with closing(sqlite3.connect((r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
        rev = sfc.reverse({bytes.fromhex(k):v for k,v in db.execute("SELECT code,glyph FROM glyphs")})
        rev.update({k:bytes.fromhex(v) for k,v in zip("遅援へ案注屈隠",("2313","2317","9e","23e3","2347","23a8","214e"))})
        rev.update({"*place $08":b"\x3b\x08","*place $0b":b"\x3b\x0b"})
        rev.update({"*place $00":b"\x3b\x00","*place $09":b"\x3b\x09",
                    "*member $00":b"\x39\x00","一":b"\xe5","没":b"\x23\x78"})
        rows = list(db.execute("SELECT line,ja,en,ja_cells FROM messages WHERE line BETWEEN 45561 AND 45708 "
                               "OR line IN (46082,46106,46119) OR line BETWEEN 72290 AND 72385 OR line BETWEEN 58118 AND 58223 ORDER BY line"))
    check(r.sha(json.dumps([row[:3] for row in rows]).encode()) ==
          "85333eb9009dccf26f73c0d44aeeb8b18aa591a91c1071ab19ed40140a7e6956","Changed Leonid source")
    for line,ja,en,cells in rows:
        block = b"".join(sfc.control(k) or rev[k] for k in sfc.symbols(json.loads(cells)))
        start = MATCHES[line]
        # Absolute offsets in the SFC stream where the remaster inserts breaks.
        extras = {45591:((0x3b4b4d,b"\x24\x2c"),(0x3b4b58,b"\x24")),
                  45658:((0x3b4c2d,b"\x24"),),
                  45670:((0x3b4c89,b"\x24"),(0x3b4cab,b"\xe7"),(0x3b4cac,b"\x24"),(0x3b4cdd,b"\x24")),
                  72290:((0x3cd179,b"\x24"),),72324:((0x3cd216,b"\x24"),(0x3cd238,b"\x24")),
                  72365:((0x3cd282,b"\x24"),)}
        for addr,extra in extras.get(line,()):
            i = addr-start
            check(block[i:i+len(extra)] == extra,"Missing remaster break")
            block = block[:i]+block[i+len(extra):]
        if line == 45591:
            # The SFC ends this sentence at Leonid’s name.
            block = block[:block.index(b"\x4a\x08")+2]
        if line == 46082:
            check(block[-1] == 0x2c,"Missing Steam hint wait")
            block = block[:-1]
        check(org[start:start+len(block)] == block,f"Wrong Japanese {line}")
    return {line:en for line,ja,en,cells in rows}


TAPE = "fb5d3fc6af62a9a41c71dd5ad15f6a73c7ee9706780148d147694268f0b8aa2e"
SNOW_TRACE = "c5f25e3ef9dc27bc42c5cfabf0713f08c632170b4280ca804b5ddda74aa4b477"
TRACE = "e615b10917b7496a6d98bc1d37d6faa976a540c95a2f54550f9e42ed8587c6ac"
RESULTS = (40330,41891,46753,53413,58019,61291,65410,80920,83110,89380,92260,96340,104799)
PURSE = ((36999,100),(40205,104),(41765,108),(57895,112),(61163,116),(65285,120),
         (109507,2120),(113379,3120),(130221,2620))
SCENES = ((28240,"853","24F"),(29437,"B3E","253"),(53581,"B44","2A3"),
          (69083,"85F","2A3"),(69101,"85F","06F"),(70705,"85F","254"),
          (72262,"85F","21F"),(72896,"4D8","21F"),(73383,"4D9","21F"),
          (73401,"4D9","220"),(75267,"4E1","220"),(84811,"4E9","07A"),
          (85458,"4E9","06F"),(109157,"4E2","220"),(109531,"B59","04F"),
          (112367,"B5E","058"),(115248,"43D","05F"),(117238,"4C5","061"),
          (119410,"4C9","233"),(123085,"4CC","2ED"),(126467,"52E","2E8"),
          (128416,"52F","005"),(129915,"88A","007"),(131650,"86C","006"),
          (132154,"87E","006"),(132441,"880","305"),(133823,"531","305"))
STAGES = {126601:0x40,128770:0x41,130790:0x42,133357:0x43,STOP-1:0x44}


def check_ram(t,raw):
    check(len(raw)==0x20000 and raw[0xf000]==3 and raw[0xf300:0xf308].hex()=="f1655e5150505050",
          f"Wrong Thomas or entered name at {t}")
    progress = next((v for tick,v in reversed(tuple(STAGES.items())) if t>=tick),0)
    check(raw[0xf483]&15==12 and raw[0xf4c5]==progress,"Wrong quest prerequisites")
    check(raw[0xf319]==(5 if t<114810 else 1),"Wrong story party")
    check(int.from_bytes(raw[0xf31a:0xf31c],"little")==next(v for tick,v in reversed(PURSE) if t>=tick),
          "Wrong purse")
    if t in (84802,84830):
        check(raw[0xf4aa]>>4==(3 if t==84802 else 5),"Wrong cave flag")
    if t>=130206:
        check(raw[0xf338:0xf33a]==bytes((236,int(t>=130221))),"Wrong jewel purchase")


def verify(label="cinnamon",root=ROOT):
    import json
    from itertools import groupby
    folder = root/label
    digest, path = IMAGES[label]
    check((folder/"sha256.txt").read_text().strip()==digest==r.sha(path.read_bytes()),"Wrong image")
    meta=json.loads((folder/"core.json").read_text())
    check(meta["route"]=="field-thomas" and meta["core"]=="Snes9x" and meta["frames"]==STOP and
          meta["captures"]=={str(t):f"t{t}" for t in SHOTS},"Missing controller evidence")
    cols=[row.split() for row in (folder/"field.tsv").read_text().splitlines()]
    keys=tape()
    check(len(cols)==len(keys)==STOP and r.sha(keys)==TAPE and all(
        len(v)==16 and int(v[0])==i and int(v[15])==keys[i] for i,v in enumerate(cols)),"Changed controls")
    check(all(v[9:11]==["3","f1655e5150505050"] and v[12]=="C" for v in cols[36999:]),
          "Thomas's name, protagonist or flag changed")
    check(tuple(int(v[0])for v in cols[36999:]if v[1]=="B45")==RESULTS,"Battle results changed")
    check(tuple((int(next(g)[0]),int(k))for k,g in groupby(cols[36999:],key=lambda v:v[11]))==PURSE,
          "Different money changes")
    check(all(cols[t][1:3]==[ev,area] for t,ev,area in SCENES),"Altered scene timeline")
    for t in RAM:
        raw=(folder/f"w{t}.bin").read_bytes()
        check(r.sha(raw)==cols[t][14],"Stale WRAM sample")
        check_ram(t,raw)
    check(cols[-1][1:5]==["531","000","216","168"] and cols[-1][7:9]==["0","0"],
          "Did not return to Pidona")
    if label in ("cinnamon","snow"):
        expected=TRACE if label=="cinnamon" else SNOW_TRACE
        check(r.sha((folder/"field.tsv").read_bytes())==expected,"Changed Thomas trace")
    for t in SHOTS:
        check((folder/f"t{t}.png").read_bytes().startswith(b"\x89PNG"),"Missing capture")
    changes=[(int(next(v)[0]),int(k))for k,v in groupby(cols[125000:],key=lambda v:v[13])]
    check([k for tick,k in changes]==[0,1,2,3,4],"Skipped Pidona quest stage")
    return {"image":digest,"frames":STOP,"inputs":TAPE,"shots":len(SHOTS),"victories":len(RESULTS),
            "pidona":changes,"control":next(int(v[0])for v in cols[136000:]if v[7]=="0"),
            "aurums":int(cols[-1][11]),"jewel":1}


def compare(root=ROOT):
    """Check every ordinary control and allow only the two measured quest flag shifts."""
    base,trial = root/"cinnamon",root/"snow"
    check(r.sha((base/"field.tsv").read_bytes())==TRACE,"Different Cinnamon reference")
    check(r.sha((trial/"field.tsv").read_bytes())==SNOW_TRACE,"Different Snow reference")
    short_calls = {131788,131789,131792,131793,*range(131799,131805),135301,135306}
    flag = {*range(128609,128618),*range(130639,130643)}
    with (base/"field.tsv").open() as a, (trial/"field.tsv").open() as b:
        for frame,(left,right) in enumerate(zip(a,b)):
            if frame<126466:
                check(left==right,"Drift before first clue")
                continue
            x,y = left.split(),right.split()
            check(x[:5]+x[7:8]+x[9:13]+x[15:] == y[:5]+y[7:8]+y[9:13]+y[15:] and
                  (x[8]!=y[8])==(frame in short_calls) and (x[13]!=y[13])==(frame in flag),
                  f"Changed field state at {frame}")
    for t in RAM:
        x,y = [(path/f"w{t}.bin").read_bytes() for path in (base,trial)]
        check(x[0xf000:0xf500]==y[0xf000:0xf500] and x[0x914:0x916]==y[0x914:0x916],
              f"Changed party, inventory, flags or RNG at {t}")
    changed = [t for t in SHOTS if (base/f"t{t}.png").read_bytes() != (trial/f"t{t}.png").read_bytes()]
    check(changed==[126601,128570,128770,130790,131775,132138,132301,134514,134810,135140,
                    135415,135722,136036],"Unexpected screenshot change")
    return dict(first_change=126466,changed_pictures=changed,bank_samples=len(RAM))


def gallery(root=ROOT, label="snow"):
    """Review actual screens from the controller replays, with untranslated sources below."""
    from html import escape
    import json
    labels=["cinnamon"] if label=="cinnamon" else ["cinnamon",label]
    reports={k:verify(k,root) for k in labels}
    if label=="snow":
        reports["comparison"]=compare(root)
    lines=source()
    html=['''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Thomas reaches Pidona</title><style>
body{background:#141918;color:#e6ebe8;max-width:1090px;margin:auto;padding:1.5rem;font:17px/1.55 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:16px}
figure{margin:0}img{width:100%;max-width:512px;image-rendering:pixelated}figcaption{color:#b3d8c4}
h2{margin-top:2.5em;color:#f8dba2}p{max-width:72ch}code{overflow-wrap:anywhere}summary{cursor:pointer;}
</style><h1>Thomas reaches Pidona</h1><p>Real Snes9x frames from power-on, with Thomas renamed Luna
at character creation. No state loads, party edits or injected quest flags. The route wins thirteen
battles, visits the cave and sails from Myules alone.</p>''']
    def shot(k,t,caption):
        src=f"{k}/t{t}.png"
        html.append(f'<figure><a href="{src}"><img src="{src}" alt="{escape(caption)}"></a>'
                    f'<figcaption>{escape(caption)} · frame {t:,}</figcaption></figure>')
    html.append('<h2>Following the northern road</h2><section>')
    for t,caption in ((39112,"First forest"),(68525,"Across the log bridge"),(69650,"Podorui"),
                      (73140,"At the gates · 45561"),(73962,"Count Leonid · 45591"),(74125,"Monika · 45617"),
                      (75352,"Cave hint · 46082"),(84987,"The cave entrance changes the story flag"),
                      (109295,"Word of victory · 46106"),(110810,"Luna at the Loanne audience"),
                      (112890,"Grandfather and House Claudius · 72324"),(117435,"Thomas’s ferry choice"),
                      (121829,"The welcome at Pidona’s docks · 58118"),(123047,"The family reunion · 58223")):
        shot(label,t,caption)
    html.append('</section><h2>From the servant to the street</h2><p>The party pays 500 aurums for the jewel. '
                'The innkeeper asks for one aurum. Choosing the middle option keeps the balance at 2,620. '
                'The stairs trigger a conversation that ends outside the inn. The solo quote still says “1 aurums” and needs review.</p>')
    for t,caption in ((126601,"The servant’s hint"),(128570,"A question in the pub"),(128770,"The man in pink"),
                      (130206,"One Pidona Jewel"),(130318,"The purchase"),(130790,"The shopkeeper’s clue"),
                      (131775,"Welcome"),(132138,"The free option"),(132301,"The invitation"),(133357,"Upstairs"),
                      (134212,"The locked door"),(134514,"The question"),(134810,"The threat"),
                      (135140,"Thomas replies"),(135415,"Downstairs"),(135722,"An apology"),
                      (136036,"The next lead"),(STOP,"Back in the street")):
        html.append(f"<h3>{escape(caption)}</h3><section>")
        for k in labels:
            shot(k,t,"Cinnamon" if k=="cinnamon" else "Clove trial")
        html.append("</section>")
    html.append('<details><summary>Earlier dialogue to translate · original Steam text</summary>')
    for line,en in lines.items():
        html.append(f"<p><b>{line}</b> {escape(en)}</p>")
    html.append('</details><h2>Cartridges checked</h2>')
    for k in labels:
        html.append(f'<p>{k} <code>{reports[k]["image"]}</code></p>')
    (root/"index.html").write_text("\n".join(html))
    (root/"report.json").write_text(json.dumps(reports,indent=2)+"\n")
    return root/"index.html"


if __name__ == "__main__":
    worker(sys.argv[1])
