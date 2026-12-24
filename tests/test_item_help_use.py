"""Field eligibility, combat consumption and optional nine-recording comparison."""
import unittest

from tools import item_help_use as u


class ItemUse(unittest.TestCase):
    def test_gate(self):
        rom=bytearray(u.r.rom_bytes())
        self.assertEqual(u.gate(rom),[*range(224,238),239])
        for p in (0x57817,0x3e9738):
            rom[p]^=128
            with self.assertRaises(ValueError):
                u.gate(rom)
            rom[p]^=128

    def test_frames(self):
        seq=u.samples([(5,'x','01 02'),(6,'x','01 FF')],'x',5,6,2)
        self.assertEqual(u.changes(seq,1),[(5,2),(6,255)])
        for invalid in ([(5,'x','01')],[(5,'x','01 02'),(5,'x','01 03')],[(5,'x','01 02')]):
            with self.assertRaises(ValueError):
                u.samples(invalid,'x',5,6,2)

    def test_combat_rejects_premature_consumption(self):
        for case,item in [('balm',0),('panacea',3)]:
            rows=[(8098,'battle','447A2E')]
            for f in range(8099,10148):
                hp=next(v for t,v in reversed(u.HP[case]) if t<=f)
                fields=(0,hp,999,999,0,0,item,item if f<8662 else 255,item,
                        item if f<u.CONSUME[case] else 255)
                rows.append((f,'combat',' '.join(f'{v:X}' for v in fields)))
            self.assertEqual(len(u.combat(rows,case)),2049)
            f,k,s=rows[360]
            a=s.split()
            a[7]='FF'
            rows[360]=(f,k,' '.join(a))
            with self.assertRaisesRegex(ValueError,'cancellation'):
                u.combat(rows,case)

    @unittest.skipUnless(all((u.ROOT/label/case/'image.sha256').exists()
                             for label in u.HASHES for case in u.CASES),'Requires local Mesen captures')
    def test_recordings(self):
        results=u.verify()
        for label in ('Inventory','Items'):
            for name,frames,records,panels in [('field',2641,79,9),('balm',2049,68,8),('panacea',2049,68,8)]:
                self.assertEqual(results[label][name],dict(frames=frames,snapshots=records,panels=panels))
        rows=u.inputs(u.ROOT/'Inventory/field','Inventory',0)
        rows=[(f,k,v.replace(' 28',' 18') if f==10050 and v.startswith('C569E5 ') else v) for f,k,v in rows]
        with self.assertRaisesRegex(ValueError,'height'):
            u.field(rows,'Inventory')
