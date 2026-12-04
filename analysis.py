"""Measurements for working out what Cage was actually doing.

Everything here reads Cage's published text, our corpus, or both. The point is
to let a hypothesis be tested in one run rather than argued about: state it as
a filter, score it, see whether it beats taking the first available word.

`cage.extract_from_pdf()` has to have been run first for the audits that need
all 198 of his lines. The Canto I measurements work without it.
"""

import itertools
import math
import re

import cage
from syllables import extract_syllable_with_letter

SPINE = "EZRAPOUND"
SEGMENT = {letter: ("EZRA" if letter in "EZRA" else "POUND") for letter in SPINE}

# Cage's choices for the one pair of lines Canto I alone can produce.
CAGE_CANTO_I = ["then", "bronze", "bearing", "arms",
                "sheep", "of", "pluto", "strong", "praised"]

# His first four lines, reachable once the corpus runs to printed page 11.
# He read the source continuously: "narrow" in line 3 comes from Canto I's
# "Unsheathed the narrow sword" on page 4, while the rest of that line is on
# page 11. The margin reference marks where a pair ends, not a window he
# jumped to.
CAGE_PP3_11 = CAGE_CANTO_I + ["the", "glazes", "upturned", "as",
                              "speak", "to", "ruy", "on", "goods"]

HERE = cage.os.path.dirname(cage.os.path.abspath(__file__))
CANTO_I = cage.os.path.join(HERE, "corpus", "canto_i.txt")
PP3_11 = cage.os.path.join(HERE, "corpus", "cantos_pp3-11.txt")
PP3_152 = cage.os.path.join(HERE, "corpus", "cantos_pp3-152.txt")


import bisect

# How far from the page his reference names a word may be found. His own
# references are the anchor; this is the slack around them.
SLACK = 12


def carries(word, letter):
    """True when `word` presents `letter`, Greek or Latin.

    Testing the raw characters misses Pound's Greek: the Latin Z is not in
    "Ζεῦ", though the zeta is exactly what Cage marked there. bare() already
    romanizes, so the test runs on that.
    """
    return letter.lower() in cage.bare(word)


def folios(words):
    """Where each printed page starts, read off the page numbers in the text.

    The text carries its own folios, and they are the only independent record
    of where in the book a word sits. They are mixed in with Pound's numerals,
    so the folios are the longest run that climbs in both page and position.
    """
    marks = [(i, int(w)) for i, w in enumerate(words)
             if re.fullmatch(r"\d{1,3}", w) and 1 <= int(w) <= 800]
    tails, back, owner = [], [None] * len(marks), []
    for k, (_, page) in enumerate(marks):
        j = bisect.bisect_left(tails, page)
        if j:
            back[k] = owner[j - 1]
        if j == len(tails):
            tails.append(page)
            owner.append(k)
        else:
            tails[j] = page
            owner[j] = k
    run, k = [], owner[len(tails) - 1]
    while k is not None:
        run.append(marks[k])
        k = back[k]
    run.reverse()
    return [(page, at) for at, page in run if at > 28000]


def place(words=None, choices=None, refs=None):
    """Where in Pound each of his choices came from.

    A running cursor cannot do this. It takes the next occurrence of a
    spelling, and across 140,000 words the next "in" is usually not his; the
    cursor then sits past the true position and a forward-only walk can never
    recover, which lost 756 of his 1,040 choices.

    So the assignment is made globally instead: of all the ways to map his
    choices onto positions in order, take the longest, restricted to
    positions his own page references allow. Returns [(choice, position)].
    """
    words = pound() if words is None else words
    if choices is None:
        choices, refs = [], []
        for ref, line in cage.load():
            for letter, word in cage.presentations(line):
                choices.append((letter, cage.bare(word)))
                refs.append(ref)

    seen = {}
    for i, word in enumerate(words):
        seen.setdefault(cage.bare(word), []).append(i)
    pages = folios(words)
    numbers = [page for page, _ in pages]
    spots = [at for _, at in pages]

    def window(page):
        """Positions a line referenced to `page` may draw on.

        His reference marks where the line ends, not where it begins: a line
        can open forty pages earlier and close on the page he names. So the
        window is bounded above and left open below, with the order of the
        placement doing the rest. Centring it on the reference put one
        `frEnch` thirty pages past the one he took, which Pound prints as
        "backed ... and French wd/ back" immediately after the word his
        previous line ends on.
        """
        if page is None or page < 153 or not pages:
            return 0, len(words)
        high = bisect.bisect_right(numbers, page + SLACK)
        return 0, spots[high] if high < len(spots) else len(words)

    # A word may carry two marks -- Pound's "Ritz-Carlton" presents Z and R --
    # and then both sit at one position. The chain climbs strictly, so it can
    # never hold both; they are placed once and expanded afterwards.
    twinned = {}
    first_of = []
    for n, (letter, wanted) in enumerate(choices):
        if n and wanted == choices[n - 1][1] and refs[n] == refs[n - 1]:
            twinned.setdefault(first_of[-1], []).append(n)
            first_of.append(first_of[-1])
        else:
            first_of.append(n)

    pairs = []
    for n, (letter, wanted) in enumerate(choices):
        if first_of[n] != n:
            continue
        low, high = window(cage.page(refs[n]))
        pairs += [(n, i) for i in seen.get(wanted, ())
                  if low <= i <= high and carries(words[i], letter)]

    # Longest run climbing in position, choices taken in order. Positions
    # within one choice descend so that only one of them can be used.
    pairs.sort(key=lambda row: (row[0], -row[1]))
    tails, back, owner = [], [None] * len(pairs), []
    for k, (_, at) in enumerate(pairs):
        j = bisect.bisect_left(tails, at)
        if j:
            back[k] = owner[j - 1]
        if j == len(tails):
            tails.append(at)
            owner.append(k)
        else:
            tails[j] = at
            owner[j] = k
    chain, k = [], owner[len(tails) - 1] if tails else None
    while k is not None:
        chain.append(pairs[k])
        k = back[k]
    chain.reverse()
    out = list(chain)
    for n, at in chain:
        out += [(m, at) for m in twinned.get(n, ())]
    return sorted(out)


def order_agreement(words=None):
    """Do his words run in Pound's order, where they can be located at all?

    Rule 1 is read off his margin references, which climb and never fall.
    This is the harder question, asked of the words themselves, and it has
    to be asked only of marks that can be placed without a guess: a word
    occurring once in the whole Cantos is at one position and no alignment
    is involved. Lines carrying two or more of those are checkable.

    This document long reported three lines running against Pound, at
    margins 8, 622-623 and 665, and a fourth at 661. None of them survives.
    661 was the scan's doing: it moved "ἀσφαλίζειν" behind "lock up &" where
    the page prints it in front, which is where Cage prints it too. The
    figure quoted beside those three, 106 of 109, was prose with no code
    under it and no record of what counted as locatable, so it cannot be
    reproduced or compared.

    Returns (lines checkable, lines in order, the ones that are not).
    """
    words = pound() if words is None else words
    at = {}
    for i, word in enumerate(words):
        at.setdefault(cage.bare(word), []).append(i)

    checked, agree, against = 0, 0, []
    for ref, line in cage.load():
        spots = [at[cage.bare(word)][0]
                 for _, word in cage.presentations(line)
                 if len(at.get(cage.bare(word), ())) == 1]
        if len(spots) < 2:
            continue
        checked += 1
        if spots == sorted(spots):
            agree += 1
        else:
            against.append((ref, line))
    return checked, agree, against


def unreadable(words=None):
    """Words past the committed pages that no reading of the book vouches for.

    A word counts as unreadable when the lexicon does not have it, the
    hand-checked pages do not have it, and the other reading of the book does
    not have it anywhere either. The last test is the one that matters: it
    separates a misreading from a word that is merely unusual. Talleyrand,
    Tching and scudi are in no dictionary and survive in both readings, so
    they are the book; "penplum" is in neither and in one reading only, so it
    belongs to the reading that made it.

    Returns (unreadable, words examined).
    """
    import syllables

    words = pound() if words is None else words
    corpus = corpus_words(PP3_152)
    known = set(syllables._cmu())
    known |= {cage.bare(w) for w in corpus}
    known |= {cage.bare(w) for _, line in cage.load() for w in line.split()}
    known |= cage._other_words()
    tail = words[len(corpus):]
    # Greek set as Greek is the book, not a misreading, whatever an English
    # lexicon makes of its romanisation. Only the rubble counts.
    bad = sum(1 for w in tail
              if cage.bare(w) and cage.bare(w) not in known
              and not cage._is_greek(w))
    return bad, len(tail)


def pound():
    """The whole Cantos, corrected: see cage.build_cantos for how it is made."""
    if cage.os.path.exists(cage.CANTOS_PATH):
        with open(cage.CANTOS_PATH, encoding="utf-8") as text:
            return text.read().split()
    return cage.pound(corpus_words(PP3_152))


def corpus_words(path=None):
    with open(path or CANTO_I, encoding="utf-8") as text:
        return text.read().split()


# --- candidate filters, each True when the word should be rejected -----------

def audit_wings(rows=None):
    """Test Cage's stated rule against his own wings.

    "I did not permit the appearance of either letter between two of the name."
    Returns (obeying, violating, examples).
    """
    rows = cage.load() if rows is None else rows
    ok, violations = 0, []
    for _, line in rows:
        words = line.split()
        marks = [(i, c) for i, w in enumerate(words) for c in w if c.isupper()]
        for (i1, first), (i2, second) in zip(marks, marks[1:]):
            for word in words[i1 + 1:i2]:
                carried = set(word.upper()) & {first, second}
                if carried:
                    violations.append((line, word, "".join(sorted(carried))))
                else:
                    ok += 1
    return ok, len(violations), violations


# invisible-mark asks whether the source already capitalised the spine letter.
# Cage recased everything he printed, so his output cannot answer it and the
# audit below leaves it out rather than report a meaningless number.
def cage_choices():
    """(letter, word) for every spine presentation Cage made, all 1,040."""
    return [(letter, cage.bare(word))
            for _, line in cage.load()
            for letter, word in cage.presentations(line)]


def agreement(words=None, target=None):
    """Would we pick Cage's word? Measured where his word can be placed.

    Placing the whole poem at once, rather than walking a cursor forward, is
    what makes this measurable over all of his choices instead of the third
    that sat inside the committed pages. For each placed choice the candidates
    are the words between his previous one and this, carrying the letter and
    with the syllable unspent, and the question is whether his is the first.

    Returns (compared, agreed, unplaced).
    """
    words = pound() if words is None else words
    chain = place(words)
    index, cursor, compared, agreed = {}, 0, 0, 0
    for n, at in chain:
        letter = cage_choices()[n][0] if target is None else target[n][0]
        admissible = [
            i for i in range(cursor, at + 1)
            if carries(words[i], letter)
            and extract_syllable_with_letter(words[i], letter)
            not in index.get(letter, [])
        ]
        if admissible:
            compared += 1
            agreed += admissible[0] == at
        index.setdefault(letter, []).append(
            extract_syllable_with_letter(words[at], letter))
        cursor = at + 1
    return compared, agreed, len(cage_choices()) - len(chain)


def oracle_walk(words=None, target=None):
    """Walk the spine, taking Cage's word whenever ours differs.

    Scoring a run end to end understates the agreement badly, because one
    different choice shifts the cursor and every later letter is picked from a
    different stretch of text. Correcting as we go separates the decisions
    Cage actually made differently from the cascade behind them.

    Returns (rows, agreed, deviations) where each row is
    (letter, cage_word, our_first_pick, rank_of_cage_word, candidates).
    """
    words = corpus_words(PP3_11) if words is None else words
    target = CAGE_PP3_11 if target is None else target
    index, cursor, rows, agreed = {}, 0, [], 0

    for letter, wanted in zip(itertools.cycle(SPINE), target):
        candidates = [
            (i, cage.bare(words[i])) for i in range(cursor, len(words))
            if carries(words[i], letter)
            and extract_syllable_with_letter(words[i], letter) not in index.get(letter, [])
        ]
        if not candidates:
            break
        ours = candidates[0][1]
        rank = next((n for n, (_, w) in enumerate(candidates, 1) if w == wanted), None)
        agreed += ours == wanted
        rows.append((letter, wanted, ours, rank, len(candidates)))
        position = next((i for i, w in candidates if w == wanted), candidates[0][0])
        index.setdefault(letter, []).append(
            extract_syllable_with_letter(words[position], letter))
        cursor = position + 1
    return rows, agreed, len(rows) - agreed


def candidate_ranks(words=None):
    """For each letter, where Cage's choice sat among the admissible words.

    Rank 1 means he took the first one available, which is what this
    implementation always does.
    """
    words = corpus_words() if words is None else words
    index, cursor, out = {}, 0, []
    for letter, chosen in zip(SPINE, CAGE_CANTO_I):
        candidates = [
            (i, cage.bare(words[i])) for i in range(cursor, len(words))
            if carries(words[i], letter)
            and extract_syllable_with_letter(words[i], letter) not in index.get(letter, [])
        ]
        rank = next((n for n, (_, w) in enumerate(candidates, 1) if w == chosen), None)
        passed = [w for _, w in candidates[:(rank or 1) - 1]]
        out.append((letter, chosen, rank, len(candidates), passed))
        position = next(i for i, w in candidates if w == chosen)
        index.setdefault(letter, []).append(
            extract_syllable_with_letter(words[position], letter))
        cursor = position + 1
    return out


def binomial_p(successes, trials):
    """Two-sided exact test against a coin. No scipy needed for one formula."""
    if not trials:
        return 1.0
    tail = sum(math.comb(trials, i)
               for i in range(min(successes, trials - successes) + 1)) / 2 ** trials
    return min(1.0, 2 * tail)


def within_span_preference(feature, limit_lines=200):
    """Compare the word Cage took against the candidates he declined beside it.

    Comparing all taken words to all declined words is the wrong test: there
    are four declined for every one taken, so the larger group dominates any
    pooled count whatever the truth. Holding the span fixed removes that.

    Returns (taken_higher, taken_lower, ties, p).
    """
    import trace as cage_trace

    rows, _ = cage_trace.walk(limit_lines)
    spans, current = [], []
    for _, _, word, verdict, _ in rows:
        if verdict == cage_trace.DECLINED:
            current.append(word)
        elif verdict == cage_trace.SPINE_MARK:
            if current:
                spans.append((current, word))
            current = []
        elif verdict == cage_trace.MISSING:
            current = []

    higher = lower = ties = 0
    for declined, taken in spans:
        peers = sum(feature(d) for d in declined) / len(declined)
        if feature(taken) > peers:
            higher += 1
        elif feature(taken) < peers:
            lower += 1
        else:
            ties += 1
    return higher, lower, ties, binomial_p(lower, higher + lower)


def source_capitalised(word):
    letters = re.sub(r"[^A-Za-z]", "", word)
    return int(bool(letters) and letters[0].isupper())


def cage_spine_words(limit_lines=200):
    """The source words Cage used to present a letter, as the source spells them."""
    import trace as cage_trace

    rows, _ = cage_trace.walk(limit_lines)
    return [w for _, _, w, v, _ in rows if v == cage_trace.SPINE_MARK]


def wing_lengths(rows=None):
    """How long his wings actually are, in characters.

    Secondary sources give a 45-character limit per wing, and this project
    took it as a rule. His own text never approaches it.
    """
    rows = cage.load() if rows is None else rows
    out = []
    for _, line in rows:
        tokens = line.split()
        marks = [i for i, w in enumerate(tokens) if any(c.isupper() for c in w)]
        if not marks:
            continue
        spans = ([tokens[:marks[0]]]
                 + [tokens[a + 1:b] for a, b in zip(marks, marks[1:])]
                 + [tokens[marks[-1] + 1:]])
        out += [len(" ".join(s)) for s in spans if s]
    return out


def report():
    print("HIS STATED RULE, against his own wings")
    ok, bad, examples = audit_wings()
    print(f"  {ok} of {ok + bad} printed wing words obey it")
    for line, word, carried in examples:
        print(f"    {word!r} carries {carried}  --  {line}")

    print("\nHOW MUCH CHOICE HE HAD, in Canto I")
    for letter, chosen, rank, total, passed in candidate_ranks():
        note = "first available" if rank == 1 else "passed over " + ", ".join(passed)
        print(f"  {letter}  {chosen:<9} rank {rank} of {total:<4} {note}")

    if cage.os.path.exists(PP3_11):
        print("\nAGAINST HIS FIRST FOUR LINES, cursor anchored to his")
        rows, agreed, deviations = oracle_walk()
        for letter, wanted, ours, rank, total in rows:
            note = "we agree" if ours == wanted else f"we took {ours} (his was {rank} of {total})"
            print(f"  {letter}  {wanted:<10} {note}")
        print(f"  -> {agreed}/{len(rows)} on first try, {deviations} independent deviations")

    if cage.os.path.exists(PP3_152):
        compared, agreed, unalignable = agreement()
        print("\nDOES HE TAKE THE FIRST ADMISSIBLE WORD? (Cantos I-XXX)")
        print(f"  {agreed} of {compared} choices  ({100 * agreed / compared:.0f}%)"
              f"   {unalignable} not alignable")

        print("\nDOES HE LEAN AWAY FROM WORDS POUND CAPITALISED?")
        higher, lower, ties, p = within_span_preference(source_capitalised)
        print(f"  his choice is the less-capitalised one in {lower} of {higher + lower}"
              f" spans  p={p:.4f}  ({ties} ties)")
        taken = cage_spine_words()
        caps = sum(source_capitalised(w) for w in taken)
        print(f"  -> and yet {caps} of his {len(taken)} choices are capitalised,"
              f" so it is a lean and not a rule")

    lengths = sorted(wing_lengths())
    print("\nTHE 45-CHARACTER WING LIMIT, against his own text")
    print(f"  {len(lengths)} non-empty wings: median {lengths[len(lengths) // 2]}, "
          f"longest {lengths[-1]}")
    print(f"  wings over 45 characters: {sum(1 for n in lengths if n > 45)}")
    print("  -> it never binds, so it is not a rule he was working to")


if __name__ == "__main__":
    report()
