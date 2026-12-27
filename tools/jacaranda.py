"""Jacaranda · Gwayne and the Young Boy."""
from html import escape
from . import dragon as u,dragon_check as tests,checkpoint

base,r=u.base,u.r
ROOT=r.WORK/'jacaranda'
SHA='21393a7826e09fa0f0c8ab251e9a3b4abc7758f0ab65bd3e31bbd85b6d6d2122'


def read():
    return checkpoint.staged('Jacaranda',SHA)


def comparisons():
    def pair(k,title,old,new=None):
        def page(v):
            return 'page'+str(v) if isinstance(v,int) else v
        return k,title,page(old),page(new or old)
    yield pair('challenge','Confronting Gwayne',1)
    yield pair('challenge','A dragon’s nature',2)
    yield pair('challenge','A dragon’s nature · continued',2,3)
    yield pair('challenge','Gwayne’s challenge · previous English preserved',3,4)
    yield pair('warning','The other warning',2)
    for j,title in enumerate(('The Abyss Gates','Shadows of the Sinistrals','The Child of Destiny',
                              'A closing opportunity','Asking for help','Gwayne’s mother','A broken pact',
                              'Gwayne’s view of humans','Buné in the sky','An alliance','Too weak'),1):
        yield pair('offer',title,j)
    yield pair('strong','Returning with greater skill',2)
    for j,title in enumerate(('The Young Boy','Sarah’s question','Reassurance'),1):
        yield pair('sarah',title,j)
    for k,name in u.NAMES.items():
        yield pair(k,'Introducing '+name,4)
    yield pair('sarah','The first pause','beat2')
    yield pair('sarah','The second pause','beat3')
    yield pair('sarah','The Young Boy’s reply',5)
    yield pair('sarah','An invitation','menu')
    yield pair('sarah','An explanation',7)
    yield pair('long','A full party','end')
    yield pair('join','A second appeal',9)
    yield pair('join','The invitation before joining',10)


def review(cart):
    data=tests.verify(cart)
    before=base.read()
    table=[]
    for i,(rows,_) in u.groups(before).items():
        for row in rows:
            table.append(f"<tr><th>{i:03X}</th><td>{row['line']}</td><td lang='ja'>{escape(row['ja'])}</td>"
                         f"<td>{escape(row['en'].replace('@','[leader]'))}</td></tr>")
    body="""<aside>Goldenrod appears on the left and Jacaranda on the right. Spoilers for Gwayne,
    Buné and the Young Boy. The nine paired Mesen runs start in the opening room with the relevant
    quest flags. The scenery and actors belong to that room.</aside>
    <p>Gwayne keeps the original transparent dialogue panel. His explanation takes one extra page,
    followed by the earlier English challenge. Both versions produced the same image for that challenge.
    The skill test reaches both the refusal and the invitation to ride.</p>
    <p>Sarah’s name comes from the party. Compare the default with two short names and eight W’s.
    The same three pauses separate the boy’s lines. We checked the invitation, refusal, full party
    and actual recruitment flags. The final movement and dragon battle are outside these tests.</p>"""
    body+=checkpoint.search_table('Find a passage',('Event','Steam','Japanese','English'),table)
    pairs=[(title,u.folder(before,k)/(a+'.png'),u.folder(cart,k)/(b+'.png'))for k,title,a,b in comparisons()]
    return 'Gwayne and the Young Boy',body,pairs,[('Progress',r.WORK/'cumin/progress.html'),
                                               ('Verification',r.ROOT/'docs/jacaranda.md')],data


if __name__=='__main__':
    print(checkpoint.publish('Jacaranda',ROOT,base,u.changes,SHA,review))
