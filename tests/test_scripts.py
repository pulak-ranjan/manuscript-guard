"""Run with: python3 -m unittest discover tests   (no network needed)"""
import json, os, subprocess, sys, tempfile, unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scientific-writing", "scripts")
if not os.path.isdir(SCRIPTS):
    SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")
sys.path.insert(0, SCRIPTS)
import check_results as cr
import compare_edit as ce
import voice_profile as vp
import verify_references as vr

DNA = {"id": "dna", "type": "article-journal", "title": "Molecular structure of nucleic acids",
       "author": [{"family": "Watson", "given": "J. D."}, {"family": "Crick", "given": "F. H. C."}],
       "container-title": "Nature", "volume": "171", "issue": "4356", "page": "737-8",
       "issued": {"date-parts": [[1953, 4, 25]]}, "DOI": "https://doi.org/10.1038/171737A0"}
RECORD = {**DNA, "title": ["Molecular Structure of Nucleic Acids: A Structure for Deoxyribose Nucleic Acid"],
          "page": "737-738", "DOI": "10.1038/171737a0"}


class References(unittest.TestCase):
    def status(self, ref, rec):
        return vr.check(ref, {ref["id"]: rec})

    def test_match_with_shortened_title_and_pages(self):
        self.assertEqual(self.status(DNA, RECORD)[1], "VERIFIED")

    def test_each_wrong_detail_is_caught(self):
        for k, v in {"volume": "172", "issue": "1", "page": "700-738", "DOI": "10.1/x",
                     "title": "A completely different paper about plants",
                     "issued": {"date-parts": [[1963]]}, "author": [{"family": "Franklin"}]}.items():
            with self.subTest(k):
                self.assertEqual(self.status({**DNA, k: v}, RECORD)[1], "MISMATCH")

    def test_retraction_beats_a_match(self):
        rec = {**RECORD, "title": ["RETRACTED: Molecular structure of nucleic acids"],
               "updated-by": [{"type": "correction", "DOI": "10.1/c"}, {"type": "retraction", "DOI": "10.1/r"}]}
        _, status, bad, notes, _ = self.status(DNA, rec)
        self.assertEqual(status, "RETRACTED OR FLAGGED")
        self.assertFalse([b for b in bad if b.startswith("title")])
        self.assertIn("correction: 10.1/c", notes)

    def test_not_found_and_unchecked_are_different(self):
        self.assertEqual(self.status(DNA, None)[1], "NOT FOUND")
        self.assertEqual(vr.check(DNA, {})[1], "UNCHECKED")

    def test_blocked_network_is_unchecked(self):
        with mock.patch.object(vr, "get", side_effect=vr.urllib.error.URLError("blocked")):
            self.assertEqual(vr.check(DNA, None)[1], "UNCHECKED")

    def test_unknown_doi_is_not_found(self):
        err = vr.urllib.error.HTTPError("u", 404, "no", None, None)
        with mock.patch.object(vr, "get", side_effect=err):
            self.assertEqual(vr.check(DNA, None)[1], "NOT FOUND")

    def test_search_without_doi(self):
        ref = {k: v for k, v in DNA.items() if k != "DOI"}
        hit = {**RECORD, "title": ["Molecular structure of nucleic acids"]}
        with mock.patch.object(vr, "get", return_value={"message": {"items": [{"title": ["Other"]}, hit]}}):
            _, status, _, notes, _ = vr.check(ref, None)
        self.assertEqual(status, "VERIFIED")
        self.assertIn("DOI to add: 10.1038/171737a0", notes)


class Results(unittest.TestCase):
    def test_known_p_values(self):
        for args, p in ((("t", 2.0484, 28), .05), (("F", 4.0012, 1, 60), .05), (("chi2", 3.8415, 1), .05),
                        (("z", 1.95996), .05), (("r", .632, 8), .05)):
            self.assertAlmostEqual(cr.p_value(*args), p, places=4)

    def test_scan(self):
        for text, ok in (("t(28) = 2.20, p = .036", True), ("t(28) = 1.20, p = .036", False),
                         ("F(2, 57) = 4.31, p = .018", True), ("\u03c7\u00b2(1, N = 100) = 3.84, p = .050", True),
                         ("t(12.4) = \u22123.10, p < .01", True), ("t(20) = 5.0, p = .000", False),
                         ("z = 1.80, p = .036", False), ("12/48 (25%)", True), ("13 of 40 patients (35%)", False),
                         ("95% CI 9.1 to 3.3", False)):
            with self.subTest(text):
                rows = cr.scan(text)
                self.assertEqual([r[0] for r in rows], [ok])

    def test_interval(self):
        self.assertTrue(cr.check_ci(1.42, 1.10, 1.83, True, 95, .007)[0])
        self.assertFalse(cr.check_ci(1.42, 1.10, 1.83, True, 95, .2)[0])
        self.assertFalse(cr.check_ci(2.5, 1.10, 1.83, True, 95, None)[0])

    def test_grim(self):
        self.assertFalse(cr.grim("3.47", 25, 1)[0])
        self.assertTrue(cr.grim("3.48", 25, 1)[0])
        self.assertIsNone(cr.grim("3.47", 250, 1)[0])


class Formatting(unittest.TestCase):
    def run_style(self, style, text=None):
        with tempfile.TemporaryDirectory() as d:
            refs = os.path.join(d, "r.json")
            with open(refs, "w") as f: json.dump([{**DNA, "DOI": "10.1038/171737a0"}], f)
            cmd = [sys.executable, os.path.join(SCRIPTS, "format_references.py"), refs, "--style", style]
            if text:
                m = os.path.join(d, "m.md")
                with open(m, "w") as f: f.write(text)
                cmd += ["--manuscript", m]
            return subprocess.run(cmd, capture_output=True, text=True)

    def test_styles(self):
        for style, start in (("apa", "Watson, J. D., & Crick, F. H. C. (1953)."), ("ama", "1. Watson JD, Crick FHC."),
                             ("vancouver", "1. Watson JD, Crick FHC."), ("ieee", "[1] J. D. Watson and F. H. C. Crick")):
            with self.subTest(style):
                r = self.run_style(style)
                self.assertTrue(r.stdout.strip().startswith(start), r.stdout + r.stderr)

    def test_markdown_output_has_formatted_citations(self):
        with tempfile.TemporaryDirectory() as d:
            refs, text, out = (os.path.join(d, n) for n in ("r.json", "m.md", "out.md"))
            with open(refs, "w") as f: json.dump([{**DNA, "DOI": "10.1038/171737a0"}], f)
            with open(text, "w") as f: f.write("# Title\n\nKnown [@dna].\n\n| A | B |\n|---|---|\n| x [@dna] | y |\n")
            r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "format_references.py"), refs, "--style", "vancouver",
                                "--manuscript", text, "-o", out], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            with open(out) as f: got = f.read()
        self.assertNotIn("@dna", got)
        self.assertNotIn(":::", got)
        self.assertIn("| x (1)", got.replace("\\", ""))
        self.assertIn("Known (1)", got.replace("\\", ""))
        self.assertIn("Watson JD, Crick FHC", got)

    def test_missing_citation_fails(self):
        self.assertEqual(self.run_style("apa", "Known [@dna].").returncode, 0)
        self.assertNotEqual(self.run_style("apa", "Unknown [@nobody].").returncode, 0)


class Edits(unittest.TestCase):
    def types(self, a, b):
        return {c["type"] for r in ce.compare(a, b) for c in r["check"]}

    def test_changes_are_found(self):
        for a, b, kind in (
                ("The drug may reduce pain in adults.", "The drug reduces pain in adults.", "hedge"),
                ("Rainfall often limited growth.", "Rainfall always limited growth.", "frequency"),
                ("Samples held roughly 1.5% water.", "Samples held exactly 1.5% water.", "precision"),
                ("Sleep was associated with recall scores.", "Sleep caused higher recall scores.", "cause or association"),
                ("The treatment was effective in this study.", "The treatment is effective.", "tense"),
                ("The treatment was effective in this study.", "The treatment is effective.", "scope"),
                ("We gave 5 mg daily to mice.", "We gave 5 g daily to mice.", "number"),
                ("Group A lost 5 kg and group B lost 7 kg.", "Group A lost 7 kg and group B lost 5 kg.", "number"),
                ("Salt slowed germination [@lee2019].", "Salt slowed germination.", "citation"),
                ("Salt slowed germination (Lee, 2019).", "Salt slowed germination (Lim, 2019).", "citation"),
                ("The gene did not affect height.", "The gene affected height.", "negation"),
                ("The sample was small. Yield rose in all plots.", "Yield rose in all plots.", "sentence removed"),
                ("Yield rose in all plots.", "Yield rose in all plots. This does not prove a general effect.", "sentence added")):
            with self.subTest(b):
                self.assertIn(kind, self.types(a, b))

    def test_faithful_edits_pass(self):
        for a, b in (("We collected leaves. We dried leaves. We weighed leaves.", "We collected, dried and weighed the leaves."),
                     ("Three plots flooded, p = .036.", "Three plots flooded, p = 0.036."),
                     ("Pressure fell by \u22126.2 mmHg [@a; @b], and this was seen early.", "Pressure fell early, by \u22126.2 mmHg [@a; @b].")):
            with self.subTest(b):
                self.assertEqual(self.types(a, b), set())

    def test_voice_profile(self):
        got = vp.profile("We measured growth in forty plots. " * 12 + "Moreover, yield \u2014 as expected \u2014 rose.")
        self.assertGreater(got["stock AI words, per 1,000"], 0)
        self.assertGreater(got["dashes as connectors, per 1,000"], 0)
        self.assertIsNone(vp.profile("Too short."))


if __name__ == "__main__":
    unittest.main()
