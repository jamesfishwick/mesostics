"""Pin the agreement with Cage's published text.

The EZRA line is the one thing this implementation gets exactly right, so it
is worth a regression guard. The POUND line is the open problem.
"""

import collections
import os

import pytest

import cage


class TestParsing:
    def test_presentations_reads_marked_words_in_order(self):
        assert cage.presentations("and thEn with bronZe") == [
            ("E", "thEn"), ("Z", "bronZe")]

    def test_a_word_can_carry_two_spine_letters(self):
        # Cage does this three times across the piece.
        # His hyphen joins two of Pound's words here, so presentations splits
        # it: "sea" is on page 21 and "jauzionda" on page 22.
        assert cage.presentations("sEa-jauZionda motheR of yeArs") == [
            ("E", "sEa"), ("Z", "jauZionda"),
            ("R", "motheR"), ("A", "yeArs")]

    @pytest.mark.parametrize("line,expected", [
        ("and thEn with bronZe lance heads beaRing yet Arms", True),
        ("sheeP slain Of plUto stroNg praiseD", True),
        ("that fortunatEly just belonged to me", False),       # a neighbouring piece
        ("lished by the Crown Point Press, Oakland", False),   # headnote prose
        ("", False),
    ])
    def test_is_spine_line(self, line, expected):
        assert cage.is_spine_line(line) is expected

    def test_bare_ignores_case_and_punctuation(self):
        assert cage.bare("Arms,") == cage.bare("Arms") == "arms"


class TestAgreement:
    def test_the_ezra_line_matches_cage_exactly(self):
        rows = cage.compare()[:4]
        assert [letter for letter, *_ in rows] == list("EZRA")
        assert all(agree for *_, agree in rows), rows

    def test_the_pound_line_still_diverges(self):
        """Pinned so a change that fixes it is noticed rather than missed."""
        rows = cage.compare()[4:9]
        assert [letter for letter, *_ in rows] == list("POUND")
        assert not any(agree for *_, agree in rows), rows

    def test_the_divergence_begins_at_p(self):
        rows = cage.compare()
        first_bad = next(r for r in rows if not r[3])
        assert first_bad[0] == "P"
        assert cage.bare(first_bad[1]) == "sheep"

    def test_overall_score(self):
        rows = cage.compare()
        assert (sum(1 for *_, agree in rows if agree), len(rows)) == (4, 9)


class TestReference:
    def test_the_canto_i_pair_is_the_committed_reference(self):
        assert len(cage.CANTO_I) == 2
        assert cage.spine_words(cage.CANTO_I) == [
            "thEn", "bronZe", "beaRing", "Arms",
            "sheeP", "Of", "plUto", "stroNg", "praiseD"]

    def test_the_committed_pair_spells_the_spine(self):
        marked = "".join(letter for _, line in cage.CANTO_I
                         for letter, _ in cage.presentations(line))
        assert marked == cage.SPINE

    def test_load_falls_back_without_the_poem(self, monkeypatch):
        """Without his text, the one verified pair stands in for it."""
        monkeypatch.setattr(cage, "POEM_PATH", "/nonexistent/poem.tsv")
        assert cage.load() == cage.CANTO_I

    def test_a_lost_margin_is_marked_and_a_read_one_is_not(self):
        """64 lines carry the reference of the line above, so they are flagged.

        His references are per line, not per pair, so a line without one has
        lost it to the scan. Fine for any question about his text, wrong for
        any question about which page of Pound he was on.
        """
        margins = [margin for margin, _ in cage.load()]
        assert sum(not cage.reads_margin(m) for m in margins) == 64
        assert cage.reads_margin("3-4") and not cage.reads_margin("~109")
        assert cage.page("~109") == 109 and cage.page("3-4") == 3
        assert cage.page("?") is None


class TestAnalysis:
    """The measurements behind FINDINGS.md, pinned so the document stays true."""

    def test_cage_took_the_first_candidate_six_times_in_nine(self):
        import analysis
        ranks = [rank for _, _, rank, _, _ in analysis.candidate_ranks()]
        assert ranks == [1, 1, 1, 1, 3, 1, 2, 1, 2]

    def test_the_cascade_accounts_for_most_of_the_divergence(self):
        import analysis
        rows, agreed, deviations = analysis.oracle_walk()
        assert (len(rows), agreed, deviations) == (18, 11, 7)

    def test_cage_read_the_source_continuously(self):
        """His line 3 pulls "narrow" from page 4 and the rest from page 11."""
        import analysis
        words = [cage.bare(w) for w in analysis.corpus_words(analysis.PP3_11)]
        narrow, glazes = words.index("narrow"), words.index("glazes")
        assert narrow < 400, "narrow should sit in Canto I, on page 4"
        assert glazes > 1500, "glazes should sit on page 11"

    def test_the_prohibition_governs_printing_not_reading(self):
        """He walks past forbidden words in the source without printing them."""
        import itertools

        import analysis
        from syllables import extract_syllable_with_letter as syl
        words = analysis.corpus_words(analysis.PP3_11)
        index, cursor, picks = {}, 0, []
        for letter, wanted in zip(itertools.cycle(analysis.SPINE), analysis.CAGE_PP3_11):
            pos = next((i for i in range(cursor, len(words))
                        if letter in words[i].upper()
                        and cage.bare(words[i]) == wanted
                        and syl(words[i], letter) not in index.get(letter, [])), None)
            if pos is None:
                break
            picks.append((letter, pos))
            index.setdefault(letter, []).append(syl(words[pos], letter))
            cursor = pos + 1

        dirty = sum(
            any(set(w.upper()) & {l1, l2} for w in words[p1 + 1:p2])
            for (l1, p1), (l2, p2) in zip(picks, picks[1:])
        )
        assert (len(picks), dirty) == (18, 9)

    def test_he_takes_the_first_admissible_word_just_over_half_the_time(self):
        import analysis
        compared, agreed, unalignable = analysis.agreement()
        assert (compared, agreed, unalignable) == (1008, 461, 0)

    @pytest.mark.parametrize("lines", [2, 4, 16, 30])
    def test_the_trace_accounts_for_every_word(self, lines):
        """Every source word Cage covered gets exactly one verdict."""
        import trace as cage_trace
        rows, _ = cage_trace.walk(lines)
        positions = [p for _, p, _, verdict, _ in rows if verdict != "MISSING"]
        assert positions == sorted(positions), "the walk must run forward"
        assert len(positions) == len(set(positions)), "no word classified twice"
        assert positions == list(range(positions[0], positions[-1] + 1)), "no gaps"
        verdicts = {v for *_, v, _ in rows}
        assert verdicts <= {"SPINE", "BLOCKED", "PASSED", "PRINTED",
                            "TIED", "MISSING", "DECLINED", "SPENT"}

    def test_almost_every_word_is_placed(self):
        """A word he printed can usually be placed, because wings keep source order."""
        import trace as cage_trace
        rows, _ = cage_trace.walk(30)
        tied = sum(1 for *_, v, _ in rows if v == "TIED")
        assert (len(rows), tied) == (11257, 69)
        assert 100 * (len(rows) - tied) / len(rows) > 99

    def test_a_tie_is_provenance_not_an_open_decision(self):
        """Every tied word is one he printed, and the counts either side are known."""
        import re
        import trace as cage_trace
        rows, wings = cage_trace.walk(4)
        printed = {w for wing in wings for w in wing}
        ties = [r for r in rows if r[3] == "TIED"]
        assert ties
        for _, _, word, _, note in ties:
            assert cage.bare(word) in printed, "a tie must be a word he printed"
            mine, same, passed = map(int, re.findall(r"\d+", note))
            assert mine + passed == same, "the counts either side must add up"

    def test_an_unfindable_word_is_reported_not_dropped(self):
        """Silently skipping a row would make the totals a lie.

        Nothing in the first thirty lines is unplaceable any more, so this
        checks the reporting rather than any particular casualty: a row the
        walk cannot place carries MISSING and a position of -1, and the
        markup therefore accounts for every mark it was given.
        """
        import trace as cage_trace
        rows, _ = cage_trace.walk(30)
        missing = [r for r in rows if r[3] == "MISSING"]
        assert all(r[1] == -1 for r in missing)
        marks = sum(1 for r in rows if r[3] in ("SPINE", "MISSING"))
        assert marks == len(cage_trace.cage_choices()[:30 * 5])

    @pytest.mark.parametrize("lines", [2, 4, 30])
    def test_the_trace_renders_as_a_table(self, lines):
        """Ragged rows break a markdown table silently; so does exceeding 512 KB."""
        import trace as cage_trace
        rows, wings = cage_trace.walk(lines)
        text = cage_trace.as_markdown(rows, wings)

        tables, run = [], []
        for line in text.split("\n"):
            if line.startswith("|"):
                run.append(line)
            elif run:
                tables.append(run)
                run = []
        if run:
            tables.append(run)
        assert tables
        for table in tables:
            assert len({r.count("|") for r in table}) == 1, "ragged table"
        assert len(text.encode()) < 512 * 1024, "GitHub truncates beyond 512 KB"

    def test_collapsing_runs_loses_no_word(self):
        import trace as cage_trace
        rows, _ = cage_trace.walk(4)
        collapsed = sum(len(group) for _, _, group, _, _ in cage_trace.runs(rows))
        assert collapsed == len(rows)

    def test_declined_candidates_are_shown(self):
        """The words he could have used and did not are the whole question."""
        import trace as cage_trace
        rows, _ = cage_trace.walk(2)
        declined = [(w, note) for _, _, w, v, note in rows if v == "DECLINED"]
        assert ("Pallor", "could have presented P as 'pal'") in declined
        assert ("upon", "could have presented P as 'pon'") in declined

    def test_no_declined_word_was_printed_in_its_own_span(self):
        """It carries the letter in play, so printing it would break his rule.

        Per span, not globally: he prints "and" in many wings, and that says
        nothing about the "and" he declined forty spans later.
        """
        import trace as cage_trace
        rows, wings = cage_trace.walk(30)
        span, leaks, declined = 0, [], 0
        for _, _, word, verdict, _ in rows:
            if verdict in ("SPINE", "MISSING"):
                span += 1
            elif verdict == "DECLINED":
                declined += 1
                wing = wings[span] if span < len(wings) else []
                if cage.bare(word) in wing:
                    leaks.append(word)
        assert declined > 300, "the check must actually examine something"
        assert leaks == []

    def test_spent_is_his_rule_and_declined_is_his_choice(self):
        import trace as cage_trace
        rows, _ = cage_trace.walk(30)
        counts = collections.Counter(v for *_, v, _ in rows)
        assert (counts["DECLINED"], counts["SPENT"]) == (354, 63)

    def test_he_leans_away_from_source_capitals(self):
        import analysis
        higher, lower, _, p = analysis.within_span_preference(
            analysis.source_capitalised)
        assert (higher, lower) == (102, 170)
        assert p < 0.017, "below the Bonferroni threshold for three tests"

    def test_the_lean_is_a_bias_not_a_rule(self):
        """He takes capitalised words often enough that no rule can forbid them."""
        import analysis
        taken = analysis.cage_spine_words()
        caps = sum(analysis.source_capitalised(w) for w in taken)
        assert (caps, len(taken)) == (257, 1000)

    def test_pooling_across_spans_would_mislead(self):
        """More declined than taken, so a pooled count leans on the bigger group."""
        import trace as cage_trace
        rows, _ = cage_trace.walk(200)
        declined = sum(1 for *_, v, _ in rows if v == "DECLINED")
        taken = sum(1 for *_, v, _ in rows if v == "SPINE")
        assert declined > taken

    def test_walking_past_a_word_does_not_burn_it(self):
        """README rule 4 once claimed the opposite. Cage refutes it 19 times."""
        import trace as cage_trace
        rows, _ = cage_trace.walk(200)
        seen, reused = {}, []
        for letter, _, word, verdict, _ in rows:
            if verdict == "DECLINED":
                seen.setdefault(letter, set()).add(cage.bare(word))
            elif verdict == "SPINE" and cage.bare(word) in seen.get(letter, ()):
                reused.append((letter, cage.bare(word)))
        assert len(reused) == 19
        assert ("E", "paper") in reused

    def test_the_45_character_wing_limit_never_binds(self):
        """Secondary sources give it as a rule. His text never approaches it."""
        import analysis
        lengths = analysis.wing_lengths()
        assert len(lengths) > 450
        assert max(lengths) == 27, "if this ever passes 45 the limit may be real"
        assert sorted(lengths)[len(lengths) // 2] == 4

    def test_rule_four_holds_without_exception(self):
        """997 presentations, no word ever presenting the same letter twice.

        A 400 dpi re-read once suggested one breach, "Pit" presenting P twice.
        That was its own duplicated line: the reading used here, whose words
        come from the text layer, has the line once.
        """
        import collections
        pairs = [(letter, cage.bare(word))
                 for _, line in cage.load()
                 for letter, word in cage.presentations(line)]
        repeats = {k: v for k, v in collections.Counter(pairs).items() if v > 1}
        assert repeats == {}
        # The count itself lives in FINDINGS, where test_documented_figures
        # recomputes it: it rises every time a line is read off the book, and
        # a number frozen here would fail on a correction that is right.
        assert len(pairs) > 900

    def test_a_word_may_present_different_letters(self):
        """Rule 4 is per letter, so the same word elsewhere is allowed."""
        import collections
        words = [cage.bare(w) for _, line in cage.load()
                 for _, w in cage.presentations(line)]
        reused = {k: v for k, v in collections.Counter(words).items() if v > 1}
        assert len(reused) > 30, "he reuses words across letters freely"

    def test_the_slips_are_recorded_in_the_markup(self):
        """Three words he printed that his own rule forbade."""
        import trace as cage_trace
        found = cage_trace.slips()
        assert [w for w, *_ in found] == ["in", "bull-dog", "in"]
        assert [c for _, c, *_ in found] == ["N", "U", "N"]
        table = cage_trace.as_slips(found)
        assert table.count("|") >= 5 * (len(found) + 2)

    def test_every_line_on_his_pages_is_accounted_for(self):
        """No line of his is unexplained: each is one of five things.

        The poem's length was recorded here as 363 until the pages were
        counted, because the extraction sliced the book from his title to the
        next titled section and swept in the piece printed after his.
        Counting the buckets is what caught it, so the buckets are what this
        asserts.
        """
        import re
        import subprocess
        pdf = os.path.expanduser("~/Downloads/Cage_John_X_Writings_78-82.pdf")
        if not os.path.exists(pdf):
            pytest.skip("needs a copy of X: Writings '79-'82")
        text = subprocess.run(
            ["pdftotext", "-layout", "-f", "115", "-l", "121", pdf, "-"],
            check=True, capture_output=True, text=True).stdout

        corrections = {}
        if os.path.exists(cage.CORRECTIONS_PATH):
            with open(cage.CORRECTIONS_PATH, encoding="utf-8") as source:
                corrections = dict(
                    row.split("\t", 1) for row in source.read().splitlines()
                    if "\t" in row and not row.startswith("#"))

        headnote = ("To write", "which I", "Finnegans", "between two",
                    "negans Wake", "the name and")
        counts = collections.Counter()
        for raw in text.split("\n"):
            line = raw.rstrip()
            margin = re.search(r"\s{3,}(\S{1,7})\s*$", line)
            if margin:
                line = line[:margin.start()]
            line = " ".join(line.split())
            if not line:
                continue
            line = corrections.get(line, line)
            if line.startswith(headnote):
                counts["headnote"] += 1
            elif line.startswith("W R I"):
                counts["title"] += 1
            elif re.fullmatch(r"\d{3}|no", line):
                counts["page number"] += 1
            elif cage.is_spine_line(line) or cage.restore_capitals(line):
                counts["spine line"] += 1
            else:
                counts["left over"] += 1

        assert counts["headnote"] == 6, "his prose note runs to six lines"
        assert counts["title"] == 1
        # 109 and 115 sit at the right margin and go with the references.
        assert counts["page number"] == 3
        assert counts["spine line"] == len(cage.load())
        # One line he left unfinished, one he mis-marked. Both are his.
        assert counts["left over"] == 2
        assert sum(counts.values()) == 243

    def test_he_never_reads_backwards(self):
        """Rule 1, with the one apparent exception accounted for.

        The reference falls once, from 421 to 2. Those seven lines are
        Italian, from Cantos LXXII and LXXIII, which are printed with their
        own pagination; he reads them in place and rejoins at 425.
        """
        pages = [cage.page(margin) for margin, _ in cage.load()]
        assert all(page is not None for page in pages)
        drops = [i for i in range(1, len(pages)) if pages[i] < pages[i - 1]]
        assert drops == [151], "one fall, into the separately paginated Italian"
        start = drops[0]
        stop = next(i for i in range(start, len(pages))
                    if pages[i] >= pages[start - 1])
        assert (stop - start, pages[start], pages[stop]) == (7, 2, 425)
        outside = [p for i, p in enumerate(pages) if not start <= i < stop]
        assert all(b <= a for b, a in zip(outside, outside[1:]))
        assert (outside[0], outside[-1]) == (3, 781)

    def test_two_readings_of_his_pages_agree_about_the_slips(self):
        """A breach of his own rule is the kind of claim that wants a witness.

        The two readings are taken by different means and have different word
        errors, so agreeing on every word and every mark of a line is not
        something either could do alone.
        """
        import analysis
        second = cage.load_second_reading()
        if not second:
            pytest.skip("needs reference/by_ocr.tsv, the 400 dpi reading")
        spelled = {" ".join(cage.bare(w) for w in line.split()): line
                   for _, line in second}
        _, _, found = analysis.audit_wings()
        for line, word, carried in found:
            other = spelled.get(" ".join(cage.bare(w) for w in line.split()))
            assert other, f"the second reading has no line matching {line!r}"
            assert ([c for w in other.split() for c in w if c.isupper()]
                    == [c for w in line.split() for c in w if c.isupper()]), other
            assert word in other.split(), f"{word!r} is not in {other!r}"

    def test_each_slip_carries_what_the_rule_allowed_instead(self):
        """The rule left him words every time, and the table has to name them.

        A slip's span is found by matching its line's whole spine sequence in
        Pound, so the two past printed page 152 need his full text.
        """
        import trace as cage_trace

        import cage
        if cage.full_pound() is None:
            pytest.skip("needs reference/cantos_full_djvu.txt to place two slips")
        for word, carried, _, _, permitted in cage_trace.slips():
            assert permitted, f"no alternative placed for the {word!r} slip"
            # An alternative that carries the letter in play would have been
            # the same breach, and a lone "m" is the scan's reading of "in".
            for alternative in permitted:
                assert carried not in alternative.upper(), alternative
                assert cage.bare(alternative) != "m", alternative

    def test_a_slip_is_not_guessed_from_the_source_walk(self):
        """Matching a slip to a source word means matching "in" by spelling.

        An earlier version did that and reported 152 slips where there are 3.
        """
        import trace as cage_trace
        rows, _ = cage_trace.walk(30)
        assert "SLIP" not in {verdict for *_, verdict, _ in rows}
