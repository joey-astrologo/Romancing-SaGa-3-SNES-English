"""Additional Japanese leads must preserve controls and instruction boundaries."""
from contextlib import closing
import sqlite3
import unittest

from tools import event_alignment as align


class EventAlignment(unittest.TestCase):
    def setUp(self):
        self.known={bytes([80+i]):chr(65+i) for i in range(8)}

    def test_substitution_arguments(self):
        self.assertEqual(align.literal("*place $0b"),b"\x3b\x0b")
        self.assertEqual(align.literal("*NPCname $FC"),b"\x4a\xfc")
        self.assertIsNone(align.literal("*place $011"))
        self.assertIsNone(align.literal("*item $01"))
        seq=tuple("ABC")+("*place $0B","*pause")
        run=[(1,b"P"),(2,b"Q"),(3,b"R"),(4,b"\x3b\x0b"),(6,b",")]
        found=align.classify([("853",run)],{1:seq},self.known)
        self.assertEqual(found[1]["hits"],[dict(event="853",start=1,end=7,proposals={})])
        self.assertFalse(align.classify([("853",run[:3]),("854",run[3:])],{1:seq},self.known))
        self.assertFalse(align.classify([("853",run)],{1:seq[:3]+("*place $01","*pause")},self.known))

    def test_repeated_source_or_two_offsets(self):
        items=list(enumerate(self.known))
        seq=tuple("ABCDEFGH")
        sources={1:seq,2:seq}
        result=align.classify([("001",items)],sources,self.known)
        self.assertEqual({r["group"] for r in result.values()},{"Repeated"})
        result=align.classify([("001",items),("002",items)],{1:seq},self.known)
        self.assertEqual(result[1]["group"],"Repeated")

    def test_only_newlines_can_be_omitted(self):
        seq=tuple("ABC")+("*newline",)+tuple("DEFGH")
        streams=[("001",list(enumerate(self.known)))]
        self.assertEqual(align.classify(streams,{1:seq},self.known)[1]["group"],"Check line breaks")
        self.assertFalse(align.classify(streams,{1:seq+("*pause",)},self.known))

    def test_unseen_characters_require_independent_support(self):
        run1=list(enumerate([*self.known,b"\x21\x56"]))
        run2=list(enumerate([*reversed(self.known),b"\x21\x56"]))
        streams=[("008",run1),("009",run2)]
        one=tuple("ABCDEFGH海")
        other=tuple("HGFEDCBA海")
        self.assertEqual(align.classify(streams,{1:one},self.known)[1]["group"],"Check glyphs")
        self.assertEqual(align.classify(streams,{1:one,2:other},self.known)[1]["group"],"Corroborated glyphs")
        bad=other[:-1]+("雨",)
        self.assertEqual(align.classify(streams,{1:one,2:bad},self.known)[1]["group"],"Check glyphs")

    def test_database_and_archive(self):
        with closing(sqlite3.connect((align.r.WORK/"rs3.sqlite").as_uri()+"?mode=ro",uri=True)) as db:
            result=align.survey(db,align.r.rom_bytes())
        self.assertEqual(result["counts"],{"Exact":33,"Check line breaks":182,
                                         "Check glyphs":55,"Corroborated glyphs":17})
        self.assertEqual((result["leads"][61516]["event"],result["leads"][61516]["group"]),("858","Exact"))
        self.assertEqual(result["leads"][61252]["group"],"Check line breaks")
        self.assertEqual(align.render(result).count("<article "),287)
