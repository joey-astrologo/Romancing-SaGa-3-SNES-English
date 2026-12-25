"""Test the centered refusal and wide Show of Wonders box on the same battle cartridge."""
from . import tarragon as t, rosemary_cry_check as inn, rosemary_pub_check as members
from .remaster import check

cry,party,r=inn.c,members.d,t.r
ROOT=t.ROOT/'myules'
SHA='4ad0d2d4509f973ad36a43d6c99b44e86509511003cf732b04cb2936665f2636'


def images():
    base=t.read()
    guest=cry.build(base)
    pub=party.build(base)
    trial=cry.build(pub)
    check(guest==cry.build(base,True) and pub==party.build(base,layout='center') and
          trial==party.build(guest)==t.battle.apply(cry.build(party.build(t.read('story')))) and
          r.sha(trial)==SHA,'Unexpected Myules layout or conflicting changes')
    return guest,pub,trial


def record(root=ROOT):
    guest,pub,trial=images()
    for key,image in [('guest',guest),('pub',pub)]:
        inn.pub.p.probes(root/key,image)
    members.c.capture(root/'guest/trial',guest,'two')
    members.record(root/'members',guest,trial)
    inn.record(root/'inn',base=pub,versions=('wide',))


def verify(root=ROOT):
    guest,pub,trial=images()
    check((root/'guest/trial/two/sha256.txt').read_text().strip()==r.sha(guest),'Different pub control')
    for d in ('selector','markers53'):
        check((root/'guest'/d/'sha256.txt').read_text().strip()==r.sha(guest),'Different inn control')
    a=members.verify(root/'members',guest,trial,reference=root/'guest')
    b=inn.verify(root/'inn',base=pub,reference=root/'pub',versions=('wide',))['wide']
    check(a['sha256']==b['sha256']==SHA and len(a['cases'])==20,'Wrong joined trial')
    for filename in ('selector/lookups.tsv','markers53/routes.bin'):
        check((root/'members'/filename).read_bytes()==(root/'inn/wide-map'/filename).read_bytes(),
              'Disagreement on joined routing')
    return dict(members=a,inn=b)


def gallery(root=ROOT):
    from .fennel_preview import STYLE,pic
    members.gallery(root/'members')
    page=[f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Myules · Approved layouts</title>
<style>{STYLE}</style><main><small>ROMANCING SAGA 3 / MYULES / PRIVATE TRIAL</small>
<h1>Two stops in Myules</h1><p>Tatyana’s reply is centered. The inn question stays in view while the player chooses. All English captures below use the same test cartridge with the ten additional battle notices.</p>
<nav><a href="members/index.html">Member and cancellation checks</a>
<a href="../cry/reading/index.html">Compare inn windows</a>
<a href="../battle/index.html">Thomas’s battle notices</a></nav>"""]
    for heading,control,trial,shot in [
        ('The member list','members/control/natural','members/trial/natural','member'),
        ('Tatyana refuses to leave','members/control/natural','members/trial/natural','refusal'),
        ('A sound at the inn','inn/female-go-original','inn/female-go-wide','cry'),
        ('Katarina’s choices','inn/female-go-original','inn/female-go-wide','options'),
        ('Highlighting the other choice','inn/male-stay-original','inn/male-stay-wide','options')]:
        page.append('<h2>'+heading+'</h2><section>')
        for path,title in [(control,'Before'),(trial,'After')]:
            page.append(pic(root,root/path/(shot+'.png'),title))
        page.append('</section>')
    page.append(f"""<p>The pub route starts from power-on. The inn scene uses temporary quest flags and a temporary role change for the male version. Both decisions set the expected flags and reach the same destinations as Japanese. All six ordinary inn visits match Rosemary.</p>
<p><a href="results.json">Test results</a></p><code>{SHA}</code></main></html>""")
    (root/'index.html').write_text(''.join(page))


if __name__=='__main__':
    import json
    record()
    report=verify()
    gallery()
    (ROOT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
