"""Keep the offline comparisons paired even when alternate formations are added."""
from base64 import b64decode
from html.parser import HTMLParser
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import linden_gallery


class Review(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=[]
        self.controls={}
        self.labels=[]
        self.links=[]
        self.images=[]

    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag=="input":
            self.controls[a["id"]]=(a["name"],"checked" in a)
        elif tag=="label":
            self.labels.append(a["for"])
        elif tag=="a" and a["href"].startswith("#"):
            self.links.append(a["href"][1:])
        elif tag=="img":
            encoded=a["src"].split(",",1)[1]
            self.images.append((a["alt"],b64decode(encoded,validate=True).decode()))


class Gallery(unittest.TestCase):
    def test_side_by_side_and_individual_views(self):
        paths=[]
        for case,frame in (("10",10980),("10",11112),("10",11340),("2",11340),
                           ("4",11340),("1",11340),("3",11340)):
            paths.extend(f"cases/{side}/{case}/{frame}.png" for side in ("control","trial"))
        for key in (*range(11),"mp"):
            paths.extend(f"gains/{side}/{key}/gain.png" for side in ("control","trial"))
        for page in ("supplies","61192"):
            paths.extend(f"camp/julian{suffix}/{page}.png" for suffix in ("-base",""))
        with tempfile.TemporaryDirectory() as temp,patch.object(linden_gallery.r,"WORK",Path(temp)):
            root=Path(temp)
            for name in paths:
                path=root/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(name.encode())
            linden_gallery.gallery(root)
            review=Review()
            review.feed((root/"linden-preview.html").read_text())
        self.assertEqual([path for _,path in review.images],paths)
        for i in range(0,len(paths),2):
            label=review.images[i][0]
            self.assertTrue(label.startswith("Aspen · "))
            self.assertEqual(review.images[i+1][0],label.replace("Aspen · ","Linden · "))
        self.assertEqual(len(review.ids),len(set(review.ids)))
        self.assertCountEqual(review.labels,review.controls.keys())
        self.assertTrue(set(review.links)<=set(review.ids))
        for key,n in (("forest",7),("gains",12),("camp",2)):
            self.assertEqual(sum(name==key for name,_ in review.controls.values()),n)
            for group in (key,key+"-view"):
                self.assertEqual(sum(name==group and active for name,active in review.controls.values()),1)
            for view in ("both","before","after"):
                self.assertEqual(review.controls[key+"-"+view],(key+"-view",view=="both"))
