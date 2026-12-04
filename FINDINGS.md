# What Cage did

Measured from _Writing Through the Cantos_ (_X: Writings '79-'82_, pp. 109-115) against Pound's _Cantos_. Every figure here is recomputed by `test_documented_figures.py` and checked against this text, so a number cannot go stale without the suite noticing.

## The rule set

| # | rule                                                       | evidence                                                                                                                                                                   | standing                                 |
| - | ---------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| 1 | Read the source once, forward, never returning             | his references climb 3 to 781 with no backward step                                                                                                                        | certain                                  |
| 2 | Spell EZRAPOUND down the page, four letters then five      | 112 EZRA lines, 110 POUND                                                                                                                                                  | certain                                  |
| 3 | A word may present two letters at once                     | once, in Pound's `Ritz-Carlton`, carrying Z and R                                                                                                                          | certain                                  |
| 4 | Never present a letter with a syllable already spent on it | no word presents the same letter twice in 1040; on syllables 13 lapses survive both cuttings; it blocks 12% of the words carrying a letter at the start and 43% at the end | certain on words, 13 lapses on syllables |
| 5 | Between two spine letters, print no word carrying either   | 550 of 553 printed wing words                                                                                                                                              | certain, 3 slips                         |
| 6 | Recase, so the mark is the only capital                    | `And`→`and`, `Pluto`→`plUto`                                                                                                                                               | certain                                  |
| 7 | Of the words that could present a letter, take one         | he tries them in order and takes the first that will do; nine rates, 0.27 to 0.60, replicating at r=+0.78, and novelty worth z=+4.22                                       | not one draw; what it is, open           |
| 8 | Of the words you may print beside it, print some           | rule 5 settles 110 spans alone; of the 930 left he decorates 458, and the same repeat test that strains rule 7 finds nothing here, z=+0.99                                 | **a draw per span**                      |
| 9 | A Greek letter presents the Latin letter it transliterates | nine times, seven letters: `ἄΡχηγε` R, `ϑΥγάτηρ` `αὝξει` U, `ἐΠι` P, `ἐλϑΟν` `askΌs` `σΟφία` O, `ἐλληνίξοΝτας` `τῶΝ` N, `ἀσφαλίΖειν` Z                                     | certain                                  |

Rule 1 looked for a long time as though it had one exception, a reference falling from 421 to 2. It is not an exception. Those seven lines are Italian, drawn from Cantos LXXII and LXXIII, which New Directions printed with their own pagination; he reads them where they sit and rejoins the main sequence at 425. Set that excursion aside and his references never once go back.

That is his references. His words say the same. Asking it of the words means asking only where a mark can be placed without a guess, so it is asked of the marks whose word occurs once in the whole Cantos, and of the **71** lines carrying two or more of those, **71** run in Pound's order.

This document reported three lines running against him, at margins 8, 622-623 and 665, and a fourth at 661, and left open whether he reordered or our reading was wrong. Our reading was wrong. 661 is the clearest: the scan put `ἀσφαλίΖειν` behind `lock up &`, where printed page 681 has it in front, which is where Cage has it. The figure quoted beside the other three, 106 of 109, was prose with no code under it and no record of what counted as locatable, so there is nothing to compare against; `analysis.order_agreement` is now the measurement.

Rules 5 and the second half of 4 are the two he wrote down. The other seven are in the poem and not in his sentence.

## What he stated

Two sentences, in a six-line note on page 109. He does not claim the method as his own: it is "the rule given me by Louis Mink", and he had already used it in _Writing for the Third and Fourth Time through Finnegans Wake_.

> I did not permit the appearance of either letter between two of the name.

> I kept an index of the syllables used to present a given letter of the name and I did not permit repetition of these syllables.

The first governs the page, not the reading. He walks past forbidden words without printing them: nine of the seventeen source spans between his first eighteen spine words contain a word carrying a letter he could not print, `Pallor` and `upon` among them. Read as a claim about the source text it would be false of his own work.

## Does he keep rule 4?

He states it on syllables and never says where he cuts them, so any count of his lapses is partly a claim about this project's splitting rather than about him. Two things can be said without that.

On whole words he keeps it exactly. In **1040** presentations no word ever presents the same letter twice. Not once.

On syllables it depends on the cut. Maximal onset, the convention here, gives a lone consonant between two vowels to the syllable that follows: `bea-ring`, `gla-zes`. The other defensible convention gives it to the syllable before: `bear-ing`, `glaz-es`. Under ours there are **94** colliding pairs; most dissolve under the other, and **13** survive both and are his:

`aldington`/`also`, `coinage`/`menage`, `parecchio`/`parents`, `fumbled`/`troubled`, `over`/`poverty`, `sterling`/`whirling`, `gemisto`/`to`, `pancreas`/`panties`, `pie`/`pietri`, `pit`/`pitching`, `princes`/`printed`, `bonzes`/`bonzesses`, `civilizing`/`colonizing`.

This table read "1040 presentations, no reuse" until the claim was checked, and nothing recomputed it. `syllables.syllabify_coda` exists as the control and nothing else should call it; it is the worse splitter, 24 of the 37 hand-checked words against 37. Two faults in the better one were found the same way and mended: `litt-le` for `lit-tle`, whose `le` collided with the `le` of `levity`, and `was-hing-ton` for `wa-shing-ton`, whose `was` collided with the word `was`.

## What rule 4 costs him

He states the index as a prohibition and it works as a tax. A syllable is spent for good, so the share of the words carrying a letter that he may no longer use only grows: **12%** of them in the first tenth of the poem against **43%** in the last, as the index fills from 5 spent syllables a letter to 109.

A blocked word is not a candidate he turns down, it is one he never meets. So this does not change how many usable words he tries, which stays flat over the whole poem, t=+1.1 against position. It changes how far he has to read to meet them, which climbs, t=+3.8, and the blocked share climbs hardest of all, t=+10.2. Blocked share against reading distance is t=+11.5.

| letter | median words travelled, first half to second | blocked by rule 4 |
| ------ | -------------------------------------------- | ----------------- |
| E      | 3 to 5                                       | 19% to 37%        |
| R      | 5 to 6                                       | 8% to 27%         |
| A      | 4 to 8                                       | 26% to 52%        |
| N      | 5 to 7                                       | 23% to 34%        |
| O      | 6 to 7                                       | 38% to 46%        |
| D      | 18 to 21                                     | 15% to 25%        |
| U      | 17 to 21                                     | 14% to 20%        |
| P      | 26 to 38                                     | 12% to 22%        |
| Z      | 554 to 857                                   | 42% to 43%        |

Every letter travels further in the second half than the first. Z is the extreme and starts already saturated: Pound has so few distinct z-syllables that Cage exhausts them almost at once, and a Z costs him a median 554 words of reading before the poem is half done and 857 after.

This is the answer to why his reach grows through the book. It is his own rule closing in, not a change of mind, and it is a separate thing from both the judgement of step 7 and the falling-off of first picks, which is Pound's text getting harder. `model.rule_four_cost()` is the measurement.

## Rules 4 and 7 do not touch each other

They could easily have been one thing. If he hoarded, taking a word he would otherwise have passed because that letter's syllables were running out, then his willingness would rise as the index filled and the rates above would be a fact about the index rather than about the words.

It does not move. Measuring how hard the index was biting on the thousand words he had already passed, so that where he stopped this time cannot affect it:

| index blocked, on text behind him | spans | took the first eligible word |
| --------------------------------- | ----- | ---------------------------- |
| 0-10%                             | 103   | **48%**                      |
| 10-20%                            | 137   | **47%**                      |
| 20-35%                            | 389   | **49%**                      |
| 35% and over                      | 267   | **49%**                      |

So rule 4 decides which words reach him and rule 7 decides what he does with them, and the first does not lean on the second. Z is the case that makes the point: it is the letter where scarcity bites hardest and it carries his lowest acceptance of all, 0.27. He is least willing exactly where he can least afford to be.

The depletion has to be measured on text already behind him. Measured over the span he actually used it is the same quantity as the answer, because that list of candidates stops at his own pick: taking the first word then means his was the only eligible one, which forces the blocked share to nothing or to a half and empties every band between. The first version of this measurement did that and reported 0% acceptance in the middle bands.

This is the weaker of the measurements here. Depletion, position in the poem and Pound's text growing harder all climb together, so an effect could hide among them. A flat line is reassurance and not proof.

## Rule 7, which word presents a letter

He tries the words carrying the letter in the order he meets them and takes the first that will do. How far he gets is what this can measure.

Two things hold. His rate is not one rate: the nine letters run from **0.27** for Z to **0.60** for E, a spread of some seven standard errors, and they belong to the letter rather than to noise, correlating at r=+0.78 across the halves of the poem. And it is not memoryless: a candidate he has never marked is taken **35%** of the time against **23%** for one he has marked already, z=+4.22, which rule 4 does not account for.

So a single randomiser is out. Nine draws with a memory are not, and nothing here separates those from a reader deciding.

Within one span he never takes a word he turned down a few words earlier: **252** sightings, none taken. This document called that decisive and it is not. A word can only be a second copy if he passed the first, so the set selects for words he passes, and those are words he takes 2% of the time on a first sighting against 37% for first sightings at large. Scored at each word's own rate the expectation is 4.2 rather than 105, and taking none of them is p=0.016. The selection it cannot correct for makes even that generous.

How many he tries is small and steady while the reading distance is not. The median is one candidate for E, R and O and three for Z, and that covers four words of Pound for E against nearly six hundred for Z. He is counting auditions, not pages.

A rate still reproduces the distribution, one per letter, and that is what the generator uses:

| rank of his choice | the rule | Cage  |
| ------------------ | -------- | ----- |
| first              | 45.6%    | 47.4% |
| second             | 22.5%    | 21.6% |
| third              | 12.6%    | 12.3% |
| seventh            | 1.6%     | 1.8%  |

This project read step 7 as a chance operation for a long time, on the pooled distribution alone. One rate fits it at chi-square 32.7 on 5 degrees of freedom and two at 4.5 on 3, and a fair coin choosing between a 2/3 and a 1/3 rate fits with no fitted parameter at all, 12.5 on 6. That last looks exactly like a chance operation with two regimes, and it is an artifact of pooling nine letters. Their rates run from 0.27 for Z to 0.60 for E, a spread of some seven standard errors, and they belong to the letter: split the poem in half and they correlate across the halves at r=+0.78. Nine fixed rates with no draw anywhere reproduce the pooled histogram, and fitting two components to that simulation returns (0.62, 0.34, 0.35) against (0.66, 0.31, 0.46) for Cage himself.

What the ranks do still rule out is any one randomiser applied per candidate: a fair coin scores chi-square 140.6 on 6 degrees of freedom and a die taken on 1 or 2 scores 102.0.

His share of first picks falls as the poem goes on, **59%** in the first tenth against **36%** in the last, z=-4.25. That is mostly Pound rather than Cage. The late cantos set Chinese transliteration, Greek and fragments, and the share of candidates that are ordinary words falls with them, from about 79% to about 64%; hold that constant by taking only the spans where every candidate he met was an ordinary word and the trend more than halves, to z=-1.77, which is inside noise. The book gets harder and he passes more. Whether anything of him is left in the residue, this cannot say.

Part of the criterion is recovered, and it was hidden by pooling. Measured over all nine letters at once, no property of the words separates the candidates he declined from the ones he took. Measured letter by letter the properties separate them plainly and point opposite ways, so the pooled test cancels them: for D the word he takes is rarer in Pound than the ones he passes beside it, Welch t=**-8.4**, and for A it is commoner, t=**+3.1**.

| letter | his rate | pull toward rare words |
| ------ | -------- | ---------------------- |
| E      | 0.60     | +0.8                   |
| A      | 0.57     | +3.1                   |
| R      | 0.56     | +1.4                   |
| O      | 0.51     | -1.7                   |
| N      | 0.47     | -6.4                   |
| P      | 0.39     | +0.8                   |
| U      | 0.33     | -5.2                   |
| D      | 0.29     | -8.4                   |
| Z      | 0.27     | -3.6                   |

That answers the rate spread, which had no account at all. The rate is how many words he tries before one will do, so a letter at 0.60 is one whose first candidate usually serves and a letter at 0.27 is one where he passes two or three. The letters whose first candidate usually serves are the ones a common word will do for; the letters he passes words on are the ones he wants a rare word for. Across the nine, his rate and his pull toward rare words correlate at **r=+0.72**, t=+2.72 on 7 degrees of freedom. The table is counted over the spans where he passed something, so that the words taken and the words passed come from the same spans; over all spans it is +0.79.

Other properties separate them too, and also by letter: he takes words of fewer syllables for A, P and R, t between -4.2 and -5.4, and words whose letter sits later in them for N and O, t=+4.3 and +3.1.

Seen word by word the two directions look like one habit. For D the commonest candidates are particles, `and` at 4767 occurrences, `under` at 250, `end` at 85, and he passes them for `lydia`, `prodiit`, `dusura`, each occurring once. For A the commonest candidates in those same spans are foreign place names, `napoli`, `venezia`, `pergusa`, `gargaphia`, and he passes those for ordinary English. Both times he skips whatever is the obvious word for that letter and takes a plain one.

Two ways of putting that were tested. As a preference for ordinary content words, in the dictionary, not a particle, not capitalised in Pound, it does not hold: seven of the nine letters lean his way but only D, P and A significantly, t=+4.9, +3.1 and +2.6, while E and Z lean the other way at -0.7 and -0.0, Z having almost no plain candidates to take at 21% either way.

As a pull toward one band of word frequency it does hold, in aggregate. The nine candidate pools differ wildly, their mean log frequency running 1.30 for Z to 4.56 for N, and picking anything out of a skewed pool pulls a mean toward the middle, so the control is a random pick from his own spans. The nine letters' taken words spread **0.54** against **0.84** for random picks, z=-3.9. He makes the letters resemble each other more than chance selection would.

It is weak per instance and it is not a target. Asked span by span whether his word sits nearer the median of everything he took than the words he passed do, it is 55% overall, z=+2.1, and it splits by letter rather than holding: 88% for D, 28% for Z, which moves away from the middle. So the habit is real in the aggregate and no rule covers all nine.

One thing stays open. One rate per letter is itself only marginal, 40.2 summed over 27 degrees of freedom, with O plainly off.

**11 of 18** letters are ones this implementation picks first as well, with **7** independent deviations, measured on his first four lines with the cursor anchored to his position so no single disagreement drags the rest.

One weak tendency does survive: comparing the word he took against the candidates he declined beside it, his is the less-capitalised one in 170 spans of 272, p=0.0000 It is not a rule. 257 of his 1000 choices are capitalised in Pound, `Pluto` among them.

## Where he slipped

Three times in the 553 words he printed between two marks, all against rule 5. `just trace` prints the table. Each is corroborated: the two readings of his pages, taken by different means and carrying different word errors, agree on every word and every mark of all three lines, differing only in reading `m's` as `m;s`.

A fourth error is of another kind and breaks no rule of wing or index: on printed page 115 he marks `baBylon`, putting the capital on the third letter where EZRA wanted the second. The line spells EZRB and presents no A at all, which is why it is one of the two lines this project cannot use.

The rule only forbids, so what it asked of him was to pass the word and print one of the others in that span, or none. There were others every time, and the last column is all of them: the words between those two marks carrying neither letter in play.

| rule | slip                                                                      | the rule allowed him                                                                                                                     |
| ---- | ------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| 5    | `in` carries N between N and D                                            | 14 words: `her.”`, `Titter`, `of`, `about`, `me,`, `always.`, `from`, `Hesperus...”`, `Hush`, `of`, `the`, `light`, `from`, `sea-crest.` |
| 5    | `bull-dog` carries U between U and N, a word already printed on that line | 9 words: `M’s`, `Mr`, `T`, `Moore’s`, `et`, `est`, `it`, `is`, `my`                                                                      |
| 5    | `in` carries N between U and N                                            | 4 words: `With`, `greek`, `tags`, `his`                                                                                                  |

A slip is placed back in Pound by its line's whole spine sequence and not by the word itself. One `in` matches hundreds of places; five marks in order pin each of these lines to a stretch of 40 source words or fewer, and the span is what makes the alternatives measurable.

## Rule 8, what he prints beside a mark

Rule 5 settles **108** of the 1040 spans by itself: it forbids every word lying between the two marks and the gap has to be bare. Of the **932** where he had any choice he decorated **460**, which is about half. This document said one span in six for a long time. That figure came from `trace.printed_wings`, which read each line on its own and so dropped every line's trailing words, and which counted capitalised tokens as marks when four of his tokens carry two, so that from mark 757 onward every wing was read off a later mark's span.

A wing is short. The median is **1** word, the longest he wrote is **6**, and one rate fits the lengths at chi-square 5.9 on 3 degrees of freedom, where this project carried two.

It hugs the mark. Of the wing words whose source position is certain, **83%** sit in the outer fifths of their span and **65%** immediately beside a spine word:

| distance from the nearest mark | share |
| ------------------------------ | ----- |
| 1 word                         | 65%   |
| within 2                       | 83%   |
| within 3                       | 87%   |

The span between two marks holds the right wing of the first and the left wing of the second, and its middle belongs to neither, so both ends are crowded and the centre is empty. This was recorded as a preference for the end of the span, which is what you see if you measure only the last fifth.

The decision looks like a draw, which rule 7's does not. Taking the words that sat next to a mark and that rule 5 allowed, he printed 35% of them; of the 112 spellings offered more than once, 33 were never printed where an independent draw predicts 28.8, z=+0.99. The same statistic on rule 7 gives z=+1.39. Neither is significant, and the honest reading is that this test has no power to separate them, not that the wings are settled.

Whether to decorate does not carry over from one span to the next: a runs test over the 930 spans where he had a choice gives z=+0.20. Over the first 200 lines alone it gives -2.19, which is what made this worth checking twice.

## Two claims his text denies

**A 45-character limit per wing.** The README takes it from two secondary sources and the generator applied it on every mode until this was measured. Against his own 481 non-empty wings:

|               |                   |
| ------------- | ----------------- |
| median wing   | **4 characters**  |
| longest wing  | **27 characters** |
| wings over 45 | **0**             |

It never binds. Reading it as a rule gets his practice backwards: what needs explaining is why he prints so little, not what stopped him printing more.

**That walking past a word spends it.** An earlier version of the README said a word carrying the letter being sought could not be passed over and used later. He does it 19 times, `a`, `asked`, `che`, `desperate` among them. The index records what was used to present a letter, not what was seen.

## Reading the markup

`just trace 30` gives every source word he covered one verdict.

| verdict  | meaning                                                          | words |
| -------- | ---------------------------------------------------------------- | ----- |
| SPINE    | he marked it, and it presents a letter                           | 150   |
| DECLINED | it could have presented the letter sought, and he walked past it | 354   |
| SPENT    | it carries the letter sought, but that syllable was used         | 63    |
| BLOCKED  | it carries one of the two letters in play                        | 4,250 |
| PASSED   | the rule allowed it as a wing and he did not print it            | 6,295 |
| PRINTED  | the rule allowed it as a wing and he printed it                  | 76    |
| TIED     | the span holds several spelt alike, one of which he printed      | 69    |

Every decision he made is recoverable. The rule forces 38% of the words by forbidding them or having spent their syllable; alignment places the rest, since the words he printed appear in source order and embed into the span's allowed words as a subsequence. TIED is open provenance rather than an open decision: where his wing holds one `with` and the span holds ten, both counts come from his text and the two readings give the same line.

DECLINED is the column that matters. His stated rules forbade none of those 354 words, and none was printed as a wing in its own span. The P this project argued over longest is three rows:

| #   | word     | verdict                                   |
| --- | -------- | ----------------------------------------- |
| 260 | `Pallor` | DECLINED, could have presented P as `pal` |
| 261 | `upon`   | DECLINED, could have presented P as `pon` |
| 273 | `sheep`  | SPINE, presents P with syllable `sheep`   |

## The texts

`corpus/cantos_pp3-152.txt` is printed pages 3 to 152 of the New Directions _Cantos_, Cantos I to XXX, 28,365 words, from an Internet Archive scan. Those cantos were published in 1925 and 1930 and are out of US copyright. His margin references map to the scan by a constant offset of 8, confirmed at printed pages 11, 179 and 328 by finding his own words there; by page 472 the offset is 28, and that drift begins well past 152. Accuracy over the stretch where a hand-typed text exists for comparison is 99.5%. They cover **1008** of his 1040 spine choices, and of those this implementation would pick his word **461 (46%)** of the time, measured with the cursor anchored to his position at each step.

The whole of it is on disk as `reference/cantos_full_djvu.txt`, outside version control because pages 153 onward are still in copyright. It is a second scan and a worse one. Over printed pages 3 to 152, where both texts cover the same words, the two agree on **95.9%** of them, and **94.5%** of the 1040 words Cage took can be found in it anywhere, which the corrections below take to 100%. Its characteristic fault is reading `ri` and `in` as `m` and `n`, so `brings` arrives as `bnngs`: a standalone `m` occurs **69** times per 10,000 words where the cleaner text has none in 28,365, and `in` is short by about as much. That is why one word is dropped from a slip's alternatives. It is not the only repair: see the section below.

His own pages are read once, from a PDF of _X: Writings '79-'82_, which is the only source here for his lines; Pound's text is not read from one. That text layer gets the words right and loses capitals, and a capital is what marks the spine: one line arrives with the R of `secuRities` gone, so it spells EZA and is unusable. The spine supplies it. The letters are EZRA then POUND in order, so a line whose capitals read E, Z, A is missing an R and the R must fall between the word carrying the Z and the word carrying the A; where exactly one word there contains the letter, the mark is determined. That takes 207 lines to 231 and 927 presentations to 1040 without a second scan.

That is nearly all of him. His pages hold 243 lines of text: 6 of headnote, the title, 3 printed page numbers, and 233 of the poem. We have **231 of the 233**, and the other two are accounted for rather than lost. One is the poem's last line, `town housE in`, which presents E and stops: he ran out of Cantos. The other is his own slip, on printed page 115, where he capitalised the B of `baBylon` and EZRA wanted the A. Eight lines were recovered by reading the book itself, and almost every one had lost its mark to Pound's Greek: he capitalises the Greek letter, and the scan turns a capital rho into P, an upsilon into Y, a pi into an `fl` ligature, a xi into X. This project recorded his poem as 363 lines until the pages were counted: that figure came of slicing the book from his title to the next titled section, which takes in the piece printed after his.

A 400 dpi re-read was tried as a second opinion and dropped. It recovered the same lines and agreed on which word carries each letter in 210 of 218 comparable ones, the eight differences being about where a word ends rather than which word is marked. But its own word errors cost more than that was worth: it read `pluto` as `piuto`, desynced the alignment against Pound, and duplicated a line so that `Pit` appeared to present P twice, inventing a breach of rule 4 that does not exist.

Every one of his 1040 marks is now placed in Pound's text. The last to resist were all the same thing: a word he took occurs twice in the Cantos, and this reading mangles the second copy while leaving the first clean, so the only findable copy sat in the wrong part of the book and no forward walk could reach it. Six were Greek, which Pound prints in Greek script and no reading here renders, and they were typed back in from the page. Three more tokens that used to resist are now placed: `sEa-jauZionda`, `uP-Other` and `psEudo-ritZ-caRlton` are each two of Pound's words joined by a hyphen he put between spine words with no wing between them, and splitting them finds both halves where he read them. `ritZ-caRlton` is one word of Pound's carrying Z and R, which is why rule 3 stands at one case.

## Correcting the scan

Past printed page 152 the only text is the djvu reading, and it is poor. Three things correct it, in increasing order of what they assume.

**What the other reading already has.** The djvu and the PDF are separate OCR passes over the same Internet Archive item, so a misreading belongs to the pass that made it, while a word that is merely unusual survives in both. That is the test used throughout, and it is what makes the rest safe: a word is unreadable when no lexicon has it, the hand-checked pages do not have it, and the other reading does not have it anywhere either. Talleyrand, Tching and scudi are in no dictionary and are in both readings, so they are the book; `penplum` is in neither and in one reading only, so it belongs to the reading that made it. Aligning the two on the words that occur exactly once in each, and letting the other reading supply what this one mangled, is the largest of the three. A replacement is taken only where the lexicon vouches for it, or where the two spellings collapse to one string under the confusions this type makes, which is what settles Pound's French, Italian and Latin, where no English lexicon can judge. Only the letters move, so a repair cannot quietly add a comma the page may not have.

**What the type confuses.** The scan reads `ri` as `n`, reads `in` and `ni` and `rn` as `m`, reads `li` as `h`, and reads `ll` as a capital `U`. Putting those back wherever exactly one of them yields a known word corrects several hundred more. The direction is not symmetric: the scan runs letters together and never apart, so the fuller spelling is the printed one. Without that rule the pass "corrects" Bernouard to Bemouard. Three kinds of word are left alone however well a repair reads, because each produced real damage: a word set in capitals, which is one of Pound's transliterations or a roman numeral rather than English, so KIEN does not become KREN; a word of three letters or fewer, which has too little around the repair to tell a lucky hit from a real one; and any word the other reading also has, which is the control above and is what stops `chih` becoming `chili` and the Hoai river becoming Hoar.

**What the page says.** Where both readings failed the same way, neither of the first two can help and the page itself settles it. Those are recorded word for word, with the printed page they were read from. The last of them was `3⅓rd on necessities` on page 301, which this reading breaks into `3` and `Jrd`, and `shih² ch'ên²` on page 565, where Pound sets two Chinese characters beside their romanisations and the scan takes the characters for `1$` and `tt` and the superscript tone numbers for asterisks.

Together these take the unreadable words past page 152 from **3,147** in 110,023 to **1,109** in 112,034. **172** of what remains is shaped like the Greek rubble, a word carrying more than one capital inside it. Pound's Greek is typed back off the scanned page run by run, into `reference/cantos_greek.tsv`, which is outside version control because these pages are past 152. Every page that carried three or more rubble tokens is done, twenty-four of them across Cantos XXXIX to XCVIII; the text holds **356** words of real Greek so far against the 9 it had, and restored Greek no longer counts as unreadable because the page vouches for it.

## Syllables

Cage's index records the syllable that presents a letter, so the split has to be right or the constraint misfires in both directions. Two different claims live here and this project once blurred them.

**How many** syllables a word has: CMU settles it, and agreement rises from pyphen's 53.4% to **98.9%** over its 124,892 scoreable entries, with no word losing characters to the split. The residue is initialisms such as `abc`, three syllables aloud with no orthographic boundary to find.

**Where** the boundaries fall: CMU says nothing, so this needs its own ground truth. The convention is maximal onset, held to hand-checked words in `test_boundaries.py`. Getting the count right does not get the cut right: pyphen offers `car-din-al`, a fair place to break a line and the wrong place to split a syllable, which collided with `jar-din` in the index and blocked one of his own words.

## Reproducing all of this

```bash
just run        # generate a mesostic by his method
just compare    # our spine against his, letter by letter
just analyse    # every measurement in this document
just trace 30   # the markup, word by word
just model      # his method as a rule, against what he did
just test
```

The audits over all of his lines need his text, which is not in this repository: it is a copyrighted 1982 work. `cage.extract_from_pdf()` rebuilds it from a copy of the book into `reference/`, which is outside version control.
