# Working in this repository

Notes that cost time to learn. Read them before touching the texts or the figures.

## The texts, and which question each one answers

| path                             | what it is                                                       | use it for                                                                                    |
| -------------------------------- | ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `corpus/canto_i.txt`             | printed pages 3-5                                                | the generator's default source                                                                |
| `corpus/cantos_pp3-152.txt`      | printed pages 3-152, Cantos I-XXX, from an Internet Archive scan | anything aligning Cage to Pound; it is committed because those cantos are out of US copyright |
| `reference/cantos_full_djvu.txt` | the whole Cantos, a second and worse scan                        | spans past page 152; gitignored, measurement only, pages 153+ are still in copyright          |
| `reference/cantos.txt`           | the whole Cantos, corrected                                      | what `analysis.pound()` returns; gitignored, built by `cage.build_cantos`                     |
| `reference/poem.tsv`             | Cage's poem, 231 of its 233 lines                                | his choices; gitignored, the 1982 book is in copyright                                        |

**Say whose text you mean.** Three of these are Pound and two are Cage, and the word "scan" fits both, which has caused real confusion. Pound: one hand-typed fragment and two OCR texts from different Internet Archive copies. Cage: `pdftotext` over his book, and a 400 dpi tesseract pass (`load_second_reading`) kept for corroborating a line rather than for measurement.

**Pound's whole text is available.** `cage.full_pound()` returns 139,669 words. "Past where our corpus stops" is never a reason a measurement cannot be made; it is only a reason to reach for the full text and say which text supplied the answer. Prefer `cantos_pp3-152.txt` where the span lies inside it, because it is hand-checked, and fall back to the scan otherwise.

There is no pure text of the whole Cantos here, and do not write as though there were. `canto_i.txt` is the only hand-typed text, 572 words. The other two are scans: they agree with each other on 95.9% of the words over pages 3 to 152, and the full one holds 93.4% of the words Cage took.

Its characteristic fault is reading `ri` and `in` as `m` and `n`, so `brings` arrives as `bnngs`. A standalone `m` runs 69 per 10,000 words in it against none in 28,365 clean ones, which is why the slips table drops that one token. Measure a token's rate in both texts before calling it damage; a blanket rule against short tokens also threw away Pound's `T.`

**`analysis.pound()` returns the corrected text, and rebuilds nothing.** It reads `reference/cantos.txt` if it is there and otherwise falls back to the plain, unrepaired join, quietly and with no warning. Deleting the file to force a rebuild therefore does the opposite: it drops every repair, and the only symptom is measurements getting worse. Rebuild with `cage.build_cantos(analysis.corpus_words(analysis.PP3_152))`, which writes the file and returns it.

**How the corrections are made** is in FINDINGS.md under "Correcting the scan". The short version: the djvu and the PDF are separate OCR passes over the same Internet Archive item, so a word in both readings is the book and a word in one is that reading's mistake. Everything else rests on that test. Do not add a repair that cannot answer it.

## Two PDFs, and only one of them is Cage

Cage's book is `~/Downloads/Cage_John_X_Writings_78-82.pdf`; Pound's Cantos is `~/Downloads/70eff45d7234316d9f01e2941e49b01a.pdf`, the Internet Archive item both Pound scans come from. Pound's is read at run time only as the already-extracted `reference/cantos_from_pdf.txt`; open the PDF itself to settle what a page actually prints, which is the only thing that can settle a word both readings got wrong. `pdftoppm -f N -l N -r 200 -png` renders a page, and printed page P is PDF page P + 8.

Cage's book, where the poem is PDF pages 115 to 121 and the printed pages are those minus 6: printed 109 to 115. The number at the foot of a page belongs to the lines above it, and the number at the right of a line is his reference into the Cantos, which is how to name a line when asking about it.

`~/Downloads/Cage_John_X_Writings_78-82.pdf`, which `cage.extract_from_pdf` reads with `pdftotext -layout` to keep the margin references on their line. Pound comes from plain text on both sides. Say "his book" rather than "the PDF", which reads as though Pound were in one too.

## Cage did not use a scanner

Every scan and text layer here is this project's reading of printed pages. He worked from the book by hand. Do not write a sentence that could be read as his using one.

## `bare()` compares letters only, so it cannot check a number

`bare("31⁄3rD")`, `bare("Jrd")` and `bare("3⅓rd")` are all `rd`. A word placed against Cage's is therefore matched on its letters and nothing else, and a repair that invents the wrong digits passes every test in the suite. `Jrd` was "corrected" to `1/3rd` and placed all 1040 marks; the page reads `3⅓rd`. Where a repair touches digits, punctuation or a fraction, read the page.

## The capitals are the spine, not a mystery

He is spelling EZRA then POUND down the page, in order. When a reading loses a capital, the missing letter is determined by position and `cage.restore_capitals` puts it back where exactly one word in the gap can carry it. That is why one reading of his pages is enough and a second scan was dropped.

## His poem is a text file, not a patch against a scan

`reference/poem.tsv` is the poem: one line per row, the margin reference his book prints beside it, and a `~` where the scan lost that reference so the line carries the one above. It was built once and corrected against the printed book, and nothing at run time reads the PDF. An earlier design kept the corrections keyed on the raw OCR string, which would have stopped matching the moment anything about the extraction changed, and would have failed silently.

## A forward walk needs a bound

He reads forward through one text and his choices are dense: the median step from one to the next is 6 words and the 90th percentile is 185. Take the next occurrence of a spelling at any distance and a token like the `sa` of `s.A.` matches 14,000 words ahead, dragging the cursor past everything after it. `analysis.find_forward` caps the reach; without it one token cost 206 alignments.

## Placing one of his words back in Pound

Never match a single word by spelling. `in` and `the` occur everywhere and the first match can be hundreds of words from where he was reading. Match the line's whole spine sequence as an ordered subsequence and take the shortest window, as `trace._window` does.

## Figures in the prose are tested

`test_documented_figures.py` recomputes every number quoted in `README.md` and `FINDINGS.md` and asserts the text still says it, per document. Change a measurement and the prose fails there. Generate a table cell from the measurement rather than typing the number.

## Editing a markdown file here

The global `pre-commit` hook runs a formatter over every staged `.md` and re-stages it, so tables come back re-padded. An edit script written against the unformatted text then matches nothing, changes nothing and reports nothing. Read the file first and `assert old in s` before `str.replace`. (Two edits no-op'd that way and a stale figure reached `main`.)

The same hook commits a staged `.md` whole, lifting unstaged hunks into the commit. To split one across commits, put the intended content in the working tree before each commit.

## His lines do not go in this repository

It is public and his book is in copyright. The README quotes the one verified pair and nothing else should appear, in any form: `corpus/output.png` held eight of his lines as an image from the first commit until it was untracked, which no `.gitignore` entry caught because it is a picture. Check what an artifact contains before committing it.

## Git

Never bundle a gated command with anything else in one Bash call. A `commit-msg` rejection kills the whole command, so a chained merge, push and branch delete ran against a commit that had not been made.
