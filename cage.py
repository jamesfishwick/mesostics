"""Check this implementation against Cage's own text.

`Writing Through the Cantos` runs to 233 lines in *X: Writings '79-'82*, and
each pair carries a margin reference to the page of *The Cantos* it was drawn
from. The count was long recorded here as 363, which came of slicing the book
from his title to the next titled section and sweeping in the piece that
follows; his own pages are 115 to 121 of the PDF and hold 243 lines of text,
of which 10 are his headnote, title and printed page numbers. Those references run from 2 to 781, so Cage wrote through the whole book
while `corpus/canto_i.txt` holds pages 3 to 5. Exactly one pair of his lines is
therefore reproducible from our corpus, and it is the pair quoted below.

The rest of his text stays out of this repository: it is a copyrighted 1982
work and committing all 233 lines would republish it. `extract_from_pdf` will
rebuild the full reference from a copy of the book for anyone who has one, and
`REFERENCE_PATH` is where it lands, outside version control.
"""

import os
import re
import subprocess
import unicodedata
import warnings

import mesostics

SPINE = "EZRAPOUND"
SEGMENTS = ("EZRA", "POUND")
_HERE = os.path.dirname(os.path.abspath(__file__))

# Two readings of his eight pages, each better at a different thing.
#
# The PDF's own text layer gets words right and loses capitals, and a capital
# is what marks the spine: one line arrives as "papEr ... braZilian ... s.A."
# with the R gone. 198 lines survive that.
#
# Rendering the pages at 400 dpi and reading them with tesseract recovers the
# capitals, 222 lines and 998 presentations, every margin reference legible
# where only 141 of 198 were before. It pays for that with word errors of its
# own, "pluto" as "piuto" and "lust" as "ust", which break an alignment
# against Pound: 205 choices unplaceable against 4.
#
# So questions about his own text are asked of the OCR reading, and questions
# that align him to Pound are asked of the text layer.
# His poem, one line per row, built once and then corrected against the
# printed book. Everything at run time reads this and nothing reads the PDF.
POEM_PATH = os.path.join(_HERE, "reference", "poem.tsv")
OCR_PATH = os.path.join(_HERE, "reference", "by_ocr.tsv")

# Lines read off the physical book, where no reading of this PDF can settle
# them: the capital fell inside Pound's Greek, or the scan turned "l'" into a
# capital P so that "l'argent" arrived as "PargeNt". His text, so the file is
# gitignored like the rest of him; the format is the raw extracted line, a
# tab, and the corrected one.
CORRECTIONS_PATH = os.path.join(_HERE, "reference", "corrections.tsv")

# The whole Cantos, for questions the committed corpus cannot reach. Pages 153
# onward are still in copyright, so they are not in this repository; this file
# sits in the gitignored reference directory and is used for measurement only.
FULL_POUND_PATH = os.path.join(_HERE, "reference", "cantos_full_djvu.txt")
REFERENCE_PATH = os.path.join(_HERE, "reference",
                              "writing_through_the_cantos.tsv")

# Verified character for character against X: Writings '79-'82, p. 109. The
# margin reference "3-4" is the page of The Cantos, which is Canto I.
CANTO_I = [
    ("3-4", "and thEn with bronZe lance heads beaRing yet Arms"),
    ("3-4", "sheeP slain Of plUto stroNg praiseD"),
]


def full_pound():
    """Pound's whole text as a word list, or None if it has not been fetched."""
    if not os.path.exists(FULL_POUND_PATH):
        return None
    with open(FULL_POUND_PATH, encoding="utf-8", errors="replace") as source:
        joined = " ".join(source.read().split())
    start = joined.lower().find("nd then went down to the ship")
    return joined[max(0, start - 2):].split() if start > 0 else None


# Pound writes Greek and Cage marks letters inside it, reading the Greek as
# Greek: the rho of ἄρχηγε presents R and the upsilon of θυγάτηρ presents U,
# not the P and Y their capitals resemble. The nine spine letters all have a
# Greek counterpart, so the mapping is total where it matters.
#
# He capitalises the Greek letter itself: ἄΡχηγε, ϑΥγάτηρ. Capital rho and
# capital upsilon are the same shapes as Latin P and Y, so the scan reads them
# as those and no reading of the page could tell the two apart. The question
# does not need answering: the letter presented is the Greek one either way,
# so both spellings are accepted and give the same mark, the same
# romanization and the same indexed syllable.
#
# Upsilon is u here rather than the y English usually gives it outside a
# diphthong, because he presents U with it and the index this feeds is his.
# It records the syllable he spent on a letter, so it should spell the word
# the way he read it: θυγάτηρ spends "thu" on U, not "thy".
_STANDS_FOR = {"P": "\u03c1", "Y": "\u03c5"}
_GREEK = {
    "\u03b1": "a", "\u03b2": "b", "\u03b3": "g", "\u03b4": "d", "\u03b5": "e",
    "\u03b6": "z", "\u03b7": "e", "\u03b8": "th", "\u03b9": "i", "\u03ba": "k",
    "\u03bb": "l", "\u03bc": "m", "\u03bd": "n", "\u03be": "x", "\u03bf": "o",
    "\u03c0": "p", "\u03c1": "r", "\u03c2": "s", "\u03c3": "s", "\u03c4": "t",
    "\u03c5": "u", "\u03c6": "ph", "\u03c7": "ch", "\u03c8": "ps", "\u03c9": "o",
}


def _is_greek(word):
    return any("\u0370" <= char <= "\u03ff" or "\u1f00" <= char <= "\u1fff"
               for char in word)


def _as_printed(word):
    """A Greek word with his Latin stand-ins put back as the Greek they mark."""
    if not _is_greek(word):
        return word
    return "".join(_STANDS_FOR.get(char, char).upper()
                   if char in _STANDS_FOR else char for char in word)


def _romanize(char):
    """The Latin letters a Greek character stands for, or the character itself.

    Diacritics are stripped first: Pound's Greek is accented and breathed, and
    an alpha with a rough breathing is still an alpha.
    """
    bare_char = "".join(c for c in unicodedata.normalize("NFKD", char)
                        if not unicodedata.combining(c))
    roman = _GREEK.get(bare_char.lower())
    if roman is None:
        return char
    return roman.upper() if bare_char.isupper() else roman


def presentations(line):
    """(spine letter, word carrying it), in order.

    A token here may carry two capitals, and that is not always one of Pound's
    words. Checked against a full text of the Cantos, "ritz-carlton" is his
    and genuinely presents both Z and R, while "sea-jauzionda" and "up-other"
    are not: the first is "sea" from page 21 beside "jauzionda" from page 22,
    the second "up" from "up-stairs" beside "other", each pair joined by a
    hyphen Cage put there because no wing fell between them.

    They are left joined all the same. Splitting them makes the alignment hunt
    for "sea" and "up", which occur everywhere in Pound, and it matched the
    wrong ones: 100 lost alignments against 4. So one word of the three really
    does present two letters, and the count below treats all three as if they
    did.
    """
    return [(_romanize(char).upper()[0], word) for word in line.split()
            for char in _as_printed(word) if char.isupper()]


def _subsequence(short, long):
    cursor = iter(long)
    return all(char in cursor for char in short)


def restore_capitals(line):
    """Put back a capital the scan dropped, using the fact that the spine is known.

    The letters are not a mystery: EZRA then POUND, in order. A line whose
    capitals read E, Z, A is missing an R, and the R has to fall between the
    word carrying the Z and the word carrying the A. Where exactly one word in
    that stretch contains the letter, the mark is determined and no better
    scan is needed.

    This is what makes one reading enough. The PDF's text layer gets the words
    right, which an alignment against Pound depends on, and loses capitals,
    which this restores: 198 lines become 222. Returns None where more than
    one word could carry the missing letter.
    """
    tokens = line.split()
    marked = [(i, c) for i, w in enumerate(tokens) for c in w if c.isupper()]
    found = "".join(c for _, c in marked)
    for segment in SEGMENTS:
        if found == segment or not found or not _subsequence(found, segment):
            continue
        out, seen, last = list(tokens), 0, -1
        for want in segment:
            if seen < len(marked) and marked[seen][1] == want:
                last = marked[seen][0]
                seen += 1
                continue
            stop = marked[seen][0] if seen < len(marked) else len(tokens)
            candidates = [j for j in range(last + 1, stop)
                          if want.lower() in tokens[j].lower()]
            if len(candidates) != 1:
                break
            j = candidates[0]
            at = out[j].lower().index(want.lower())
            out[j] = out[j][:at] + want + out[j][at + 1:]
            last = j
        else:
            return " ".join(out)
    return None


def is_spine_line(line):
    """True when the line's capitals spell one complete half of the name.

    This is what separates Cage's mesostic from everything around it. The
    headnotes have incidental capitals, and the pieces either side of it in the
    book are mesostics on other names, so neither spells EZRA or POUND.
    """
    marked = "".join(letter for letter, _ in presentations(line))
    return marked in SEGMENTS


def spine_words(lines):
    """The marked words of a mesostic, in spine order.

    A spine word is the one carrying the capital Cage added to present a
    letter; every other word on the line is wing.
    """
    return [word for _, line in lines for word in line.split()
            if any(char.isupper() for char in word)]


# Words this project's own reading of Cage's pages gets wrong. Each was
# checked against his printed line and against Pound's text, which supplies
# the spelling. These are errors in extracting his book, not his.
EXTRACTION_ERRORS = {
    "rotterdm": "rotterdam",   # the a is in his line and in Pound's "Rotterdam"
}


def bare(word):
    """A word reduced to letters, so "arms," and "Arms" compare equal.

    Greek is romanized rather than discarded. Dropping it would empty a word
    like θυγάτηρ, which then matches nothing in Pound and carries no syllable
    into the index, when it is an ordinary word of his source text.
    """
    romanized = "".join(_romanize(char) for char in _as_printed(word))
    stripped = re.sub(r"[^a-z]", "", romanized.lower())
    return EXTRACTION_ERRORS.get(stripped, stripped)


def compare(reference=None):
    """Run the generator and match its spine against Cage's, letter by letter.

    Returns a list of (letter, cage_word, our_word, agree) in spine order,
    truncated to whichever sequence is shorter.
    """
    reference = CANTO_I if reference is None else reference
    cage = spine_words(reference)

    # The comparison asks whether his word is the first one admissible, which
    # is a question about the rule and not about his chance draw. SHOW_ALL
    # turns the draw off, so the walk takes the first candidate every time.
    ours, mode = [], mesostics.WING_MODE
    try:
        mesostics.WING_MODE = "SHOW_ALL"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            mesostics.generate_mesostic(ours)
    finally:
        mesostics.WING_MODE = mode

    rows = []
    for (letter, our_word), cage_word in zip(ours, cage):
        rows.append((letter, cage_word, our_word, bare(our_word) == bare(cage_word)))
    return rows


# References this scan reads as letters: 11 arrives as "n" and 110 as "no".
# The climb check refuses either if it ever stops fitting, and the folio at
# the foot of the page, which is also "no", is excluded by the rule that a
# reference only counts when text remains beside it.
_MISREAD = {"n": "11", "no": "110"}


def _climbs(token, previous):
    """True when `token` continues the run of references `previous` is in.

    He reads forward, so a reference never goes back more than the one
    backward step his text makes. A number that would go backwards is one of
    Pound's, not a page of him.
    """
    start = int(token.split("-")[0])
    if previous == "?":
        return True
    return start >= int(str(previous).split("-")[0])


def extract_from_pdf(pdf_path, infer=True):
    """Rebuild the full 233-line reference from a copy of the book.

    Shells out to pdftotext because the margin references sit in a right-hand
    column and only a layout-preserving extraction keeps them on their line;
    pypdf reflows the page and loses them. Writes REFERENCE_PATH and returns
    the rows, so the comparison can widen once the corpus grows past Canto I.
    """
    try:
        text = subprocess.run(
            ["pdftotext", "-layout", pdf_path, "-"],
            check=True, capture_output=True, text=True,
        ).stdout
    except FileNotFoundError:
        raise RuntimeError(
            "pdftotext is needed to keep the margin references on their line "
            "(brew install poppler)"
        ) from None

    body = text.split("W R I T I N G THROUGH THE CANTOS", 1)
    if len(body) < 2:
        raise ValueError(f"{pdf_path} does not contain Writing Through the Cantos")
    body = body[1].split("COMPOSITION IN RETROSPECT", 1)[0]

    corrections = {}
    if os.path.exists(CORRECTIONS_PATH):
        with open(CORRECTIONS_PATH, encoding="utf-8") as source:
            corrections = dict(
                line.split("\t", 1) for line in source.read().splitlines()
                if "\t" in line and not line.startswith("#"))

    rows, page = [], "?"
    for raw in body.split("\n"):
        stripped = raw.rstrip()
        if not stripped.strip():
            continue
        # The margin reference is a page of The Cantos, set off by wide space.
        # Reading it off the scan turns some into letters -- 11 comes through
        # as n -- and inheriting the previous page would be worse than
        # admitting we do not know.
        inherited = False
        reference = re.search(r"\s{3,}(\S{1,7})\s*$", stripped)
        if reference:
            token = _MISREAD.get(reference.group(1), reference.group(1))
            remainder = stripped[:reference.start()].strip()
            # The folio at the foot of his page is indented like a reference
            # and is not one. Taking it set `page` to 109 for the whole piece,
            # which then made every real reference look like a step backwards.
            if remainder:
                page = token if re.fullmatch(r"\d+(?:-\d+)?", token) else "?"
            stripped = remainder
        else:
            # A long line leaves no wide gap, so 25 of his references arrive a
            # single space from the last word and were read as part of the
            # line: the page number counted as a wing word, and the line took
            # the reference above it. Only a number that continues his climb
            # is taken, which is what keeps an ordinary numeral in his text.
            # "55" arrives as "5 5" on one line, so a pair of lone digits is
            # read as one number. The climb check is what makes that safe.
            close = re.search(r"\s(\d{1,3}(?:-\d+)?)\s*$", stripped)
            split = re.search(r"\s(\d)\s(\d)\s*$", stripped)
            if split and _climbs(split.group(1) + split.group(2), page):
                page = split.group(1) + split.group(2)
                stripped = stripped[:split.start()]
            elif close and _climbs(close.group(1), page):
                page = close.group(1)
                stripped = stripped[:close.start()]
            else:
                # No reference of its own, so it carries the one above. Marked
                # rather than silently inherited: fine for any question about
                # his text, wrong for any question about where he was reading.
                inherited = True
        line = " ".join(stripped.split())
        line = corrections.get(line, line)
        if not is_spine_line(line):
            # The scan may have dropped a capital. The spine says which one
            # and roughly where, so it can often be put back. The alignment
            # reading is built without this: the recovered lines carry page
            # references the scan did not print, so they inherit one and some
            # land inside a page range they do not belong to, which desynced a
            # forward-only walk against Pound.
            line = restore_capitals(line) if infer else None
            if not line:
                continue
        rows.append((f"~{page}" if inherited else page, line))

    os.makedirs(os.path.dirname(REFERENCE_PATH), exist_ok=True)
    with open(REFERENCE_PATH, "w", encoding="utf-8") as out:
        for page, line in rows:
            out.write(f"{page}\t{line}\n")
    return rows


def _load(path):
    """Rows of <reference>\t<line>, ignoring the file's comment header."""
    if not os.path.exists(path):
        return CANTO_I
    with open(path, encoding="utf-8") as source:
        return [tuple(line.split("\t", 1))
                for line in source.read().splitlines()
                if "\t" in line and not line.startswith("#")]


def load():
    """His poem: 231 of its 233 lines, each with his reference into the Cantos.

    This is a text file of the poem, not a patch against a scan. It was built
    once by extract_from_pdf and then corrected against the printed book, and
    nothing at run time depends on the PDF, the OCR or the particular
    pdftotext that read it.

    A margin beginning "~" is one the scan lost, so the line carries the
    reference of the line above and `reads_margin` is False for it. Those 24
    are fine for any question about his text and wrong for any question that
    needs to know which page of Pound he was on.
    """
    return _load(POEM_PATH)


def reads_margin(margin):
    """True when that line's reference is his and not inherited from above."""
    return not margin.startswith("~")


def page(margin):
    """The printed page of the Cantos a margin reference points at, or None."""
    digits = re.match(r"~?(\d+)", margin)
    return int(digits.group(1)) if digits else None


def load_second_reading():
    """His lines as a 400 dpi tesseract pass reads them, for corroboration only.

    Two readings of the same pages, taken by different means, make a claim
    about his text checkable. This one is not used for measurement: its word
    errors desync an alignment against Pound, which is why that experiment was
    dropped. What it is good for is agreeing or disagreeing with the other
    reading about a particular line.

    Returns [] where the file has not been built.
    """
    return _load(OCR_PATH) if os.path.exists(OCR_PATH) else []


def report():
    """Print the letter-by-letter comparison."""
    rows = compare()
    print(f"{'letter':<8}{'Cage':<16}{'ours':<16}")
    for letter, cage_word, our_word, agree in rows:
        print(f"{letter:<8}{cage_word:<16}{our_word:<16}{'match' if agree else 'DIFFERS'}")
    agreed = sum(1 for *_, agree in rows if agree)
    print(f"\n{agreed}/{len(rows)} spine letters agree with Cage")
    if not os.path.exists(REFERENCE_PATH):
        print("\nComparing against the one pair of Cage's 233 lines that Canto I can\n"
              "produce. Add more of The Cantos to corpus/ to widen this, and run\n"
              "extract_from_pdf() against the book to get the rest of his text.")


if __name__ == "__main__":
    report()
