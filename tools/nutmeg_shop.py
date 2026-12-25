"""Replay the high-resolution shop and settings overlays together on Nutmeg."""
from . import nutmeg, cinnamon_shop as shop
from .remaster import check

r,settings=nutmeg.r,nutmeg.settings
ROOT=r.WORK/'nutmeg-shop'


def images():
    control=nutmeg.read()
    no_menu=nutmeg.read('no-menu')
    trial=shop.apply(control)
    no_settings=shop.apply(no_menu)
    raw=settings.source()
    check(nutmeg.s.redwood.yew.join(no_settings,raw,settings.edits(raw))==trial,
          'Settings and shop edits do not commute')
    return control,no_settings,trial


def replay(root=ROOT):
    control,no_settings,trial=images()
    shop.replay(root/'shop',control,trial)
    settings.replay(root/'settings',no_settings,trial)


SHA='e72febeb4c41c0e6e66009a6f8221a7fd88aa4678046f2a2c16f0c32953f1d8e'
NO_SETTINGS='0879a1e1f98878ab23628988e76806c60c8e52a551ca082e02b993c1fac779fb'


def verify(root=ROOT):
    control,no_settings,trial=images()
    check(r.sha(trial)==SHA and r.sha(no_settings)==NO_SETTINGS and settings.forms.corrected(trial),
          'Nutmeg shop guard')
    return dict(control=r.sha(control),trial=SHA,no_settings=NO_SETTINGS,
                shop=shop.verify(root/'shop',control,trial),
                settings=settings.verify(root/'settings',no_settings,trial))


def gallery(root=ROOT):
    import json
    report=verify(root)
    base,_,image=images()
    shop.gallery(root/'shop',base,image)
    details=root/'shop/index.html'
    details.write_text(details.read_text().replace('CINNAMON','NUTMEG').replace('Cinnamon','Nutmeg'))
    page=['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nutmeg · Shop and Settings</title><style>
body{max-width:1080px;margin:auto;padding:3%;background:#10283c;color:#fff6e1;font:17px/1.5 system-ui}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(380px,100%),1fr));gap:24px}
img{width:100%;image-rendering:pixelated}figure{margin:0}a,small{color:#a9e6d2}
h1,h2{font:38px Georgia}h2{margin:1.4em 0 .4em;font-size:28px}p{max-width:80ch}
figcaption{margin:.6em 0}</style>
<main><small>PRIVATE COMBINATION / NUTMEG</small><h1>Shop and Settings</h1>
<p>The right-hand image always uses the same cartridge. Each left-hand image removes just the change being checked.</p>
<p><a href="shop/index.html">Enlarged shop comparisons</a> · <a href="results.json">Recorded results</a></p>''']
    for area,mode,f,title in [('shop','scan',1875,'Shield defense and evade'),
                              ('shop','sale',2685,'Armor and sale value'),
                              ('shop','sale',3975,'Returning to Inventory'),
                              ('settings','restore',1380,'Stereo and Normal'),
                              ('settings','keep',2700,'Reopening with Mono and Fast'),
                              ('settings','later',2820,'Entering Equipment afterward')]:
        left='control' if area=='shop' else 'base'
        label='Nutmeg · original preview digits' if area=='shop' else 'Japanese Settings · compact shop digits'
        page.append(f'<h2>{title}</h2><section>')
        for side,text in ((left,label),('trial','Nutmeg · compact digits and English Settings')):
            path=f'{area}/{mode}/{side}/{f}.png'
            page.append(f'<figure><figcaption>{text}</figcaption><a href="{path}"><img src="{path}" alt="{title} · {text}"></a></figure>')
        page.append('</section>')
    page.append('''<p>The shop tests use assisted entry and supplied items. Controller inputs handle the transactions.
The Settings tests begin with a two-member save and revisit both choices during the same session.</p></main></html>''')
    (root/'index.html').write_text(''.join(page))
    (root/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    return report
