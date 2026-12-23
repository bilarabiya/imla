# Sources

1. `common.tsv` holds word counts made by `count.py` from one file of the Arabic Wikipedia dump of 2026-12-01, `arwiki-20261201-pages-articles1.xml-p1p340838.bz2` (sha1 `58cf1fc553683358101f3a2474bb94e06d269d13`): 53,578 articles and 36,298,516 words. The 40 articles used for measuring are left out. A word is kept when it appears in at least five articles.
2. `wrong.tsv` holds forms the dictionary accepted by error, each with its reason. The letters attached before a word are added by `build.py`.
3. `joining.txt` holds nouns that begin with a joining alef, read one by one. Writing them with a hamza, as in أستخدام or الإقتصاد, is refused. Roots that can also be a verb with an object, as in أستدعاني, are not in it.
