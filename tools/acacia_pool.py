"""Check the new field bank together with the live buyer and Ryblov."""
from . import acacia, larkspur_pool_check as probe
from .remaster import check

p=probe.p
r=acacia.r


def install(cart):
    base=p.b.read()
    changes=p.edits(base)
    for a,d in changes:
        check(cart[a:a+len(d)]==base[a:a+len(d)],'Changed Cosmos branch or used 73 storage')
    check(cart[p.FIRST:p.STOP]==base[p.FIRST:p.STOP],'Used 73 mirror')
    image=p.c.q.yew.join(cart,cart,changes)
    p.validate(image,[])
    return image


def validate(folder,cart,marks,prior):
    p.validate(cart,marks)
    root=folder/'pool'
    # The two independent selector sweeps must use the same cumulative image.
    check((root/'selector/sha256.txt').read_text()==r.sha(cart) and
          (root/'selector/lookups.tsv').read_bytes()==(folder/'safety/routing/selector/lookups.tsv').read_bytes(),
          'Different pool selectors')
    before=acacia.FINAL/'pool'
    check((before/'selector/sha256.txt').read_text()==acacia.SHA and
          (before/'selector/lookups.tsv').read_bytes()==(acacia.FINAL/'safety/routing/selector/lookups.tsv').read_bytes(),
          'Wrong Acacia selector reference')
    ref,old=probe.trace(before/'cpu',acacia.SHA,installed=False)
    data,clocks=probe.trace(root/'cpu',r.sha(cart))
    check(ref[-65536:]==b'0'*65536 and
          ref[-131072:-65536]==(acacia.FINAL/'cosmos/routes.bin').read_bytes()[-65536:],
          'Incorrect Acacia sweep')
    check(data[-131072:-65536]==(folder/'cosmos/routes.bin').read_bytes()[-65536:],
          'Disagreement between 75 sweeps')
    newer,earlier=map(set,(marks,prior))
    check(len(newer)==len(marks)and len(earlier)==len(prior),'Duplicated live marks')
    for i,(bank,at,mode)in enumerate(probe.CASES):
        if bank==0x73:
            check(ref[i]==48 and data[i]==48+int(mode<16 and p.FIRST+at in newer),'Incorrect 73 edge')
            continue
        expected=48+int(mode<16 and p.c.FIRST+at in earlier)if bank==0x75 else ref[i]
        check(data[i]==expected,'Changed prior bank')
        reject=bank%2 and 0x56<=bank<0xef and bank!=0x75
        forwarded=bank!=0xe1 or (0x6000<=at<0x8000 and data[i]==48)
        extra=38 if reject and forwarded else 0
        if ref[i]==data[i]:
            check(clocks[i]-old[i]-extra in (-40,0,40),'Different CPU timing '+hex(bank))
    for i in range(len(probe.CASES),len(probe.CASES)+65536):
        if ref[i]==data[i]:
            check(clocks[i]-old[i]in (-40,0,40),'Changed old field timing')
    check(data[-65536:]==bytes(48+int(pc in newer)for pc in range(p.FIRST,p.STOP)),'Wrong 73 hits')
    return dict(probes=len(data),marks=len(newer),prior=len(earlier))
