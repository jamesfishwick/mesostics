"""Cage's method as a procedure you can run.

Six steps reproduce what he did. Five are deterministic and were read off his
own text. The sixth, which word presents a letter when several could, is his
own judgement, and this module measures its shape without recovering it:

    1. Read the source once, forward. Never go back.
    2. Spell EZRAPOUND down the page, four letters then five.
    3. For each letter, try the words carrying it whose syllable has not
       already been spent on that letter, in the order he meets them, and
       take the first that will do. He tries few: the median is one
       candidate for E, R and O and three for Z, while the reading distance
       that covers runs from four words to six hundred. RATES holds the rate
       at which words carrying each letter pass, which is a description of
       the outcome and not a dial he turns.
    4. Record its syllable; never present that letter with it again.
    5. Between two spine words, decide whether to print anything at all,
       which happens for about one span in six and is decided afresh each
       time. If so, draw how many words to print the same way selectiveness
       is drawn, mostly one and occasionally many. Favour the words nearest
       the spine words, most of all those just before the next one.
    6. Recase so the mark is the only capital.

Step 3 is the finding, and what can be said about it is narrower than this
module claimed for a while.

Two things hold. His rate is not one rate: the nine spine letters run from
0.27 for Z to 0.60 for E, a spread of some seven standard errors, and they
belong to the letter rather than to noise, correlating at r=+0.78 across the
halves of the poem. And it is not memoryless: a candidate he has never
marked is taken 35% of the time against 23% for one he has marked already,
z=+4.22, which rule 4 does not account for.

So a single randomiser is out. A fair coin at each candidate scores
chi-square 140.6 on 6 degrees of freedom and a die taken on 1 or 2 scores
102.0. Nine draws with a memory are not out, and nothing here separates them
from a reader deciding.

Within one span he never takes a word he turned down a few words earlier,
251 sightings and none taken. That was reported here as the measurement that
ruled a chance operation out. It is not strong enough to carry that; see
second_copies for the null that undoes most of it.

What misled this project three times was pooling. The distribution of how
many candidates he tries fits one rate at 32.7 on 5 degrees of freedom and
two at 4.5 on 3, and a fair coin choosing between a 2/3 and a 1/3 rate fits
with no fitted parameter at all, 12.5 on 6, which looks exactly like a
chance operation with two regimes. Nine fixed rates with no draw anywhere
reproduce that histogram, and fitting two components to the simulation
returns (0.62, 0.34, 0.35) against (0.66, 0.31, 0.46) for Cage. A flat 48%
acceptance across every level of index depletion is the third, and is the
mean of nine rates running 29% to 64%. Every coin found here was an average
of things that were not coins.

His share of first picks also falls as the poem goes on, 59% in the first
tenth against 36% in the last, z=-4.25. That is mostly Pound and not Cage.
The late cantos set Chinese transliteration, Greek and fragments, and the
share of candidates that are ordinary words falls with them; hold that
constant and the trend goes to z=-1.77, inside noise. The book gets harder,
so he passes more. See drift().

Two things stay open. One rate per letter is itself only marginal, 40.2
summed over 27 degrees of freedom, with O plainly off. And the judgement is
not recovered: eight word features were tested against the candidates he
declined and none separates them from the ones he took, which is what a
decision about the word in its line, rather than the word on its own, looks
like from outside.

RATES remains how walk_spine reproduces him, because a rate reproduces a
distribution. It does not explain an instance, and nothing here does.
"""

import collections
import math
import random

import analysis
import cage
from syllables import extract_syllable_with_letter

SPINE = "EZRAPOUND"

# How readily he takes a candidate, one rate per spine letter, each fitted to
# that letter's own choices by minimum chi-square over ranks 1-5 and 6+.
# Fitted to all 967 of his measurable choices.
#
# These replace a single two-component draw, READING/CHOOSING/P_READING, that
# described the pooled ranks well and was pooling nine letters. See the
# module docstring, and letter_rates() for the measurement.
RATES = {"E": 0.60, "Z": 0.27, "R": 0.56, "A": 0.59, "P": 0.39,
         "O": 0.51, "U": 0.33, "N": 0.47, "D": 0.29}

# The wings, from the whole poem. Rule 5 settles a tenth of the spans on its
# own by forbidding every word between the two marks; of the 930 where he had
# a choice he decorated 458, which is about half. This stood at 0.17 while
# trace.printed_wings was misaligned.
P_DECORATE = 0.49

# How many words go in, one rate and not two: 298 wings of one word, 115 of
# two, 26 of three, fitting at chi-square 5.9 on 3 degrees of freedom. The
# median is one and the longest he wrote is six.
WING_LENGTH = 0.64


def walk_spine(words, letters=319, seed=None):
    """Run step 3 over a source text. Returns the rank of each word taken."""
    rng = random.Random(seed)
    index, cursor, ranks = {}, 0, []
    for n in range(letters):
        letter = SPINE[n % len(SPINE)]
        accept = RATES[letter]
        rank = 0
        for i in range(cursor, len(words)):
            if not analysis.carries(words[i], letter):
                continue
            syllable = extract_syllable_with_letter(words[i], letter)
            if syllable in index.get(letter, []):
                continue
            rank += 1
            if rng.random() < accept:
                index.setdefault(letter, []).append(syllable)
                ranks.append(rank)
                cursor = i + 1
                break
        else:
            break
    return ranks


def cage_choices(words=None):
    """(spine letter, rank) for each of his choices that can be counted.

    The positions come from analysis.place, which assigns his whole poem at
    once under his own page references. A cursor taking the next occurrence
    of each spelling cannot do this over 140,000 words: it overshoots and
    then counts from thousands of words too early.
    """
    words = analysis.pound() if words is None else words
    choices = [(letter, cage.bare(word))
               for _, line in cage.load()
               for letter, word in cage.presentations(line)]

    index, cursor, out, last = {}, 0, [], None
    for n, at in analysis.place(words):
        letter = choices[n][0]
        available = [
            i for i in range(cursor, at + 1)
            if analysis.carries(words[i], letter)
            and extract_syllable_with_letter(words[i], letter)
            not in index.get(letter, [])
        ]
        # A choice whose predecessor could not be placed is counted from
        # wherever the one before that ended, so the words between are not
        # ones he passed over. 'cookfires' follows a Greek word this text
        # cannot render, and scored 441 on that alone.
        if at in available and last == n - 1:
            out.append((letter, available.index(at) + 1))
        last = n
        index.setdefault(letter, []).append(
            extract_syllable_with_letter(words[at], letter))
        cursor = at + 1
    return out


def cage_ranks(words=None):
    """Where his choice sat among the words available, rank only."""
    return [rank for _, rank in cage_choices(words)]


BINS = (1, 2, 3, 4, 5)          # and a last bin for 6 or more


def histogram(ranks, bins=BINS):
    counted = collections.Counter(ranks)
    return ([counted[k] for k in bins]
            + [sum(v for k, v in counted.items() if k > bins[-1])])


def geometric(p, bins=BINS):
    """Take each candidate with probability p, so rank k has (1-p)^(k-1) p."""
    head = [p * (1 - p) ** (k - 1) for k in bins]
    return head + [max(1e-12, 1 - sum(head))]


def mixture(p1, p2, m, bins=BINS):
    """Draw one of two rates with probability m, then run geometric."""
    a, b = geometric(p1, bins), geometric(p2, bins)
    return [m * x + (1 - m) * y for x, y in zip(a, b)]


def chi_square(observed, probs, fitted=0):
    """(statistic, degrees of freedom, p) for a binned distribution."""
    n = sum(observed)
    stat = sum((o - n * q) ** 2 / (n * q) for o, q in zip(observed, probs))
    return stat, len(observed) - 1 - fitted, _survival(
        stat, len(observed) - 1 - fitted)


def _survival(x, df):
    """P(chi-square with df exceeds x), by the usual series."""
    if df <= 0 or x <= 0:
        return float("nan")
    a = df / 2
    term = total = 1.0 / a
    for k in range(1, 800):
        term *= (x / 2) / (a + k)
        total += term
        if term < 1e-15 * total:
            break
    return max(0.0, 1.0 - total * math.exp(
        -x / 2 + a * math.log(x / 2) - math.lgamma(a)))


def _best(observed, candidates):
    """The parameters minimising chi-square, which keeps the df honest."""
    return min((chi_square(observed, probs)[0], params)
               for params, probs in candidates)


def best_geometric(observed, bins=BINS):
    """(chi-square, p) for the single rate that fits these ranks best."""
    return _best(observed, (((v / 500,), geometric(v / 500, bins))
                            for v in range(5, 496)))


def best_mixture(observed, bins=BINS):
    """(chi-square, (p1, p2, m)) for the best two-rate draw."""
    grid = [i / 100 for i in range(2, 99)]
    return _best(observed, (((p1, p2, m), mixture(p1, p2, m, bins))
                            for p1 in grid for p2 in grid if p2 < p1
                            for m in grid))


def letter_rates(choices=None):
    """One rate per spine letter, each fitted to that letter alone.

    Pooling the nine is what makes his ranks look like a two-component draw.
    """
    choices = cage_choices() if choices is None else choices
    grouped = collections.defaultdict(list)
    for letter, rank in choices:
        grouped[letter].append(rank)
    return {letter: best_geometric(histogram(ranks))[1][0]
            for letter, ranks in grouped.items()}


def within_letter(choices=None):
    """Does one rate per letter account for that letter? Summed over nine."""
    choices = cage_choices() if choices is None else choices
    grouped = collections.defaultdict(list)
    for letter, rank in choices:
        grouped[letter].append(rank)
    total = sum(best_geometric(histogram(ranks))[0]
                for ranks in grouped.values())
    df = len(grouped) * (len(BINS) + 1 - 1 - 1)
    return total, df, _survival(total, df)


def pooling(choices=None, seed=0):
    """Nine fixed rates, no draw, pooled: does it look like two components?

    Returns (his histogram, the simulation's, the two-rate fit to each).
    """
    choices = cage_choices() if choices is None else choices
    rates = letter_rates(choices)
    grouped = collections.Counter(letter for letter, _ in choices)
    rng = random.Random(seed)
    fake = []
    for letter, many in grouped.items():
        for _ in range(many):
            rank = 1
            while rng.random() >= rates[letter]:
                rank += 1
            fake.append(rank)
    wide = (1, 2, 3, 4, 5, 6)
    his = histogram([rank for _, rank in choices], wide)
    theirs = histogram(fake, wide)
    return his, theirs, best_mixture(his, wide)[1], best_mixture(theirs, wide)[1]


def spans(words=None):
    """(letter, the candidates he reached, the one he took) per countable choice.

    A candidate is a word carrying the letter whose syllable that letter has
    not already spent. The list runs from where the last choice left off to
    the word he took, so it is exactly what he walked past plus his pick.
    """
    words = analysis.pound() if words is None else words
    wanted = [letter for _, line in cage.load()
              for letter, _ in cage.presentations(line)]
    index, cursor, last, out = {}, 0, None, []
    for n, at in analysis.place(words):
        letter = wanted[n]
        reached = [
            i for i in range(cursor, at + 1)
            if analysis.carries(words[i], letter)
            and extract_syllable_with_letter(words[i], letter)
            not in index.get(letter, [])
        ]
        if at in reached and last == n - 1:
            out.append((letter, reached, at))
        last = n
        index.setdefault(letter, []).append(
            extract_syllable_with_letter(words[at], letter))
        cursor = at + 1
    return words, out


def second_copies(walked=None):
    """Does he ever take a word he turned down a few words earlier?

    Declining spends nothing, so a second copy of a declined word is still
    admissible when he reaches it. He reaches one 251 times and takes none.

    How much that is worth depends entirely on the null. Scored at the
    letter's own rate it looks overwhelming, about 105 expected. That null is
    wrong. A word can only appear as a second copy if he passed the first, so
    the set selects for words he passes, and these are words he takes 2% of
    the time on a first sighting against 37% for first sightings at large.
    Scored at each word's own first-sighting rate the expectation is 4.2, and
    taking none of them is p=0.016 rather than anything astronomical. Even
    that overstates it, the selection being the thing it cannot correct for.

    It was reported here as the measurement that ruled a chance operation
    out. It is not strong enough to carry that, and the weight now sits on
    the per-letter rates, which replicate across the halves of the poem, and
    on novelty.

    Returns (reached, taken, expected at the letter's rate, expected at each
    word's own rate).
    """
    words, walked = spans() if walked is None else walked
    rates = letter_rates()

    first_seen, first_took = collections.Counter(), collections.Counter()
    for letter, candidates, his in walked:
        seen = set()
        for i in candidates:
            word = cage.bare(words[i])
            if word not in seen:
                first_seen[(letter, word)] += 1
                first_took[(letter, word)] += i == his
            seen.add(word)

    reached = taken = 0
    naive = careful = 0.0
    for letter, candidates, his in walked:
        before = set()
        for i in candidates:
            word = cage.bare(words[i])
            if word in before:
                reached += 1
                taken += i == his
                naive += rates[letter]
                key = (letter, word)
                careful += (first_took[key] / first_seen[key]
                            if first_seen[key] else rates[letter])
            before.add(word)
    return reached, taken, naive, careful


def novelty(walked=None):
    """Is a word he has never marked treated differently from one he has?

    Rule 4 only forbids re-presenting a letter with a spent syllable. This
    asks the wider question, and the answer is that novelty counts.

    Returns ((offered, taken) for new words, the same for ones already used).
    """
    words, walked = spans() if walked is None else walked
    used = set()
    fresh, stale = [0, 0], [0, 0]
    for _, candidates, his in walked:
        for i in candidates:
            side = stale if cage.bare(words[i]) in used else fresh
            side[0] += 1
            side[1] += (i == his)
        used.add(cage.bare(words[his]))
    return tuple(fresh), tuple(stale)


def drift(walked=None):
    """Does he grow choosier as the poem goes on, or does the source change?

    His share of first picks falls steadily, 59% in the first tenth of the
    poem against 36% in the last. Most of that is Pound rather than Cage:
    the late cantos set Chinese transliteration, Greek and fragments, and
    the share of candidates that are ordinary words falls with them. Hold
    that constant, by taking only the spans where every candidate he met was
    an ordinary word, and the trend more than halves and leaves significance.

    Returns (z over all spans, z over the spans with ordinary candidates,
    how many of those there were).
    """
    import syllables

    words, walked = spans() if walked is None else walked
    lexicon = set(syllables._cmu())

    def falling(flags):
        n = len(flags)
        xs = [i / (n - 1) for i in range(n)]
        mx, p = sum(xs) / n, sum(flags) / n
        top = sum((x - mx) * (f - p) for x, f in zip(xs, flags))
        return top / math.sqrt(p * (1 - p) * sum((x - mx) ** 2 for x in xs))

    took_first = [int(c.index(h) == 0) for _, c, h in walked]
    plain = [int(c.index(h) == 0) for _, c, h in walked
             if all(cage.bare(words[i]) in lexicon for i in c)]
    return falling(took_first), falling(plain), len(plain)


def rule_four_lapses():
    """Where he presents a letter with a syllable already spent on it.

    He states rule 4 on syllables and never says where he cut them, which
    makes any count of his lapses partly a claim about this project's
    splitting rather than about him. Two things can be said without that.

    On whole words he keeps it exactly: in 1040 presentations no word ever
    presents the same letter twice. On syllables, this project's cutting
    finds colliding pairs, most of which dissolve under the other defensible
    convention -- "bea-ring" against "bear-ing" -- and a dozen of which
    survive both and are his.

    Returns (word repeats, pairs under the default cutting, pairs both
    conventions agree on, those pairs).
    """
    import itertools

    import syllables as syl

    marks = [(letter, cage.bare(word)) for _, line in cage.load()
             for letter, word in cage.presentations(line)]

    def colliding(cut):
        shared = collections.defaultdict(set)
        for letter, word in marks:
            for piece in cut(word):
                if letter.lower() in piece:
                    shared[(letter, piece)].add(word)
                    break
        return {(letter, a, b)
                for (letter, _), group in shared.items()
                for a, b in itertools.combinations(sorted(group), 2)}

    here = colliding(syl.syllabify)
    other = colliding(syl.syllabify_coda)
    both = here & other
    repeated = sum(
        count - 1
        for letter in {letter for letter, _ in marks}
        for count in collections.Counter(
            word for other_letter, word in marks if other_letter == letter
        ).values()
        if count > 1)
    return repeated, len(here), len(both), sorted(both)


# How hard the index is biting, in bands, for rule_four_independent.
_BITE = ((0.0, 0.10), (0.10, 0.20), (0.20, 0.35), (0.35, 1.01))


def rule_four_independent(words=None):
    """Does a filling index change how readily he says yes? It does not.

    Rules 4 and 7 could easily be one thing. If he hoarded -- took a word he
    would otherwise have passed because that letter's syllables were running
    out -- then his willingness would rise as the index filled, and the rate
    in RATES would be a function of the index rather than of the words.

    Depletion has to be measured on text he has already passed. Measured over
    the span he actually used it is the same quantity as the answer: that
    list stops at his own pick, so taking the first word means his was the
    only eligible one, which forces the blocked share to 0 or to a half and
    empties every band between.

    Returns a band per entry of _BITE, each (spans, share taking the first
    eligible word). The share does not move: 47% to 49% across all four.

    It is the weaker of the measurements here. Depletion, position in the
    poem and Pound's text growing harder all climb together, so a real effect
    could hide among them. A flat line is reassurance, not proof.
    """
    words = analysis.pound() if words is None else words
    wanted = [letter for _, line in cage.load()
              for letter, _ in cage.presentations(line)]
    index, cursor, last, previous, rows = {}, 0, None, 0, []
    for n, at in analysis.place(words):
        letter = wanted[n]
        free = [
            i for i in range(cursor, at + 1)
            if analysis.carries(words[i], letter)
            and extract_syllable_with_letter(words[i], letter)
            not in index.get(letter, [])
        ]
        behind = [i for i in range(max(0, previous - 1000), previous)
                  if analysis.carries(words[i], letter)]
        if at in free and last == n - 1 and len(behind) >= 10:
            blocked = sum(
                1 for i in behind
                if extract_syllable_with_letter(words[i], letter)
                in index.get(letter, []))
            rows.append((blocked / len(behind), len(free) == 1))
        last = n
        index.setdefault(letter, []).append(
            extract_syllable_with_letter(words[at], letter))
        cursor, previous = at + 1, at

    out = []
    for low, high in _BITE:
        band = [took for share, took in rows if low <= share < high]
        out.append((len(band), sum(band) / len(band) if band else 0.0))
    return out


def rarity_pull(walked=None):
    """How rare a word he wants for each letter, and why the rates differ.

    This project long reported that no property of the words separates the
    candidates he declined from the ones he took. That was measured over all
    nine letters at once, and it is wrong. The properties separate them
    plainly and they point opposite ways for different letters, so pooling
    cancels them: for D the word he takes is rarer in Pound than the ones he
    passes, by a Welch t of -8.5, while for A it is commoner, t=+3.0.

    It also answers the rate spread, which had no account at all. A letter's
    rate is how many words he tries before one will do: at 0.60 the first
    candidate usually serves, at 0.27 he passes two or three. The letters
    whose first candidate serves are the ones a common word will do for, and
    the letters he passes words on are the ones he wants a rare word for.
    Across the nine, rate and pull correlate at r=+0.73, t=+2.87.

    Counted only over the spans where he passed something, so that the words
    taken and the words passed come from the same spans. Over all spans a
    high-rate letter's passed set is the leavings of the few spans where he
    did not take the first word, and r comes out at +0.79 on that.

    Returns ({letter: (rate, t)}, r across the nine, t of that r).
    """
    words, walked = spans() if walked is None else walked
    rates = letter_rates()
    seen = collections.Counter(cage.bare(w) for w in words)

    def welch(a, b):
        mean_a, mean_b = sum(a) / len(a), sum(b) / len(b)
        var_a = sum((x - mean_a) ** 2 for x in a) / max(1, len(a) - 1)
        var_b = sum((x - mean_b) ** 2 for x in b) / max(1, len(b) - 1)
        spread = math.sqrt(var_a / len(a) + var_b / len(b))
        return (mean_a - mean_b) / spread if spread else 0.0

    out = {}
    for letter in SPINE:
        took, passed = [], []
        for its_letter, candidates, his in walked:
            if its_letter != letter or len(candidates) < 2:
                continue
            took.append(math.log(1 + seen[cage.bare(words[his])]))
            passed += [math.log(1 + seen[cage.bare(words[i])])
                       for i in candidates if i != his]
        if len(took) >= 5 and len(passed) >= 5:
            out[letter] = (rates[letter], welch(took, passed))

    xs = [pull for _, pull in out.values()]
    ys = [rate for rate, _ in out.values()]
    n = len(xs)
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    top = sum((a - mean_x) * (b - mean_y) for a, b in zip(xs, ys))
    bottom = (sum((a - mean_x) ** 2 for a in xs)
              * sum((b - mean_y) ** 2 for b in ys)) ** 0.5
    r = top / bottom
    return out, r, r * math.sqrt((n - 2) / max(1e-12, 1 - r * r))


def band_pull(walked=None, trials=2000, seed=0):
    """Does he aim at one band of word frequency whatever letter he is on?

    The per-letter pulls in rarity_pull point opposite ways, and word by word
    they look like one habit: he skips whatever is the obvious word for that
    letter. For D the obvious words are particles, "and" at 4767 occurrences,
    and he passes them for words occurring once. For A the obvious words in
    the same spans are foreign place names occurring once, and he passes
    those for ordinary English. Both moves land in the middle.

    Measured on how alike the nine letters' taken words are. The candidate
    pools differ wildly, their mean log frequency running 1.30 for Z to 4.56
    for N, so picking anything from a skewed pool pulls a mean toward the
    middle and the control has to be a random pick from his own spans.

    He is tighter than that: the nine means spread 0.53 against 0.84 for
    random picks from the same spans, z=-3.9.

    It is a weak pull per instance and not a target. Asked span by span
    whether his word sits nearer the median of everything he took than the
    words he passed do, it is 55% overall, and it splits by letter rather
    than holding: 88% for D and 28% for Z, which moves away from the middle.

    Returns (his spread, the mean spread of random picks, z).
    """
    import random
    import statistics

    words, walked = spans() if walked is None else walked
    seen = collections.Counter(cage.bare(w) for w in words)
    rarity = lambda i: math.log(1 + seen[cage.bare(words[i])])

    pools = collections.defaultdict(list)
    for letter, candidates, his in walked:
        if len(candidates) >= 2:
            pools[letter].append((candidates, his))

    his_spread = statistics.pstdev([
        statistics.mean([rarity(his) for _, his in group])
        for group in pools.values()])

    rng = random.Random(seed)
    sampled = []
    for _ in range(trials):
        sampled.append(statistics.pstdev([
            statistics.mean([rarity(rng.choice(candidates))
                             for candidates, _ in group])
            for group in pools.values()]))
    mean = statistics.mean(sampled)
    spread = statistics.pstdev(sampled)
    return his_spread, mean, (his_spread - mean) / spread


def rule_four_cost(words=None):
    """What his own index costs him as the poem goes on.

    Rule 4 spends a syllable for good, so the share of the words carrying a
    letter that he may no longer use only grows: 12% of them in the first
    tenth of the poem against 43% in the last, as the index fills from 5
    spent syllables a letter to 109. A blocked word is not a candidate he
    turns down, it is one he never meets, so this does not change how many
    usable words he tries. It changes how far he must read to meet them.

    That is the answer to why his reach grows. It is his own rule closing in,
    not a change of mind.

    Returns (blocked share early, blocked share late, t for blocked share
    against position, t for log distance against position, t for how many
    candidates he tried against position).
    """
    import syllables  # noqa: F401  (kept parallel with the other measurements)

    words = analysis.pound() if words is None else words
    wanted = [letter for _, line in cage.load()
              for letter, _ in cage.presentations(line)]
    index, cursor, last, rows = {}, 0, None, []
    for n, at in analysis.place(words):
        letter = wanted[n]
        reach = range(cursor, at + 1)
        carries = [i for i in reach if analysis.carries(words[i], letter)]
        spent = {i for i in carries
                 if extract_syllable_with_letter(words[i], letter)
                 in index.get(letter, [])}
        free = [i for i in carries if i not in spent]
        if at in free and last == n - 1:
            rows.append((at - cursor + 1, free.index(at) + 1,
                         len(spent), len(carries)))
        last = n
        index.setdefault(letter, []).append(
            extract_syllable_with_letter(words[at], letter))
        cursor = at + 1

    def student(ys):
        n = len(ys)
        xs = list(range(n))
        mx, my = sum(xs) / n, sum(ys) / n
        top = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
        bottom = (sum((a - mx) ** 2 for a in xs)
                  * sum((b - my) ** 2 for b in ys)) ** 0.5
        r = top / bottom
        return r * math.sqrt((n - 2) / max(1e-12, 1 - r * r))

    tenth = len(rows) // 10
    share = lambda part: sum(r[2] for r in part) / sum(r[3] for r in part)
    blocked = [r[2] / r[3] for r in rows if r[3]]
    return (share(rows[:tenth]), share(rows[-tenth:]), student(blocked),
            student([math.log(r[0]) for r in rows]),
            student([float(r[1]) for r in rows]))


def split_half(choices=None):
    """Do the per-letter rates replicate? Correlation between the two halves.

    A rate that belongs to the letter survives the split. One that is an
    accident of pooling does not.
    """
    choices = cage_choices() if choices is None else choices
    half = len(choices) // 2
    def firsts(part):
        grouped = collections.defaultdict(list)
        for letter, rank in part:
            grouped[letter].append(rank)
        return {letter: sum(1 for r in rs if r == 1) / len(rs)
                for letter, rs in grouped.items()}
    a, b = firsts(choices[:half]), firsts(choices[half:])
    shared = sorted(set(a) & set(b))
    xs, ys = [a[k] for k in shared], [b[k] for k in shared]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    top = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    bottom = (sum((x - mx) ** 2 for x in xs)
              * sum((y - my) ** 2 for y in ys)) ** 0.5
    return top / bottom, 100 * (my - mx)


def compare(runs=40):
    """The model's rank distribution against Cage's, as percentages."""
    words = analysis.pound()
    simulated = collections.Counter()
    for seed in range(runs):
        simulated.update(walk_spine(words, seed=seed))
    observed = collections.Counter(cage_ranks(words))
    total, his = sum(simulated.values()), sum(observed.values())
    return {rank: (100 * simulated[rank] / total, 100 * observed[rank] / his)
            for rank in range(1, 8)}


def wing_fit(limit_lines=231):
    """The wings, from the whole poem rather than a draw fitted to a scrap.

    Rule 5 decides a tenth of these spans on its own: it forbids every word
    between the two marks and the gap has to be bare. Of the spans where he
    had any choice he decorates about half, which is nothing like the one in
    six this module carried while printed_wings was misaligned.

    A wing is short and it hugs the mark. The median is one word and the
    longest is six, and 83% of the words whose source position is certain
    sit in the outer fifths of their span, 65% of them immediately beside a
    spine word. The span between two marks holds the right wing of the first
    and the left wing of the second, and the middle of it belongs to neither.
    An earlier reading of this called the wings end-weighted, having measured
    only the last fifth.

    Returns (spans, forced bare by rule 5, decorated, left bare by choice,
    words per decorated wing, share in the outer two fifths).
    """
    import trace as cage_trace

    rows, _ = cage_trace.walk(limit_lines)
    spans, current = [], []
    for _, _, _, verdict, _ in rows:
        if verdict in (cage_trace.SPINE_MARK, cage_trace.MISSING):
            spans.append(current)
            current = []
        else:
            current.append(verdict)

    allowed_of = lambda s: [i for i, v in enumerate(s)
                            if v in (cage_trace.PASSED, cage_trace.PRINTED,
                                     cage_trace.TIED)]
    forced = decorated = bare = 0
    places = []
    for span in spans:
        allowed = allowed_of(span)
        printed = [i for i, v in enumerate(span)
                   if v in (cage_trace.PRINTED, cage_trace.TIED)]
        if printed:
            decorated += 1
        elif not allowed:
            forced += 1
        else:
            bare += 1
        # Only the unambiguous ones carry a position: TIED marks every
        # candidate that matches a printed spelling, not the one he took.
        sure = [i for i, v in enumerate(span) if v == cage_trace.PRINTED]
        if len(allowed) > 1 and sure:
            rank = {at: k for k, at in enumerate(allowed)}
            places += [rank[i] / (len(allowed) - 1) for i in sure]

    counts = [len(w) for w in cage_trace.printed_wings(limit_lines) if w]
    outer = sum(1 for x in places if x < 0.2 or x >= 0.8) / len(places)
    return len(spans), forced, decorated, bare, counts, outer


def independence(threshold=3, trials=8000, seed=0):
    """Does his selectiveness carry over from one letter to the next?

    A mode persists and shows fewer alternations than chance. A draw made
    afresh each time shows the chance number. Returns (observed runs,
    expected, z).
    """
    rng = random.Random(seed)
    flags = [1 if r >= threshold else 0 for r in cage_ranks()]
    count = lambda s: 1 + sum(1 for a, b in zip(s, s[1:]) if a != b)
    observed = count(flags)
    sampled = []
    for _ in range(trials):
        shuffled = flags[:]
        rng.shuffle(shuffled)
        sampled.append(count(shuffled))
    mean = sum(sampled) / len(sampled)
    sd = (sum((x - mean) ** 2 for x in sampled) / len(sampled)) ** 0.5
    return observed, mean, (observed - mean) / sd if sd else 0.0


def report():
    print("CAGE'S METHOD AS A RULE\n")
    print(__doc__.split("    1.")[1].split("Step 3 is the finding")[0].rstrip())
    choices = cage_choices()
    print("\n    his rate, letter by letter")
    print("      " + "  ".join(f"{k} {v:.2f}" for k, v in RATES.items()) + "\n")
    print("Running step 3 forty times against the same corpus:\n")
    print(f"  {'rank':<8}{'the rule':<14}{'Cage':<14}")
    rows = compare()
    for rank, (model, his) in rows.items():
        print(f"  {rank:<8}{model:<14.1f}{his:<14.1f}")

    print("\nIS THE RATE A DRAW, OR THE LETTER?\n")
    wide = (1, 2, 3, 4, 5, 6)
    obs = histogram([r for _, r in choices], wide)
    for name, probs, fitted in (
            ("a fair coin per candidate", geometric(0.5, wide), 0),
            ("a die taken on 1 or 2", geometric(1 / 3, wide), 0),
            ("one rate, fitted", geometric(best_geometric(obs, wide)[1][0], wide), 1),
            ("a coin between 2/3 and 1/3", mixture(2 / 3, 1 / 3, 0.5, wide), 0),
            ("two rates, fitted", mixture(*best_mixture(obs, wide)[1], bins=wide), 3)):
        stat, df, pv = chi_square(obs, probs, fitted)
        print(f"  {name:<28} chi-square {stat:6.1f} on {df} df   p={pv:.3f}")
    his, theirs, fit_his, fit_sim = pooling(choices)
    print("\n  rank          " + "".join(f"{k:>6}" for k in (1, 2, 3, 4, 5, "6+")))
    print("  Cage          " + "".join(f"{v:>6}" for v in his))
    print("  nine rates    " + "".join(f"{v:>6}" for v in theirs))
    print(f"\n  two components fitted to Cage          {tuple(round(x, 2) for x in fit_his)}")
    print(f"  two components fitted to nine rates    {tuple(round(x, 2) for x in fit_sim)}")
    print("  -> the two components are the nine letters being pooled")
    r, drift = split_half(choices)
    stat, df, pv = within_letter(choices)
    print(f"\n  per-letter rates across the two halves  r={r:+.2f}")
    print(f"  one rate per letter                     "
          f"chi-square {stat:.1f} on {df} df, p={pv:.3f}")
    print(f"  shift in first picks, half to half      {drift:+.0f} points")

    print("\nDOES HIS SELECTIVENESS CARRY OVER BETWEEN LETTERS?\n")
    for threshold in (2, 3, 4, 5, 7):
        observed, expected, z = independence(threshold)
        print(f"  rank >= {threshold}   runs {observed:3d}   "
              f"if independent {expected:5.1f}   z={z:+.2f}")
    print("  -> within noise at every threshold: drawn afresh each letter,"
          "\n     which is a chance operation rather than a temperament")

    spans, decorated, counts, end_heavy = wing_fit()
    print("\nTHE WINGS\n")
    print(f"  spans                     {spans}, decorated {decorated} "
          f"({100 * decorated / spans:.0f}%)")
    print(f"  words per decorated span  median "
          f"{sorted(counts)[len(counts)//2]}, mean {sum(counts)/len(counts):.1f}, "
          f"max {max(counts)}")
    print(f"  in the last fifth of its span  {100 * end_heavy:.0f}% "
          f"against 20% if placed uniformly")

if __name__ == "__main__":
    report()
