"""Keep the original 84E, B49 and high-byte title readers on both rows."""
from . import campanula_rows as rows
from .remaster import check

r,h=rows.r,rows.h


def edits(img):
    parts=dict(rows.edits(img))
    # Keep the same event comparison on the fourth row. 84E has Julian
    # in a different position. His earlier menu should retain both rows.
    parts[0x68c27b]=h('c903 f003 4cd8c2 af1bd57e5cb062ed')
    prior=parts[0x2d62b0]
    check(prior[18:23]==h('a580c90700') and prior[94:98]==h('5c40a56a'),'Changed command gates')
    code=bytearray(h('c94af000 b000 c93cf000 c2202480')+prior[18:98])
    # Higher event numbers use the exact width continuation in ED:6272.
    code[5]=len(code)-6
    code+=h('c22024804c7262')
    # The special Loanne and Yarmouth readers check all 16 event bits.
    code[3]=len(code)-4
    code+=h('c220af1bd57ec94a0bd019 24808000ea 5c1c8668')
    code[9]=len(code)-10
    code+=h('c220af1bd57ec93c0bd005 ea 5c108268 5c8bc268')
    check(len(code)==141 and max(code[3],code[5],code[9])<128,'Fourth-row gate overlap')
    parts[0x2d62b0]=bytes(code)
    # Match the initial draw on B. Slice can be displayed through the
    # two special underlays. Artful Slash keeps the previous fourth row
    # for those same event bytes, including unrelated high-byte aliases.
    parts[0x6a9b80]=h('c96a28d013 af1bd57e29ff00c93c00f018 c94a00b013 800c '
                      'af1bd57e29ff00c94b00b005 a5aa4c009a 68285cdaaafe')
    result=sorted(parts.items())
    check(all(a+len(raw)<=b for (a,raw),(b,_)in zip(result,result[1:])),'Overlapping row readers')
    return result


def apply(img):
    return rows.c.d.p.d.yew.join(img,img,edits(img))
