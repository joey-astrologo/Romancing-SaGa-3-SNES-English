"""Check the complete Dill battle-spell matrix against aligned Sage and Thyme."""
from unittest.mock import patch

from . import chestnut_spells as matrix, dill as d, hemlock_preview
from .remaster import check


FOLDER=d.FINAL/"spells"
BRIGHTNESS="52f5865582402959af418773c189bf82940abd3917942ab9736da5e42ec405be"
CURSOR="960d4d1d15c3cd11427be208dd049d86ddb9aeb28c5c5bc4bd77c03f80755a93"


def lights(folder):
    return {p.relative_to(folder):p.read_bytes()for p in folder.rglob("light.tsv")}


def unchanged(folder,*,current=d,prior=d.s):
    """Check all 121 underlying logs in addition to the standard label tests."""
    previous=prior.FINAL/"spells"
    check((folder/"test.sfc").read_bytes()==current.read()and
          (previous/"test.sfc").read_bytes()==prior.read(),"Wrong spell replay image")
    actual=lights(folder)
    check(len(actual)==80 and actual==lights(previous)==lights(d.t.ALIGNED/"spells"),
          "Changed brightness timing after aligned Thyme")
    # Logs in the fixture have no embedded build IDs. Each individual
    # side records the cartridge digest separately.
    paths={path for path,_ in matrix.jobs()}
    check(len(paths)==121 and
          {str(p.parent.relative_to(folder))for p in folder.rglob("sha256.txt")}==paths,
          "Incomplete spell cases")
    def names(folder):
        return {p.name for p in folder.iterdir()if p.suffix in (".bin",".tsv",".srm")
                or p.name in ("speech.png","11199-label.png")}
    for path in sorted(paths):
        old,new=previous/path,folder/path
        matrix.w.captured(old,prior.SHA)
        matrix.w.captured(new,current.SHA)
        fields=names(old)
        check(fields==names(new)and "initial.srm"in fields,"Missing records in "+path)
        matrix.w._match(old,new,sorted(fields))
    # Check the whole blink phase from the independently recorded Sage
    # timing control. The ordinary command also receives the full mask test.
    image=matrix.titles.m.art.picture(folder/"ordinary/command.png").tobytes()
    check(d.r.sha(image)==CURSOR and all(
        image==matrix.titles.m.art.picture(d.s.FINAL/f"squall-control/phase{i}.png").tobytes()
        for i in (10593,10594)),"Changed ordinary Squall cursor")


def verify():
    unchanged(FOLDER)
    evidence=matrix.audit(FOLDER,candidate=d.SHA)
    check(evidence["brightness"]==BRIGHTNESS,"Changed earlier brightness comparison")
    return dict(spells=evidence["summary"],margins=hemlock_preview.margins(evidence))


def gallery():
    unchanged(FOLDER)
    # Pass the independently checked digest to the shared gallery builder
    # for this call, leaving the original reference builds unchanged.
    with patch.dict(matrix.PHASES,{d.SHA:BRIGHTNESS}):
        stats=matrix.gallery(FOLDER,candidate=d.SHA)
    page=FOLDER/"index.html"
    html=page.read_text(encoding="utf-8").replace("Chestnut","Dill").replace("CHESTNUT","DILL")
    marker="<h1>Spells in battle</h1>"
    check(html.count(marker)==1,"Missing gallery heading")
    note=("<p>Dill matches aligned Sage and Thyme in all 80 recorded brightness logs. "
          "The clock offsets below use the older Beech control. "
          '<a href="../combat/index.html">See the three new spoken skills in Loanne</a>.</p>')
    page.write_text(html.replace(marker,marker+note),encoding="utf-8")
    return stats
