"""Offline preview pages with keyboard-accessible screenshot pairs."""
from base64 import b64encode
from html import escape


def comparison(root,version,previous,links,*,switchable=False):
    page = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{version} · Romancing SaGa 3</title>
<style>
:root{color-scheme:dark;--gold:#ffdda5;--teal:#9bdfcf;--line:#44626b}
*{box-sizing:border-box}
body{background:#0e1d25;color:#f9f4e5;font:17px/1.5 system-ui;margin:auto;max-width:1112px;padding:2rem 1rem 4rem}
header,footer,article{padding:1.4rem 0;border-bottom:1px solid var(--line)}
h1,h2{font:700 3.2rem/1.1 Georgia,serif;color:var(--gold);margin:.4em 0}
h2{font-size:1.95rem;margin-top:.1em}p{max-width:77ch}
small,legend,figcaption{color:var(--teal)}small{letter-spacing:.13em}
a{color:var(--gold);text-underline-offset:.2em}nav{display:flex;gap:.6em 1.4em;flex-wrap:wrap}
fieldset{border:0;min-width:0;margin:0;padding:0}legend{font-size:.95rem}
label{display:inline-block;cursor:pointer;border:1px solid var(--line);border-radius:2em;padding:.25em .8em;margin:.45em .35em 0 0}
input{position:absolute;opacity:0}input:checked+label{background:var(--gold);color:#0e1d25}
input:focus-visible+label{outline:3px solid white;outline-offset:2px}
section{display:none;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem;margin:1rem 0 .5rem}
figure{margin:0;max-width:512px}figcaption{margin:0 0 .35rem}img{image-rendering:pixelated;display:block;width:100%}
@media(max-width:710px){section{grid-template-columns:1fr}h1{font-size:2.5rem}figure:last-child{grid-row:1}}
</style><body id="top"><header><small>ROMANCING SaGa 3 · SUPER FAMICOM</small>
<h1>{version} preview</h1>'''.replace('{version}',escape(version))]
    page.append('<nav>'+'\n'.join(f'<a href="#{key}">{escape(text)}</a>' for key,text in links)+'</nav></header>')

    if switchable:
        page.append('''<style>
.views{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem;margin:.8rem 0}
.views label{border-radius:.35rem;padding:.25rem .7rem;font-size:.94rem;margin:0}
.views span{font-size:.94rem;color:var(--teal);padding-right:.35rem}
fieldset:has(.before:checked) figure:last-child,fieldset:has(.after:checked) figure:first-child{display:none}
fieldset:has(.single:checked) section{grid-template-columns:minmax(0,1fr)}
fieldset:has(.single:checked) figure{grid-row:1;width:100%;max-width:768px;margin:auto}
@supports not selector(fieldset:has(input)){.views{display:none}}
</style>''')

    def compare(key,title,description,legend,rows,*,captions=None):
        page.append(f'<article id="{key}"><h2>{escape(title)}</h2><p>{escape(description)}</p>'
                    f'<fieldset><legend>{escape(legend)}</legend>')
        for i,(name,_,_) in enumerate(rows):
            tag = key+str(i)
            page.append(f'<input type="radio" id="{tag}" name="{key}"'+(' checked' if not i else '')+
                        f'><label for="{tag}">{escape(name)}</label>')
        if switchable:
            page.append('<div class="views" role="group" aria-label="Screenshot layout"><span>View</span>')
            for mode,caption in (("both","Side by side"),("before","Before"),("after","After")):
                tag = key+"-"+mode
                page.append(f'<input type="radio" class="{mode}'+(' single' if mode!="both" else '')+
                            f'" id="{tag}" name="{key}-view"'+(' checked' if mode=="both" else '')+
                            f'><label for="{tag}">{caption}</label>')
            page.append('</div>')
        for i,(name,before,after) in enumerate(rows):
            page.append(f'<style>#{key}{i}:checked~section:nth-of-type({i+1}){{display:grid}}</style><section>')
            labels = captions or (previous if key=="camp" else "Control",version)
            for label,path in zip(labels,(before,after)):
                data = b64encode((root/(path+".png")).read_bytes()).decode()
                text = escape(label+" · "+name)
                page.append(f'<figure><figcaption>{text}</figcaption><img loading="lazy" alt="{text}" '
                            f'src="data:image/png;base64,{data}"></figure>')
            page.append('</section>')
        page.append('</fieldset></article>')

    return page,compare
