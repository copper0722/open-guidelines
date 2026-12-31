import pathlib, sys, unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools"))
from verify import check

ART = ET.fromstring("""<article><body><p>We recommend drug A (5 mg) in adults with eGFR ≥30 mL/min/1.73 m<sup>2</sup>
 [<xref ref-type="bibr">1</xref>, <xref ref-type="bibr">2</xref>] and platelets below 50 × 10<sup>9</sup>/L (1B).
 Do not use drug B<sup>3–5</sup> in pregnancy. Use <sup>68</sup>Ga imaging.</p></body></article>""")


class Verify(unittest.TestCase):
    def setUp(self):
        self.v = check(ART)

    def test_true_quotations(self):
        t = "We recommend drug A (5 mg) in adults with eGFR ≥30 mL/min/1.73 m² and platelets below 50 × 10⁹/L"
        self.assertEqual(self.v({"text": t, "grade": "1B"}), "same")
        self.assertEqual(self.v({"text": "Do not use drug B in pregnancy."}), "same")
        self.assertEqual(self.v({"text": "Use ⁶⁸Ga imaging."}), "same")

    def test_any_change_is_caught(self):
        for t in ("We recommend drug A (50 mg) in adults", "We recommend drug A in adults", "with eGFR >30 mL/min", "Do use drug B in pregnancy.",
                  "platelets below 50 × 109/L", "We suggest drug A (5 mg)", "Use Ga imaging.", "Do not use drug B⁻ in pregnancy."):
            self.assertEqual(self.v({"text": t}), "text", t)
        self.assertEqual(self.v({"text": "Do not use drug B in pregnancy.", "grade": "2C"}), "grade")


if __name__ == "__main__":
    unittest.main()
