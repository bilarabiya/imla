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

Tried on 2026-12-23 with empty profiles, in a system apart from the user's:

1. LibreOffice 26.8, with the extension. The document language must be Arabic, and then the red lines appear by themselves. Words with vowel marks are accepted.
2. Thunderbird 162, with its extension, and without any other copy of the dictionary.
3. Firefox. It reads the files from the system folder. The extension also works, but Firefox only keeps extensions signed by Mozilla, so ordinary people need it on Mozilla's site.
4. Kate, and the spelling library of KDE (sonnet).
5. The spelling libraries of GTK programs (enchant and gspell). No GTK program window was opened.
6. Emacs, through hunspell.
7. Vim and Neovim, with a file of their own made by `vim.py`.

On Linux, 2 to 5 need only the two files in `/usr/share/hunspell`.

Chromium was not tried: it uses its own dictionary format and its own list of languages.

### Vim and Neovim

1. The converted dictionary marked المكتبة, so `vim.py` writes the words out: about 1.5 million, each accepted by the dictionary. Vim adds و and ف itself.
2. In correct text it marks 2.2%, against 2.1% for the main dictionary.
3. Vim treats ل and an alef after it as one letter while `arabicshape` is on, and then never suggests الإنسان for الانسان. With `termbidi`, or `noarabicshape`, the right word is first in 78% of the 511 real mistakes it marks, against 49%.
4. A table of more than 32,767 replacements crashes both editors. Ours has 11.
5. Vim cannot ignore vowel marks, so it marks words that carry them.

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

### Result of the final check

Run once, on 2026-12-23, on the 297 mistakes made only by the people kept aside. These pairs were read once, to clean the set, but nothing was built or chosen from them. The right word is first in 72.5% of the mistakes marked, against 60.5% for Ayaspell 3.5, and in the first three in 82.5%, against 78.6%. It marks 211 of the mistakes, against 210. The gain is smaller than on the mistakes we worked with (78.9% against 60.4%), so 72.5% is the number we publish.

## Version 0.1.1

Made while writing the reference topic on spelling, which asks several checkers about the same words.

1. Pronouns after plural verbs. The word file of Ayaspell 3.5 uses the flags Hj to Hq, for a pronoun after وا, ون, ن and تم, but its rules file never defines them. So كتبوه, يعرفونه and استخدموها were marked. `build.py` writes the missing rules. 5,871 of the common word forms that were marked are now accepted.
2. Text stored in another way. A hamza stored as its own character, the old letter shapes, hidden characters, and ڤ and پ no longer make a correct word a mistake.
3. Known mistakes. `words/wrong.tsv` also holds pairs such as لاكن and لكن, and pairs with a missing space such as لايزال and لا يزال. Their correction comes first. A letter typed three times or more is brought back to one.

Measured again on 2026-12-23: the right word is first in 79.1% of the mistakes we work with (78.9% before), in 97.7% of the common ones (96.9%), and in 73.0% of those kept aside (72.5%). Words marked in correct text went from 2.1% to 2.0%. The mistakes kept aside have now been measured twice, so we still publish the lower number, 72%.

A word that a person adds is accepted by itself and not with و or ب before it. That is how hunspell works, and a dictionary cannot change it.

## Version 0.1.2

LibreOffice did not mark some mistakes on systems that have their own Arabic dictionary, such as Debian with `hunspell-ar`. The words and rules are the same as in 0.1.1. Only the extension changed.

LibreOffice sets the dictionary of the system aside when an extension covers the first language that dictionary names. For a file called `ar.dic` that first language is `ar`, with no country. Our extension named the countries only, so both dictionaries stayed, and a word passed when either one accepted it: شيئ and اكثر were not marked. The extension now names `ar` and every country that LibreOffice gives to such a file. Removing the extension brings the dictionary of the system back.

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
