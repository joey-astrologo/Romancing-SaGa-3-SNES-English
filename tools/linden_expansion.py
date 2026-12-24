"""Exercise the three expanded script pools with the complete 4 MiB Linden input."""
from . import aspen_expansion as exp
from .remaster import check

LAYOUT=exp.Layout(parent="2bccd31bf2c94a25dc048131f683fd8632695f73736b682c95d805cdba70466c",
                  version="linden",growth=72,markers=1551,
                  guard="476f6e2a17af63a9e3c13ce9cb02cbf0e33e7c568a51296d1cf761a18ff51ea8")


def relocate(trial):
    cart,spans,moving=exp.relocate(trial,layout=LAYOUT)
    check(spans[0x853]==(0xef7414,0xef7665) and len(moving)==1551,
          "Changed supplies script or marker coverage")
    return cart,spans,moving


def capture(root,trial):
    exp.capture(root,trial,LAYOUT)


def verify(root,trial,reference):
    return exp.verify(root,trial,reference,LAYOUT)
