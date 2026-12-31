import pathlib, sys, unittest
from unittest import mock
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build, update


class Catalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec, cls.issuers, cls.rows, cls.manual, cls.recs, _, _, _, cls.errors = build.load()

    def test_data_is_valid(self):
        self.assertEqual(self.errors, [])
        self.assertGreater(len(self.rows), 10000)

    def test_no_guideline_text_fields(self):
        for r in self.rows + self.manual:
            self.assertFalse({"abstract", "text", "recommendation", "summary"} & set(r))

    def test_incomplete_fetch_writes_nothing(self):
        status = (ROOT / "data/status.json").read_bytes()
        with mock.patch.object(update, "ids", return_value=["999999999"]), mock.patch.object(update, "call", return_value=[]), \
                mock.patch.object(sys, "argv", ["update.py", "--days", "1"]), self.assertRaises(SystemExit):
            update.main()
        self.assertEqual((ROOT / "data/status.json").read_bytes(), status)

    def test_parse_record(self):
        x = ET.fromstring("""<PubmedArticle><MedlineCitation><PMID>1</PMID><Article><Journal><ISOAbbreviation>J X</ISOAbbreviation>
        <JournalIssue><PubDate><MedlineDate>2024 Jan-Feb</MedlineDate></PubDate></JournalIssue></Journal><ArticleTitle>[A <i>B</i> guideline].</ArticleTitle>
        <Language>chi</Language><AuthorList><Author><CollectiveName>Group</CollectiveName></Author></AuthorList><PublicationTypeList/></Article>
        <CommentsCorrectionsList><CommentsCorrections RefType="RetractionIn"><PMID>2</PMID></CommentsCorrections></CommentsCorrectionsList></MedlineCitation>
        <PubmedData><History><PubMedPubDate PubStatus="entrez"><Year>2024</Year><Month>2</Month><Day>3</Day></PubMedPubDate></History>
        <ArticleIdList><ArticleId IdType="doi">10.1/x</ArticleId></ArticleIdList></PubmedData></PubmedArticle>""")
        r = update.parse(x)
        self.assertEqual((r["title"], r["year"], r["added"], r["doi"], r["lang"], r["retracted_by"]),
                         ("A B guideline", 2024, "2024-02-03", "10.1/x", ["chi"], ["2"]))

    def test_parse_book(self):
        x = ET.fromstring("""<PubmedBookArticle><BookDocument><PMID>9</PMID><ArticleIdList><ArticleId IdType="bookaccession">NBK1</ArticleId></ArticleIdList>
        <Book><Publisher><PublisherName>P</PublisherName></Publisher><BookTitle>Whole guideline</BookTitle><PubDate><Year>2025</Year></PubDate>
        <AuthorList><Author><CollectiveName>World Health Organization</CollectiveName></Author></AuthorList></Book></BookDocument><PubmedBookData><History>
        <PubMedPubDate PubStatus="entrez"><Year>2025</Year><Month>5</Month><Day>6</Day></PubMedPubDate></History></PubmedBookData></PubmedBookArticle>""")
        r = update.parse(x)
        self.assertEqual((r["title"], r["year"], r["added"], r["nbk"], r["groups"]), ("Whole guideline", 2025, "2025-05-06", "NBK1", ["World Health Organization"]))


if __name__ == "__main__":
    unittest.main()
