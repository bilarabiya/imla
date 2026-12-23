#!/usr/bin/env python3
import argparse
import os
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import build

HERE = Path(__file__).resolve().parent
JOINED = ["و", "ف"]
BEFORE = ["بال", "كال", "ال", "لل", "ب", "ل", "ك", "س"]
SWAPS = [("ا", "أ"), ("ا", "إ"), ("ا", "آ"), ("أ", "ا"), ("إ", "ا"), ("أ", "إ"), ("إ", "أ"), ("ه", "ة"), ("ة", "ه"), ("ى", "ي"), ("ي", "ى")]
AFTER = ["ونها", "ونه", "ونهم", "وها", "وه", "وهم", "وني", "هما", "تها", "ته", "تهم", "ها", "هم", "هن", "نا", "كم", "ات", "ان", "ين", "ون", "وا", "ية", "ه", "ي", "ك", "ة", "ا", "ت"]


def accepted(dictionary, words, workers):
    words = sorted(words)
    size = max(1, min(200000, len(words) // workers + 1))
    parts = [words[start:start + size] for start in range(0, len(words), size)]
    with ThreadPoolExecutor(workers) as pool:
        for part, wrong in zip(parts, pool.map(lambda part: build.marked(dictionary, part), parts)):
            yield from (word for word in part if word not in wrong)


def without(words, parts, front):
    for word in words:
        for part in parts:
            if len(word) - len(part) > 2 and (word.startswith(part) if front else word.endswith(part)):
                yield word[len(part):] if front else word[:-len(part)]


def grow(dictionary, common, workers):
    known = set(accepted(dictionary, common, workers))
    cores = known | set(without(known, JOINED, True))
    cores |= set(without(cores, BEFORE, True))
    stems = cores | set(without(cores, AFTER, False))
    candidates = set(cores)
    candidates.update(part + word for part in BEFORE for word in cores)
    candidates.update(stem + part for part in AFTER for stem in stems)
    return known | set(accepted(dictionary, candidates, workers))


def compile_words(words, common, target, swaps):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        source = Path(folder) / "ar"
        with open(f"{source}.dic", "w", encoding="utf-8") as output:
            output.write(f"{len(words)}\n")
            output.writelines(f"{word}/J\n" for word in sorted(words))
        rules = ["SET UTF-8", "PFX J Y 2", "PFX J 0 و .", "PFX J 0 ف .", "MAP 4", "MAP اأإآ", "MAP هة", "MAP ىي", "MAP ءئؤ"]
        rules += [f"REP {len(swaps)}"] + [f"REP {typed} {meant}" for typed, meant in swaps]
        rules += [f"COMMON {' '.join(common[start:start + 20])}" for start in range(0, len(common), 20)]
        Path(f"{source}.aff").write_text("\n".join(rules) + "\n", encoding="utf-8")
        subprocess.run(["vim", "-u", "NONE", "-i", "NONE", "-es", "-c", "set encoding=utf-8 mkspellmem=900000,3000,800", "-c", f"mkspell! {source} {source}", "-c", "qa!"], check=False, stdout=subprocess.DEVNULL)
        shutil.move(f"{source}.utf-8.spl", target)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dictionary", default=str(HERE / "build" / "dictionary" / "ar"))
    parser.add_argument("--out", default=str(HERE / "build" / "packages" / "ar.utf-8.spl"))
    options = parser.parse_args()
    common = [row["word"] for row in build.table(HERE / "words" / "common.tsv")]
    wrong = [(row["typed"], row["meant"].replace(" ", "_")) for row in build.table(HERE / "words" / "wrong.tsv")]
    words = grow(Path(options.dictionary), common, min(6, os.cpu_count() or 1))
    print(f"{len(words)} words", flush=True)
    compile_words(words, [word for word in common if word in words][:20000], Path(options.out), wrong + SWAPS)


if __name__ == "__main__":
    main()
