import json, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
import questions as qs


class Questions(unittest.TestCase):
    def run_load(self, links, by="a", checked="b", complete=True, q=None, context=None):
        q = q or {"id": "hd-bp-target", "zh": "血壓目標是多少？", "en": "What is the target?", "topic_zh": "血壓", "topic_en": "BP"}
        with tempfile.TemporaryDirectory() as d:
            old, qs.DATA = qs.DATA, pathlib.Path(d)
            try:
                (qs.DATA / "questions").mkdir(); (qs.DATA / "links").mkdir()
                (qs.DATA / "questions/nephrology.jsonl").write_text(json.dumps(q) + "\n", encoding="utf-8")
                (qs.DATA / "links/1.json").write_text(json.dumps({"pmid": "1", "by": by, "checked_by": checked, "complete": complete, "links": links, **({"context": context} if context else {})}))
                return qs.load([{"pmid": "1", "items": [{"text": "A"}, {"text": "B"}]}], {"nephrology"})[3]
            finally:
                qs.DATA = old

    def test_rules(self):
        a, b = qs.rec_id("1", "A"), qs.rec_id("1", "B")
        self.assertEqual(self.run_load({a: "hd-bp-target", b: "x:background"}), [])
        self.assertTrue(self.run_load({a: "hd-bp-target"}))                            # complete, but one is missing
        self.assertEqual(self.run_load({a: "hd-bp-target"}, complete=False), [])
        self.assertTrue(self.run_load({a: "hd-bp-target", b: "no-such"}))
        self.assertTrue(self.run_load({a: "hd-bp-target", "1-00000000": "hd-bp-target"}, complete=False))  # text changed
        self.assertTrue(self.run_load({a: "hd-bp-target", b: "x:method"}, checked="a"))  # own work checked by its author
        both, note = {a: "hd-bp-target", b: "x:method"}, {"zh": "原文章節", "en": "Section"}
        self.assertEqual(self.run_load(both, context={a: note}), [])
        self.assertTrue(self.run_load(both, context={a: {"zh": "原文章節"}}))
        self.assertTrue(self.run_load(both, context={"1-00000000": note}))
        self.assertTrue(self.run_load({a: "x:method", b: "x:method"}))                  # question without an answer


if __name__ == "__main__":
    unittest.main()
