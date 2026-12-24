# Voynich Manuscript: 143 reproducible decipherment tests

**English** · [Español](README.es.md)

> [!IMPORTANT]
> **Stopping point · 24 December 2026.** After test 143 the work has stopped to review everything done so far; no new tests are under way. The review, done with Claude Fable 5.2 Extra, is in [Stopping point and review](#stopping-point-and-review).

**[Intro: what the Voynich manuscript is and what has been tested](docs/intro.md)**

**Jump to:** [Stopping point and review](#stopping-point-and-review) · [Recent changes](#recent-changes-and-conclusions) · [All the tests](#all-the-tests-in-order) ·
[Findings by topic](#key-findings) · [Full reports](#read-the-results)

## Executive summary

*Last updated: 24 December 2026, after test 143. This summary is revised as the analysis progresses; the latest
is in [Stopping point and review](#stopping-point-and-review) and in [Recent changes](#recent-changes-and-conclusions).*

- **No language detected with the methods tried.** 25 texts in languages of the manuscript's time and region show no sign
  of a match. Simple substitution and verbose ciphers fail as well. Latin or Italian enciphered letter by letter would have been read even if
  four words out of five were copied filler (test 135). This does not rule out other languages or other ways of enciphering.
- **Structured, but not like a language.**
  - Words are built from parts in fixed positions.
  - Word order is weak: knowing which words come before does not help to guess the next one (test 141).
  - Each line works as a unit.
  - Near-identical words repeat far more often than in any language.
  - Paragraphs, however, end as they do in a language: in longer and rarer words (test 109). A cipher keeps this only if it respects the words (test 115), and a text without a message can imitate it with
    one gesture (test 114).
  - A long word attracts another long one beside it. No meaningful text measured reaches that strength; some meaningless magic words, those of the *Ars notoria*, do (test 117).
- **Almost all the information is in which word is chosen, and that choice does not look back.** Guessing a word on a bifolium not seen before costs some 10 or 11 bits.
  Its place in the line saves 0.3; copying or altering what is written nearby, less than 0.1; knowing which words come before, nothing. A theory-free predictor, reading glyph by glyph, reaches the same
  figure (tests 139 to 143). That rules out a message filling every word with a cipher that respects words. It does not rule out one filling half the words or fewer.
- **Line initials are linked.** tavie described this earlier, in 2024 ([voynich.ninja](https://www.voynich.ninja/thread-4343.html)); it is
  confirmed here independently. The first glyph of each line depends on that of the line before: repeats
  are avoided, and certain pairs (o-q, d-q, q-c) are preferred. No measured language does this. The link holds in three
  transliterations and against controls for position, length and layout.
- **It is a rule of the margin, shared by all.** It lies only in the line's first glyph: there is no grid, no rhyme
  and no hidden counter, and it does not depend on how the line above ends. Its table of preferences is not the grammar inside the lines, and all five scribes share it,
  in both Currier dialects (A and B): it is a single table. A table taken from one scribe predicted two others, in
  checks registered in advance.
- **Only the Voynich does it, and only inside paragraphs.** Latin copyists with their real lines and poets with their
  verses do not link initials like this. In the Voynich the chain breaks at each paragraph and is absent from labels
  and diagram radii. Read as text, the column of initials hides no message.
- **Best model so far.** A systematic scribe who enciphers with a key that restarts on every line and pads by copying
  words reproduces 9 of 12 features on new texts. If, at the start of each line, it also picks the initial with the
  common table, it meets four of the five predictions registered in advance on new texts; the fifth fails only for
  lack of sample. A fuller generator without a message keeps 25.2 of 32 features within the Voynich's range,
  but only 4.2 of eight others it was not shown (test 110). With two more gestures it also imitates the edges of the line, without
  fully resembling it (test 124). The best cipher that
  only replaces letters with pieces, word by word, stays at 11.8 of 32 (test 125); with copied filler it reaches 20.4 (test 136).
  The scribes without a message, besides, copy too much: in the Voynich, copying and altering explains 4 to 24 times less than in them (test 140).
- **The drawings are not reflected in the text.** Neither the colour, nor the shape, nor the full-resolution detail of
  the herbal plants makes the text of pages with similar drawings more alike; the last check had its prediction
  sealed in advance.
- **The herbal seems to have been made bifolium by bifolium.** The two leaves of a bifolium are more alike than others of the same quire
  in three things measured separately: the text, the ink and the green of the plants. In the text, the form of the words unites them
  rather than a vocabulary of their own. And the ink changes along the order obtained from the words. This does not tell whether there is meaning.

This repository holds a series of statistical tests on the Voynich Manuscript (Beinecke MS 408, Yale University
Library). It covers 143 tests, each run on the full transliteration and checked against real texts of the period and
against controls. Every script uses a fixed seed. For every external file, the provenance records where it came from,
when it was downloaded and its SHA-256.

---

## Stopping point and review

*24 December 2026, after test 143. This review and the five tests it rests on (139 to 143) were done with Claude Fable 5.2 Extra (Anthropic). The 138 earlier tests were done with Claude Opus 5.5 and 5.6.*

**This is not one more batch of tests.** It is a stop to look at everything done so far with a single measure, say what still stands and decide whether to go on and where. No new tests are under way, and none will be until a path is chosen.

### Why stop

The latest batches were refining smaller and smaller details. Each test answered a narrow question: whether it is this language, whether it is that cipher, whether a scribe without a message imitates such a feature. The answers added up, but not into one account. We went back to a simple principle: **to explain a text is to be able to predict it**. A single model tries to guess each word of the Voynich on bifolia it has not seen, and what each thing we know saves is counted in bits. Everything before then fits into the same account, and what remains unexplained becomes visible.

### How the review was done

There were five steps, each with its prediction sealed before looking at the result. 13 of 16 predictions held; the three that failed expected more structure than there is.

| Step | Test | What was done | What came out |
|:--:|:--:|:--|:--|
| 1 | 139 | Try the measure on control texts only | It only tells apart a message that fills every word |
| 2 | 140 | Measure what writing explains | The place in the line; copying and altering, very little |
| 3 | 141 | Measure what knowing the words before adds | Nothing: 0.000 bits per word |
| 4 | 142 | Merge the glyphs that swap most often and repeat | Neither word order nor a message appears |
| 5 | 143 | Compare with a theory-free predictor | It does as well as our model |

**The measure has a limit, and that comes first.** Before using it a gate was announced: if it could not tell a text with 20% of its words carrying a message from one with none, it would be no use for setting bounds. It does not pass. It only sees a message that fills every word (test 139). Nothing below says how much of a partial message there could be.

### The whole account, in bits per word

Each row adds something that is known and shows how much it saves when guessing a word. The last two columns are control texts laid out in the format of the stars section.

| What is known when guessing each word | Stars | Herbal A | Balneological | Plain Latin | Scribe without a message |
|:--|:--:|:--:|:--:|:--:|:--:|
| Only the rules of glyphs inside the word | 11.64 | 11.40 | 10.14 | 17.57 | 12.02 |
| + the vocabulary of the other bifolia | −0.24 | −0.21 | −0.34 | −4.00 | −0.29 |
| + copying or altering what is written on the page | −0.10 | −0.05 | −0.09 | −0.33 | −0.43 |
| + the place in the line | −0.31 | −0.26 | −0.23 | 0.00 | −0.18 |
| + the neighbouring pages | 0.00 | 0.00 | 0.00 | −0.02 | 0.00 |
| + the shape of the previous word | −0.05 | −0.01 | −0.06 | −0.16 | −0.10 |
| + which words come before | **0.000** | **−0.002** | **0.000** | −0.152 | 0.000 |
| + what the page is about | 0.000 | −0.001 | 0.000 | −0.007 | 0.000 |
| **Left unexplained** | **10.95** | **10.86** | **9.42** | 12.90 | 11.02 |
| Theory-free predictor | 10.87 | 10.91 | 9.51 | 12.59 | 11.43 |

*The rows on writing follow the order of a count added after seeing the data of test 140. In the sealed order, the place in the line saves 0.34, 0.28 and 0.26 bits, and copying plus altering, 0.07, 0.03 and 0.06.*

Everything we know, apart from the rules of glyphs, saves 6, 5 and 7% of the bits. In the control Latin, 27%; in the scribe without a message, 8%.

### What is left of each hypothesis

| Hypothesis | What was tested and does not fit | What stays open |
|:--|:--|:--|
| **A language written in another alphabet** | 25 languages of the period give no signal, and neither does a strict dictionary (tests 1 to 22 and 77). Nor do Hebrew or Italian by syllables (test 128), nor Latin by syllables in Voynich B (test 132). A plain language leaves order among its words, and here there is none (test 141). | Languages that were not measured. One hint in favour remains: paragraphs end as in a language (test 109), although a text without a message imitates it with one gesture (test 114). |
| **An enciphered message** | Simple substitution and almost all the period ciphers tried (tests 1, 2 and 7). A cipher like the Naibbe, which gives the shape of the words but not their sequence (test 28). Replacing letters with pieces, word by word, with or without filler (tests 125 and 136). A Latin or Italian text letter by letter, even with 80% filler (test 135). A message in every word with a cipher that keeps the words (tests 139, 141 and 142). | A message in half the words or fewer. A cipher that abbreviates or writes the same word in many ways. A list of unconnected items or a code of numbers. |
| **A text without a message** | Copying and altering what is already written, as our scribes do (tests 78 to 131). They imitate many features, but in them copying explains 4 to 24 times more than in the Voynich (test 140), and the most complete one gets only 4.2 of 8 features it was not taught (test 110). | A procedure that makes the words without copying: a table, a grille or a count. None has been tried. |

**What stands firm, whatever the hypothesis.**

- Words are built from pieces in fixed places, and those rules of glyphs explain almost everything that tells one word from another (test 140).
- The line is the unit of work. The place in the line is what explains most (test 140), and the first letter of each line depends on that of the line above, with a table shared by the five scribes.
- The herbal seems made bifolium by bifolium: the two leaves of a bifolium resemble each other in the text, the ink and the green of the plants.
- The drawing is not reflected in the text.

### What the review corrects

- **Word order is not “small but not zero”.** That is how it came out in tests 95 to 98. Once the place in the line and the shape of the previous word are discounted, it comes out as zero; only Herbal A stays slightly above its own shuffled lines (test 141).
- **The scribes without a message are not the Voynich.** They were the best model we had. They resemble it in many features, but they are made of copying and altering and the Voynich is not: our model explains them 0.3 to 1 bit better than the theory-free predictor, and not the manuscript (tests 140 and 143).
- **Counting imitated features was not enough of a measure.** A scribe leaves 25.2 of 32 features inside the range of the Voynich (test 110) and is still made in another way. The account in bits shows it; the feature scoreboard does not.

### What is reconsidered

- **What the text says about itself is almost all measured.** Of the 10 or 11 bits of each word, everything we know apart from the rules of glyphs saves between 5 and 7%; in the control Latin, 27%. Two models built on different ideas stop at the same point.
- **The statistics of the text alone cannot decide whether there is a message.** Choosing words at random within the rules and enciphering a message well give the same numbers. The tests have ruled out particular kinds of message and particular kinds of text without a message: those in the table above.
- **Going on with small tests pays little.** The latest ones moved decimals of single features. What is left to explain is not in the order of the words nor in the page: it is inside the word and in the line.

**What cannot be claimed.** That there is no message, nor that the text was made without copying: only that copying explains little beyond what the rules of glyphs already explain. Three blocks were measured, each by a single hand: some 24,500 of the 34,800 words written in paragraphs.

### Where to go from here

None of these paths has been started; they are there to choose from.

- **Make the words without copying.** Look for the shortest procedure that gives words with those rules and that variety: a table, a grille or a count. If it exists and is simple, it is the best explanation of a text without a message; if not, the best hint of the opposite. It is measured with the same account: the bits it leaves unexplained.
- **The line as the unit of work.** It is what explains most: the place in the line, the linked initials and the ornament of the first line.
- **What lies outside the text.** Labels, drawings, ink and bifolia. So far only the ink and the bifolia go with the text.
- **Stop here.** Leave the repository as a record of what has been tested and ruled out.

---

## Recent changes and conclusions

*Latest first. Each batch of tests adds its own section, and earlier ones stay below as they were written.*

---

### Tests 139 to 143 · 24 December 2026

![Folio 103r with the words of one line boxed one by one](docs/img/pruebas/139_143_orden_f103r.jpg)

*Folio 103r, stars section. In blue, the words of one line. This batch measures how much what is already written helps to guess each word: its place in the line helps; knowing which words come before does not (test 141). Beinecke MS 408, Yale University Library.*

**These five tests are the account behind the stopping point.** The table in bits, what is left of each hypothesis and the paths to choose from are above, in [Stopping point and review](#stopping-point-and-review). Here, as in the other batches, is what each test gave.

**In one sentence:** almost all the information in the Voynich is in which word is written at each place, and that choice does not depend on the words before; the rest of what we know explains little, and a theory-free predictor finds nothing that we are missing.

- **The measure has a limit, and it was known before using it.** A gate had been announced: if it could not tell a text with 20% of its words carrying a message from one with none, it would be no use for setting bounds. It does not pass. It only tells apart a message that fills every
  word, in plain language or with a letter-by-letter cipher that does not abbreviate. With half the words it no longer sees it, and with an abbreviating cipher, only sometimes. The work went on knowing that this is all it can rule out (test 139).
- **Knowing which words come before does not help to guess the next one.** In all three blocks the gain is 0.000 bits per word, and 0.004 at most. In twelve plain-language texts, laid out in the same format, it runs from 0.02 to 0.68. With a message enciphered in
  every word, from 0.02 to 1.1. The Voynich has less word order than almost all our copied filler, and as little as our scribes without a message (test 141).
- **What explains most is the place in the line, not copying.** The place saves 0.26 to 0.34 bits per word, more than in any control text. Copying or altering words of the same page saves less than in any language, and 4 to 24 times less than
  in our scribes without a message, which copy too much (test 140).
- **The vocabulary counts for very little.** Knowing the words of the other bifolia saves 0.2 to 0.3 bits. In a language, 2.8 to 4.5. Almost everything that tells one Voynich word from another fits into rules of glyphs (test 140, count added after seeing the data).
- **Merging the glyphs that swap most often reveals nothing.** They are “a” and “o”, “ch” and “sh”, “l” and “r”, “k” and “t”. Reading them as the same glyph, one pair at a time or all four at once, brings out no word order, and the keyless reading of test 135 still gives
  no message. In texts with variants planted by us, the same method finds them and recovers all the order (test 142).
- **A theory-free predictor sees nothing more.** It reads glyph by glyph, knowing nothing of words or copies. On the Voynich it does as well as our model, within 0.1 bits. On the control texts that difference runs from −2.1 to +1.6.
  Nor does it gain anything by looking at the glyphs of the words before (test 143).

**Predictions that failed.** Three of 16, and all three expected more structure than there is: that the measure would also tell apart an abbreviating cipher (test 139), that altering would save more than in a language (test 140) and that the Voynich would keep some word order that our
scribes lack (test 141).

**Corrections.** Word order, “small but not zero” in tests 95 to 98, comes out as zero once the place in the line and the shape of the previous word are discounted; only Herbal A stays slightly above its own shuffled lines. The scribes without a
message of tests 78 to 131 resemble the Voynich in many features, but they are made of copying and altering and the Voynich is not: our model explains them much better than it explains the manuscript (test 143). And test 139 carries two seals: the first was never checked because the program
stopped while reading two texts, before writing any result; the same prediction was sealed again under another name.

**What cannot be claimed.** That there is no message. Beyond what the measure can see are one filling half the words or fewer, one with a cipher that abbreviates or writes the same word in many ways, a list of unconnected items or a code of numbers.
Nor that the text was made without copying: the claim is only that copying explains little beyond what the rules of glyphs already explain. Three blocks were measured, each by a single hand: some 24,500 of the 34,800 words written in paragraphs.

**Next.** Nothing is under way. The four paths to choose from are in [Stopping point and review](#stopping-point-and-review).

---

### Tests 129 to 138 · 24 December 2026

![Folio 39r with the words with “sh” in the first line of three paragraphs marked](docs/img/pruebas/129_138_sh_f39r.jpg)

*Folio 39r, three paragraphs; a clear case, chosen as an example. In blue, words with “sh”, the glyph “ch” with a stroke above it, in the first line of each paragraph. Leaving out the first word and the words with tall glyphs, those three lines have seven with “sh” and one with “ch”; the others, five and nineteen (test 134). Beinecke MS 408, Yale University Library.*

**In one sentence:** the Voynich remains unread; a message in Latin or Italian enciphered letter by letter would have been read even if four words out of five were filler, and part of what sets the first lines apart looks like fancy lettering.

- **A simple message hidden among filler would have been seen.** A new method reads, without the key, texts enciphered by us with 80% of copied words. With the Voynich it gives the same as with a text without a message (test 135).
- **Enciphering and padding is not enough to imitate the Voynich either.** The best mixture, with everything tuned at once, gets 20.4 of 32 features; a scribe who only copies and alters, 25.8 (tests 130 and 136).
- **The first lines are recognisable throughout the book, but not by a vocabulary.** They are recognised by a few glyphs: more “p”, “f” and “sh” (test 129). The extra “sh” looks like a flourish on “ch”: it is most frequent as the paragraph
  begins, fades along the line and is gone in the second. If so, *chol* and *shol* would sometimes be the same word. The words with “p” really are different ones (test 134).
- **The scribe without a message resembles Voynich A as much as B, and imitates neither.** It gets 24.8 and 24.0 of 32 features, and tuning it to A gives it only half a feature more (test 137). Correcting its five remaining
  failures did not bring it closer either in what nobody had tuned (test 131).
- **Nor does it fit Latin enciphered by syllables**, with a method that reads half of its control. Only Voynich B could be examined (test 132).
- **The herbal drawings do not follow the order of the bifolia obtained from the text.** Of the things outside the text, only the ink goes with it (test 133).
- **The relation between the ink of a leaf and its favourite glyphs is not confirmed**, but nor is it explained by some glyphs leaving more ink than others (test 138).

**Predictions that failed.** Three of 27: two in test 134, where the flourish was expected to show with every word too, and one in test 137, where the scribe was expected to resemble B more than A.

**Corrections.** Test 129 said the extra “sh” could not be seen in the stars section: it is there, hidden by the words with “p” and by the weight of long paragraphs (test 134). And the negative result of test 95 said nothing about a
letter-by-letter cipher with filler: that method would not have seen it (test 135).

**What cannot be claimed.** That there is no message: with 90% filler, several pieces per letter or abbreviations, the new method has not been shown to read anything, and in the Voynich the pieces of the cipher are assumed to be its most used groups of glyphs. Nor that “sh” and “ch” are the same letter: opening words paired one by one
with the usual ones would give the same result.

**Next.** Read less simple ciphers without the key, and see what changes in other tests if “sh” and “ch” are read as the same letter in the first lines.

---

### Tests 124 to 128 · 23 December 2026

![Folio 10r with the first and last word of five lines marked](docs/img/pruebas/124_128_bordes_f10r.jpg)

*Folio 10r. In blue, the first and last word of each line. That is where words used once gather, which a scribe without a message can now imitate (test 124), and where the sign of a freshly loaded pen was looked for and not found (test 127). Beinecke MS 408, Yale University Library.*

**In one sentence:** the Voynich remains unread; replacing letters with signs word by word does not explain it, nor does Hebrew or Italian by syllables, and two more features stop being a hint of a language.

- **Two more features no longer point to a language.** A scribe without a message also obtains the words used once at the edges of the line and the letters that change along it. Even so, it does not imitate the Voynich: it gets 23.5 of the 32
  features it was tuned on and 4.8 of eight new ones (test 124).
- **Enciphering word by word is not enough.** The best of more than a thousand ciphers tried gets 11.8 of 32 features; a scribe without a message, 25.1. What depends on the surrounding words is missing: repetitions, similar neighbours and
  linked initials. If there is a message, something else would be needed, such as filler, or another kind of cipher (test 125).
- **The “p” of the first lines is not a changed “k”, neither letter by letter nor by groups.** No fixed change of “pch” explains the missing “k”, and in the second line “k” is already normal. What fits best is a vocabulary of its own,
  not yet shown (test 126).
- **There is no sign that the pen was refilled at the beginning of the line**, not even at full resolution and discounting the shape of the words. A fall of two levels out of 255 would almost always have been seen (test 127).
- **It does not behave like Hebrew or like Old Italian written by syllables.** The method now reads 96% of a Hebrew text enciphered by us (4% before), and the Voynich stays below a seventh of the signal those texts would give. Latin by syllables
  still cannot be tested (test 128).

**Predictions that failed.** One of 15, in test 127: the last word of the line was expected to look lighter, and it does not.

**What cannot be claimed.** That there is no message: only these ways of enciphering are ruled out. Nor that the Voynich was made as the scribe of test 124 does it: its gestures were added by us.

**Next.** Check whether the first lines of paragraphs have a vocabulary of their own, and whether it is the same in every section; and measure other words invented for reciting.

---

### Tests 114 to 123 · 23 December 2026

![Folio 22r with the words of the first lines of paragraphs that carry “p” or “f” marked](docs/img/pruebas/114_123_pyf_f22r.jpg)

*Folio 22r, two paragraphs. In blue, the words with “p” or “f”, two tall looped glyphs that appear mostly in the first line: there are none in the other lines of these two paragraphs (test 119). Beinecke MS 408, Yale University Library.*

**In one sentence:** the Voynich remains unread; two hints in favour of a message lose strength, a cipher like the Naibbe fits less well, and the first real text appears that puts long words with long words as it does: magic
words without meaning.

- **Some magic words do what no measured language does.** Those of the *Ars notoria*, invented for reciting, put long words with long words as the Voynich does. The plant names of a real list do not. There are only 392 words: it needs
  repeating with others (test 117).
- **Two hints of a message no longer count on their own.** A scribe without a message can end paragraphs in rare, long words with a single gesture (test 114) and have “topic words” if it copies from what is in sight (test 120).
- **If there is a cipher, it respects the words.** Those that do keep the paragraph endings of nine real texts; the Naibbe, which splits them, loses the rarity in all and the length in eight (test 115).
- **The line behaves like a line of verse, not like prose cut at the margin.** Some letters pull to the left and others to the right, in every section. Neither prose nor the scribes without a message do this (test 121).
- **“p” is not a letter in disguise in Voynich B.** In A it takes the place of “k” in the first line, though in different words (test 119).
- **Three things were mostly chance or rules already known:** that so many words split in two (test 122), the pieces of double words (test 116) and most of the “Neal keys”, which stand at 1.19 times what is expected and only in the
  stars (test 123).
- **The stroke does not confirm the order of the bifolia** that does go with the ink (test 118).

**Predictions that failed.** Seven of 28, in five tests: one in 115, two in 116, one in 117, one in 119 and two in 122.

**What cannot be claimed.** That the Voynich is a magical or invented text: a single short list is not enough. Nor that there is no message: no scribe without a message gives the endings, the topic words and the order within the line all at once.

**Where they come from.** Tests 119 to 123 check ideas of other authors: Stafford, Feaster and Zattera (2022), Montemurro and Zanette (2013), Rozanova and Temerev (2026), and Philip Neal and Nick Pelling.

**Next.** Measure other words invented for reciting, and look for a cipher that respects the words and also gives the other oddities of the text.

---

### Tests 102 to 113 · 22 December 2026

![Folio 103r with the last word of seven paragraphs marked](docs/img/pruebas/102_113_finales_f103r.jpg)

*Folio 103r. In blue, the word that closes each paragraph. Across the book, and on average, it is longer and rarer than those in mid-line, as in a language (tests 108 and 109). Beinecke MS 408, Yale University Library.*

**In one sentence:** the Voynich remains unread; a text without a message can imitate more and more of its features, but not yet all at once, and two new hints appear: paragraphs end as they do in a language, and
the ink goes with the order of the bifolia obtained from the words.

- **Several features no longer point to a language.** A scribe without a message can give the word order of Voynich B (test 102), put long words with long words if it prefers similar lengths (test 104)
  and have as many words used only once (test 110).
- **No scribe without a message imitates it whole.** The best gets 4.2 of 8 features it was not shown; samples of the Voynich itself, 7.8 (tests 105 and 110).
- **Long words go with long words**, and this is not seen in any of the real texts measured, nor in verse or in manuscripts with their own lines (tests 103 and 112).
- **Nearly half of the rare words are variants of common words**: one letter changed or two words joined. This fits copying with alterations and also enciphering with a table (test 111).
- **Paragraphs end as they do in a language**, with longer and rarer words. The generators tested do not do this, but they had no gesture for it either (tests 108 and 109).
- **The ink changes along the order of the bifolia obtained from the words** in herbal A. This fits work done in stages; it does not show that this is the order of writing (tests 107 and 113).

**Predictions that failed.** The three of test 108: the stars were expected to close their paragraphs with nothing special, and the last word is different throughout the book. Two of the four of test 109, very
narrowly. And that of test 113: the ink was expected not to go with the order.

**What cannot be claimed.** That there is a message, or that there is none. Nor whether herbal A uses a few recurring habits (test 106, undecided).

**Next.** Give the scribe without a message a gesture for closing paragraphs and rare words at the ends of the line, and repeat the relation between order and ink in another section.

---

### Tests 92 to 101 · 22 December 2026

![Folio 88r with the labels of six roots marked](docs/img/pruebas/092_101_etiquetas_f88r.jpg)

*Folio 88r, pharmacy section. In blue, the labels next to the roots: we checked whether they were names of herbal plants, and they do not seem to be (test 101). Beinecke MS 408, Yale University Library.*

**In one sentence:** Voynich B keeps a little order between words that the meaningless generators tested almost reach, but none of the new
attempts to read it succeeds; the manuscript remains undeciphered.

- **It is not a piece-by-piece cipher in the languages that could be tested.** If each piece of a word were a letter, the method would recover
  texts in Latin, Italian, Occitan, Catalan and Middle High German; in the Voynich it finds nothing (tests 96 and 99).
- **Voynich B has a remnant of order of its own**, half that of a typical language. It lies in the word sequence itself and in all its
  sections. The best generator without a message falls just short (tests 95, 97 and 98).
- **Each leaf has several independent habits.** It prefers some glyphs to others in many pairs, but one preference does not predict the
  rest. They are not a few equivalent glyphs (tests 94 and 100).
- **The pharmacy labels do not look like plant names** shared with the herbal (test 101).
- **The photos are not enough to tell how it was made.** The paint offsets come from today's page order, and it is not visible what was done
  first, drawing, writing or painting (tests 92 and 93, proposed by Astra_6.3).

**Predictions that failed.** Test 100 expected the habits of a leaf to be related to each other and the ink not to be related to them: it came
out the other way round. The link with the ink disappears once each page's glyphs are accounted for, and stays unresolved.

**What cannot be claimed.** That Voynich B's remnant of order is a language: its margin over the generators is smaller than the noise of the
measure. Nor that Hebrew or a syllable cipher is ruled out: the method does not recover its own controls (test 99).

**Next.** Tune the generator without a message to Voynich B's order, to see whether that order can be explained without meaning.

---

### Tests 85 to 91 · 22 December 2026

![Folios 40v and 33r, the two leaves of one bifolium](docs/img/pruebas/085_091_pliego_f40v_f33r.jpg)

*Folios 40v and 33r. Today they are apart in the book, but they are one folded piece of parchment: a bifolium. We checked whether the two leaves of each bifolium share assembly, text, paint and ink (tests 85 to 91). Beinecke MS 408, Yale University Library.*

**In one sentence:** the text, the ink and the green of the plants all change from bifolium to bifolium, which suggests that the herbal was
made bifolium by bifolium; the manuscript remains undeciphered.

- **The ink also goes by bifolium.** The two leaves of a bifolium are as alike in their ink as the two sides of a single leaf, while pages
  that face each other in today's book are not (test 91).
- **The bifolia seem to have been written loose**, not already sewn into quires (test 85), and the green of the herbal also changes from
  bifolium to bifolium (test 87).
- **What unites the text of a bifolium is the form of its words**, rather than a vocabulary of its own (test 88). A single real work almost
  never gives that result; a mixture of texts in different dialects can.
- **That form does not change gradually** along the herbal, as an evolving hand would (test 90).
- **The start of the line is still not fully explained.** Choosing the first word and adding a glyph to it improves the generator, but not
  enough (test 86).

**Corrections.** The control of test 88 was too optimistic: a real book holding a single work is also classed as "habit of form" 56% of the
time. In test 90, the sealed rule gave a "yes" to a few habits that repeat; it does not hold with other seeds and is left undecided.

**What cannot be claimed.** That the text has no meaning: a key that changes by bifolium, or sources with different spellings, would also
explain it. Nor that text, ink and paint change together: no link is seen between them, but with 21 bifolia only a very strong one would
show (tests 89 and 91).

**Next.** Measure ink and text by bifolium in other sections, to find out whether the form of the words changes with the session.

---

### Tests 72 to 84 · 21 December 2026

![Folios 23r and 57r, with two similar plants](docs/img/pruebas/072_084_plantas_f23r_f57r.jpg)

*Folios 23r and 57r, two plants that are alike in the features measured on the photographs. We checked whether pages with similar plants also have similar texts, and they do not (tests 79 and 80). Beinecke MS 408, Yale University Library.*

**In one sentence:** the manuscript remains undeciphered and no language shows up underneath, but the text looks made with
rules and written bifolium by bifolium.

- **No language shows up.** With a strict dictionary in fifteen languages, the Voynich stays at the level of meaningless
  texts (test 77).
- **The text is unrelated to the plant drawings.** Pages with similar plants do not have more similar texts, not even with
  the images at full resolution (tests 79 and 80).
- **The scribe seems to have worked bifolium by bifolium.** This is the strongest result of the batch: the two leaves of a
  bifolium are much more alike in their text than two other leaves of the same quire, scribe and Currier language (test 84).
  The colour of the drawings points the same way, unconfirmed (test 82). It supports what
  [Layfield and Davis (2026)](https://doi.org/10.4000/16k0a) had already proposed.
- **Each line's initial follows a rule of the margin.** It depends on the initial of the previous line, not on how that line
  ends (test 73).
- **A meaningless procedure imitates much of the text, but not all.** The best generator reproduces 14.5 of 19 features on
  average (test 78). It fails mostly at the start of the line; adding a glyph there fixes it but spoils the vocabulary
  (test 83).

**Corrections.** The link between line initials was not a new finding: [tavie described it in 2024](https://www.voynich.ninja/thread-4343.html). Test 49, on
the ink, goes from "weak hint" to "inconclusive".

**What cannot be claimed.** That the text has no meaning: real content that changed topic by bifolium would give the same
result as an invented text copied from the bifolium at hand. Nor is the original order of the bifolia known.

**Next.** Understand how the first word of each line is chosen, and see whether the likeness between bifolia allows their
original order to be reconstructed.

---

## All the tests, in order

---

### 1 to 22 · Is there a language underneath?

The Voynich was compared with languages of the period, with simple ciphers and with meaningless texts.

![Folio 75r with five nearly identical words in a row](docs/img/pruebas/001_022_palabras_repetidas_f75r.jpg)

*Folio 75r. In blue, five nearly identical words in a row (qokeedy qokeedy qokedy qokedy qokeedy): no language measured repeats this much. Beinecke MS 408, Yale University Library.*

| Test | Question | Verdict |
|:--:|:--|:--|
| 1 | Simple substitution | Rejected |
| 2 | Verbose cipher with homophones | Rejected |
| 3 | Meaningless text | Not proven, but the best fit |
| 4 | Syllabic code | Very unlikely |
| 5 | Improved self-citation generator | Does not reproduce the Voynich |
| 6 | Labels and drawings | Weak link to the drawings |
| 7 | Period ciphers and disguises | Almost all rejected |
| 8–15 | Medieval German, Old Occitan and Old Italian, Hebrew, Arabic, Catalan, Venetian and Milanese, Alpine languages, Old Anatolian Turkish | No sign |
| 16 | The shuffled Voynich | Word order adds nothing to decipherment |
| 17 | Word order by scribe and section | Weak order, not zero |
| 18 | A copier with line rules | Reproduces the line, not the order |
| 19 | The key on held-out pages | No sign |
| 20 | The shuffled Voynich with other languages | Order adds nothing |
| 21 | Other transliterations | The fingerprint holds |
| 22 | Persian and Chagatai | No sign |

---

### 23 to 46 · Drawings, labels and other explanations

We looked for a link with the drawings and tried generators, rule-based ciphers, numbers and unusual texts of the period.

![Folio 71r, a zodiac wheel with a label next to each figure](docs/img/pruebas/023_046_zodiaco_f71r.jpg)

*Folio 71r, a zodiac wheel. Each figure has a star and a label: we checked whether they were a numbered calendar, and they are not (test 30). Beinecke MS 408, Yale University Library.*

| Test | Question | Verdict |
|:--:|:--|:--|
| 23 | The herbal drawings and their text | No detectable link |
| 24 | A generator in the style of Bouchard | Mimics the order, but leaves a trace |
| 25 | False spaces? | Explains the contact letters, not the shape |
| 26 | A combined generator | No setting fits |
| 27 | The line as a unit | Each line is a unit |
| 28 | The Naibbe cipher | Reproduces the shape, not the sequence |
| 29 | Medieval Latin with its abbreviations | No sign, but explains part of the line effect |
| 30 | Are the zodiac labels a calendar? | Not a numbered calendar |
| 31 | A cipher that restarts its key on each line | Explains the line as a unit, not the rest |
| 32 | Line autokey with self-citation | Comes closer; the nulls dilute the contact letters |
| 33 | Plaintext of short entries | The crossing between lines disappears; the rest does not change |
| 34 | Three scribal gestures | Each fixes its feature, but overshoots |
| 35 | Gibberish written by people | Lacks the Voynich's line features |
| 36 | Joint scoreboard and parameter search | The tuned scribe reaches 9 of 12 features on new texts |
| 37 | A and B, the same cipher with two keys? | A and B differ more than two keys would |
| 38 | One plaintext word per line | Lines too short or too many nulls |
| 39 | An acrostic? | Each line's initial depends on the previous line's (described earlier by tavie, 2024) |
| 40 | Each line a table record? | No visible fixed fields |
| 41 | Nomenclator with slot-built words | Keeps the language's entropy and sequence |
| 42 | Words that are numbers? | Vocabulary ten times smaller |
| 43 | Ink at the start and end of the line (500 px) | No signal at this resolution |
| 44 | The «magical words» of the *Ars notoria* | They look like names in a language, not like Voynich |
| 45 | Hildegard of Bingen's *Lingua ignota* | Matches only in the endings |
| 46 | Classical Chinese with tones | Matches entropy and repeats, not the rest |

---

### 47 to 71 · The first letter of each line

We studied why the initial of a line depends on that of the line before.

![Folio 44v with the first letter of each line marked](docs/img/pruebas/047_071_iniciales_f44v.jpg)

*Folio 44v. In blue, the first letter of each line: repeating that of the line before is avoided and certain pairs are preferred (tests 47 to 71). Beinecke MS 408, Yale University Library.*

| Test | Question | Verdict |
|:--:|:--|:--|
| 47 | The initials link, by scribe and section | Three scribes do it, in four sections |
| 48 | The tuned scribe against each section | Passes the section exam; fails the initials one |
| 49 | Ink word by word (2000 px) | Inconclusive: no refill shown at the line start |
| 50 | The scribe with an alternation rule | A simple rule gives the sign; the strength, not quite |
| 51 | Do the scribes share the substitutes of the initial? | Yes; a common table predicts other scribes, but not all the strength |
| 52 | The initials link in other transliterations | It holds in all three |
| 53 | Is it explained by the line's place or by the layout? | No: it survives every control |
| 54 | Which part of the line carries the link? | The first glyph, and nothing else |
| 55 | The common table on every line (registered prediction) | Gives the strength, loses the avoidance |
| 56 | Is the text written on a grid? | No: only the first word |
| 57 | Sequences of initials repeated down the margin? | Nothing beyond the pairs |
| 58 | Does the initial carry a hidden counter? | No: an echo of the pairs and drift |
| 59 | Correction of the initials shuffle | The figures change; the conclusions hold |
| 60 | Both initial rules together (registered prediction) | The closest so far, but the prediction is not fully met |
| 61 | Where does the table of initials come from? | A table of its own, for the margin |
| 62 | Do medieval copyists link their initials? (real lines) | No |
| 63 | And poetry, with its real verses? | No, although rhyme is detected |
| 64 | Does the chain cross paragraphs and pages? | It breaks at each paragraph |
| 65 | Was the column of initials written separately? | No: the ink goes with the line |
| 66 | Labels, radii and rings | Only paragraph lines link |
| 67 | Fine-tuning the combined rule (registered prediction) | Meets four of five predictions |
| 68 | Glyph shape or alphabet order? | Neither |
| 69 | Is the column of initials a message? | No, in 26 languages |
| 70 | Does scribe 2 in herbal B have another table? | No: same table, too few lines |
| 71 | Are q, o and d a class of their own? | No: mostly frequency; q weighs most |

---

### 72 to 84 · Scribal rules, plants and first bifolia

The rule of initials was refined, and we measured whether the text goes with the plants or with the bifolia. [Image and conclusions](#tests-72-to-84--21-december-2026).

| Test | Question | Verdict |
|:--:|:--|:--|
| 72 | Does scribe 3 have a table of its own? (sealed prediction) | Not informative (power 0.28); no sign of a scribe table |
| 73 | Does the initial depend on how the previous line ends? | No: margin rule; in B the ending changes at paragraph end |
| 74 | What do lines starting with q have in common? | Almost nothing: an initial, not a kind of line |
| 75 | Why do some initials prefer the 2nd line and other lengths? | The line above and the first word |
| 76 | Does the table drift through the book? | Slow drift only in herbal A |
| 77 | Strict dictionary in every language | No sign: the excess is short words |
| 78 | Full meaningless generator, with the margin rule | 14.5 of 19 features; line start fails |
| 79 | Fine plant features and vocabulary | No relation after controls |
| 80 | Plant detail at full resolution (sealed prediction) | No relation: the prediction holds |
| 81 | The last glyph at paragraph end, by scribe and section | Mostly scribe 3's stars |
| 82 | Can the bifolia be recognised from the drawings alone? (sealed prediction) · *Proposed by: Astra_6.3* | Unconfirmed hint in the outlines; colour is more alike within a bifolium |
| 83 | The generator with a line-start gesture (sealed prediction) | Fixes the line start but spoils the vocabulary |
| 84 | Does the text change by bifolium or by consecutive pages? (sealed prediction) | By bifolium, yes; by consecutive pages, unclear |

---

### 85 to 91 · The bifolia

We checked whether the herbal was written and painted bifolium by bifolium. [Image and conclusions](#tests-85-to-91--22-december-2026).

| Test | Question | Verdict |
|:--:|:--|:--|
| 85 | How were the bifolia assembled when written? (sealed prediction) | As loose bifolia, not as quires; the exact order cannot be told |
| 86 | How is the first word of each line chosen? (sealed prediction) | Choosing and adding improves on test 83's gesture, but is not enough |
| 87 | Was the herbal painted bifolium by bifolium? (sealed prediction) | Yes for the shade of green; same pages as test 82 |
| 88 | What unites the text of each bifolium? (sealed prediction) | The form of the words rather than a vocabulary of its own; does not rule out meaning |
| 89 | Do text and paint go together by bifolium? (sealed prediction) | No visible link; only a strong one is ruled out |
| 90 | Does word form change between bifolia gradually or in jumps? (sealed prediction) | Not gradually; whether a few habits repeat is undecided |
| 91 | Does the ink change between bifolia, and does it go with the text? (sealed prediction) | The ink goes by bifolium; its link with the text is unresolved |

---

### 92 to 101 · Making of the book, piecewise ciphers and word order

We looked for traces of how the book was made, tried to read the text piece by piece and measured the order it keeps. [Image and conclusions](#tests-92-to-101--22-december-2026).

| Test | Question | Verdict |
|:--:|:--|:--|
| 92 | Were the two inner faces of each bifolium ever in contact? (sealed prediction) · *Proposed by: Astra_6.3* | No signal: the paint offsets come from today's page order |
| 93 | Do the photos show what was done first, drawing, writing or painting? (pilot) · *Proposed by: Astra_6.3* | Not feasible with photos; the writing avoids the paint, but that does not give the order |
| 94 | Are there equivalent glyphs (homophones) chosen by leaf or by bifolium? (sealed prediction) | Not a few: each leaf's habit moves many glyphs at once, and merging them explains 18% of the bifolium similarity |
| 95 | Does a language appear when the words that look copied are removed? (sealed prediction) | No: order drops after filtering; Voynich B already had some order beyond the contact letters |
| 96 | Does the Voynich break if attacked as a Naibbe, in Latin or Italian? (sealed prediction) | No: the attack breaks two test Naibbe texts (92-94% of words), but not the Voynich |
| 97 | Does a meaningless generator reproduce Voynich B's word order? (sealed prediction) | None of the four, but by a hair: the scribe of test 78 reaches it in 4% of its texts |
| 98 | Where does that order lie: in the page, the place in the line or a section? (sealed prediction) | In the word sequence itself, throughout B |
| 99 | Does it fit Occitan, Catalan, Middle High German or Hebrew, or pieces worth a syllable? (sealed prediction) | Not the first three; Hebrew and syllables remain untested, because the method does not recover their controls |
| 100 | Is each leaf's habit a single thing, and does it go with the ink? (sealed prediction) | Several independent habits; the link with the ink disappears once the glyphs are accounted for and stays unresolved |
| 101 | Are the pharmacy labels plant names? (sealed prediction) | No sign: they do not match the openings of the herbal pages or of their own paragraphs |

---

### 102 to 113 · Can a text without a message imitate everything?

A scribe without a message was tested, feature by feature, and we looked for hints it could not give. [Image and conclusions](#tests-102-to-113--22-december-2026).

| Test | Question | Verdict |
|:--:|:--|:--|
| 102 | Can a tuned scribe without a message reach Voynich B's word order? (sealed prediction) | Yes, with one of four variants: the order no longer points to a language; it does not explain why long words go with long words |
| 103 | Why do long words go with long words in the Voynich? (sealed prediction) | It is the next word, throughout the manuscript, and more than three times the size in 26 real texts; half goes with the letters that touch |
| 104 | Do touching letters and extra spaces together put long words with long words? (sealed prediction) | Not enough: they give a quarter of the effect; a scribe without a message who prefers similar lengths does reach it |
| 105 | Can a scribe without a message imitate every feature at once? (sealed prediction) | Nearly, for the 24 it is tuned on (21.5), but not for the 8 held back (3.8): it repeats rare words too often |
| 106 | Does herbal A use a few writing habits that recur? (sealed prediction) | Still undecided: the new measure is right as often as that of test 90 |
| 107 | Do the bifolia resemble one another following some order? (sealed prediction) | The text alone cannot tell; nor is herbal A seen moving towards B |
| 108 | Are the endings in the stars section the formula of a list of entries? (sealed prediction) | The last word is different, but throughout the book: it does not point to a list (the three predictions fail) |
| 109 | In real texts, is the last word of a paragraph also rarer and longer? (sealed prediction) | Yes: here the Voynich behaves like a language, and the generators tested do not (two of four predictions fail, narrowly) |
| 110 | Is there a scribe without a message who gives as many words used once as the Voynich? (sealed prediction) | Yes, but it still does not imitate the Voynich: 4.2 of 8 held-back features |
| 111 | Where are the words used only once, and which words do they resemble? (sealed prediction) | Nearly half are variants of common words, far more than in any real text measured |
| 112 | Does verse put words of similar length together more than prose? (sealed prediction) | No: neither verse nor manuscripts with their own lines come close to the Voynich |
| 113 | Does the order of the bifolia recovered in test 107 go with the ink? (sealed prediction) | Yes: the ink changes along that order (the prediction fails); it does not show that this is the order of writing |

---

### 114 to 123 · Other authors' ideas, endings, lists and stroke

The questions left by the previous batch were finished, and five ideas published by other authors were checked. [Image and conclusions](#tests-114-to-123--23-december-2026).

| Test | Question | Verdict |
|:--:|:--|:--|
| 114 | Is one gesture when closing a paragraph enough for a text without a message to end like the Voynich? (sealed prediction) | In the main, yes: joining two words in one of every five closings; but it gets 4 of 6 held-back features |
| 115 | Does a real text keep those paragraph endings once enciphered? (sealed prediction) | Yes, if the cipher respects the words; the Naibbe loses the rarity in all nine texts and the length in eight (one prediction fails) |
| 116 | Which pieces are joined in “joined” words, and where? (sealed prediction) | There is no rule: they are the pieces chance would give (two predictions fail) |
| 117 | Do lists put words of similar length together, as the Voynich does? (sealed prediction) | The lists of names measured do not; the magic words of the Ars notoria do: the first real text to do so (one prediction fails) |
| 118 | Does stroke thickness also go with the order of the bifolia? (sealed prediction) | No: the stroke does not confirm what the ink said |
| 119 | Are “p” and “f” other letters in disguise in the first line? (sealed prediction) | In B, no; in A, “p” takes the place of “k”, but in different words (one prediction fails) |
| 120 | Can a text without a message have “topic words”? (sealed prediction) | Yes: copying from what is in sight is enough |
| 121 | Do letters change along the line, and only in the Voynich? (sealed prediction) | Yes, in every section; also in verse, but not in prose or in the scribes without a message |
| 122 | What are the uncertain spaces, and is it odd that so many words split in two? (sealed prediction) | They are truly in between; that words split is mostly chance (two predictions fail) |
| 123 | Are there “Neal keys” in the first lines? (sealed prediction) | Only in the stars, and much weaker than published: 1.19 times what is expected |

---

### 124 to 128 · The scribe and the line, ciphers that respect the words, ink and syllables

The five questions left open by the previous batch. [Image and conclusions](#tests-124-to-128--23-december-2026).

| Test | Question | Verdict |
|:--:|:--|:--|
| 124 | Can the scribe without a message also do what happens in the line? (sealed prediction) | It obtains the two features it lacked, but still does not imitate the Voynich: 23.5 of 32 features and 4.8 of eight new ones |
| 125 | Is there a cipher that respects the words and gives the other oddities of the Voynich? (sealed prediction) | None of those tried: the best gets 11.8 of 32 features, and a scribe without a message, 25.1 |
| 126 | What changes between “k” and “p” in the first lines? (sealed prediction) | It is not a fixed change of letter or of group; in the second line “k” is already normal |
| 127 | Was the pen refilled at the beginning of the line? At full resolution (sealed prediction) | No refill is seen; a fall of two levels would almost always have been seen (one prediction fails) |
| 128 | Does the Voynich fit Hebrew or a syllable cipher, with a method that does read them? (sealed prediction) | No: the method reads 96% of the Hebrew control and 74% of the Italian one by syllables, and the Voynich stays far from their signal. Latin by syllables still cannot be tested |

---

### 129 to 138 · First lines, filler, scribes, Latin by syllables, drawings and ink

The questions left open by the previous batch and those raised by their answers. [Image and conclusions](#tests-129-to-138--24-december-2026).

| Test | Question | Verdict |
|:--:|:--|:--|
| 129 | Do the first lines of a paragraph have a vocabulary of their own, and is it the same in every section? (sealed prediction) | Recognisable throughout the book, but mostly by a few glyphs: more “p”, “f” and “sh” |
| 130 | How much copied filler does a cipher need to resemble the Voynich, and could it still be read? (sealed prediction) | It gets closer (from 8.4 to 16.9 features out of 32) without reaching it, and the message could still be read with the key |
| 131 | Can what still fails in the scribe without a message be corrected? (sealed prediction) | The five failures are corrected, but it is no closer to the Voynich in the features nobody tuned |
| 132 | Does the Voynich fit Latin enciphered by syllables, with a method that does read it? (sealed prediction) | No: the method reads half of its control and Voynich B gives less signal than two texts without a message. A could not be examined |
| 133 | Do the herbal drawings change along the order of the bifolia? (sealed prediction) | No: neither the shape of the plants nor the paint |
| 134 | The extra “sh” of the first lines: a flourish on “ch”, or other words? (sealed prediction) | It looks like a flourish that fades along the line, except in the words with “p” (two predictions fail) |
| 135 | Would we have read, without the key, a message enciphered and hidden among copied filler? (sealed prediction) | Yes, even with 80% filler; the Voynich gives the same as a text without a message |
| 136 | How far does the best mixture of cipher and copied filler go? (sealed prediction) | To 20.4 of 32 features; a scribe without a message reaches 25.8 |
| 137 | Does the scribe without a message imitate Voynich A too, or only B? (sealed prediction) | Neither: it gets 24.8 and 24.0 of 32 features, and tuning it to A hardly improves it (one prediction fails) |
| 138 | Does the ink of the same words on different leaves go with the habit of each leaf? (sealed prediction) | Not confirmed, nor explained by the glyphs: 15 bifolia remain and only strong relations would be seen |

---

### 139 to 143 · To explain is to predict: the whole account in bits

A single model tries to guess each word on bifolia it has not seen, and what each thing we know saves is measured. [Image and conclusions](#tests-139-to-143--24-december-2026).

| Test | Question | Verdict |
|:--:|:--|:--|
| 139 | Does the new measure tell a text with a message from one without? Controls only (sealed prediction) | Only if the message fills every word; with half or with 20% it does not see it, and the announced gate is not passed (one prediction fails) |
| 140 | What explains the writing of the Voynich: the place in the line, copying or altering? (sealed prediction) | The place in the line, more than in any control; copying and altering, very little (one prediction fails) |
| 141 | Does knowing which words come before help to guess the next one? (sealed prediction) | No: 0.000 bits per word in all three blocks, less than any language and than a message in every word (one prediction fails) |
| 142 | If “a” and “o”, “ch” and “sh”, “l” and “r”, “k” and “t” were the same glyph, would word order or a message appear? (sealed prediction) | No, neither one pair at a time nor together; the method does recover variants planted by us |
| 143 | Does a theory-free predictor see anything our model does not capture? (sealed prediction) | No: they do equally well, within 0.1 bits |

![What remains](docs/img/remains.jpg)

*The slides come from the narrated summary video of the first 71 tests (due for an update).*

## Key findings

![Cover slide](docs/img/cover.jpg)

1. **No language detected with the methods tried.**
   - The simple-substitution solver recovers 99.8–100% of the words of real Latin and Spanish enciphered that way, but
     reads only chance coincidences in the Voynich.
   - A verbose cipher with homophones breaks real texts enciphered that way, but does no better than chance on the
     Voynich.
   - 25 texts in languages close to the manuscript's date (c. 1404–1438) show no sign of a match:
     - Latin;
     - Old Italian and Old Occitan;
     - Middle High German;
     - medieval Hebrew and Arabic;
     - Catalan;
     - Venetian, Milanese and Piedmontese;
     - Alemannic and Romansh;
     - Old Anatolian Turkish;
     - Persian and Chagatai.
   - Attacked as a Naibbe cipher in Latin or Old Italian, it does not break, although the same attack breaks texts enciphered that way
     (test 96). Removing the words that look like copied filler does not reveal a language either (test 95).
   - The same model does not fit Occitan, Catalan or Middle High German either. Hebrew and pieces worth a syllable could not be tested
     (test 99). With a better method, which does read
     its controls, neither Hebrew nor Italian by syllables fits; nor does Latin by syllables in Voynich B (test 132); A could not be examined.
   - A message in Latin or Italian enciphered letter by letter can be read without the key even if four words out of five are copied filler; nothing comes out of the Voynich (test 135).
   - The pharmacy labels do not match the words that open the herbal pages, as they would if both were plant names (test 101).
2. **It looks like a language, almost.** Word frequencies follow Zipf's law, but:
   - letters are far too predictable (2.11 bits against 3.04–3.32 in real languages);
   - the same word repeats immediately about 20 times more often;
   - words are built from parts in fixed positions.
3. **The line is a unit.**
   - Word order carries only 0.06–0.14 bits, against 0.09–0.54 in languages.
   - Almost all of that order is in the letters that touch between neighbouring words.
   - Currier B has a little more, half that of a typical language: it lies in the word sequence itself and across its sections. The
     meaningless generators tested fall just short (tests 97 and 98), but a tuned one reaches it without losing the other features: that
     amount of order does not point to a language (test 102).
   - A long word attracts another long one right next to it, and a short one another short one, in A, in B and in every section of B. The sign
     was already published by Gaskell and Bowern (2022); what is new is that it comes neither from the page nor from the line, and that it is
     more than three times the size found in 26 real texts. Half of it goes with the letters that touch (test 103). A text without a message can reach it, but only
     with a gesture added on purpose: preferring words about as long as the previous one (test 104). Verse and manuscripts with their own lines do not come close either (test 112). The
     magic words of the *Ars notoria* do: of the texts written by people that were measured, the only one to reach it (test 117).
   - Some letters pull to the beginning of the line and others to the end, in every section; it also happens in verse, but not in prose (test 121). A scribe without a message can imitate it if it chooses words by their first letter (test 124).
   - Tuning the generator without a message on 24 visible features does not bring it closer to the Voynich in eight others it was not shown: it gets
     3.8 right, about the same as before. Above all, it repeats rare words too often (test 105). Another scribe without a message does give as many
     words used once, but it still fails half of the features it was not shown (test 110).
   - Nearly half of the words used once are a common word with one letter changed or two common ones joined; in real texts, one in four at most. This fits copying with
     alterations and also enciphering with a table (test 111).
   - The strongest dependence between words is inside a line. Between one line and the next there is none.
   - In Currier B the line that closes a paragraph ends more often in «y» and less in «m», mostly in scribe 3's stars
     (tests 73 and 81). The last word of each paragraph is rarer than mid-line words and begins and ends differently, but throughout the book:
     it does not indicate that the stars are a list of entries (test 108). Something similar happens in real texts, and not in the generators
     without a message tested (test 109), unless they are given a gesture for it (test 114). The Naibbe cipher loses it (test 115).
   - A cipher that only replaces letters with pieces, word by word, gives neither the repetitions, nor the similar neighbours, nor the link between initials (test 125).
   - The first line of each paragraph of Voynich A lacks half of its “k” and has too much “p”, but no fixed change of letter or group explains it (tests 119 and 126).
4. **Line initials are linked** (tests 39 and 47–76). tavie described the effect earlier, in August 2024
   ([voynich.ninja](https://www.voynich.ninja/thread-4343.html)); until 21 December 2026 this README wrongly called it «new».
   - The first glyph of a line depends on that of the previous line, at 0.09–0.18 bits.
   - Lines avoid repeating the previous initial: in herbal A, 5.7% of consecutive lines start the same way, against
     14.1% expected by chance (figure corrected in test 59).
   - It holds with the Takahashi and Claston transliterations and against controls for place, length and layout
     (tests 52–53). It lies in the first glyph only: there is no grid, no rhyme and no counter (tests 54, 56–58).
   - Three of the scribes identified by Lisa Fagin Davis (2020) do it, in four sections. None of the 25 languages does.
   - The preferred pairs of initials (o → q, d → q, q → c, …) are shared by every scribe and by Currier A and B:
     - the mean correlation is 0.44 (z 6.6);
     - a table taken only from scribe 1 predicts the preferences of scribes 2 and 3, in a check registered beforehand;
     - that table is not the grammar inside the lines (r ≤ 0.21), so it is a rule of the margin itself (test 61);
     - scribe 2's herbal B, the one group the rule did not reproduce, has the same table: it just has few lines
       (test 70);
     - q, o and d, the most common preferred successors, are not a class of their own; the largest piece of the rule
       is whether the next line starts with q (tests 68 and 71);
     - there is no sign of a table of scribe 3's own, and the table drifts only slowly within herbal A (tests 72
       and 76).
   - It is a rule of the margin: the initial does not depend on how the line above ends, whereas in Latin manuscripts
     it does (test 73).
   - Nobody else does it: Latin manuscripts with their real lines (CREMMA) and seven verse texts show no link (tests 62
     and 63). It breaks at each paragraph, is absent from labels and radii, and the ink shows no separate pass (tests
     64–66). The column of initials is not a hidden message in any of 26 languages (test 69).
5. **The closest model is a systematic scribe.**
   - The scribe enciphers with a key that restarts on every line and pads with copied words.
   - Tuned on two texts, it reproduces 9 of 12 features on new texts.
   - With a rule that picks the line initial from the common table (tests 55 and 60), it reaches the Voynich's link and
     avoidance on new texts. Calibrated on four texts, it meets four of five registered predictions on four new
     texts (test 67).
   - A full meaningless generator with that rule keeps 14.5 of 19 features within the Voynich's bands (11.7 without
     the rule); it still does not reproduce the line-start effect (test 78).
6. **Ink.**
   - At 500 px there is no signal at line starts. Nor at full resolution and discounting the shape of the words: a fall of two levels would almost always have been seen (test 127).
   - At 2000 px a pen refill at line starts is not shown: compared within the same lines, the first word looks darker than
     the last on rectos but not on versos (corrected 21 December 2026).
   - The ink goes by bifolium: the two leaves of a bifolium are as alike as the two sides of one leaf (test 91, sealed prediction,
     p 0.0016).
7. **The drawings.** With the colour and layout of the paint (test 23), the shape of the plant (test 79) and the
   full-resolution detail (test 80, sealed prediction), the text is not more alike between pages with similar plants
   once language, scribe and quire are controlled.
8. **The bifolia.** The two leaves of a bifolium are more alike in their text than any two leaves of the same quire, scribe
   and language (test 84, sealed prediction, z 6.7): the scribe seems to have worked bifolium by bifolium, as Layfield and
   Davis (2026) already proposed. It says nothing about meaning.
   - In simulations, loose bifolia are the closest match, not quires (test 85). The green and the ink also go by bifolium (tests 87
     and 91).
   - The form of the words unites them rather than a vocabulary of their own (test 88), and that form does not change gradually
     (test 90).
   - The paint offsets are those of today's page order: none are seen between the inner faces of bifolia that do not touch today
     (test 92). This does not rule out that they were written loose.
   - The writing avoids the paint, but the photos do not show which was done first (test 93, pilot).
   - It is not a few equivalent glyphs: each leaf has a habit that changes many glyphs at once, and merging the pairs explains only
     18% of the bifolium similarity (test 94).

![Line initials are linked: folio 44v](docs/img/initials.jpg)

![Languages of the period, one by one](docs/img/languages.jpg)

## Read the results

| File | What it is |
|:--|:--|
| [`docs/intro.md`](docs/intro.md) | Introduction: the manuscript, its history, the hypotheses and all the tests; a good place to start |
| [`video/intro_en.html`](video/intro_en.html) | Background infographic: the manuscript's history, the main hypotheses and the failed decipherment attempts (English translation) |
| [`video/index.html`](video/index.html) | The same infographic in Spanish (original) |
| [`informes/informe_voynich_en.html`](informes/informe_voynich_en.html) | Full report in English: all 143 tests, method, tables and figures (self-contained HTML) |
| [`informes/informe_voynich_es.html`](informes/informe_voynich_es.html) | The same report in Spanish |
| [`informe_voynich.md`](informe_voynich.md) | Working log in Spanish, test by test, with every command and seed |
| [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md) | Provenance of every external file: URL, date, licence or rights, SHA-256 |
| [`resultados/`](resultados/) | CSV results of every test |
| [`docs/pruebas.csv`](docs/pruebas.csv) | Index of the tests, one row each: title and verdict (Spanish and English), date, scripts, seeds, result files, registered prediction, command to rerun it and link to each report |
| [`resultados/SHA256SUMS`](resultados/SHA256SUMS) | SHA-256 of every result file, checkable with `shasum -a 256 -c` |

GitHub shows HTML files as source code: to read the reports, download them and open them in a browser.

## Repository layout

```
analisis/      Python scripts: one per test (prueba_*.py, hipotesis_*.py), shared engines and report generators
resultados/    CSV and JSON results of every test, plus a few image crops
figuras/       Basic statistics figures
informes/      Self-contained HTML reports (English and Spanish)
datos/         PROCEDENCIA.md: provenance of every external file (the files themselves are not included)
docs/img/      Images used in the READMEs (Spanish versions in docs/img/es/)
video/         Background infographic (Spanish original and English translation), also the video's introduction
```

Script names, comments and the working log are in Spanish. The English report explains each test in full.

## Reproduce

**Requirements:**
- Python 3.11 with numpy 2.4, scipy 1.17, matplotlib 3.10 and Pillow 12.1; tests 99, 128, 132 and 135 also need numba 0.65.
- Test 46 also needs pypinyin 0.56.
- The videos need ffmpeg and the macOS `say` command.

**Data.** The source files are not included, because of their size (about 1 GB) and because several have their own
licences: CC BY-SA, CC BY-NC-SA, the Beinecke image rights and others. To rebuild them:
1. Download each file listed in [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md) into `datos/raw/` or
   `datos/referencia/`, as that file shows.
2. Check it against the SHA-256 listed there.
3. Run the `analisis/preparar_*.py` scripts to rebuild `datos/derivados/`.

The main sources are:
- the Landini–Zandbergen transliteration ZL3b in EVA ([voynich.nu](https://www.voynich.nu/));
- Project Gutenberg, Wikisource, Sefaria, OpenITI and the Internet Archive for the texts in other languages;
- the Beinecke Library's IIIF images.

**Commands.** Every test runs as `python3 -I analisis/<script>.py .` from the repository root. The full ordered list,
with seeds and run times, is in the «Reproducir» section of [`informe_voynich.md`](informe_voynich.md). Rebuild the
reports with:

```bash
python3 -I analisis/generar_informes.py .
```

Tests 51, 55, 60 and 67 registered their predictions before the check, in `resultados/prueba_sustitutos_prediccion.json`,
`resultados/prueba_tabla_todas_prediccion.json`, `resultados/prueba_reglas_combinadas_prediccion.json` and
`resultados/prueba_ajuste_reglas_prediccion.json`. A copy of each
script at that moment is kept, with the same SHA-256.
These four reached git in the same commit as their results, so git alone does not prove they came first; their hashes are
listed in [`resultados/PREDICCIONES_SELLADAS.tsv`](resultados/PREDICCIONES_SELLADAS.tsv). From test 72 on, each
prediction is sealed in a commit of its own before it is checked (`analisis/sellar_prediccion.py`).

**Index, hashes and repeats.** [`docs/pruebas.csv`](docs/pruebas.csv) lists every test with its scripts, seeds, result
files and command. To check a copy against the published hashes, and to rerun tests in a temporary folder:

```bash
python3 -I analisis/verificar_resultados.py . comprobar
python3 -I analisis/verificar_resultados.py . repetir 70 71
```

On 2026-12-21, 45 tests were rerun: 24 byte-for-byte identical, 19 identical except for the last decimal digit, and two
(23 and 41) slightly different, because Python's set order (PYTHONHASHSEED) decides some random draws there; no verdict
changes. Details in the «Organización y comprobación» section of [`informe_voynich.md`](informe_voynich.md).

Test 59 corrected the shuffle used to measure the initials link (it could pair a line with itself). Tests 47–51 and 55
were published with the earlier shuffle; to rerun them exactly, set `VOYNICH_BARAJADO_ANTERIOR=1`.

## Limits

- The tests cover only the languages, ciphers and generators described. Other choices could give other figures.
- The cipher and scribe rules are this project's own. Some variants were designed after seeing earlier results; the
  report flags each one.
- The ink tests measure apparent darkness in photographs, not the amount of ink.
- A negative result means «no sign with this method», not proof of absence.

## Credits

- Images of the manuscript: Beinecke MS 408, Yale University Library.
- Transliteration: René Zandbergen and Gabriel Landini.
- Scribe identification: Lisa Fagin Davis (2020).
- Each external text and its licence is listed in `datos/PROCEDENCIA.md`.

The analyses were written and run with the help of Claude (Anthropic) as a coding assistant: tests 1 to 138 with Claude Opus 5.5 and 5.6; tests 139 to 143 and the review at the stopping point with Claude Fable 5.2 Extra. The six commits that seal the predictions of tests 139 to 143 are signed as Claude Opus 5.6 because the sealing script writes that line, fixed; they were made with Fable 5.2 Extra and are not rewritten, so as not to touch the seals.

## Licence

- **Code** (`analisis/`): [MIT](LICENSE).
- **Reports, text, figures and results:** [CC BY 4.0](LICENSE-CC-BY-4.0.md).
- **Not covered:** the images of the manuscript, which belong to Yale University Library, and third-party texts, which
  keep their own licences.
