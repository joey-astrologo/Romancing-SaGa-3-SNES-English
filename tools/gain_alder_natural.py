"""Verify controller-only party skill growth during Julian's opening."""
from . import aspen_cases, compatibility, gain_alder, regression as r
from .remaster import check


def capture(folder,image):
    route,last = compatibility.ROUTES["julian"]
    check((route,last)==(0,14000) and r.sha(r.POWER.read_bytes())==r.POWER_SHA,
          "Changed Julian compatibility replay")
    folder = folder.resolve()
    (folder/"window").mkdir(parents=True)
    (folder/"initial.srm").write_bytes(r.fills()["FF"])
    params = dict(RS_POWER=str(r.POWER),RS_ROUTE=str(route),RS_LAST=str(last),
                  RS_DIALOGUE="compat",RS_MOVED="1",RS_DIRECTORY="1",RS_BATTLE="0",
                  RS_INVENTORY_WATCH="1",RS_WINDOWS=str(r.TEST/"gain_alder_natural.lua"),
                  RS_COMPAT_OBSERVER=str(r.TEST/"compatibility.lua"),
                  RS_COMPAT_WINDOWS=str(r.TEST/"windows.lua"))
    if image[0x2D5FBF:0x2D6000]!=b"\xff"*65:
        params["RS_CAMP_EXTENSION"] = "1"
    aspen_cases.run(folder,image,"opening.lua",**params)


def replay(root,base,image):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(capture,root/side,rom) for side,rom in
                (("control",base),("trial",image))]
        for job in jobs:
            job.result()
    return verify(root,base,image)


# Both independently recorded controller runs in the compatibility matrix
# reached B49, the forest battle, and the same post-combat branch through B44.
TRACE = "499ae903a6917cf757b460123e4b14a6612efd010a89215684aa36904f49ae99"
WINDOWS = "19048d09d5bf76fbf033a615fe29446adf87e6a75bd5990cad23e4b67d57f520"
CONTROLLER = {
    "0d7527efeccebd91783ba7a6d66ff3fe5e637c02d389c16cdec697c8defcf006":
        "dd93a8543396955c9fcc5a9735c9410cce9bae7ceba943e67b2f22d86616823c",
    "feeed773ae7de6553f39729eea4918d5e27b98368147c8cf29d4fe2503157541":
        "46405d1e3d1d2ee0c0b362ebec0c11baa4ef6fa4c14075f2131c077f587ad568",
}


def opening(folder,image):
    sha = r.sha(image)
    check((folder/"image.sha256").read_text().strip()==sha,"Wrong skill replay image")
    check((folder/"initial.srm").read_bytes()==r.fills()["FF"],"Wrong initial save")
    check(r.sha((folder/"trace.tsv").read_bytes())==TRACE,"Changed Julian opening")
    check(r.sha((folder/"windows.tsv").read_bytes())==WINDOWS,"Changed Julian window trace")
    if sha in CONTROLLER:
        check(r.sha((folder/"storage.tsv").read_bytes())==CONTROLLER[sha],
              "Different from independent controller replay")


def outcome(folder):
    """Require the actual awards in battle and again after the field returns."""
    before = (folder/"party.bin").read_bytes()
    after = (folder/"awards.bin").read_bytes()
    players = (folder/"players.bin").read_bytes()
    check(len(before)==len(after)==640 and before[::128]==after[::128]==bytes((4,0,1,2,3)),
          "Changed natural party order")
    check(len(players)==0x46A and players[0x322]==10,"Wrong opening formation")
    check(before[256+0x34:256+0x36]==b"\x00\x40","Missing Ellen axe usage")
    rates = (folder/"rates-2380.bin").read_bytes()
    check(len(rates)==17 and rates[:11]==b"\0\x32"+bytes(9),"Wrong Axe/Club growth candidates")
    fields = [(folder/f"{tick}-field.bin").read_bytes() for tick in (12581,12700,14000)]
    check(all(len(field)==0x46A and field[:640:128]==bytes(range(5)) for field in [players,*fields]),
          "Wrong natural field records")
    for slot,actor in enumerate(before[::128]):
        battle = slot*128
        field = actor*128
        # Maximum HP, maximum WP/MP and the 11 skill levels.
        def stats(record,pos):
            return record[pos+0x16:pos+0x18]+record[pos+0x1B:pos+0x1E:2]+record[pos+0x25:pos+0x30]
        expected = bytearray(stats(before,battle))
        check(expected==stats(players,field),"Different starting field stats")
        if actor==1:
            check(expected[5]==1,"Wrong Ellen starting skill")
            expected[5] = 2
        if actor==4:
            check(expected[:2]==b"\xaa\x00","Wrong Khalid starting HP")
            expected[:2] = b"\xb0\x00"
        check(stats(after,battle)==expected and all(stats(data,field)==expected for data in fields),
              "Wrong awarded or committed stats")


def verify(root,base,image):
    from . import party_names
    a,b = root/"control",root/"trial"
    for folder,rom in ((a,base),(b,image)):
        opening(folder,rom)
        check(party_names.defaults(rom,1)==bytes.fromhex("85abae5050505050") and
              party_names.NAMES[1]==gain_alder.ACTORS[2]=="Ellen","Wrong party ID for Ellen")
    files = ("growth.tsv","positions.bin","party.bin","players.bin","awards.bin",
             *(f"rates-{p:04X}.bin" for p in range(0x2280,0x2500,128)),
             *(f"{tick}-{kind}.bin" for tick in (12581,12700,14000) for kind in ("field","flags")))
    for name in files:
        check((a/name).read_bytes()==(b/name).read_bytes(),"Changed result "+name)
    check(all((b/f"{t}-flags.bin").stat().st_size==256 for t in (12581,12700,14000)),
          "Truncated story flags")
    trace = (b/"growth.tsv").read_bytes()
    check(r.sha(trace)=="d31a2c1ce2004fc45846282b067defe689b41a06ee166ee015b5d41a3ba3d1f7",
          "Changed opening damage, award timing or random draws")
    outcome(b)
    result = gain_alder.pixels(a,b,image,2,1,0x0F11,12460,12467)
    check((result["left"],result["right"])==(36,36),"Wrong Axe/Club centering")
    return dict(result,assisted=False,before=1,after=2,draw=12460,roll=18,threshold=50,
                hp_actor="Khalid",hp_before=170,hp_after=176,field_return=12582,last=14000)
