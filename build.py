#!/usr/bin/env python3
import argparse
import csv
import hashlib
import re
import subprocess
import unicodedata
import urllib.request
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREFIXES = ["", "و", "ف", "ب", "ل", "ك", "وب", "ول", "وك", "فب", "فل", "ال", "وال", "فال", "بال", "كال", "وبال", "وكال", "لل", "ولل", "فلل"]
JOINING = re.compile("^([وف]?[بلك]?(?:ال|ل)?)ا(ست[^اىي]{2}ا[^ا]|[^سا]ت[^اىي]ا[^ا]|ن[^اتىي]{2}ا[^ا]|[صضط]ط[^اىي]ا[^ا]|زد[^اىي]ا[^ا])(.*)$")
HAMZA = {"أ": "ا", "إ": "ا", "آ": "ا", "ؤ": "و", "ئ": "ي"}
ENDS = {"ة": "ه", "ه": "ة", "ى": "ي", "ي": "ى"}
ATTACHED = ["", "و", "ف", "ب", "ل", "ك", "وب", "ول", "وك"]
DEFINITE = ["ال", "وال", "فال", "بال", "كال", "وبال", "لل", "ولل"]
REFUSED = "ZZ"
PRONOUNS = {"Hj": ["ني"], "Hk": ["نا"], "Hl": ["ك"], "Hn": ["كما"], "Ho": ["كم"], "Hp": ["كن"], "Hq": ["ه", "ها", "هما", "هم", "هن"]}
JOINTS = [("ا", "", "وا"), ("0", "", "ن"), ("0", "و", "تم")]
LETTERS = {"ا\u0653": "آ", "ا\u0654": "أ", "ا\u0655": "إ", "و\u0654": "ؤ", "ي\u0654": "ئ", "ى\u0654": "ئ", "ڤ": "ف", "پ": "ب"}
HIDDEN = "\u061c\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\ufeff"
SHAPES = {chr(code): unicodedata.normalize("NFKC", chr(code)) for code in range(0xFE80, 0xFEF5)}
REPEATED = [(letter * size, letter) for size in range(6, 2, -1) for letter in "اويهةرلمن"]


def table(path):
    with open(path, encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE))


def fetch(folder):
    facts = [line.split() for line in (HERE / "upstream.txt").read_text(encoding="utf-8").splitlines()]
    source = next(line[1] for line in facts if line[0] == "source")
    commit = next(line[1] for line in facts if line[0] == "commit")
    raw = source.replace("https://github.com/", "https://raw.githubusercontent.com/")
    folder.mkdir(parents=True, exist_ok=True)
    for _, path, digest in (line for line in facts if line[0] == "file"):
        target = folder / Path(path).name
        if not target.exists():
            with urllib.request.urlopen(f"{raw}/{commit}/{path}", timeout=60) as answer:
                target.write_bytes(answer.read())
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{target} is not the expected file")


def repair(source, target):
    rules = source.with_suffix(".aff").read_text(encoding="utf-8")
    groups = []
    for flag, pronouns in PRONOUNS.items():
        if re.search(rf"^SFX {flag} ", rules, re.M):
            raise SystemExit(f"the rule {flag} is already there")
        lines = [f"SFX {flag} {cut} {link}{pronoun} {end}\n" for pronoun in pronouns for cut, link, end in JOINTS]
        groups.append(f"\nSFX {flag} Y {len(lines)}\n" + "".join(lines))
    count = int(re.search(r"^ICONV (\d+)$", rules, re.M)[1])
    letters = LETTERS | SHAPES
    pairs = "".join(f"ICONV {typed} {letter}\n" for typed, letter in letters.items())
    rules = re.sub(r"^ICONV \d+\n", f"ICONV {count + len(letters)}\n{pairs}", rules, count=1, flags=re.M)
    rules = re.sub(r"^(IGNORE \S+)", lambda line: line[1] + HIDDEN, rules, count=1, flags=re.M)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.with_suffix(".aff").write_text(rules.rstrip("\n") + "\n" + "".join(groups), encoding="utf-8")
    target.with_suffix(".dic").write_bytes(source.with_suffix(".dic").read_bytes())


def read_roots():
    return set((HERE / "words" / "joining.txt").read_text(encoding="utf-8").split())


def marked(dictionary, words):
    words = list(words)
    result = subprocess.run(["hunspell", "-i", "utf-8", "-d", str(dictionary), "-l"], input="\n".join(words) + "\n", capture_output=True, text=True, encoding="utf-8", check=True)
    return set(result.stdout.split())


def spellings(word):
    forms = {word}
    first = re.match("^([وف]?[بلك]?(?:ال|ل)?)([اأإآ])(.+)$", word)
    if first:
        forms |= {first[1] + letter + first[3] for letter in "اأإ"}
    for form in list(forms):
        inner = "".join(HAMZA.get(letter, letter) for letter in form)
        forms.add(inner)
        if first:
            forms.add(form[:len(first[1]) + 1] + inner[len(first[1]) + 1:])
    for form in list(forms):
        if form[-1] in ENDS:
            forms.add(form[:-1] + ENDS[form[-1]])
    return sorted(forms - {word})


def additions(dictionary, rows):
    forms = set()
    for row in rows:
        word = row["word"]
        if word.startswith("ال"):
            forms |= {prefix + word[2:] for prefix in DEFINITE}
            continue
        forms |= {prefix + word for prefix in ATTACHED}
        if row["with the"] == "yes":
            forms |= {prefix + word for prefix in DEFINITE}
    return marked(dictionary, sorted(forms)) & forms


def suggestions(dictionary, common, limit, refused, added=frozenset()):
    unknown = marked(dictionary, common) - added
    good = [word for word in common if word not in unknown and word not in refused and len(word) > 1][:limit]
    best = {}
    for word in good:
        for form in spellings(word):
            best.setdefault(form, word)
    wrong = marked(dictionary, best) - added
    found = {form: word for form, word in best.items() if form in wrong or form in refused}
    found.update(refused)
    return found


def known(dictionary, rows, refused):
    pairs = {prefix + row["typed"]: prefix + row["meant"] for row, prefix in product(rows, ["", "و", "ف"])}
    wrong = marked(dictionary, [*pairs, *(part for word in pairs.values() for part in word.split())])
    return {
        form: word.replace(" ", "_")
        for form, word in pairs.items()
        if form in wrong and form not in refused and not wrong.intersection(word.split())
    }


def refusals(dictionary, common, rows, roots, exact):
    wanted = {row["typed"]: row["meant"] for row in exact}
    for row, prefix in product(rows, PREFIXES):
        wanted.setdefault(prefix + row["typed"], prefix + row["meant"])
    unknown = marked(dictionary, common)
    for word in common:
        parts = JOINING.match(word)
        if parts and "ا" + parts[2] in roots and word not in unknown:
            for letter in "أإ":
                wanted.setdefault(parts[1] + letter + parts[2] + parts[3], word)
    accepted = set(wanted) - marked(dictionary, wanted)
    right = set(wanted.values()) - marked(dictionary, set(wanted.values()))
    return {form: word for form, word in wanted.items() if form in accepted and word in right}


def write_dictionary(source, target, replacements, refused, added):
    rules = source.with_suffix(".aff").read_text(encoding="utf-8")
    count = int(re.search(r"^AF (\d+)$", rules, re.M)[1])
    if re.search(rf"\b{REFUSED}\b", rules):
        raise SystemExit(f"the flag {REFUSED} is already used")
    last = [match for match in re.finditer(r"^AF .*\n", rules, re.M)][-1].end()
    rules = rules[:last] + f"AF {REFUSED}\n" + rules[last:]
    rules = re.sub(r"^AF \d+$", f"AF {count + 1}", rules, count=1, flags=re.M)
    old = re.findall(r"^REP[ \t]+(\S+)[ \t]+(\S+)[ \t]*$", rules, re.M)
    rules = re.sub(r"^REP\b.*\n", "", rules, flags=re.M)
    general = REPEATED + [("ک", "ك"), ("ی", "ي"), ("^ا", "أ"), ("^ا", "إ"), ("^الا", "الأ"), ("^الا", "الإ"), ("^وا", "وأ"), ("ه$", "ة")]
    lines = [(f"^{form}$", word) for form, word in replacements.items()] + general + old
    place = rules.index("MAP ")
    block = f"FORBIDDENWORD {REFUSED}\nREP {len(lines)}\n" + "".join(f"REP {a} {b}\n" for a, b in lines) + "\n"
    target.with_suffix(".aff").write_text(rules[:place] + block + rules[place:], encoding="utf-8")
    entries = source.with_suffix(".dic").read_text(encoding="utf-8").split("\n", 1)
    total = int(entries[0].split()[0]) + len(refused) + len(added)
    added = "".join(f"{form}/{count + 1}\n" for form in sorted(refused)) + "".join(f"{form}\n" for form in sorted(added))
    target.with_suffix(".dic").write_text(f"{total}\n{added}{entries[1]}", encoding="utf-8")


def build(target, limit):
    folder = HERE / "build" / "upstream"
    fetch(folder)
    source = target.parent / "base" / "ar"
    repair(folder / "ar", source)
    common = [row["word"] for row in table(HERE / "words" / "common.tsv")]
    wrong = table(HERE / "words" / "wrong.tsv")
    refused = refusals(source, common, wrong, read_roots(), table(HERE / "words" / "doubtful.tsv"))
    added = additions(source, table(HERE / "words" / "added.tsv")) - set(refused)
    found = suggestions(source, common, limit, refused, added)
    found.update(known(source, wrong, refused))
    target.parent.mkdir(parents=True, exist_ok=True)
    write_dictionary(source, target, found, refused, added)
    return found, refused, added


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(HERE / "build" / "dictionary" / "ar"))
    parser.add_argument("--limit", type=int, default=30000, help="how many common words the suggestions are made from")
    options = parser.parse_args()
    found, refused, added = build(Path(options.out), options.limit)
    print(f"{len(found)} suggestions, {len(refused)} refused forms, {len(added)} added forms")


if __name__ == "__main__":
    main()
