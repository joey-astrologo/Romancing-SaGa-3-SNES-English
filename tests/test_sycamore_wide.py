"""Sycamore spell matrix, actor protection, battle outcome and reuse."""
from collections import Counter
from pathlib import Path
import json
import shutil
import tempfile
import unittest

from tools import sycamore_wide as m


class SycamoreWide(unittest.TestCase):
    def test_matrix_jobs(self):
        jobs=list(m.jobs())
        self.assertEqual(len(jobs),133)
        self.assertEqual(len({(side,path)for side,path,_ in jobs}),len(jobs))
        self.assertEqual(Counter(s for s,_,_ in jobs),{"control":18,"trial":115})
        targets=Counter(int(path.split("/")[-1],16)for side,path,_ in jobs if side=="trial")
        targets[0xbf]+=1
        self.assertEqual(set(targets),set(range(0xaa,0xd4)))
        self.assertEqual(Counter(targets.values()),{1:5,3:37})
        self.assertEqual(sum(targets.values()),116)

    def test_wrong_source_rejected(self):
        with self.assertRaisesRegex(ValueError,"guarded"):
            m.apply(b"")

    @unittest.skipUnless(m.CART.exists(),"requires private parent")
    def test_guards_and_approved_layers(self):
        base=m.CART.read_bytes()
        trial=m.apply(base)
        self.assertEqual(m.r.sha(trial),m.SHA)
        self.assertEqual(trial[0x10000:0x50000],base[0x10000:0x50000])
        self.assertEqual(trial[0x2a0f69:0x2a0f6c],bytes.fromhex("e8a35b"))
        self.assertEqual(trial[0x5ba380:0x5ba400],base[0x5ba380:0x5ba400])
        self.assertEqual(trial[0x540000:0x558000],base[0x540000:0x558000])
        self.assertEqual(trial[0x5d0000:0x5e0000],base[0x5d0000:0x5e0000])
        with self.assertRaisesRegex(ValueError,"Unexpected"):
            m.check_trial(base,trial,m.sy.PUNCT)
        for pos in (0x2a0f69,0x5ba3e8,0x5bdf80,0x2a0fdf):
            corrupt=bytearray(trial)
            corrupt[pos]^=1
            with self.assertRaisesRegex(ValueError,"spell or actor"):
                m.check_trial(base,bytes(corrupt),m.r.sha(corrupt))

    @unittest.skipUnless((m.ROOT/"trial/dim/ba/sha256.txt").exists(),"requires all first-slot replays")
    def test_all_spells(self):
        image=(m.ROOT/"test.sfc").read_bytes()
        report=m.spell_checks(m.ROOT,m.CART.read_bytes(),image)
        self.assertEqual((report["count"],report["pairs"],report["casts"]),(42,116,57))
        self.assertEqual((report["prior_frames"],report["wide_frames"]),(94900,19610))
        self.assertEqual({int(row["slot"],16)for row in report["cases"]if row["cast"]},
                         set(range(0xaa,0xd4)))
        self.assertEqual([row["name"]for row in report["cases"]if row["scene"]=="ordinary"],["Squall"])
        self.assertEqual([row["mp"]for row in report["cases"]if row["slot"]=="BE"],
                         [[99,90],[6,6],[0,0]])
        self.assertEqual([row["mp"]for row in report["cases"]if row["slot"]=="C5"],
                         [[99,0],[6,0],[0,0]])

    @unittest.skipUnless((m.r.WORK/"magnolia/spells/results.json").is_file(),
                         "requires the combined Magnolia spell recordings")
    def test_magnolia_spells(self):
        folder=m.r.WORK/"magnolia/spells"
        image=(folder.parent/"test.sfc").read_bytes()
        digest="26137bdabfa5645056d4bd136f07f16962dfa60d7e075fe9a99143f048318e2e"
        report=m.spell_checks(folder,m.CART.read_bytes(),image,candidate=digest)
        self.assertEqual((report["count"],report["pairs"],report["casts"]),(42,116,57))
        self.assertEqual(json.loads(json.dumps(report)),json.loads((folder/"results.json").read_text()))

    @unittest.skipUnless((m.ROOT/"trial/assisted/be/sha256.txt").exists(),"requires Hypergravity")
    def test_changed_state_rejected(self):
        with tempfile.TemporaryDirectory()as tmp:
            root=Path(tmp)
            for side in ("control","trial"):
                sub=side+"/assisted/be"
                shutil.copytree(m.ROOT/sub,root/sub)
            path=root/"trial/assisted/be/frames.bin"
            raw=path.read_bytes()
            path.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
            with self.assertRaisesRegex(ValueError,"frames.bin"):
                m._wide(root,0xbe,"assisted")

    @unittest.skipUnless((m.PALACE/"story.json").exists(),"requires paired audience replays")
    def test_palace_and_forest(self):
        proof=m.palace((m.PALACE/"test.sfc").read_bytes())
        self.assertEqual((proof["dialogue"]["field"],proof["dialogue"]["boss"]),(23451,6684))
        self.assertEqual(len(proof["names"]),13)
        self.assertEqual(m.forest(m.ROOT),dict(frames=54517,shots=104))
