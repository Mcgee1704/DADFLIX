import json
from pathlib import Path
import tempfile
import unittest
from dadflix import highlights, plan_rows, external, ROOT, frame
from server import interval

class Pipeline(unittest.TestCase):
    def test_return_to_originals(self):
        cuts=[("a",25,175),("b",250,400)]
        self.assertEqual(highlights(cuts,[5]),[("a",75,175),("b",250,350)])

    def test_overlap(self):
        self.assertEqual(highlights([("a",0,250)],[0,1,1]),[("a",0,150)])

    def test_edges(self):
        for marks in ([],[100],[False],[float("nan")],[-1],list(range(13))):
            with self.assertRaises(ValueError):
                highlights([("x",0,2000)],marks)
        self.assertEqual(frame(5.5)-frame(.5),125)

    def test_private_is_default(self):
        with tempfile.TemporaryDirectory() as d:
            book=Path(d)/"plan.json"
            book.write_text(json.dumps({"version":1,"titles":[{},{"audience":"private"}]}))
            self.assertEqual(list(plan_rows(book)),[])

    def test_reject_outside_source(self):
        with tempfile.TemporaryDirectory() as d:
            parent=Path(d)
            sub=parent/"folder"
            sub.mkdir()
            (parent/"a.mp4").touch()
            (sub/"fake.mp4").symlink_to(parent/"a.mp4")
            for filename in ("../a.mp4","fake.mp4"):
                book=sub/"cuts.json"
                item=dict(id="demo",title="Review",audience="family",kind="Film",cuts=[[filename,0,1]])
                book.write_text(json.dumps(dict(version=1,titles=[item])))
                with self.assertRaises(ValueError):
                    list(plan_rows(book))

    def test_private_parent(self):
        with tempfile.TemporaryDirectory() as d:
            book=Path(d)/"cuts.json"
            child={"id":"cut","kind":"Short","from":"not-approved","marks":[1],"audience":"family"}
            book.write_text(json.dumps(dict(version=1,titles=[child])))
            with self.assertRaises(ValueError):
                list(plan_rows(book))

    def test_keep_separate(self):
        with self.assertRaises(ValueError):
            external(ROOT/"test")

    def test_ranges(self):
        for value,expected in [("bytes=3-5",(3,6)),("bytes=4-",(4,10)),("bytes=-2",(8,10)),("bytes=2-70",(2,10))]:
            self.assertEqual(interval(value,10),expected)
        for value in ("bytes=-0","bytes=-","bytes=5-2","bytes=10-","bytes=1-2,4-5"):
            with self.assertRaises(ValueError):
                interval(value,10)
