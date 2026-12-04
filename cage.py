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

import bisect
import collections
import difflib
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

# The same Internet Archive item read from its PDF rather than its djvu
# text. It runs 4,600 words longer and holds 45 of the words Cage took that
# the djvu lost, the Padraic Colum passage on page 503 among them, so it is
# the better reading of his vocabulary.
#
# It is not used, and the reason is now measured rather than open. Its
# folios climb cleanly -- 551 of them, median step one page -- but they do
# not sit where Cage's references say. Taking every mark whose word occurs
# once, the djvu's page map agrees with his references at a median offset of
# 0; the PDF's is +20, split between +1 and +20 rather than spread, so part
# of that text is labelled right and part is twenty pages adrift.
#
# That is why building on it places more marks and places them worse: 1,015
# against 1,008, with the median page error going from 0 to 12 and the share
# within two pages from 86% to 43%. Correcting the offset would make this the
# better source, since it holds 45 of his words the djvu lost.
PDF_POUND_PATH = os.path.join(_HERE, "reference", "cantos_from_pdf.txt")

# The Cantos as this project corrects them: the committed pages, then the
# djvu text beyond them with the repairs that measurement supports. Built
# once by build_cantos(); everything reads this and nothing re-derives it.
CANTOS_PATH = os.path.join(_HERE, "reference", "cantos.txt")

# Cantos LXXII and LXXIII, which Pound wrote in Italian. The djvu text of
# this edition omits them and Cage's copy had them, printed with their own
# pagination, which is why seven of his lines carry references 2 to 8 and
# then resume at 425. Taken from the same Internet Archive item's PDF,
# where they sit between Canto LXXI and the Pisan Cantos.
ITALIAN_PATH = os.path.join(_HERE, "reference", "cantos_lxxii_lxxiii.txt")

# Words this reading of The Cantos broke, found by looking where Cage's own
# margin reference said to look. Each is a word he printed, so it is in
# Pound; each garbled form occurs exactly once.
CANTOS_FIXES_PATH = os.path.join(_HERE, "reference", "cantos_corrections.tsv")
GREEK_PATH = os.path.join(_HERE, "reference", "cantos_greek.tsv")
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


def pound(corpus=None):
    """The whole Cantos, best text first: the committed pages, then the scan.

    They are one work and he read it straight through, so there is no reason
    to stop at printed page 152. The committed corpus covers pages 3 to 152
    and is the better reading, and the scan carries on from where it ends, at
    "Explicit canto XXX". Returns None where the scan has not been fetched.
    """
    scan = full_pound()
    if scan is None:
        return None
    if corpus is None:
        return scan
    bare_scan = [bare(w) for w in scan]
    tail = bare(corpus[-1])
    join = next((i + 1 for i in range(len(bare_scan))
                 if bare_scan[i] == tail and bare_scan[i - 1] == bare(corpus[-2])), None)
    return scan if join is None else list(corpus) + scan[join + 1:]


def build_cantos(corpus):
    """Write the corrected Cantos, and return it.

    Two texts cover the same work. The committed corpus is the better reading
    and stops at printed page 152, where it ends mid-phrase at "Explicit
    canto"; the djvu text carries on. Beyond the join, two repairs are applied
    that the overlap justifies: this reading turns "in" into "m" and "tn", and
    putting them back corrected 120 words there without breaking one. A word
    is only mended when exactly one repair makes it a word of Pound's, of
    Cage's, or of the dictionary.
    """
    import syllables

    scan = full_pound()
    if scan is None:
        return None
    join = next(i for i in range(len(scan) - 1)
                if bare(scan[i]) == "explicit" and bare(scan[i + 1]) == "canto")
    lexicon = set(syllables._cmu())
    lexicon |= {bare(w) for w in corpus}
    lexicon |= {bare(w) for _, line in load() for w in line.split()}

    fixes = {}
    if os.path.exists(CANTOS_FIXES_PATH):
        with open(CANTOS_FIXES_PATH, encoding="utf-8") as rows:
            fixes = dict(r.split("\t", 1) for r in rows.read().splitlines()
                         if "\t" in r and not r.startswith("#"))
    elsewhere = _other_words()
    tail = [fixes.get(w, _mend(w, lexicon, elsewhere)) for w in scan[join + 3:]]
    # The Italian cantos go back where they belong, before the Pisan ones --
    # unless the base already carries them, as the PDF reading does, since
    # that is where they were taken from. Splicing them twice puts the same
    # words in the text in two places and no monotonic placement survives it.
    already = any(bare(w) == "spieghi" for w in tail)
    if not already and os.path.exists(ITALIAN_PATH):
        with open(ITALIAN_PATH, encoding="utf-8") as text:
            italian = text.read().split()
        at = next((i for i in range(len(tail) - 1)
                   if bare(tail[i]) == "pisan" and bare(tail[i + 1]) == "cantos"), None)
        if at is not None:
            tail = tail[:at] + italian + tail[at:]
    # Words this reading broke in two, either across a line or on a stray
    # character. The pair is unique, so joining it cannot touch anything else.
    for joined, parts in _UNJOIN.items():
        at = next((i for i, w in enumerate(tail) if w == joined), None)
        if at is not None:
            tail[at:at + 1] = list(parts)
    for first, second, whole in _SPLIT:
        at = next((i for i in range(len(tail) - 1)
                   if tail[i] == first and tail[i + 1] == second), None)
        if at is not None:
            tail[at:at + 2] = [whole]
    tail = _passages(tail)
    tail = _restore_gaps(tail)
    # The other reading of the same scans corrects what this one misread.
    tail = _other_reading(tail, lexicon)
    # The context repairs run over the whole text, not just the stretch past
    # the committed pages: "(S.A. securities)" loses its "(S." on page 55,
    # which is inside them.
    out = _restore_greek(_in_context(list(corpus) + tail))
    os.makedirs(os.path.dirname(CANTOS_PATH), exist_ok=True)
    with open(CANTOS_PATH, "w", encoding="utf-8") as text:
        text.write(" ".join(out))
    return out


# Stretches the djvu reading drops and the PDF reading has, named by a word
# either side that occurs exactly once in both. 423 words go missing between
# "benito" and "hoarded", the passage Cage takes "billyUm", "seNate",
# "treaD" and "voltagE" from -- two of his lines out of one gap.
_GAPS = (("benito", "hoarded"),)

_REPAIRS = (("m", "in"), ("tn", "in"), ("m", "ni"), ("m", "rn"),
            ("n", "ri"), ("n", "ii"), ("h", "li"), ("u", "ll"),
            ("i", "r"), ("d", "cl"), ("fls", "ffi"), ("fl", "ffi"))

# Words this reading runs together that Pound sets apart. "(kung fu tseu)"
# arrives as one token, so the "fu" Cage marks is not a word of the text at
# all. The PDF reading has them separate, which is how this was found.
_UNJOIN = {"(kungfutseu)": ("(kung", "fu", "tseu)")}

# Words this reading split in two. Each pair occurs once.
# Clusters this reading mangled whole, given as it has them and as the page
# prints them. Each run occurs once, so the replacement cannot land anywhere
# else. Read off the page rather than reasoned about.
_PASSAGES = (
    # p. 565, Canto LXXXV. Pound sets two Chinese characters beside their
    # romanisations; this reading takes the characters for "1$" and "tt" and
    # the superscript tone numbers for asterisks. Neither reading of the book
    # captures a Chinese character anywhere, so they are dropped rather than
    # invented, and the romanisations the page prints are kept.
    (("pot", "1$", "tt", "shih*", "ch\u2019Sn*"),
     ("poi", "shih\u00b2", "ch\u2019\u00ean\u00b2")),
)


def _restore_greek(text):
    """Put back Pound's Greek, typed off the scanned page.

    Neither reading of the book renders it. It arrives as rubble, "p.Y)
    au^avovre^" for "μὴ αὐξάνοντες", and the two readings disagree about the
    rubble, so neither can correct the other and nothing in a lexicon can
    judge it. The page itself is clean at 300 dpi and the Greek is read off
    it by eye.

    Keyed on the rubble as the finished text has it, so this runs last, after
    the menders have had their turn at those tokens. A run is replaced only
    where it occurs exactly once; one that has moved or been mended since it
    was recorded simply does not apply, and says so to anyone counting.

    The file is outside version control, these pages being past 152 and still
    in copyright.
    """
    if not os.path.exists(GREEK_PATH):
        return text
    with open(GREEK_PATH, encoding="utf-8") as rows:
        runs = [line.rstrip("\n").split("\t", 1) for line in rows
                if "\t" in line and not line.startswith("#")]
    for rubble, greek in runs:
        old, new = rubble.split(), greek.split()
        at = [i for i in range(len(text) - len(old) + 1)
              if text[i:i + len(old)] == old]
        if len(at) == 1:
            text[at[0]:at[0] + len(old)] = new
    return text


def _passages(tail):
    """Put back runs of words this reading mangled together."""
    for old, new in _PASSAGES:
        at = [i for i in range(len(tail) - len(old) + 1)
              if tuple(tail[i:i + len(old)]) == old]
        if len(at) == 1:
            tail[at[0]:at[0] + len(old)] = list(new)
    return tail


_SPLIT = (("Schuh-", "macher", "Schuhmacher"),
          ("9", "cophancy)", "sycophancy)"),
          ("Par", "gent", "l’argent"),
          # "3⅓rd on necessities": the stacked fraction reads as a "J",
          # and the space before it is this reading's, not the page's.
          ("3", "Jrd", "3⅓rd"))

# A word this reading broke into another real word, so it can only be mended
# where it stands: Pound's Italian "Che nominar e vergogna" arrives as
# "nominal", which is a word of English and occurs elsewhere untouched.
_IN_CONTEXT = (("Che", "nominal", "e", "nominar"),
               ("Barre", "Massachusetts", "and", "Mass’chusetts"),
               ("blamed", "amencan", "cml", "american"),
               ("my", "rum,", "That", "ruin,"),
               ("as", "com", "was", "coin"),
               ("of", "Spam", '"The', "Spain"),
               ("Bresaan", "hons", "effaced,", "lions"),
               ("securities", "A.", "securities),", "S.A."),
               ("third", "seu", "Mat", "szu'"))


def _in_context(text):
    """Mend words that are another real word, so only their setting names them."""
    for before, word, after, whole in _IN_CONTEXT:
        at = next((i for i in range(1, len(text) - 1)
                   if text[i] == word and text[i - 1] == before
                   and text[i + 1] == after), None)
        if at is not None:
            text[at] = whole
    return text


def _restore_gaps(tail):
    """Put back stretches this reading drops, from the PDF reading.

    Both are the same Internet Archive item; the djvu text loses whole
    passages the PDF keeps. A gap is named by a word either side that occurs
    exactly once in both, so the splice cannot land anywhere else.
    """
    if not os.path.exists(PDF_POUND_PATH):
        return tail
    with open(PDF_POUND_PATH, encoding="utf-8", errors="replace") as text:
        other = text.read().split()
    theirs = [bare(w) for w in other]
    for before, after in _GAPS:
        mine = [bare(w) for w in tail]
        if mine.count(before) != 1 or mine.count(after) != 1:
            continue
        if theirs.count(before) != 1 or theirs.count(after) != 1:
            continue
        here, there = mine.index(before), theirs.index(before)
        stop, their_stop = mine.index(after), theirs.index(after)
        if stop > here and their_stop > there:
            tail = tail[:here] + other[there:their_stop] + tail[stop:]
    return tail


# Letter shapes this type runs together, and what the scan reads them as.
# Both readings make these mistakes, so a word the two spell differently is
# the same printed word when the two spellings collapse to one string.
_MERGE = (("iri", "m"), ("ivi", "m"), ("rn", "m"), ("ni", "m"), ("in", "m"),
          ("ri", "n"), ("ii", "n"), ("li", "h"), ("lt", "h"), ("cl", "d"),
          ("vv", "w"), ("ffi", "f"), ("ffl", "f"), ("fli", "f"), ("ff", "f"),
          ("fl", "f"), ("tt", "n"), ("st", "sr"))

# Single letters the scan swaps for one another.
_SAME = {"1": "l", "i": "l", "j": "l", "!": "l", "|": "l",
         "0": "o", "c": "o", "e": "o", "5": "s", "8": "b", "6": "b",
         "9": "g", "t": "f", "y": "v", "u": "v", "z": "s", "x": "k", "q": "g"}

_SHAPE = re.compile(r"^(\W*)(.*?)(\W*)$", re.UNICODE)
_RUBBISH = re.compile(r"[^0-9A-Za-z\u00c0-\u024f'\u2019.,;:!?()\[\]\"\u201c\u201d*\u2020-]")


def _shape(word):
    """A word as (leading punctuation, the word itself, trailing)."""
    return _SHAPE.match(word).groups()


def _collapse(word):
    """A spelling reduced to what the type cannot distinguish."""
    out = re.sub(r"[^0-9a-z]", "", word.lower())
    for run, read_as in _MERGE:
        out = out.replace(run, read_as)
    return "".join(_SAME.get(char, char) for char in out)


def _edits(first, second):
    """How many single-letter changes separate two spellings."""
    row = list(range(len(second) + 1))
    for i, a in enumerate(first, 1):
        nxt = [i]
        for j, b in enumerate(second, 1):
            nxt.append(min(row[j] + 1, nxt[j - 1] + 1, row[j - 1] + (a != b)))
        row = nxt
    return row[-1]


def _anchors(mine, theirs):
    """Words occurring once in each reading, in the order both agree on.

    A word that occurs once in both is the same occurrence in both, so the
    pairs that climb together in the two texts tie them to each other. The
    longest such run is taken, by the same patience sort used to place Cage's
    lines, and the stretches between two anchors are then short enough to
    align word by word.
    """
    here, there = collections.Counter(mine), collections.Counter(theirs)
    at = {word: i for i, word in enumerate(theirs)}
    pairs = [(i, at[word]) for i, word in enumerate(mine)
             if len(word) > 3 and here[word] == 1 and there.get(word) == 1]
    ends, back, tails = [], [None] * len(pairs), []
    for k, (_, j) in enumerate(pairs):
        slot = bisect.bisect_left(tails, j)
        if slot == len(tails):
            tails.append(j)
            ends.append(k)
        else:
            tails[slot] = j
            ends[slot] = k
        back[k] = ends[slot - 1] if slot else None
    run, k = [], ends[-1] if ends else None
    while k is not None:
        run.append(pairs[k])
        k = back[k]
    return run[::-1]


def _other_words():
    """Every spelling the other reading of the book has."""
    if not os.path.exists(PDF_POUND_PATH):
        return frozenset()
    with open(PDF_POUND_PATH, encoding="utf-8", errors="replace") as text:
        return frozenset(bare(w) for w in text.read().split())


def _other_reading(tail, lexicon):
    """Let the other reading of the same scans correct this one.

    The two texts are separate OCR passes over one Internet Archive item, so
    a misreading belongs to the pass that made it while a word that is merely
    unusual -- Talleyrand, Tching, scudi -- survives in both. That is the test
    applied here: a word is suspect when it is not in the lexicon and the
    other reading does not have it anywhere. Of 112,021 words past the
    committed pages, 2,327 are suspect by that test.

    A suspect is replaced by what the other reading has in the same place,
    found by aligning the two, when one of two things vouches for it:

      the lexicon  -- the other reading's word is a word and is a letter or
                      two away, which settles most of the English; or
      the type     -- the two spellings collapse to the same string, which
                      settles Pound's French, Italian, Latin and Chinese,
                      where no English lexicon can judge.

    The second test cannot say which reading is right, only that they read
    one printed word. Direction comes from the scan itself: it runs "rn" into
    "m" and "li" into "h" and never the other way, so the fuller spelling is
    the printed one, and where the two are the same length the lexicon has to
    decide. Without that rule the pass "corrects" Bernouard to Bemouard.

    Only the letters move. The punctuation this reading saw is kept, so a
    repair cannot quietly add a comma the page may not have.
    """
    if not os.path.exists(PDF_POUND_PATH):
        return tail
    with open(PDF_POUND_PATH, encoding="utf-8", errors="replace") as text:
        other = text.read().split()
    mine, theirs = [bare(w) for w in tail], [bare(w) for w in other]
    elsewhere = collections.Counter(theirs)

    anchors = _anchors(mine, theirs)
    for (i0, j0), (i1, j1) in zip([(0, 0)] + anchors,
                                  anchors + [(len(mine), len(theirs))]):
        # A long stretch without an anchor is one the two readings do not
        # agree about; aligning it word by word would pair up unrelated words.
        if i1 - i0 > 2000 or j1 - j0 > 2000:
            continue
        steps = difflib.SequenceMatcher(None, mine[i0:i1], theirs[j0:j1],
                                        autojunk=False).get_opcodes()
        for tag, a0, a1, b0, b1 in steps:
            if tag != "replace" or (a1 - a0) != (b1 - b0):
                continue
            for step in range(a1 - a0):
                i, j = i0 + a0 + step, j0 + b0 + step
                if not mine[i] or mine[i] in lexicon:
                    continue
                if elsewhere[theirs[j]] and theirs[j] == mine[i]:
                    continue
                if elsewhere[mine[i]]:
                    continue
                word = _repair(tail[i], other[j], mine[i], theirs[j], lexicon)
                if word is not None:
                    tail[i] = word
    return tail


def _repair(mine, theirs, plain, their_plain, lexicon):
    """The other reading's word, if it is vouched for, else None."""
    if not their_plain or their_plain == plain:
        return None
    _, right, _ = _shape(theirs)
    head, wrong, foot = _shape(mine)
    if len(right) < 4 or _RUBBISH.search(right) or re.search(r"[a-z][A-Z]", right):
        return None
    by_lexicon = (their_plain in lexicon
                  and abs(len(wrong) - len(right)) <= 1
                  and not wrong.startswith(right)
                  and not right.startswith(wrong)
                  and _edits(plain, their_plain) <= 2)
    # Only the fuller spelling can be the printed one; see _other_reading.
    by_type = _collapse(plain) == _collapse(their_plain) and len(right) > len(wrong)
    return head + right + foot if by_lexicon or by_type else None


# "ll" is read as a capital "U"; every other repair is case-blind.
_BY_CASE = {"u": str.isupper}


def _cased(word, plain, at, wrong):
    """Is the letter being repaired written the way this repair needs?"""
    wants = _BY_CASE.get(wrong)
    if wants is None:
        return True
    spot = word.lower().find(wrong, max(0, at - (len(word) - len(plain))))
    return spot >= 0 and wants(word[spot])


def _mend(word, lexicon, elsewhere=frozenset()):
    """A word this reading broke, put back, or the word unchanged.

    Three things are left alone however well a repair reads. A word set in
    capitals is one of Pound's transliterations or a roman numeral, never
    English, and mending KIEN to KREN or VOU to VOll is pure damage. A word
    of three letters or fewer has too little around the repair to tell a
    lucky hit from a real one. And "ll" is read as a capital "U" because that
    is what the ligature looks like, so the repair belongs at the capital:
    "guU" is "gull", and lowercasing first loses the one letter that says so.
    """
    plain = bare(word)
    if not plain or plain in lexicon or len(plain) < 4:
        return word
    # A spelling the other reading of the book also has is a word of the
    # book, whatever an English lexicon makes of it: Pound's transliterated
    # Chinese is only in the dictionary by accident, and without this "chih"
    # becomes "chili" and the Hoai river becomes "Hoar". The price is the
    # repairs both readings need equally, which neither can supply.
    if plain in elsewhere:
        return word
    letters = [c for c in _as_printed(word) if c.isalpha()]
    if letters and all(c.isupper() for c in letters):
        return word
    hits = set()
    for wrong, right in _REPAIRS:
        at = plain.find(wrong)
        while at != -1:
            if (plain[:at] + right + plain[at + len(wrong):] in lexicon
                    and _cased(word, plain, at, wrong)):
                hits.add((at, wrong, right))
            at = plain.find(wrong, at + 1)
    if len(hits) != 1:
        return word
    at, wrong, right = hits.pop()
    spot = word.lower().find(wrong, max(0, at - (len(word) - len(plain))))
    return word if spot < 0 else word[:spot] + right + word[spot + len(wrong):]


def marks_in(token):
    """How many spine letters one of his tokens presents, usually 0 or 1.

    Four of them present two, so counting capitalised tokens gives 1036
    against the 1040 presentations and anything aligned that way slips by
    four. See presentations for why the joined ones are left joined.
    """
    word = _BROKEN.get(token, token)
    return sum(1 for part in _JOINED.get(bare(word), (word,))
               for char in _as_printed(part) if char.isupper())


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
    return [(_romanize(char).upper()[0], part)
            for raw in line.split()
            for word in (_BROKEN.get(raw, raw),)
            for part in _JOINED.get(bare(word), (word,))
            for char in _as_printed(part) if char.isupper()]


# Three tokens where his hyphen joins two of Pound's words rather than
# marking one of them. Checked against the Cantos: "sea" is on page 21 and
# "jauzionda" on page 22, "up-stairs" and "other" are apart, and
# "Ritz-Carlton" is one word of Pound's which "pseudo" precedes. Splitting
# them is what lets each half be found where he read it.
# "uP-Other" joins two of Pound's words, and the first of them is
# "up-stairs": he keeps the "up" and his hyphen hides where it was cut.
# Tokens where his hyphen joins words of Pound's rather than marking one.
# Two of them keep only the head of a hyphenated word, so the whole word is
# given here: "up-stairs" and "pseudo-Beardsley". "pseudo-Ritz-Carlton" is
# not a phrase of Pound's at all -- he takes "pseudo" from Beardsley's page
# and "Ritz-Carlton" from further on, and sets them together with a hyphen.
_JOINED = {
    "seajauzionda": ("sEa", "jauZionda"),
    "upother": ("uP-stairs", "Other"),
    "pseudoritzcarlton": ("psEudo-beardsley", "ritZ-caRlton"),
}

# The one word his own typesetting breaks across a line. He prints "bAck-"
# at the end of margin 64 and Pound's word is "back-scratchers", so the
# fragment matches nothing until it is completed.
_BROKEN = {"bAck-": "bAck-scratchers"}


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
                # No reference of its own, so it ends on the page the row
                # above ends on. Marked so that the distinction survives:
                # the page is right, but it is not a number he printed.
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
    """True when that row prints a reference of its own.

    He prints the page where a row's reading ends, and only when it differs
    from the row above. A row with none is not a row whose reference the scan
    lost: it ends on the same page, because the typesetting broke one line of
    his across two rows. 64 of the 231 rows are continuations like that, and
    55 of them spell POUND directly after an EZRA row.
    """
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
