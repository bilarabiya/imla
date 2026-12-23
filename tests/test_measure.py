import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import measure

ROOT = Path(measure.HERE)


class Data(unittest.TestCase):
    def test_no_mistake_equals_its_correction(self):
        for name in ("real", "common"):
            for typed, meant, _ in measure.read_mistakes(ROOT / "mistakes" / f"{name}.tsv"):
                self.assertNotIn(typed, meant)
                self.assertTrue(all(meant))

    def test_no_mistake_is_repeated(self):
        for name in ("real", "common"):
            rows = [(typed, tuple(meant)) for typed, meant, _ in measure.read_mistakes(ROOT / "mistakes" / f"{name}.tsv")]
            self.assertEqual(len(rows), len(set(rows)))

    def test_every_change_has_a_reason(self):
        for row in measure.read_table(ROOT / "mistakes" / "real-changes.tsv"):
            self.assertTrue(row["reason"])

    def test_people_kept_aside_are_never_seen(self):
        seen, aside = measure.split_people(measure.read_mistakes(ROOT / "mistakes" / "real.tsv"))
        self.assertTrue(seen and aside)
        self.assertFalse({row[0] + row[1][0] for row in seen} & {row[0] + row[1][0] for row in aside})
        self.assertTrue(all(row[2] <= measure.KEPT_ASIDE for row in aside))


class Scores(unittest.TestCase):
    def test_answers(self):
        self.assertEqual(measure.parse("& اخر 2 1: آخر, أخر"), ["آخر", "أخر"])
        self.assertEqual(measure.parse("# اخر 1"), [])
        self.assertIsNone(measure.parse("*"))

    def test_counts(self):
        rows = [("ا", ["أ", "إ"], set()), ("ب", ["ت"], set()), ("ج", ["ح"], set())]
        found = measure.score(rows, [["إ"], ["ث", "ت"], None])
        self.assertEqual(list(found.values()), [3, 2, 1, 2, 2])

    def test_small_dictionary(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder) / "ar"
            Path(f"{base}.aff").write_text("SET UTF-8\nMAP 1\nMAP ةه\n", encoding="utf-8")
            Path(f"{base}.dic").write_text("2\nمدرسة\nكتاب\n", encoding="utf-8")
            self.assertEqual(measure.suggest(base, ["مدرسه", "كتاب"], 2), [["مدرسة"], None])
            text = [{"word": "كتاب", "times": "3"}, {"word": "قلم", "times": "1"}]
            self.assertEqual(measure.score_text(base, text)["marked"], 1)


if __name__ == "__main__":
    unittest.main()
