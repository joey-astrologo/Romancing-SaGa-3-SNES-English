"""Keep the extended spells and Hawthorn's actor-specific timing together."""
from pathlib import Path
import shutil
import tempfile
import unittest

from tools import hawthorn_wide as m


class HawthornWide(unittest.TestCase):
    def test_unknown_sources_rejected(self):
        with self.assertRaisesRegex(ValueError,"Expected"):
            m.apply(b"")
        with self.assertRaisesRegex(ValueError,"Expected"):
            m.selector(b"")

    @unittest.skipUnless(m.CART.exists() and m.wide.CART.exists(),"requires private Hawthorn and Holly")
    def test_overlay_and_actor_guard(self):
        base=m.CART.read_bytes()
        trial=m.apply(base)
        self.assertEqual(m.r.sha(trial),m.SHA)
        self.assertEqual(base[0x2a0f69:0x2a0f6c],trial[0x2a0f69:0x2a0f6c])
        self.assertEqual(base[0x5ba380:0x5ba400],trial[0x5ba380:0x5ba400])
        self.assertEqual(base[0x10000:0x50000],trial[0x10000:0x50000])
        self.assertEqual(base[0x540000:0x558000],trial[0x540000:0x558000])
        self.assertEqual(base[0x5d0000:0x5e0000],trial[0x5d0000:0x5e0000])
        self.assertEqual(base[0x2a0fe5:0x2a0ff9],trial[0x5bdf80:0x5bdf94])
        self.assertEqual(trial[0x5bdf94:0x5bdf98],bytes.fromhex("5cf90fea"))
        self.assertEqual(trial[0x5b5352:0x5b5356],bytes.fromhex("5c80df5b"))
        self.assertEqual(0x2a0fd4+trial[0x2a0fd3]-256,0x2a0fc9)
        self.assertEqual(0x2a0fce+trial[0x2a0fcd],0x2a0ffb)
        self.assertEqual(0x2a0fdd+trial[0x2a0fdc],0x2a0fec)
        self.assertEqual(0x2a0fe2+trial[0x2a0fe1],0x2a0ff1)
        self.assertEqual(trial[0x2a0fec:0x2a0ff6],bytes.fromhex("8b5c48535b8b5ca0da5b"))
        with self.assertRaisesRegex(ValueError,"Expected"):
            m.apply(trial)

    def test_command_classification(self):
        def target(word):
            return "prior" if not word&0xd031 else "extended" if word>=0x2ea0 else "stock"
        for key in m.wide.ROWS:
            self.assertEqual(target(0x27c0+10*key),"extended")
        for word in (0x28ce,0x2f40):
            self.assertEqual(target(word),"prior")
        for word in (0x28ec,0x2bd0):
            self.assertEqual(target(word),"stock")

    @unittest.skipUnless((m.PAIR/"throne/trial/sha256.txt").exists(),"requires cold throne route")
    def test_cold_throne(self):
        proof=m.verify_throne(m.PAIR)
        self.assertEqual((proof["field"],proof["boss"]),(21052,6684))
        self.assertEqual(proof["summary"],dict(bytes=85,frames=29,adjacent=82))

    @unittest.skipUnless((m.PAIR/"trial/dim/d2/sha256.txt").exists(),"requires local spell recordings")
    def test_all_six(self):
        report=m.verify(m.PAIR,m.CART.read_bytes(),(m.PAIR/"trial/test.sfc").read_bytes())
        self.assertEqual(len(report["cases"]),18)
        self.assertEqual((report["frames"],report["layers"],report["brightness"]),(19610,612,31559))
        self.assertEqual(sum(c["speech"] is not None for c in report["cases"]),7)
        be=[c for c in report["cases"]if c["slot"]=="BE"]
        self.assertEqual([c["mp"]for c in be],[[99,90],[6,6],[0,0]])
        self.assertEqual(be[0]["margins"],[8,9])

    @unittest.skipUnless((m.PAIR/"trial/assisted/be/sha256.txt").exists(),"requires Hypergravity")
    def test_hypergravity_rejects_wrong_registers(self):
        with tempfile.TemporaryDirectory()as tmp:
            root=Path(tmp)
            for side in ("control","trial"):
                sub=side+"/assisted/be"
                shutil.copytree(m.PAIR/sub,root/sub)
            path=root/"trial/assisted/be/gate.tsv"
            path.write_text(path.read_text().replace("017E","017D"))
            with self.assertRaisesRegex(ValueError,"registers"):
                m.compare(root,0xbe,"assisted")
