"""Every number the documentation asserts, checked against live measurement.

A figure in a README is a claim, and claims rot. This file recomputes each one
and asserts the text still says it, so changing the code without changing the
prose fails here rather than in somebody's reading.

Written after two stale figures reached main: a markdown formatter re-pads
tables on commit, so an edit matching the unformatted text silently did
nothing and the old number survived. A test does not care how the table is
padded.
"""

import re
import warnings
from pathlib import Path

import pytest

HERE = Path(__file__).parent
DOCS = {name: (HERE / name).read_text(encoding="utf-8")
        for name in ("README.md", "FINDINGS.md")}


def claimed(figure, where):
    """True when `figure` appears in that document."""
    return figure in re.sub(r"[ \t]+", " ", DOCS[where])


def assert_claimed(figure, what, *where):
    """Assert the figure appears in EVERY document named.

    Naming them individually matters. An earlier version accepted the figure
    in any document, which passes while one file is stale and another is
    right, and a stale file is exactly the failure this guards against.
    """
    assert where, "name the documents that carry this figure"
    stale = [name for name in where if not claimed(figure, name)]
    assert not stale, (
        f"{', '.join(stale)} no longer says {figure!r} for {what}; "
        f"recompute and update the prose"
    )


class TestSyllableFigures:
    def test_count_accuracy(self):
        import re as _re

        import cmudict

        import syllables as S
        ok = total = 0
        for word in cmudict.dict():
            if not _re.fullmatch(r"[a-z']+", word):
                continue
            n = S.cmu_syllable_count(word)
            if n is None:
                continue
            total += 1
            ok += len(S.syllabify(word)) == max(1, n)
        assert_claimed(f"{100 * ok / total:.1f}%", "count agreement with CMU",
                       "README.md", "FINDINGS.md")
        assert_claimed(f"{total:,}", "scoreable CMU entries", "README.md", "FINDINGS.md")

    def test_pyphen_alone_is_the_stated_baseline(self):
        import re as _re

        import cmudict

        import syllables as S
        ok = total = 0
        for word in cmudict.dict():
            if not _re.fullmatch(r"[a-z']+", word):
                continue
            n = S.cmu_syllable_count(word)
            if n is None:
                continue
            total += 1
            ok += len(S._pyphen_split(word)) == max(1, n)
        assert_claimed(f"{100 * ok / total:.1f}%", "pyphen's count agreement",
                       "README.md")


class TestCageFigures:
    def test_wing_audit(self):
        import analysis
        ok, bad, _ = analysis.audit_wings()
        assert_claimed(f"{ok} of {ok + bad}", "wing words obeying his rule", "FINDINGS.md")
        assert bad == 3, "three slips; if this moves, re-read the lines"

    def test_presentation_count(self):
        import cage
        total = sum(len(cage.presentations(line)) for _, line in cage.load())
        assert_claimed(f"{total}", "his spine presentations", "FINDINGS.md")

    def test_line_count(self):
        import cage
        assert_claimed(f"{len(cage.load())}", "his mesostic lines", "FINDINGS.md")
        # How much of his poem we hold. It rises as lines are read off the
        # book, so the prose has to move with it.
        assert_claimed(f"**{len(cage.load())} of the 233**",
                       "how much of his poem we hold", "FINDINGS.md")

    def test_slip_alternatives(self):
        """The alternatives are the point of the slips table, so they are checked.

        Two of the three slips fall past printed page 152, so they need the
        full text of the Cantos, which is not in this repository.
        """
        import trace as cage_trace

        import cage
        if cage.full_pound() is None:
            pytest.skip("needs reference/cantos_full_djvu.txt to place two slips")
        for word, _, _, _, permitted in cage_trace.slips():
            assert permitted, f"no alternative placed for the {word!r} slip"
            assert_claimed(f"{len(permitted)} words", f"alternatives to {word!r}",
                           "FINDINGS.md")
            for alternative in permitted:
                assert_claimed(f"`{alternative}`", f"an alternative to {word!r}",
                               "FINDINGS.md")

    def test_the_full_text_is_as_good_as_the_prose_says(self):
        """The scan supplying the later spans is measured, not assumed."""
        import collections
        import difflib

        import analysis
        import cage
        if cage.full_pound() is None:
            pytest.skip("needs reference/cantos_full_djvu.txt")
        clean = [cage.bare(w) for w in analysis.corpus_words(analysis.PP3_152)]
        scan = [cage.bare(w) for w in cage.full_pound()]
        # Compared over the overlap plus a margin, because the scan carries
        # front matter the corpus does not and the two never line up exactly.
        blocks = difflib.SequenceMatcher(
            None, clean, scan[:len(clean) + 3000], autojunk=False
        ).get_matching_blocks()
        agreed = 100 * sum(n for _, _, n in blocks) / len(clean)
        assert_claimed(f"**{agreed:.1f}%**", "the two scans agreeing", "FINDINGS.md")

        his = [cage.bare(w) for _, line in cage.load()
               for _, w in cage.presentations(line)]
        vocabulary = set(scan)
        found = 100 * sum(w in vocabulary for w in his) / len(his)
        assert_claimed(f"**{found:.1f}%**", "his words the scan holds", "FINDINGS.md")

        stray = 10000 * collections.Counter(scan)["m"] / len(scan)
        assert_claimed(f"**{stray:.0f}**", "stray m per 10,000 words", "FINDINGS.md")
        assert collections.Counter(clean)["m"] == 0, (
            "a standalone m in the clean text would make it a word of Pound's "
            "and the slips table drops it as scan damage"
        )

    def test_the_markup_table(self):
        """The verdict counts in the prose, against a live walk.

        Nothing watched this table and it went stale: four of its seven rows
        were wrong after two of his lines were read off the book.
        """
        import collections
        import trace as cage_trace
        rows, _ = cage_trace.walk(30)
        counts = collections.Counter(verdict for *_, verdict, _ in rows)
        for verdict in ("SPINE", "DECLINED", "SPENT", "BLOCKED", "PASSED",
                        "PRINTED", "TIED"):
            assert_claimed(f"| {counts[verdict]:,} |", f"{verdict} words",
                           "FINDINGS.md")
        forced = counts["BLOCKED"] + counts["SPENT"]
        assert_claimed(f"{100 * forced / len(rows):.0f}%",
                       "the share the rule forces", "FINDINGS.md")

    def test_rule_8_figures(self):
        """The wings, after printed_wings was mending."""
        import model

        spans, forced, decorated, bare, counts, outer = model.wing_fit()
        assert_claimed(f"**{forced}**", "spans rule 5 settles alone", "FINDINGS.md")
        assert_claimed(f"**{decorated}**", "spans he decorated", "FINDINGS.md")
        assert_claimed(f"**{decorated + bare}**", "spans he had a choice in",
                       "FINDINGS.md")
        assert_claimed(f"**{sorted(counts)[len(counts) // 2]}** word",
                       "the median wing", "FINDINGS.md")
        assert_claimed(f"**{max(counts)}**", "the longest wing in words",
                       "FINDINGS.md")
        assert_claimed(f"**{100 * outer:.0f}%**", "the share in the outer fifths",
                       "FINDINGS.md")
        assert spans == 1040

    def test_the_wing_lengths(self):
        """The 45-character limit is disproved by these three numbers."""
        import analysis
        lengths = sorted(analysis.wing_lengths())
        assert_claimed(f"{len(lengths)} non-empty wings", "his wings", "FINDINGS.md")
        assert_claimed(f"**{lengths[len(lengths) // 2]} characters**",
                       "the median wing", "FINDINGS.md")
        assert_claimed(f"**{lengths[-1]} characters**", "the longest wing", "FINDINGS.md")

    def test_agreement(self):
        import analysis
        compared, agreed, _ = analysis.agreement()
        assert_claimed(f"**{compared}**", "choices compared", "FINDINGS.md")
        assert_claimed(f"**{agreed} ({100 * agreed / compared:.0f}%)**", "where we match him",
                       "FINDINGS.md")

    def test_the_rate_spread_is_a_pull_toward_rare_words(self):
        """What the pooled test cancelled, and what it explains."""
        import model

        per_letter, r, t = model.rarity_pull()
        assert len(per_letter) == 9
        assert r > 0.6 and t > 2.5, f"r={r:.2f}, t={t:.2f}"
        assert per_letter["D"][1] < -6 and per_letter["A"][1] > 2, per_letter
        assert_claimed(f"**r={r:+.2f}**", "the correlation", "FINDINGS.md")
        prose = re.sub(r"[ \t]+", " ", DOCS["FINDINGS.md"])
        for letter, (rate, pull) in per_letter.items():
            assert f"| {letter} | {rate:.2f} | {pull:+.1f} |" in prose, letter

    def test_he_pulls_the_letters_toward_one_band(self):
        """Against a random pick from his own spans, not against nothing."""
        import model

        his, random_pick, z = model.band_pull(trials=400)
        assert z < -2.5, f"his {his:.2f}, random {random_pick:.2f}, z={z:.2f}"
        assert_claimed(f"**{his:.2f}**", "his spread", "FINDINGS.md")
        assert_claimed(f"**{random_pick:.2f}**", "the random spread",
                       "FINDINGS.md")

    def test_rule_7_is_not_one_draw(self):
        """What survives of the step 7 claim, and what does not.

        The second-copy count stays in the prose beside the null that
        undoes it, so neither can be quoted without the other.
        """
        import model

        reached, taken, naive, careful = model.second_copies()
        assert (reached, taken) == (252, 0)
        assert naive > 100 and careful < 6
        assert_claimed(f"**{reached}**", "second copies of a declined word",
                       "FINDINGS.md")
        (new_n, new_k), (old_n, old_k) = model.novelty()
        assert_claimed(f"**{100 * new_k / new_n:.0f}%**",
                       "unmarked candidates he takes", "FINDINGS.md")
        assert_claimed(f"**{100 * old_k / old_n:.0f}%**",
                       "already-marked candidates he takes", "FINDINGS.md")
        rates = model.letter_rates()
        assert_claimed(f"**{min(rates.values()):.2f}**", "his lowest rate",
                       "FINDINGS.md")
        assert_claimed(f"**{max(rates.values()):.2f}**", "his highest rate",
                       "FINDINGS.md")

    def test_rule_4_is_kept_on_words_and_mostly_on_syllables(self):
        """He states it on syllables; only the word claim is free of our cut."""
        import model

        repeats, here, both, pairs = model.rule_four_lapses()
        assert repeats == 0, "no word presents the same letter twice"
        assert len(pairs) == both
        assert_claimed(f"**{repeats if repeats else 1040}**",
                       "presentations with no word repeated", "FINDINGS.md")
        assert_claimed(f"**{here}**", "colliding pairs under our cutting",
                       "FINDINGS.md")
        assert_claimed(f"**{both}**", "lapses both cuttings agree on",
                       "FINDINGS.md")
        for letter, first, second in pairs:
            assert f"`{first}`/`{second}`" in DOCS["FINDINGS.md"], (
                f"{letter} {first}/{second} is not listed")

    def test_rule_4_does_not_change_what_he_takes(self):
        """A filling index moves which words reach him, not his willingness."""
        import model

        bands = model.rule_four_independent()
        rates = [share for _, share in bands]
        assert max(rates) - min(rates) < 0.05, (
            f"acceptance should not track depletion: {rates}")
        for count, share in bands:
            assert count > 50, f"band too small to read: {count}"
            assert_claimed(f"**{100 * share:.0f}%**",
                           "acceptance at that depletion", "FINDINGS.md")

    def test_rule_4_is_what_makes_his_reach_grow(self):
        """His index blocks more as it fills: distance climbs, tries do not."""
        import model

        early, late, blocked_t, distance_t, tried_t = model.rule_four_cost()
        assert blocked_t > 8 and distance_t > 3, (
            f"blocked t={blocked_t:.1f}, distance t={distance_t:.1f}")
        assert abs(tried_t) < 2, (
            f"how many he tries should not trend; t={tried_t:.1f}")
        assert_claimed(f"**{100 * early:.0f}%**", "candidates blocked early",
                       "FINDINGS.md")
        assert_claimed(f"**{100 * late:.0f}%**", "candidates blocked late",
                       "FINDINGS.md")

    def test_the_drift_is_the_source_not_him(self):
        """His first picks fall off, but mostly because Pound gets harder."""
        import model

        everything, ordinary, n = model.drift()
        assert everything < -4 and -2 < ordinary, (
            f"all spans z={everything:.2f}, ordinary-word spans z={ordinary:.2f}")
        assert n == 600

    def test_the_greek_is_coming_back(self):
        """Typed off the page, so the count is the progress of that work."""
        import analysis
        import cage

        words = analysis.pound()
        greek = sum(1 for word in words if cage._is_greek(word))
        corpus = analysis.corpus_words(analysis.PP3_152)
        known = {cage.bare(w) for w in corpus} | cage._other_words()
        import syllables
        known |= set(syllables._cmu())
        known |= {cage.bare(w) for _, line in cage.load() for w in line.split()}
        rubble = sum(
            1 for word in words[len(corpus):]
            if cage.bare(word) and cage.bare(word) not in known
            and not cage._is_greek(word)
            and sum(1 for c in word if c.isalpha() and c.isupper()) > 1)
        assert greek >= 299, f"Greek has gone backwards: {greek}"
        assert_claimed(f"**{greek}**", "words of real Greek", "FINDINGS.md")
        assert_claimed(f"**{rubble}**", "rubble still shaped like Greek",
                       "FINDINGS.md")

    def test_his_words_run_in_pounds_order(self):
        """Rule 1 asked of the words, not the margin references."""
        import analysis

        checked, agree, against = analysis.order_agreement()
        assert not against, f"against Pound's order: {against}"
        assert_claimed(f"**{checked}**", "lines checkable", "FINDINGS.md")
        assert_claimed(f"**{agree}**", "lines in order", "FINDINGS.md")

    def test_the_scan_is_corrected(self):
        """The repairs past page 152, measured before and after."""
        import analysis
        import cage

        bad, total = analysis.unreadable()
        was, before = analysis.unreadable(
            cage.pound(analysis.corpus_words(analysis.PP3_152)))
        assert (was, before) == (3147, 110023)
        assert (bad, total) == (1157, 112033)
        assert_claimed(f"**{was:,}** in {before:,}", "unreadable words before",
                       "FINDINGS.md")
        assert_claimed(f"**{bad:,}** in {total:,}", "unreadable words after",
                       "FINDINGS.md")

    def test_oracle_walk(self):
        import analysis
        rows, agreed, deviations = analysis.oracle_walk()
        assert_claimed(f"**{agreed} of {len(rows)}**", "first-try agreement", "FINDINGS.md")
        assert_claimed(f"**{deviations}**", "independent deviations", "FINDINGS.md")


class TestOutputFigures:
    @pytest.mark.parametrize("rule", ["100%", "50%", "0%"])
    def test_strictness_character_counts(self, rule):
        import mesostics
        before = mesostics.MESOSTIC_RULE, mesostics.WING_MODE
        try:
            mesostics.MESOSTIC_RULE = rule
            # The strictness table is about what the prohibition admits, so it
            # is measured with the draw off.
            mesostics.WING_MODE = "SHOW_ALL"
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                size = sum(len(line) for line in mesostics.generate_mesostic())
        finally:
            mesostics.MESOSTIC_RULE, mesostics.WING_MODE = before
        assert_claimed(f"{size} characters", f"output size at {rule}", "README.md")

    def test_the_sample_output_is_the_real_output(self):
        """The README prints the poem. It has to be the poem the code makes."""
        import mesostics
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            lines = mesostics.generate_mesostic()
        for line in lines:
            assert line in DOCS["README.md"], f"README no longer shows: {line[:60]}"
