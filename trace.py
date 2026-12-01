"""A word-by-word account of Cage's walk through the source.

Everything the rule says can be checked against the text, word by word. For
each word between one of his spine words and the next, exactly one of these
happened:

  SPINE     he marked it, and it presents a letter of the name
  BLOCKED   it carries one of the two letters in play, so the rule forbade
            printing it, and he read straight past
A slip is a word he printed that one of these verdicts forbade. Those are
listed separately at the end rather than as rows here, because a slip is a
fact about his printed line and this walk is over the source: matching one to
a source position means matching a word like "in" by spelling, and there are
too many of those in a span to tell which he took.
  DECLINED  it could have presented the letter he was seeking, with a syllable
            he had not spent, and he walked past it anyway
  SPENT     it carries the letter he was seeking but its syllable was already
            indexed, so his own no-repeat rule ruled it out
  PASSED    the rule allowed it and he demonstrably did not print it
  PRINTED   the rule allowed it and he printed it
  TIED      the rule allowed it, he printed a word spelt the same, and the
            span holds several, so one of them is his and the rest were
            passed over; which is which has no effect on the poem

PASSED and PRINTED are decided by subsequence alignment. The words he printed
in a wing appear in source order, so they embed into that span's allowed words
as a subsequence; where that embedding is unique the placement is forced, and
where a word of his does not occur at all he plainly did not print it. Only a
repeated common word inside one span leaves a choice, and that is UNSETTLED.

Every decision Cage made is recoverable: which word presents each letter, and
which words stand in each wing, with their multiplicity. TIED is not an open
decision but open provenance. Where his wing holds one "with" and the span
holds ten, exactly one was printed and nine were passed; the counts are fixed
by his own text and the two readings produce the same line.

MISSING marks a spine word absent from the scan, four cases in thirty lines,
reported rather than skipped: a trace that drops a row is not an account of
anything.

    uv run python trace.py            # the first four lines
    uv run python trace.py 12         # the first twelve
"""

import sys

import analysis
import cage
from analysis import SPINE, cage_choices, pound
from syllables import extract_syllable_with_letter

SPINE_MARK, BLOCKED, MISSING = "SPINE", "BLOCKED", "MISSING"
PASSED, PRINTED, TIED = "PASSED", "PRINTED", "TIED"
DECLINED, SPENT = "DECLINED", "SPENT"


def embeddings(allowed, printed):
    """How many distinct ways `printed` sits inside `allowed` as a subsequence.

    One means his wing can only have come from one set of positions, so every
    word in the span is decided.
    """
    total = [1] + [0] * len(printed)
    for word in allowed:
        for j in range(len(printed), 0, -1):
            if printed[j - 1] == word:
                total[j] += total[j - 1]
    return total[len(printed)]


def printed_wings(limit_lines):
    """The words he printed before each spine mark, one list per mark.

    Flattened across his lines. A line break is typography and Pound's text
    runs on, so the words after a line's last mark and before the next
    line's first lie in one span of the source. Reading each line on its own
    dropped every line's trailing words, 52 wings and 87 words of them.

    One list per presentation, not per token. Four of his tokens carry two
    marks, so a count of capitalised tokens runs 1036 against 1040, and
    every wing from the first of those at mark 757 was read off the span
    belonging to a later mark. A token's second mark takes an empty wing,
    there being no room between a word and itself.
    """
    out, pending = [], []
    for _, line in cage.load()[:limit_lines]:
        for raw in line.split():
            marks = cage.marks_in(raw)
            if not marks:
                pending.append(cage.bare(raw))
                continue
            out.append(pending)
            out.extend([] for _ in range(marks - 1))
            pending = []
    return out


def walk(limit_lines=4):
    """Classify every source word Cage covered, in order.

    Returns a list of (segment, letter, position, word, verdict, note).
    """
    words = pound()
    choices = cage_choices()
    wings = printed_wings(limit_lines)

    # Where each of his choices came from, assigned for the whole poem at
    # once rather than by a cursor that cannot go back. See analysis.place.
    placed = dict(analysis.place(words))

    out, index, cursor, previous = [], {}, 0, None
    for span, (letter, wanted) in enumerate(choices[:limit_lines * 5]):
        printed = wings[span] if span < len(wings) else []
        position = placed.get(span)
        if position is None:
            # Not placeable: his word is one the text does not hold, or no
            # position for it keeps his reading in order. Say so; do not drop.
            out.append((letter, -1, wanted, MISSING,
                        "cannot be placed in Pound's text"))
            continue

        forbidden = {previous, letter} - {None}
        span_rows, allowed = [], []
        for i in range(cursor, position):
            word = words[i]
            carried = sorted(c for c in forbidden if analysis.carries(word, c))
            if analysis.carries(word, letter):
                # It could have presented the letter. Say whether his own rule
                # stopped him or he simply did not take it: this is the only
                # column where his choice is visible.
                spent = extract_syllable_with_letter(word, letter)
                if spent in index.get(letter, []):
                    span_rows.append((letter, i, word, SPENT,
                                      f"syllable {spent!r} already presented {letter}"))
                else:
                    span_rows.append((letter, i, word, DECLINED,
                                      f"could have presented {letter} as {spent!r}"))
            elif carried:
                span_rows.append((letter, i, word, BLOCKED,
                                  "carries " + ",".join(carried)))
            else:
                allowed.append(cage.bare(word))
                span_rows.append((letter, i, word, None, ""))

        forced = bool(printed) and embeddings(allowed, printed) == 1
        for n, row in enumerate(span_rows):
            if row[3] is not None:
                out.append(row)
                continue
            bare = cage.bare(row[2])
            if bare not in printed:
                out.append(row[:3] + (PASSED, "allowed; he did not print it"))
            elif forced:
                out.append(row[:3] + (PRINTED, "allowed, and his wing fixes it here"))
            else:
                same = allowed.count(bare)
                mine = printed.count(bare)
                note = (f"{mine} of these {same} identical words went into "
                        f"his wing, {same - mine} passed")
                out.append(row[:3] + (TIED, note))

        syllable = extract_syllable_with_letter(words[position], letter)
        repeat = syllable in index.get(letter, [])
        index.setdefault(letter, []).append(syllable)
        out.append((letter, position, words[position], SPINE_MARK,
                    f"presents {letter} with syllable {syllable!r}"
                    + ("  REPEAT" if repeat else "")))
        cursor, previous = position + 1, letter
    return out, wings


def runs(rows):
    """Collapse consecutive words that got the same verdict for the same reason.

    Every word is still named. A run of thirty BLOCKED words is thirty words
    in one cell rather than thirty rows, which is the difference between a
    table that renders and one that does not.
    """
    out = []
    for letter, position, word, verdict, note in rows:
        if out and out[-1][0] == letter and out[-1][3] == verdict \
                and out[-1][4] == note and verdict not in (SPINE_MARK, MISSING):
            out[-1][2].append(word)
            out[-1][1][1] = position
        else:
            out.append([letter, [position, position], [word], verdict, note])
    return out


def as_markdown(rows, wing_counts=()):
    """One table per spine letter, which is the unit the rule operates on."""
    lines, current, span = [], None, -1
    for letter, (first, last), group, verdict, note in runs(rows):
        if letter != current:
            current = letter
            span += 1
            allowed = sum(1 for r in rows if r[0] == letter
                          and r[3] in (PASSED, PRINTED, TIED))
            printed = wing_counts[span] if span < len(wing_counts) else "?"
            tally = (f"The rule allowed {allowed} wing words here. "
                     f"He printed {len(printed) if printed != '?' else '?'}.")
            lines += ["", f"### Seeking **{letter}**", "", tally, "",
                      "| # | words | what happened | why |",
                      "| --- | --- | --- | --- |"]
        where = "-" if first < 0 else (f"{first}" if first == last else f"{first}-{last}")
        shown = " ".join(f"`{w}`" for w in group)
        count = "" if len(group) == 1 else f" _({len(group)})_"
        lines.append(f"| {where} | {shown}{count} | {verdict} | {note} |")
    return "\n".join(lines)


def summary(rows):
    counts = {}
    for *_, verdict, _ in rows:
        counts[verdict] = counts.get(verdict, 0) + 1
    total = sum(counts.values())
    out = ["", "## Totals", "", "| outcome | words | share |", "| --- | --- | --- |"]
    for verdict in (SPINE_MARK, DECLINED, SPENT, BLOCKED,
                    PASSED, PRINTED, TIED, MISSING):
        n = counts.get(verdict, 0)
        out.append(f"| {verdict} | {n} | {100 * n / total:.0f}% |")
    tied = counts.get(TIED, 0)
    forced = counts.get(BLOCKED, 0) + counts.get(SPENT, 0)
    chose = counts.get(DECLINED, 0) + counts.get(PASSED, 0) + counts.get(PRINTED, 0) + tied
    first = (f"The rule forced {forced} of {total} words "
             f"({100 * forced / total:.0f}%): it forbade printing them, or his "
             f"own no-repeat rule had spent their syllable.")
    second = (f"He chose over the other {chose} ({100 * chose / total:.0f}%). "
              f"{counts.get(DECLINED, 0)} of those could have presented the "
              f"letter he was seeking and he walked past them; that column is "
              f"where his judgement is visible. {tied} words are tied, meaning "
              f"the span holds several spelt alike and the counts are known "
              f"but not which token is which.")
    out += ["", first, "", second]
    return "\n".join(out)


def _window(bare, sequence):
    """The shortest stretch of a text holding `sequence` as an ordered subsequence.

    One word is not enough to place a slip. `in` and `the` occur everywhere,
    and matching the first one puts the span hundreds of words from where he
    was reading. A whole line's spine words in order are specific: five of
    them pinned every slip here to a stretch of forty words or fewer.
    """
    best = None
    for first in [j for j, b in enumerate(bare) if b == sequence[0]]:
        at, hit = first, [first]
        for want in sequence[1:]:
            at = next((k for k in range(at + 1, len(bare)) if bare[k] == want), None)
            if at is None:
                break
            hit.append(at)
        else:
            if best is None or hit[-1] - hit[0] < best[-1] - best[0]:
                best = hit
    return best


def slips():
    """Words he printed that his own rule forbade, and what it left him instead.

    A slip is a fact about his printed line, so it is found there rather than
    on the source walk. Placing it back in Pound then gives the span he was
    working in, and the span gives the alternatives: the words between the two
    marks carrying neither letter in play, which is the whole of what the rule
    allowed him to print there.

    The committed corpus answers this for a slip on pages 3 to 152 and the
    gitignored full text for the two past it. Returns
    (word, carried, between, source, permitted) per slip.
    """
    _, _, found = analysis.audit_wings()
    texts = [("pages 3-152", analysis.corpus_words(analysis.PP3_152)),
             ("the full text", cage.full_pound() or [])]

    out = []
    for line, word, carried in found:
        tokens = line.split()
        marks = [(i, c) for i, w in enumerate(tokens) for c in w if c.isupper()]
        at = next(i for i, w in enumerate(tokens) if w == word)
        before = [(i, c) for i, c in marks if i < at][-1]
        after = next((i, c) for i, c in marks if i > at)
        sequence = [cage.bare(tokens[i]) for i, _ in marks]

        permitted, source = None, None
        for name, words in texts:
            hit = _window([cage.bare(w) for w in words], sequence)
            if hit is None:
                continue
            placed = [i for i, _ in marks]
            span = range(hit[placed.index(before[0])] + 1,
                         hit[placed.index(after[0])])
            forbidden = {before[1], after[1]}
            # A lone "m" is this scan reading Pound's "in", never his word:
            # it occurs 69 times per 10,000 words in the scan and not once in
            # 28,365 clean ones, and "in" is short by about as much. Leaving
            # it in puts the word he printed among the words he could have
            # printed instead.
            permitted = [words[j] for j in span
                         if not set(words[j].upper()) & forbidden
                         and cage.bare(words[j]) != "m"]
            source = name
            break
        out.append((word, carried, f"{before[1]} and {after[1]}", source, permitted))
    return out


def as_slips(rows):
    """The slips as a table: what he printed, and what the rule left him."""
    # One-letter tokens are dropped above rather than listed. The scan of the
    # pages past the corpus reads Pound's "in" as "m", so the word he printed
    # would otherwise appear among the words he could have printed instead.
    preamble = ("Words he printed that his own rule forbade. The last column is "
                "every word the rule did allow him in that span: the ones "
                "carrying neither letter in play.")
    lines = ["", "## Slips", "", preamble, "",
             "| printed | carries | between | the rule allowed him | from |",
             "| --- | --- | --- | --- | --- |"]
    for word, carried, between, source, permitted in rows:
        if permitted is None:
            allowed = "unplaced in Pound"
        elif len(permitted) > 20:
            allowed = f"{len(permitted)} words, too many to name"
        else:
            allowed = ", ".join(f"`{w}`" for w in permitted)
        lines.append(f"| `{word}` | {carried} | {between} | {allowed} "
                     f"| {source or '-'} |")
    return "\n".join(lines)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    rows, wings = walk(n)
    print(f"# Cage's walk, first {n} lines\n")
    print(f"Spine: {SPINE}.  Source: the whole of *The Cantos*.")
    print(as_markdown(rows, wings))
    print(summary(rows))
    try:
        print(as_slips(slips()))
    except FileNotFoundError:
        pass
