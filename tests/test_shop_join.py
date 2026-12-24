"""Combined menu, combat and shop regressions."""
import json
import unittest

from tools import shop_page as page, shop_join as join


class ShopJoin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.image=join.build(join.elm.ROM.read_bytes())

    def test_joined_trial(self):
        self.assertEqual(join.r.sha(self.image),join.SHA)
        for pos in (0xffdc,0x40ffdc):
            value=int.from_bytes(self.image[pos+2:pos+4],"little")
            self.assertEqual(sum(self.image)&65535,value)
            self.assertEqual(int.from_bytes(self.image[pos:pos+2],"little")^value,65535)

    def test_paired_runs(self):
        result=join.verify_scenes(join.ROOT,self.image)
        self.assertEqual(result["weapons"]["frames"],97)
        self.assertEqual(sum(result[name]["frames"] for name in join.potions.CASES),25)
        previous=json.loads((join.ROOT/"verified.json").read_text())
        safety=previous.pop("safety")
        self.assertEqual(previous,result)
        self.assertEqual(safety["routing"]["sha256"],join.SHA)
        self.assertEqual(safety["saves"]["reloads"],27)
        self.assertEqual(safety["player"]["battle"]["name"],"ABC")

    def test_changed_page_parent(self):
        wrong=bytearray(self.image)
        wrong[0x5a69e]^=1
        with self.assertRaises(ValueError):
            page.build(wrong)

    def test_three_page_return(self):
        result=page.verify(join.ROOT,self.image)
        self.assertEqual(result["panels"],7)
        self.assertEqual(result["numbers"],67)
        self.assertEqual(result["screens"],19)
        self.assertEqual(result["frames"],2341)

    def test_inventory_after_shop(self):
        from tools import field_page
        image=field_page.build(page.build(self.image))
        result=field_page.verify(join.ROOT,image)
        self.assertEqual(result["menu"]["screens"],60)
        self.assertEqual(result["menu"]["exit"],2001)
        self.assertEqual(result["pages"],3)
        self.assertEqual(result["frames"],2941)
