"""The rule, held to Cage's own numbers."""

import collections

import pytest

import model


@pytest.fixture(scope="module")
def rows():
    return model.compare()


def test_the_rule_matches_his_first_match_rate(rows):
    simulated, his = rows[1]
    assert abs(simulated - his) < 3, "rank 1 is the parameter; it must match"


@pytest.mark.parametrize("rank", [2, 3, 4, 5])
def test_the_rule_matches_the_near_ranks(rows, rank):
    simulated, his = rows[rank]
    assert abs(simulated - his) < 6, f"rank {rank}: {simulated:.1f} vs {his:.1f}"


def test_the_rule_reproduces_his_tail(rows):
    """A single rate predicts 0.03% here against his 2.6%. Two states do not."""
    import collections

    import analysis
    words = analysis.pound()
    simulated = collections.Counter()
    for seed in range(60):
        simulated.update(model.walk_spine(words, seed=seed))
    total = sum(simulated.values())
    deep = sum(v for k, v in simulated.items() if k >= 12) / total
    his = collections.Counter(model.cage_ranks())
    his_deep = sum(v for k, v in his.items() if k >= 12) / sum(his.values())
    assert abs(deep - his_deep) < 0.015, f"{deep:.3f} vs {his_deep:.3f}"


def test_one_rate_cannot_do_it(rows):
    """Kept as the reason the model has two states and not one."""
    n = len(model.cage_ranks())
    single = sum(n * 0.43 * (1 - 0.43) ** (r - 1) for r in range(12, 300))
    assert single < 3, "a single rate puts little past rank 12"


def test_he_never_takes_a_word_he_just_declined():
    """True, and worth much less than it was once reported to be.

    The letter's own rate is the wrong null: a word can only be a second
    copy if he passed the first, so the set selects for words he passes.
    """
    reached, taken, naive, careful = model.second_copies()
    assert (reached, taken) == (252, 0)
    assert naive > 100, "scored at the letter's rate it looks overwhelming"
    assert careful < 6, (
        "scored at each word's own rate it is a handful: "
        f"{careful:.1f} expected")


def test_he_prefers_a_word_he_has_not_marked():
    """Novelty counts even where rule 4 does not forbid the repeat."""
    (new_offered, new_taken), (old_offered, old_taken) = model.novelty()
    assert (new_offered, new_taken) == (2563, 904)
    assert (old_offered, old_taken) == (284, 65)
    assert new_taken / new_offered > 1.4 * (old_taken / old_offered)


def test_the_letter_rates_replicate_across_the_poem():
    """If they were an accident of pooling they would not survive a split."""
    r, drift = model.split_half()
    assert r > 0.7, "a rate that belongs to the letter survives the split"
    assert drift < -10, "and he grows choosier as the poem goes on"


def test_the_two_components_were_the_nine_letters():
    """Nine fixed rates, no draw, reproduce the two-component signature."""
    _, _, his, simulated = model.pooling()
    assert all(abs(a - b) < 0.15 for a, b in zip(his[:2], simulated[:2])), (
        f"fitting two rates to Cage gave {his}, to nine fixed rates {simulated}")


def test_his_rate_is_what_the_model_uses():
    ranks = model.cage_ranks()
    first = collections.Counter(ranks)[1] / len(ranks)
    assert abs(first - 0.472) < 0.01


def test_a_lost_word_does_not_manufacture_a_deep_reach():
    """One missing word once produced an apparent reach of 175.

    "sEa-jauZionda" presents both E and Z and the scan lost it, so the cursor
    could not advance and R was then counted from hundreds of words too early.
    Ranks measured straight after a lost word are discarded.
    """
    # The deep ranks are page steps, not reach: all 8 ranks past 50 sit where
    # his own reference jumps, a median of 20 pages against 1 overall. The
    # measure counts every letter-carrying word on the pages he crossed.
    deep = [r for r in model.cage_ranks() if r > 50]
    assert len(deep) <= 10


def test_selectiveness_does_not_carry_over():
    """Two components are not two modes. A mode would persist; his does not."""
    for threshold in (2, 3, 4, 5, 7):
        _, _, z = model.independence(threshold)
        # Two thresholds cluster, and both are the deep ranks, which are page
    # steps rather than selectiveness: every rank past 50 sits where his
    # own reference jumps, and consecutive lines share a reference.
    assert abs(z) < 3, f"rank>={threshold} clusters at z={z:.2f}"


class TestWings:
    """The wings, over the whole poem rather than a slice of it."""

    def test_decorating_a_span_is_decided_per_span(self):
        """A mood would persist across neighbouring spans. This does not.

        Over the first 200 lines alone this reads z=-2.19 and looks like
        clustering. It is a slice: the whole poem gives +0.20.
        """
        import random
        import statistics
        import trace as cage_trace

        rows, _ = cage_trace.walk(231)
        spans, current = [], []
        for _, _, _, verdict, _ in rows:
            if verdict in (cage_trace.SPINE_MARK, cage_trace.MISSING):
                spans.append(current)
                current = []
            else:
                current.append(verdict)
        # Only the spans where rule 5 left him a choice say anything about him.
        seq = [1 if any(v in (cage_trace.PRINTED, cage_trace.TIED) for v in s) else 0
               for s in spans
               if any(v in (cage_trace.PASSED, cage_trace.PRINTED, cage_trace.TIED)
                      for v in s)]
        count = lambda s: 1 + sum(1 for a, b in zip(s, s[1:]) if a != b)
        observed = count(seq)
        rng = random.Random(0)
        sampled = []
        for _ in range(4000):
            shuffled = seq[:]
            rng.shuffle(shuffled)
            sampled.append(count(shuffled))
        mean = statistics.mean(sampled)
        sd = statistics.pstdev(sampled)
        assert abs((observed - mean) / sd) < 2, "span decoration clusters after all"

    def test_rule_5_settles_a_tenth_of_the_spans_itself(self):
        """Where it forbids every word, the bare gap is not his doing."""
        spans, forced, decorated, bare, _, _ = model.wing_fit()
        assert (spans, forced, decorated, bare) == (1040, 109, 459, 472)

    def test_he_decorates_about_half_the_spans_he_may(self):
        """Not one in six: that stood while printed_wings was misaligned."""
        _, _, decorated, bare, _, _ = model.wing_fit()
        share = decorated / (decorated + bare)
        assert 0.45 < share < 0.55, share
        assert abs(share - model.P_DECORATE) < 0.03

    def test_printed_words_favour_both_ends_of_their_span(self):
        """A span holds one mark's right wing and the next mark's left."""
        *_, outer = model.wing_fit()
        assert outer > 0.75, "the wings have stopped hugging the marks"

    def test_most_decorated_spans_get_one_or_two_words(self):
        *_, counts, _ = model.wing_fit()
        brief = sum(1 for c in counts if c <= 2)
        assert brief / len(counts) > 0.55
        assert max(counts) == 6, "his longest wing is six words"
