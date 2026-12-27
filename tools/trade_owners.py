"""Continuation of the 14-byte property table after the original export cutoff."""
from contextlib import closing
import sqlite3
from . import sfc,trade_firms as f
from .remaster import check
LABELS=(
    'Sinon 6','Sinon 7',
    'Rashkuta Lumber','Rashkuta Carvers','Rashkuta Tea','Rashkuta Silk','Rashkuta Weavers',
    'Hotel Rashkuta','Elephant Village','Elephant Caravan','Rashkuta Gold','Rashkuta Gems',
    'Rashkuta Farms','Rashkuta Cartel','Rashkuta 13',
    'Mung Bazaar','Temujin Caravan','Mung Carpets','Timur the Bowyer','Mung Salt Mine','Mung 6','Mung 7',
    'Xuan Stables','Black Dragon Iron','Red Dragon Gold','Xuan Arms','Xuan Army','Xuan 6','Xuan 7',
    'Huang Farms','Soryu Fisheries','Old Dragon Sake','Grotto Tea','Soryu Lumber','Huang Cotton',
    'Huang White Silk','Huang Fabrics','Byakko Pottery','Huang Paper','Huang Farm Tools',
    'Continental Trade','Huang Sky Books','Sky Tavern','Grand Tavern','Dragon Pharmacy',
    'Xinjing Caravan','Huang Products','Soryu Shipyard','Huang 20','Huang 21','Huang 22','Property 254')


def extra(cart):
    check(f.r.sha(cart[0x3d495a:0x3d4c32])=='c69d2972611c51a0c243713fc41cb1a18fb78f7a9fbbc89af1936ec417855175'
          and cart[0x3d4c32:0x3d4c40]==b'P'*14 and len(LABELS)==52,'Property table tail')
    rows={}
    with closing(sqlite3.connect((f.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
        m={bytes.fromhex(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')}
        for i,label in enumerate(LABELS,203):
            offset=0x3d3e40+i*14
            jp=''.join(sfc.decode(sfc.tokenize(cart[offset:offset+14]),m)).rstrip()
            hit=db.execute('SELECT category,id,en FROM strings WHERE ja=? and length(trim(en))>0',(jp,)).fetchall()
            check(hit==([('goods',31,label)] if i==239 else []) and f.batch.width(label)<=116,'Property '+str(i))
            src='Steam goods 31' if hit else 'Numbered slot' if label[-1].isdigit() else 'SFC draft'
            rows[i]=(jp,label,src)
    return rows
