import json
import sys
import tempfile
import unittest
import xml.dom.minidom
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pack
import vim


class Packages(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.base = Path(self.folder.name) / "ar"
        self.base.with_suffix(".aff").write_text("SET UTF-8\n", encoding="utf-8")
        self.base.with_suffix(".dic").write_text("1\nكتاب\n", encoding="utf-8")
        self.office, self.mozilla, self.plain = pack.pack(self.base, Path(self.folder.name) / "one", "1.2.3")

    def tearDown(self):
        self.folder.cleanup()

    def test_files_are_complete(self):
        with zipfile.ZipFile(self.office) as package:
            self.assertEqual(package.read("ar.dic"), self.base.with_suffix(".dic").read_bytes())
            self.assertIn("COPYING", package.namelist())
            for name in ("dictionaries.xcu", "description.xml", "META-INF/manifest.xml"):
                xml.dom.minidom.parseString(package.read(name))
        with zipfile.ZipFile(self.mozilla) as package:
            manifest = json.loads(package.read("manifest.json"))
            self.assertEqual(manifest["version"], "1.2.3")
            self.assertIn(manifest["dictionaries"]["ar"], package.namelist())
            self.assertIn("dictionaries/ar.aff", package.namelist())

    def test_the_office_leaves_the_dictionary_of_the_system(self):
        with zipfile.ZipFile(self.office) as package:
            tree = xml.dom.minidom.parseString(package.read("dictionaries.xcu"))
        values = {prop.getAttribute("oor:name"): prop.getElementsByTagName("value")[0].firstChild.data.split() for prop in tree.getElementsByTagName("prop")}
        system = {"ar"} | {f"ar-{country}" for country in "AE BH DJ DZ EG ER IL IN IQ JO KM KW LB LY MA MR OM PS QA SA SD SO SY TD TN YE".split()}
        self.assertEqual(set(values["Locales"]), system)

    def test_every_package_has_its_licences(self):
        for path in (self.office, self.mozilla, self.plain):
            with zipfile.ZipFile(path) as package:
                for name in ("COPYING", "LICENSES/GPL-2.0.txt", "LICENSES/LGPL-2.1.txt", "LICENSES/MPL-1.1.txt"):
                    self.assertTrue(package.read(name))

    def test_same_input_gives_same_files(self):
        again = pack.pack(self.base, Path(self.folder.name) / "two", "1.2.3")
        self.assertEqual([path.read_bytes() for path in again], [path.read_bytes() for path in (self.office, self.mozilla, self.plain)])


class Vim(unittest.TestCase):
    def test_parts_are_removed(self):
        self.assertEqual(list(vim.without(["والكتاب"], ["و"], True)), ["الكتاب"])
        self.assertEqual(list(vim.without(["كتابها"], ["ها"], False)), ["كتاب"])
        self.assertEqual(list(vim.without(["ولد"], ["و"], True)), [])


if __name__ == "__main__":
    unittest.main()
