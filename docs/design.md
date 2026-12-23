# Imla (إملاء): a better free Arabic spelling dictionary

Status: approved on 2026-12-23.

## Why

Free programs already check Arabic spelling with one dictionary, Ayaspell. It knows the language well, but its last release is from 2014, its source has not changed since 2020, and it often suggests words that do not exist. A new checker would reach few people. A better dictionary can reach everyone who uses LibreOffice and the other programs that read the same files.

## What we measured

With hunspell 1.7.6 and Ayaspell 3.5:

1. It accepts about 97% of the running words in 40 featured Wikipedia articles. Most of the words it marks are names, such as تشرشل and السلاجقة.
2. Of 1,014 different pairs from a set of real mistakes, it marks 703. The right word is first in 58% of those, and in the list in 88%.
3. It accepts some mistakes: شيئ, انجليزي, اكثر, افضل.
4. About 26,000 entries of "written this way, meant that way", made from common words, raise 58% to 70%. They mark no more words in the same articles, and the start takes the same time.
5. Ordering by word frequency in a separate program gives 77%. That is the most we have seen, so it is the mark to compare with.

These numbers will change a little when the set is cleaned. We have seen that some of its corrections are wrong, such as الابتزاز changed to الإبتزاز.

## What people get

1. The two dictionary files, `ar.aff` and `ar.dic`, for programs that read the hunspell format.
2. An extension for LibreOffice, and one for Firefox and Thunderbird if their current versions accept it.
3. A file made for Vim and Neovim, which use a format of their own.
4. Nothing to learn and no new key. The red line appears where it should, and the first suggestion is usually the right one.

## Where it works

Tried on 2026-12-23 with the trial dictionary and empty profiles:

1. Firefox reads the files as they are. It marks المدرسه and suggests المدرسة first.
2. Emacs, through hunspell, does the same.
3. Vim and Neovim convert the files, but the result marks المكتبة, which is correct. They lose some of the letters attached before a word. They need a word list written out in full, so this is separate work.

Not tried yet: LibreOffice, Thunderbird, GTK programs (through enchant), KDE programs (through sonnet) and Chromium. No program is named in the readme before it is tried.

## What changes in the dictionary

1. Suggestions: the entries above, made by a program from a list of common words.
2. Missing words: names of people, places and states, and modern words. Each comes from a list of candidates that the dictionary marks and well edited text uses often, and a person reads each one before it is added.
3. Wrong words: forms that are only ever a mistake are refused, such as شيئ. A rare but real word is never removed because it looks like a mistake. Where both are possible the word stays accepted.
   One strict reading we set aside: a question can begin with a hamza that replaces the joining alef, so أجتماع could mean "is it a meeting?". We found no such use, and refuse the form.
   Decided on 2026-12-23: اكثر, واكثر, افضل, اكبر, احد, اصبح, اشهر and اهم are refused. They can be read as rare verbs, but in the counted articles the form with a hamza is at least 200 times more common. Only these eight forms are refused, because واحد and واهم are real words.
4. Spellings that differ between countries, such as مسؤول and مسئول, are both accepted. The dictionary does not take a side.

## How the project is built

1. `upstream.txt`: the exact version of Ayaspell we start from, with its checksum. We do not copy its files by hand.
2. `words/added.tsv`, `words/wrong.tsv`, `words/doubtful.tsv`, `words/joining.txt`: small files a person can read and correct, with a source for each line.
3. `words/common.tsv`: how often each common word appears, counted from one Wikipedia dump file.
4. `build.py`: takes the files above, and writes the dictionary and the files for each program. The same input always gives the same output.
5. `measure.py` and `tests`: the numbers in this file, for any dictionary, so anyone can check theirs.

Python only, with hunspell for measuring.

## The test

1. Real mistakes: the set "Manual Arabic spelling-errors correction for collected documents" (LINDAT, 29 people), cleaned by hand. Lines whose correction is wrong are listed with the reason and left out.
2. Common mistakes: Wikipedia's own list, with doubled forms of the same word counted once.
3. Correct text: featured articles that the word counts did not come from.
4. Four numbers: mistakes marked, right word first, right word in the first three, and correct words marked by error. No single score.
5. A change that raises one number and marks more correct words is not accepted by itself. A person decides.

We improved the suggestions while looking at the first set, so before the first release we test on mistakes we have not seen: a third of the people in the set, kept aside from now on.

## Licenses

1. Ayaspell is under GPL 2 or later, LGPL 2.1 or later, or MPL 1.1 or later. Our dictionary keeps all three and names its authors, Mohamed Kebdani and Taha Zerrouki, first.
2. The two test sets are CC BY-SA. They stay in their own folder with their own license and never enter the dictionary files.
3. Word counts are numbers taken from Wikipedia. We name the source.

## With the Ayaspell project

Our name is different, so nobody confuses the two. The change files are made so that Ayaspell can take them as they are. Offering them is the user's decision, and nothing is sent without asking.

## Order of work

1. Clean the test sets and write `measure.py`.
2. `build.py` with the suggestions.
3. Wrong words, then missing names and words.
4. Try it inside each program in "Where it works", in a separate folder with an empty profile.
5. The file for Vim and Neovim.
6. Readme in Arabic, then review.

## Not in this version

Mistakes that depend on the sentence, such as إن and أن, grammar, dialects, and a program of our own. The reference topic «الإملاء» comes after the dictionary, because the test will show which rules people break most.
