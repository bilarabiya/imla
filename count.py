#!/usr/bin/env python3
import argparse
import csv
import hashlib
import os
import re
import subprocess
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from html import unescape
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORD = re.compile("[\u0621-\u063a\u0640-\u0652\u0670\u0671]+")
MARKS = re.compile("[\u0640\u064b-\u0652\u0670]")
REFERENCE = re.compile(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->|<(math|pre|code|syntaxhighlight|gallery|timeline)\b.*?</\1>", re.S)
TAG = re.compile(r"<[^>]+>")
TEMPLATE = re.compile(r"\{\{[^{}]*\}\}|\{\|[^{}]*\|\}", re.S)
FILE = re.compile(r"\[\[[^\[\]|]*:[^\[\]]*(?:\[\[[^\[\]]*\]\][^\[\]]*)*\]\]")
LINK = re.compile(r"\[\[[^\]|]*\|([^\]]*)\]\]")
WEB = re.compile(r"\[?https?://\S+")


def plain(text):
    text = TAG.sub(" ", REFERENCE.sub(" ", text))
    for _ in range(8):
        shorter = TEMPLATE.sub(" ", text)
        if shorter == text:
            break
        text = shorter
    return WEB.sub(" ", LINK.sub(r"\1", FILE.sub(" ", text)))


def words(text):
    for found in WORD.findall(text):
        word = MARKS.sub("", found).replace("\u0671", "\u0627")
        if len(word) > 1:
            yield word


def count(pages, left_out):
    times, articles, used = Counter(), Counter(), 0
    for page in pages:
        title = unescape(re.search(r"<title>(.*?)</title>", page).group(1))
        body = re.search(r"<text[^>]*>(.*?)</text>", page, re.S)
        if "<ns>0</ns>" not in page or "<redirect " in page or title in left_out or not body:
            continue
        found = Counter(words(plain(unescape(body.group(1)))))
        times += found
        articles.update(found.keys())
        used += 1
    return times, articles, used


def pages(source, size=400):
    group, lines = [], None
    for line in source:
        if line == "  <page>\n":
            lines = []
        elif line == "  </page>\n":
            group.append("".join(lines))
            lines = None
            if len(group) == size:
                yield group
                group = []
        elif lines is not None:
            lines.append(line)
    if group:
        yield group


def count_dump(path, left_out, workers):
    times, articles, used = Counter(), Counter(), 0
    unpack = subprocess.Popen(["bzip2", "-dc", str(path)], stdout=subprocess.PIPE, text=True, encoding="utf-8")
    with ProcessPoolExecutor(workers) as pool:
        waiting = set()

        def collect(done):
            nonlocal used
            for job in done:
                one, two, number = job.result()
                times.update(one)
                articles.update(two)
                used += number

        for group in pages(unpack.stdout):
            waiting.add(pool.submit(count, group, left_out))
            if len(waiting) > workers * 2:
                done, waiting = wait(waiting, return_when=FIRST_COMPLETED)
                collect(done)
        collect(wait(waiting).done)
    if unpack.wait():
        raise SystemExit("the dump could not be unpacked")
    return times, articles, used


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dump")
    parser.add_argument("--least", type=int, default=5, help="fewest articles a word must appear in")
    options = parser.parse_args()
    with open(HERE / "correct" / "articles.tsv", encoding="utf-8", newline="") as source:
        left_out = {row["title"] for row in csv.DictReader(source, delimiter="\t")}
    times, articles, used = count_dump(options.dump, left_out, min(6, os.cpu_count() or 1))
    kept = sorted((word for word in times if articles[word] >= options.least), key=lambda word: (-articles[word], word))
    with open(HERE / "words" / "common.tsv", "w", encoding="utf-8") as output:
        output.write("word\ttimes\tarticles\n")
        output.writelines(f"{word}\t{times[word]}\t{articles[word]}\n" for word in kept)
    digest = hashlib.sha1(Path(options.dump).read_bytes()).hexdigest()
    print(f"{used} articles, {sum(times.values())} words, {len(times)} different, {len(kept)} kept, sha1 {digest}")


if __name__ == "__main__":
    main()
