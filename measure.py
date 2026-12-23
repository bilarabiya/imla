#!/usr/bin/env python3
import argparse
import csv
import json
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEPT_ASIDE = {3, 6, 9, 12, 15, 18, 21, 24, 27}


def read_table(path):
    with open(path, encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source, delimiter="\t", quoting=csv.QUOTE_NONE))


def read_mistakes(path):
    rows = []
    for row in read_table(path):
        people = {int(number) for number in (row.get("people") or "").split(",") if number}
        rows.append((row["typed"], row["meant"].split("/"), people))
    return rows


def split_people(rows):
    seen = [row for row in rows if row[2] - KEPT_ASIDE]
    aside = [row for row in rows if row[2] and not row[2] - KEPT_ASIDE]
    return seen, aside


def run(dictionary, mode, lines):
    command = ["hunspell", "-i", "utf-8", "-d", str(dictionary), mode]
    result = subprocess.run(command, input="\n".join(lines) + "\n", capture_output=True, text=True, encoding="utf-8")
    if result.returncode or "Can't open" in result.stderr:
        raise SystemExit(result.stderr.strip() or "hunspell failed")
    return result.stdout


def parse(line):
    if line[0] == "&":
        return [word.strip() for word in line.split(":", 1)[1].split(",")]
    if line[0] == "#":
        return []
    return None


def suggest(dictionary, words, workers):
    if not words:
        return []
    parts = [words[start::workers] for start in range(min(workers, len(words)))]

    def ask(part):
        output = run(dictionary, "-a", ["^" + word for word in part])
        answers = [parse(line) for line in output.split("\n")[1:] if line]
        if len(answers) != len(part):
            raise SystemExit("hunspell gave a different number of answers than words")
        return answers

    answers = [None] * len(words)
    with ThreadPoolExecutor(len(parts)) as pool:
        for start, part in enumerate(pool.map(ask, parts)):
            answers[start::len(parts)] = part
    return answers


def score(rows, answers):
    marked = [(row, answer) for row, answer in zip(rows, answers) if answer is not None]
    return {
        "mistakes": len(rows),
        "marked": len(marked),
        "first": sum(bool(set(row[1]) & set(answer[:1])) for row, answer in marked),
        "first three": sum(bool(set(row[1]) & set(answer[:3])) for row, answer in marked),
        "listed": sum(bool(set(row[1]) & set(answer)) for row, answer in marked),
    }


def score_text(dictionary, table):
    times = {row["word"]: int(row["times"]) for row in table}
    marked = set(run(dictionary, "-l", list(times)).split()) & set(times)
    return {
        "words": sum(times.values()),
        "marked": sum(times[word] for word in marked),
        "different words": len(times),
        "different marked": len(marked),
    }


def measure(dictionary, aside=False, workers=None):
    workers = workers or min(8, os.cpu_count() or 1)
    seen, kept = split_people(read_mistakes(HERE / "mistakes" / "real.tsv"))
    sets = {"real": seen, "common": read_mistakes(HERE / "mistakes" / "common.tsv")}
    if aside:
        sets["kept aside"] = kept
    rows = [row for group in sets.values() for row in group]
    answers = suggest(dictionary, [row[0] for row in rows], workers)
    result, start = {}, 0
    for name, group in sets.items():
        result[name] = score(group, answers[start:start + len(group)])
        start += len(group)
    result["correct text"] = score_text(dictionary, read_table(HERE / "correct" / "words.tsv"))
    return result


def percent(part, whole):
    return f"{100 * part / whole:.1f}%" if whole else "none"


def show(result):
    for name, found in result.items():
        print(name)
        if name == "correct text":
            print(f"  words marked: {percent(found['marked'], found['words'])}")
            print(f"  different words marked: {percent(found['different marked'], found['different words'])}")
            continue
        print(f"  mistakes marked: {found['marked']} of {found['mistakes']}, {percent(found['marked'], found['mistakes'])}")
        for key in ("first", "first three", "listed"):
            print(f"  right word {key}: {percent(found[key], found['marked'])}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dictionary", help="path of the dictionary without .aff or .dic")
    parser.add_argument("--aside", action="store_true", help="also use the people kept aside for the final test")
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args()
    path = Path(options.dictionary).resolve()
    for ending in (".aff", ".dic"):
        if not Path(str(path) + ending).is_file():
            parser.error(f"{path}{ending} was not found")
    result = measure(path, options.aside)
    if options.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        show(result)


if __name__ == "__main__":
    main()
