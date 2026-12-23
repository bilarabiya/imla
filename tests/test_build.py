import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build
import measure

ROOT = Path(build.HERE)
SOURCE = ROOT / "build" / "upstream" / "ar"


class Parts(unittest.TestCase):
    def test_spellings_people_type(self):
        self.assertIn("المدرسه", build.spellings("المدرسة"))
        self.assertIn("افريقيه", build.spellings("أفريقية"))
        self.assertIn("الى", build.spellings("إلى"))
        self.assertIn("مسالة", build.spellings("مسألة"))
        self.assertNotIn("كتاب", build.spellings("كتاب"))

    def test_every_wrong_word_has_a_reason(self):
        for row in build.table(ROOT / "words" / "wrong.tsv"):
            self.assertTrue(row["reason"])
            self.assertNotEqual(row["typed"], row["meant"])

    def test_every_root_is_a_joining_noun(self):
        for root in build.read_roots():
            self.assertIsNotNone(build.JOINING.match(root), root)


class Dictionary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.fetch(SOURCE.parent)
        cls.folder = tempfile.TemporaryDirectory()
        cls.first = Path(cls.folder.name) / "one" / "ar"
        cls.found, cls.refused, cls.added = build.build(cls.first, 3000)
        cls.base = cls.first.parent / "base" / "ar"
        cls.common = [row["word"] for row in build.table(ROOT / "words" / "common.tsv")]

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_same_input_gives_same_output(self):
        second = Path(self.folder.name) / "two" / "ar"
        command = [sys.executable, str(ROOT / "build.py"), "--limit", "3000", "--out", str(second)]
        for seed in ("1", "2"):
            subprocess.run(command, env={**os.environ, "PYTHONHASHSEED": seed}, check=True, capture_output=True)
            for ending in (".aff", ".dic"):
                self.assertEqual(self.first.with_suffix(ending).read_bytes(), second.with_suffix(ending).read_bytes())

    def test_wrong_words_are_marked(self):
        words = ["اكثر", "احد", "شيئ", "الشيئ", "انجليزي", "والانجليزية", "أستخدام", "الأقتصاد", "بأستخدام"]
        self.assertEqual(build.marked(self.first, words), set(words))

    def test_real_words_stay(self):
        words = ["كأن", "علية", "نشا", "سنه", "أستطاع", "أستدعاني", "أشتات", "أستار", "أنحاء", "واحد", "واهم", "مسؤول", "مسئول", "شيء", "استخدام"]
        self.assertEqual(build.marked(self.first, words), build.marked(SOURCE, words))
        self.assertEqual(build.marked(self.first, words), set())

    def test_only_refused_words_change(self):
        change = build.marked(self.first, self.common) ^ build.marked(self.base, self.common)
        self.assertLessEqual(change, set(self.refused) | self.added)

    def test_added_words_are_known(self):
        words = ["تشرشل", "وتشرشل", "السلاجقة", "للسلاجقة", "هشة", "عصائر", "سرطانات", "إنزيمات"]
        self.assertEqual(build.marked(self.first, words), set())

    def test_plural_verbs_take_a_pronoun(self):
        words = ["يعرفونه", "فسيكتبونها", "كتبوه", "لتكتبوه", "كتبتموه", "استخدموها", "يعرفونني"]
        self.assertEqual(build.marked(SOURCE, words), set(words))
        self.assertEqual(build.marked(self.first, words), set())
        broken = ["كتبواه", "يكتبواها", "كتبتمه"]
        self.assertEqual(build.marked(self.first, broken), set(broken))

    def test_repair_only_accepts_more(self):
        self.assertEqual(build.marked(self.base, self.common) - build.marked(SOURCE, self.common), set())

    def test_hamza_stored_apart(self):
        words = ["الا\u0655سلام", "مسو\u0654ول", "ا\u0654كثر", "القرا\u0653ن", "\ufedb\ufe98\ufe8e\ufe8f", "ڤيديو"]
        self.assertEqual([len(answer or []) for answer in measure.suggest(self.first, words, 1)], [0] * len(words))

    def test_common_typing_mistakes_stay_marked(self):
        words = ["نانت", "دعى", "لايزال", "الى", "مبارة", "الاعب"]
        self.assertEqual(build.marked(self.first, words), set(words))

    def test_right_word_first(self):
        pairs = {"المدرسه": "المدرسة", "الى": "إلى", "شيئ": "شيء", "أستخدام": "استخدام", "الان": "الآن", "هاذا": "هذا", "ولاكن": "ولكن", "ذالك": "ذلك", "انشاءالله": "إن شاء الله", "جدااا": "جدا", "کتاب": "كتاب", "لايزال": "لا يزال"}
        answers = measure.suggest(self.first, list(pairs), 2)
        self.assertEqual([answer[0] for answer in answers], list(pairs.values()))


if __name__ == "__main__":
    unittest.main()
