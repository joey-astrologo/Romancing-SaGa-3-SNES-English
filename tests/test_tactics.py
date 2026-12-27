import unittest
from tools import forsythia as f

t=f.t


class BattlePrep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cart=t.trial()
        cls.text,cls.names,cls.labels,cls.roles,cls.suffix=t.source(cls.cart)

    def test_roundtrip(self):
        self.assertEqual(self.cart,f.read())
        self.assertEqual(self.cart[0x3db000:0x3db826],f.r.rom_bytes()[0x3db000:0x3db826])
        self.assertEqual(self.cart[0x5bbd0:0x5bdd6],f.base.read()[0x5bbd0:0x5bdd6])

    def test_japanese_order(self):
        from tools import rosemary_orders as orders
        with t.closing(t.sqlite3.connect((f.r.WORK/'rs3.sqlite').as_uri()+'?mode=ro',uri=True))as db:
            glyphs={t.raw(k):v for k,v in db.execute('SELECT code,glyph FROM glyphs')}
            source={(cat,i):ja for cat,i,ja in db.execute("SELECT category,id,ja FROM strings WHERE category LIKE 'army_%'")}
        extra={'22a2':'央','23db':'順','2343':'線','232a':'限','22f2':'激','22ab':'了','22fd':'両',
               '2239':'的','2265':'態','235a':'画'}
        glyphs.update({t.raw(k):v for k,v in {**orders.CODES,**extra}.items()})
        def row(i):
            pos=0x3db000+2*i
            a,z=(0x3db094+int.from_bytes(self.cart[p:p+2],'little') for p in (pos,pos+2))
            ja=''
            while a<z:
                n=1+(self.cart[a]<0x50)
                ja+=glyphs[self.cart[a:a+n]]
                a+=n
            self.assertEqual(a,z)
            return ja.replace('　','')
        def norm(s):
            return ''.join(s.split()).replace('一','ー')
        for k in range(11):
            self.assertEqual(row(k+3),norm(source['army_formation_help',k+1]))
        self.assertEqual(row(14),'最小限の人数で前線を守り、後列を温存します。')
        for i in range(45):
            ja=norm(source['army_order_help',orders.IDS[i] or (34 if i else 1)])
            if i==23:
                # Japanese changed in the port, English still describes SFC archers.
                self.assertEqual(row(42),'命令後、時間差で後方から弓部隊の攻撃がはじまります。')
                self.assertEqual(self.text[42],'After delay, archers fire from back.')
            else:
                self.assertEqual(row(i+19).replace('代わ','替わ').rstrip('。'),ja.replace('代わ','替わ').rstrip('。'),i)

    def test_cells(self):
        def pointer(addr):
            return int.from_bytes(self.cart[t.BANK+addr:t.BANK+addr+2],'little')
        def compare(addr,i,expected):
            start=pointer(addr+2*i)
            packed=bytearray()
            for k in range(len(expected)//32):
                at=t.BANK+pointer(start+k*2)
                packed.extend(self.cart[at:at+32])
            self.assertEqual(packed,expected)
        for i,s in self.text.items():
            lines=t.wrap(s)
            self.assertEqual(' '.join(s.split()),' '.join(' '.join(lines).split()))
            compare(t.TABLE,i,b''.join(t.cells(line,14)for line in lines))
        for k,addr in [(6,0x5042),(67,0x4fe0)]:
            for i,s in t.calls.names(self.cart)[k].items():
                compare(addr,i,t.cells(s,6,True))

    def test_banner(self):
        for s in (*self.names.values(),'W'*8):
            for role in self.roles:
                self.assertLessEqual(t.width(f'{role} {s}’s {self.suffix}'),192)

    def test_controller(self):
        proof=f.verify(self.cart)
        self.assertEqual((sum(proof['samples'].values()),proof['pictures'],len(proof['help_ids'])),(7200,89,60))
