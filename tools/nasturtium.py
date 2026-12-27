"""Combined battle calls and drop notices for the private translation."""
from html import escape
from . import battle_loot as loot, checkpoint

calls,base,r=loot.calls,loot.base,loot.r
ROOT=r.WORK/'nasturtium'
SHA='7e17a0a0ad42bedd74a5d59036b73cbcf2ee525b52b213968cf07d4dc366be86'


def read():
    return checkpoint.staged('Nasturtium',SHA)


def changes(cart):
    return calls.changes(cart)+loot.changes(cart)


def review(cart):
    info=dict(speech=calls.audit(cart),margins=calls.verify(cart),
              items=loot.audit(cart),notifications=loot.verify(cart))
    names=calls.labels(cart)
    items=loot.names(cart)
    rows=[]
    for src,name in sorted(names.items()):
        cells,_=calls.sizes(cart,src,name)
        margins=info['margins'].get(src)
        text=' / '.join(map(str,margins)) if margins else ''
        rows.append(f'<tr><td>FD {src:04X}</td><td>{escape(name)}!</td><td>{cells}</td><td>{text}</td></tr>')
    for idx,name in sorted(items.items()):
        rows.append(f'<tr><td>FD {0x280+idx*8:04X}</td><td>{escape(name)} · item</td>'
                    f'<td>{loot.cells(name)} / 9</td><td></td></tr>')
    table=checkpoint.search_table('Search speech and item names',
                                  ('Source','English','Cells','Measured margins'),rows)
    pairs=[]
    for title,ids in (('cast',(0,)),('assist',(0x2856,0x29f0,0x2b94,0x301c,0x3e18)),
                      ('edge',(0x3012,0x28ce,0x2eb4,0x2f5e))):
        for i in ids:
            name=names[i or 0x2f36]+'!'
            pairs.append((name+(' · display substitution' if i else ' · normal cast'),
                         *(p/f'{i}.png' for p in calls.folders(cart,title))))
    for idx in (220,219,86,254,255,297,342):
        name=items[idx%256]
        label='Gwayne drop' if idx==220 else 'breakage preview' if idx>=256 else 'drop preview'
        pairs.append((name+' · '+label,*(p/f'{idx}.png' for p in loot.folders(cart))))
    body="""<p>Snapdragon on the left, Nasturtium on the right. The speech reader covers 306
    technique and formation entries. Each bubble leaves three pixels before the exclamation mark.
    The 256 item slots use the reviewed inventory spelling for both receipt and breakage.
    Numbered placeholders and duplicate records appear in the search. This lists display
    coverage, including slots the game might never choose.</p>
    <details><summary>Evidence and limits</summary><p>The unmodified Squall selection agrees across
    2,000 samples. The other speech previews change only the rendered technique before measurement.
    The 17 different names span all nine window widths. Sparkling Mist and Flashfire have the
    approved 40 pixels on each side. The Gwayne checkpoint comes from an assisted fight.
    Twelve of the thirteen reward previews substitute the display ID or breakage flag after combat.
    Two breakage comparisons differ by one tick on the party clock. All sampled combat, inventory
    and random cursor data otherwise agree. Other victory notices and army work continue.</p></details>"""
    links=[('Commands',base.ROOT/'index.html'),('Move titles',base.base.ROOT/'index.html'),
           ('Targets',base.base.base.ROOT/'index.html')]
    return 'Spoken moves and item rewards',body+table,pairs,links,info


if __name__=='__main__':
    print(checkpoint.publish('Nasturtium',ROOT,base,changes,SHA,review))
