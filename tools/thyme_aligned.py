"""Timing study for the low end of the Thyme party-title dispatcher."""
from . import thyme as t,thyme_actions as q
from .remaster import check

r=q.r
ROOT=r.WORK/"thyme-aligned"


def recipe(source,params):
    # BCC still leads to the native comparison for Knee Split and all
    # lower sources. Higher cases already pass the saved status to DB01.
    raw=dict(q.recipe(source,params))
    check(raw.pop(0x3a5e1c)==q.h("5c00db5e") and
          source[0x3a5e16:0x3a5e20]==q.h("e06028f057285cdaaafe")and
          source[0x3a5e64:0x3a5e69]==q.h("e0d42c90ad"),"Unexpected low fallback")
    raw[0x3a5e65]=q.word(0x2861)
    return sorted(raw.items())


PARAMS=(188932,314812,314698,229790,446178)


def edits(source):
    check(r.sha(source)==q.BASE,"Expected Basil")
    q.guard(source)
    data=recipe(source,PARAMS)
    check(r.sha(q.s.anise.join(source,source,data))==ONLY,"Unexpected aligned image")
    return data


def apply(image):
    source=q.parent()
    q.guard(image)
    return q.s.anise.join(image,source,edits(source))


SHA="e0aae4a2dfa3778fe54106355993be1b7f7309f137f3603bec54ee16553b3610"
BASE="0e05112815a7ca8fb595c1e20b7703997eff279f9aeaeecd75b0ee0bedb6c9db"
ONLY="1597e2c5f395f975323920ad2b2512aee015da4e1d5dedc31def5f9b0ea76262"
LIGHTS=(22175,22235,22355)


def pair_images(control,trial):
    check(r.sha(control)==BASE and r.sha(trial)==SHA and apply(control)==trial,"Unexpected aligned actions")
    return control,trial


def lighting(root):
    for label,sha,filename in (("control",BASE,"no_battle.sfc"),("trial",SHA,"test.sfc")):
        image=(t.ALIGNED/filename).read_bytes()
        check(r.sha(image)==sha,"Unexpected lighting image")
        q.n.th.loanne_gate.h._capture(root/label,image,sha,module="tools.thyme_aligned")


if __name__=="__main__":
    from . import thyme_julian as j
    from unittest.mock import patch
    import sys
    with patch.object(j,"STEPS",tuple(tick+d for tick in LIGHTS for d in (-1,0,1))):
        j.worker(sys.argv[1])


REJECT="a12f392218c96ba86ae933f185408359aa651e99c76919865caac44990528c7a"


def assisted(root,images):
    from unittest.mock import patch
    old,_,state=q.PROBES["reject"]
    with patch.dict(q.PROBES,{"reject":(old,REJECT,state)}):
        return {key:q._mesen(root,images,key)for key in q.CASES}


def replay(root,control,trial):
    from concurrent.futures import ThreadPoolExecutor
    images=pair_images(control,trial)
    def run(side):
        label,image=side
        for route in q.TURNS:
            q.capture(root/label,image,route)
        for key in q.CASES:
            q.probe(root/label,image,key)
    with ThreadPoolExecutor(2)as jobs:
        list(jobs.map(run,zip(q.SIDES,images)))


def verify(root,control,trial,*,write=False):
    from unittest.mock import patch
    import json
    images=pair_images(control,trial)
    result={}
    for route in q.TURNS:
        pair=[root/d/route for d in q.SIDES]
        for d,img in zip(pair,images):
            check((d/"sha256.txt").read_text().strip()==r.sha(img),"Wrong route image")
        if route=="thomas":
            with patch.object(q.s.c,"buttons",return_value=q.tape(control)):
                rows,changed=q.s._fields(pair,route,images)
        else:
            rows,changed=q.khalid(pair)
            q._boss(pair)
        q._turns(pair,route)
        with patch.dict(q.SPARSE,SPARSE):
            memory=q._memory(pair,route,rows,changed)
        video=q._pictures(pair,route,write)
        check(memory==MEMORY[route] and video==q.PROOF[route][1],"Changed display evidence on "+route)
        result[route]=dict(field=len(rows),samples=len(q.FRAMES[route]),temporary=len(changed),
                           visible=len(q.TURNS[route])*34,memory=memory,video=video)
    result["mesen"]={k:list(v)for k,v in assisted(root,images).items()}
    if write:
        q.gallery(root)
        (root/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    return result


MEMORY={"thomas":"f20d7883d221ff26c2d7739708534134846f5dd9d1092163f205ba97ff94f912",
        "khalid":"335ee43275034ce23c1da0f0d9e32ade5e14c7853c6713707bd11631c4615d85"}
SPARSE={"thomas":"ecbb98811f90c51fc3c4ee34213cfb8c9120189080a972884325bf033cce27e1",
        "khalid":"0abdf8ebd9a036a84d49c166670971c5e6e8037e0e815cc34f062a757ee15f91"}


def light_gallery(root=t.ALIGNED/"combat/lighting"):
    from base64 import b64encode
    from . import thyme_julian as j
    import json
    info=j.compare(t.b.FINAL/"routes/julian",t.ALIGNED/"routes/julian","states.z",root=root)
    text="""<!doctype html><html lang=en><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Julian · forest lighting</title>
<style>body{background:#122336;color:#dceaea;font:16px/1.5 system-ui;max-width:1080px;margin:4vw auto;padding:1rem}
h1,h2{color:#ffd490}section{display:grid;grid-template-columns:1fr 1fr;gap:1rem}
img{display:block;width:100%;image-rendering:pixelated;margin-top:.5rem}
@media(max-width:650px){section{grid-template-columns:1fr}}</style>
<h1>Forest light during Julian’s battle</h1>
<p>The two recordings have identical party, action, RNG and field state samples.
Of 25,301 pictures, three differ on the sixth row of pixels. Each picture matches again on the following frame.</p>"""
    for tick,count in zip(LIGHTS,info["pixels"]):
        text+=f"<h2>Frame {tick:,} · {count} pixels</h2><section>"
        for label,caption in zip(q.SIDES,("Thyme without five actions","Thyme with five actions and revised timing")):
            d=root/label
            file=d/f"{tick}.png"
            q.n.z.gate.a.CORE.png(file,(d/f"pic{tick}.bin").read_bytes(),256,224,512,2)
            src=b64encode(file.read_bytes()).decode()
            text+=f'<div>{caption}<img alt="{caption}" src="data:image/png;base64,{src}"></div>'
        text+="</section>"
    (root/"index.html").write_text(text+"</html>",encoding="utf-8")
    (root/"results.json").write_text(json.dumps(info,indent=2)+"\n")
