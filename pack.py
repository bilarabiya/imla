#!/usr/bin/env python3
import argparse
import json
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCALES = ["ar"] + [f"ar-{country}" for country in "AE BH DJ DZ EG ER IL IN IQ JO KM KW LB LY MA MR OM PS QA SA SD SO SY TD TN YE".split()]
MOMENT = (2026, 1, 1, 0, 0, 0)
NAME = "إملاء"
ENGLISH = "Imla, Arabic spelling"

DICTIONARIES = """<?xml version="1.0" encoding="UTF-8"?>
<oor:component-data xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" oor:name="Linguistic" oor:package="org.openoffice.Office">
  <node oor:name="ServiceManager">
    <node oor:name="Dictionaries">
      <node oor:name="HunSpellDic_ar_imla" oor:op="fuse">
        <prop oor:name="Locations" oor:type="oor:string-list"><value>%origin%/ar.aff %origin%/ar.dic</value></prop>
        <prop oor:name="Format" oor:type="xs:string"><value>DICT_SPELL</value></prop>
        <prop oor:name="Locales" oor:type="oor:string-list"><value>{locales}</value></prop>
      </node>
    </node>
  </node>
</oor:component-data>
"""

DESCRIPTION = """<?xml version="1.0" encoding="UTF-8"?>
<description xmlns="http://openoffice.org/extensions/description/2006" xmlns:d="http://openoffice.org/extensions/description/2006" xmlns:xlink="http://www.w3.org/1999/xlink">
  <version value="{version}"/>
  <identifier value="io.github.bilarabiya.imla"/>
  <display-name><name lang="en">{english}</name><name lang="ar">{name}</name></display-name>
  <publisher><name xlink:href="https://bilarabiya.github.io" lang="en">Bilarabiya</name><name xlink:href="https://bilarabiya.github.io" lang="ar">بالعربية</name></publisher>
  <platform value="all"/>
</description>
"""

MANIFEST = """<?xml version="1.0" encoding="UTF-8"?>
<manifest:manifest xmlns:manifest="http://openoffice.org/2001/manifest">
  <manifest:file-entry manifest:media-type="application/vnd.sun.star.configuration-data" manifest:full-path="dictionaries.xcu"/>
</manifest:manifest>
"""


def write(target, files):
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as package:
        for name, content in sorted(files.items()):
            entry = zipfile.ZipInfo(name, MOMENT)
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o644 << 16
            package.writestr(entry, content)
    return target


def pack(dictionary, target, version):
    rules = dictionary.with_suffix(".aff").read_bytes()
    words = dictionary.with_suffix(".dic").read_bytes()
    licences = {"COPYING": (HERE / "COPYING").read_bytes()}
    licences.update((f"LICENSES/{path.name}", path.read_bytes()) for path in (HERE / "LICENSES").glob("*.txt"))
    plain = {"ar.aff": rules, "ar.dic": words, **licences}
    office = {
        "ar.aff": rules,
        "ar.dic": words,
        **licences,
        "dictionaries.xcu": DICTIONARIES.format(locales=" ".join(LOCALES)),
        "description.xml": DESCRIPTION.format(version=version, english=ENGLISH, name=NAME),
        "META-INF/manifest.xml": MANIFEST,
    }
    mozilla = {
        "dictionaries/ar.aff": rules,
        "dictionaries/ar.dic": words,
        **licences,
        "manifest.json": json.dumps({
            "manifest_version": 2,
            "name": f"{NAME} ({ENGLISH})",
            "version": version,
            "browser_specific_settings": {"gecko": {"id": "imla@bilarabiya.github.io"}},
            "dictionaries": {"ar": "dictionaries/ar.dic"},
        }, ensure_ascii=False, indent=2),
    }
    packages = {"oxt": office, "xpi": mozilla, "zip": plain}
    return [write(target / f"imla-{version}.{kind}", files) for kind, files in packages.items()]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dictionary", default=str(HERE / "build" / "dictionary" / "ar"))
    parser.add_argument("--out", default=str(HERE / "build" / "packages"))
    options = parser.parse_args()
    version = (HERE / "VERSION").read_text(encoding="utf-8").strip()
    for path in pack(Path(options.dictionary), Path(options.out), version):
        print(path)


if __name__ == "__main__":
    main()
