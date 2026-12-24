"""The held-input, modal and field-return help trial only."""
from collections import Counter
from pathlib import Path
import tempfile
import unittest

from tools import help_merge, help_modes, help_use, juniper_names, regression as r


class HelpUse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rowan=r.WORK/"rowan4/test.sfc"
        earlier=help_use.OUT.parent/"control.sfc"
        if rowan.exists() and earlier.exists():
            cls.rowan=rowan.read_bytes()
            cls.control=earlier.read_bytes()
        else:
            from tools import rowan_build
            parent=rowan_build.build()
            cls.rowan=parent[1]
            cls.control,_=help_merge.pair(parent)
        cls.trial=help_merge.attach(cls.control,cls.rowan)

    def test_checked_application(self):
        self.assertEqual(r.sha(self.trial),help_modes.FINAL[help_merge.PARENT])
        for p in (0xffdc,0x40ffdc):
            total=sum(self.trial)&65535
            self.assertEqual(self.trial[p:p+4],(total^65535).to_bytes(2,"little")+total.to_bytes(2,"little"))
        for a,b in ((0x455000,0x456000),(0x530000,0x550000),(0x451080,0x4510b8),
                    (0x6a200,0x6a35b),(0x3e94c3,0x3e95c3),(0x5dd2f,0x5de2f)):
            self.assertEqual(self.control[a:b],self.trial[a:b])

    def test_name_hook_first(self):
        elm=juniper_names.install(self.control,align=True)
        self.assertEqual(r.sha(elm),help_merge.ELM)
        named=help_merge.attach(elm,self.rowan)
        self.assertEqual(r.sha(named),help_modes.FINAL[help_merge.ELM])
        self.assertEqual(named[0x455000:0x456000],elm[0x455000:0x456000])
        self.assertEqual(named[0x456000:0x457000],self.trial[0x456000:0x457000])

    def test_reject_changed_source(self):
        damaged=bytearray(self.control)
        damaged[0x456500]^=1
        with self.assertRaises(ValueError):
            help_merge.attach(damaged,self.rowan)
        with self.assertRaises(ValueError):
            help_merge.attach(self.trial,self.rowan)
        with self.assertRaises(ValueError):
            help_modes.apply(self.control,self.rowan)

    def test_native_heights(self):
        sizes=self.trial[0x456680:0x456780]
        self.assertEqual(Counter(sizes),{0:111,8:38,24:107})
        self.assertEqual([sizes[i] for i in (15,17,191)],[8,24,8])
        for k,fields in help_merge.atlas.demo.helptext.fields(self.rowan).items():
            self.assertEqual(sizes[k],{1:0,2:8,3:24}[len(fields)])

    def test_retained_mesen_and_core_captures(self):
        if not (help_use.OUT/"return/trial/sha256.txt").exists():
            self.skipTest("Private replays unavailable")
        result=help_use.verify(help_use.OUT,self.rowan)
        self.assertEqual(result["squall"]["mp"],5)
        self.assertEqual(sum(result[k]["frames"] for k in help_use.MODES),2443)
        self.assertEqual(sum(result[k]["visible"] for k in help_use.MODES),1132)
        self.assertEqual([result[k]["states"] for k in help_use.CORES],[6,0])

    def test_hidden_window_regression(self):
        if not (help_use.OUT/"return/trial/sha256.txt").exists():
            self.skipTest("Private replays unavailable")
        control,trial=help_use.pair(help_use.OUT,"return")
        with tempfile.TemporaryDirectory() as tmp:
            copy=Path(tmp)
            for name in ("field.bin","13300.ram","14495.ram","14975.ram","15050.ram"):
                (copy/name).write_bytes((trial/name).read_bytes())
            data=bytearray((copy/"15050.ram").read_bytes())
            data[0x57b7]=24
            (copy/"15050.ram").write_bytes(data)
            with self.assertRaisesRegex(ValueError,"WRAM drift"):
                help_use.verify_return(control,copy)
