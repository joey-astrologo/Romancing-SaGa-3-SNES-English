"""Strict controller-only route comparison for the three Rapid Volley parties."""
from hashlib import sha256
from pathlib import Path
from . import parsley as p
from .remaster import check

# Original Oregano route manifests. Include trace, compressed state, core metadata,
# dialogue if recorded, and every screenshot. The ROM hash is checked separately.
MANIFEST={
    'routes/ellen': '01c9a70f158164503dfd51e1a654c571d630c2f937833685c425ce3a7db062f1',
    'keyboard/camp/ellen/Luna': 'ea921690bffd8320f176ad4ac1cc9b1ba6e0eedaab7375d88204896566cde250',
    'keyboard/camp/ellen/WWWWWWWW': '4e85432ce568e7017717602738eaeac179938f30a7fdb4b1284084f32c5ee4f8',
    'routes/sarah': '2bbd070a2c970197ebd168f8930850c0742a66e8003b80f821f7fa61a36ee279',
    'keyboard/camp/sarah/Luna': 'dd010c94151a88c7c3e9883159823fb6eab7bd5eb0976a4becd6ec98d5b3805a',
    'keyboard/camp/sarah/WWWWWWWW': '9bb04f9c5323e4afc0cd7f79682b985d6abaebde9642f433360d99dade285075',
    'routes/monika': 'e3e3c7c769c4bc6e84ede368b639b50a68a9c3772f19c5857753da2a5901e4e3',
    'keyboard/camp/monika/Luna': 'b5d3c233bd8542d12e3ac53e3a1367dd2e9d5a00824f01484611e4420b832454',
    'keyboard/camp/monika/WWWWWWWW': '3920804faaade867de9914a55fec49625765683803130bbb7e63fced1d44a0fe',
}


def _files(folder,rom):
    check((folder/'sha256.txt').read_text().strip()==rom,'Wrong recording image')
    return {f.name:sha256(f.read_bytes()).digest() for f in sorted(folder.iterdir())
            if f.suffix in ('.z','.png','.json','.tsv')}


def verify(folder):
    folder=Path(folder).resolve()
    key=folder.relative_to(p.FINAL.resolve()).as_posix()
    check(key in MANIFEST,'Unknown Rapid Volley route')
    control=_files(p.parent.FINAL/key,p.parent.SHA)
    digest=sha256(b''.join(k.encode()+b'\0'+v for k,v in control.items())).hexdigest()
    check(digest==MANIFEST[key],'Oregano route changed at '+key)
    trial=_files(folder,p.SHA)
    changes=sorted(k for k in control.keys()|trial.keys() if control.get(k)!=trial.get(k))
    check(not changes,f'{key} difference in {changes}')
    return set(control)


def all_routes():
    return {key:sum(k.endswith('.png') for k in verify(p.FINAL/key)) for key in MANIFEST}
