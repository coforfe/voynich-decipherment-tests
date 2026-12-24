# The book no one has managed to read in 600 years

**English** · [Español](intro.es.md)

[← Back to the tests](../README.md)

The Voynich Manuscript is a 15th-century codex written in an alphabet found nowhere else. It has resisted military cryptographers, linguists and artificial-intelligence algorithms. This is what we know, what is suspected and where research is looking today.

![Five pages of the manuscript, one per section](img/intro_secciones.jpg)

*Left to right: herbal (folio 2r), zodiac (71r), balneological section (78r), pharmaceutical (88r) and recipes (103r). Beinecke MS 408, Yale University Library.*

**Jump to:** [Its history](#six-centuries-of-owners-letters-and-conjectures) · [What the text has](#it-looks-like-a-language-but-behaves-like-none) · [Three hypotheses](#three-explanations-compete-and-none-has-won) · [Our tests](#what-we-have-tested-here-143-tests) · [Failed solutions](#the-deciphered-headlines-have-not-survived-review) · [The latest](#where-research-stands-today) · [Artificial intelligence](#artificial-intelligence-has-not-read-it-either) · [Sources](#sources)

---

## The book in five facts

| Fact | What it is |
| :--: | :-- |
| **1404–1438** | Date of the parchment by radiocarbon (University of Arizona, 2009). It rules out a modern forgery. |
| **~240** | surviving pages of about 272. At least 14 folios are missing. It measures 23.5 × 16.2 cm. |
| **5** | different scribal hands, according to the palaeographic analysis of Lisa Fagin Davis (2020). |
| **2** | statistical “dialects” in the text, called Currier A and Currier B. |
| **0** | decipherments accepted by the academic community at the end of 2026. |

It is kept at Yale University’s Beinecke Library as MS 408. Yale has digitised the whole codex and anyone can view it online.

---

## Six centuries of owners, letters and conjectures

The codex passed through the court of Prague, alchemists, the Jesuits of Rome and an antiquarian bookseller before reaching Yale. Its journey is almost as debated as its content.

| Year | Milestone | What happened |
| :--: | :-- | :-- |
| 1404–38 | **The parchment** | Radiocarbon dates the skin to 1404–1438. The text was probably written soon after. |
| c. 1600 | **Rudolf II** | According to a later letter, the emperor bought it for 600 ducats. This is not proven. |
| before 1622 | **Horčický de Tepenec** | His name appears on the first folio, erased and visible under ultraviolet light. He was an alchemist at the court of Prague. |
| 1639 | **Georg Baresch** | The Prague alchemist writes to Athanasius Kircher, in Rome, asking for help with the text. |
| 1665 | **Marci’s letter** | Jan Marek Marci sends the book to Kircher. The letter is still attached to the codex. |
| 1912 | **Wilfrid Voynich** | The bookseller buys it from the Jesuits at Villa Mondragone, near Rome, and gives it his name. |
| 1950 | **Friedman and Tiltman** | The cryptographers who had broken codes in the war study it without success. |
| 1969 | **Yale** | Hans P. Kraus, who had bought it in 1961, donates it to the Beinecke Library. |
| 2009 | **Radiocarbon** | The University of Arizona dates several samples of the parchment. |
| 2024 | **Multispectral imaging** | Ultraviolet and infrared scans of ten pages are published. |
| 2026 | **Folios out of order** | A study proposes that the leaves were bound in the wrong order. |

---

## It looks like a language, but behaves like none

The text, called *Voynichese*, has about 170,000 characters. To study it, researchers transcribe it into Latin letters with the conventional EVA system. That transcription shows features of a real language: word frequencies follow Zipf’s law and some words cluster by the topic of each section.

But it also has oddities that no known European language shows. Its entropy is very low: each character is highly predictable from the previous one. Words also repeat two and three times in a row, as in `qokedy qokedy dal qokedy qokedy`. Almost all are built on the same rigid template.

![Folio 75r with five nearly identical words in a row](img/pruebas/001_022_palabras_repetidas_f75r.jpg)

*Folio 75r. In blue, five nearly identical words in a row (qokeedy qokeedy qokedy qokedy qokeedy): no language measured repeats this much. Beinecke MS 408, Yale University Library.*

| Prefix | Core | Suffix | Word |
| :--: | :--: | :--: | :--: |
| `qo` | `ked` | `y` | `qokedy` |

Very frequent words in the EVA transcription: `daiin, ol, chedy, aiin, shedy, chol`.

### A herbal fills more than half the book

Pages per section, by their illustrations. The plants drawn have not been conclusively identified.

| Section | Pages |
| :-- | :--: |
| Herbal | 126 |
| Recipes | 25 |
| Balneological | 20 |
| Astronomical | 17 |
| Pharmaceutical | 16 |
| Cosmological | 14 |

Eight more pages have text only. Source: description of the codex on Wikipedia, based on Yale’s catalogue.

---

## Three explanations compete, and none has won

Almost all serious research falls into three hypotheses. Each explains some features of the text well and clashes with others.

### Hypothesis 1. A natural language with its own alphabet

The text encodes a real language, perhaps poorly documented in writing, with an invented or very particular spelling.

- **For.** Zipf’s law, the distribution of words by topic and the differences between the “dialects” A and B, reminiscent of two scribes with different habits.
- **Against.** No known language has such low entropy or such repetitive words, and no one has convincingly linked it to a language family.
- **Key names.** William Friedman thought of an artificial language. There are proposals based on Romance, Germanic or Asian languages, none confirmed.
- **What our tests add.** 25 texts in languages of the period give no signal, nor does a strict dictionary (tests 1 to 22 and 77). With a method that does read its controls, neither Hebrew nor Italian by syllables fits (test 128), nor does Latin by syllables in Voynich B (test 132). One hint remains in favour: paragraphs end as they do in a language (test 109), although a text without a message can imitate it with one gesture (test 114). And knowing which words come before does not help to guess the next one: 0.000 bits per word, where in twelve plain-language texts it helps by 0.02 to 0.68 (test 141).

### Hypothesis 2. A 15th-century cipher or code

A text in Latin, Italian or another language was transformed with a system that could be applied by hand and that hides the original.

- **For.** Physicians of the time recommended enciphering recipes on women’s health. A “verbose” cipher, in which each letter becomes a syllable, would explain the low entropy and the words with a fixed template.
- **Against.** The known ciphers of the time are much simpler. After decades of cryptanalysis, no one has recovered a readable text.
- **Key names.** John Tiltman (1950), Michael Greshko and the Naibbe cipher (2025).
- **What our tests add.** Neither simple substitution nor almost any of the period ciphers tried fits (tests 1, 2 and 7). The Naibbe gives the shape of the words, but not their sequence (test 28), attacking the text as if it were one yields nothing readable (test 96) and, by splitting the words, it loses the paragraph endings, which a cipher that respects them does keep (test 115). But replacing letters with pieces, word by word, is not enough either: the best cipher gets 11.8 of 32 features, and a scribe without a message, 25.1 (test 125). With copied filler it reaches 20.4 (test 136). And Latin or Italian enciphered letter by letter would have been read without the key even with 80% filler (test 135). A message filling every word, with a cipher that respects words, would have left order among them, and there is none; with half the words or fewer, the measure would no longer see it (tests 139 and 141). Reading as the same glyph those that swap most often reveals nothing either (test 142).

### Hypothesis 3. A meaningless text, generated with a method

Someone produced pages that look like text, with a mechanical or mental technique that creates patterns without content.

- **For.** A Cardan grille (Rugg, 2003) or “self-citation”, copying and modifying words already written (Timm and Schinner, 2019–2020), reproduce many of its statistics.
- **Against.** It is hard to explain why the vocabulary changes from section to section and why there are five coordinated scribes. A 2026 preprint cannot reproduce all its constraints with these generators either.
- **Key names.** Gordon Rugg, Torsten Timm, Andreas Schinner and Christophe Parisel (2026).
- **What our tests add.** A scribe without a message imitates more and more features, but none gives them all: the best gets 4.2 of 8 it was not shown, and the Voynich itself, 7.8 (test 110). Copying from what is in sight already gives “topic words” (test 120), and some meaningless magic words put long words with long words as the Voynich does (test 117). Two more gestures also give it what happens at the edges of the line (test 124). And it resembles Voynich A as much as B, without imitating either (test 137). But our scribes copy too much: in the Voynich, copying or altering what is already written on the page explains 4 to 24 times less than in them, and what explains most is the place in the line (test 140). A theory-free predictor sees nothing more (test 143).

---

## What we have tested here: 143 tests

This repository tests those hypotheses one by one. Each test has controls that show what the method can detect and, in the most recent ones, a prediction sealed before looking.

**Where we stand.** Almost all the information in the Voynich is in which word is written at each place, and that choice does not depend on the words before; the rest of what we know explains little, and a theory-free predictor finds nothing that we are missing. The conclusions of each batch are in [Recent changes](../README.md#recent-changes-and-conclusions).

> [!IMPORTANT]
> **Stopping point · 24 December 2026.** After test 143 the work has stopped to review everything done so far; no new tests are under way. The review, done with Claude Fable 5.2 Extra, is in [Stopping point and review](../README.md#stopping-point-and-review).

### Tests 1 to 22 · Is there a language underneath?

The Voynich was compared with languages of the period, with simple ciphers and with meaningless texts.

<details>
<summary>See the 22 tests</summary>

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

</details>

### Tests 23 to 46 · Drawings, labels and other explanations

We looked for a link with the drawings and tried generators, rule-based ciphers, numbers and unusual texts of the period.

![Folio 71r, a zodiac wheel with a label next to each figure](img/pruebas/023_046_zodiaco_f71r.jpg)

*Folio 71r, a zodiac wheel. Each figure has a star and a label: we checked whether they were a numbered calendar, and they are not (test 30). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 24 tests</summary>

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

</details>

### Tests 47 to 71 · The first letter of each line

We studied why the initial of a line depends on that of the line before.

![Folio 44v with the first letter of each line marked](img/pruebas/047_071_iniciales_f44v.jpg)

*Folio 44v. In blue, the first letter of each line: repeating that of the line before is avoided and certain pairs are preferred (tests 47 to 71). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 25 tests</summary>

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

</details>

### Tests 72 to 84 · Scribal rules, plants and first bifolia

The rule of initials was refined, and we measured whether the text goes with the plants or with the bifolia.

![Folios 23r and 57r, with two similar plants](img/pruebas/072_084_plantas_f23r_f57r.jpg)

*Folios 23r and 57r, two plants that are alike in the features measured on the photographs. We checked whether pages with similar plants also have similar texts, and they do not (tests 79 and 80). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 13 tests</summary>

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

</details>

### Tests 85 to 91 · The bifolia

We checked whether the herbal was written and painted bifolium by bifolium.

![Folios 40v and 33r, the two leaves of one bifolium](img/pruebas/085_091_pliego_f40v_f33r.jpg)

*Folios 40v and 33r. Today they are apart in the book, but they are one folded piece of parchment: a bifolium. We checked whether the two leaves of each bifolium share assembly, text, paint and ink (tests 85 to 91). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 7 tests</summary>

| Test | Question | Verdict |
|:--:|:--|:--|
| 85 | How were the bifolia assembled when written? (sealed prediction) | As loose bifolia, not as quires; the exact order cannot be told |
| 86 | How is the first word of each line chosen? (sealed prediction) | Choosing and adding improves on test 83's gesture, but is not enough |
| 87 | Was the herbal painted bifolium by bifolium? (sealed prediction) | Yes for the shade of green; same pages as test 82 |
| 88 | What unites the text of each bifolium? (sealed prediction) | The form of the words rather than a vocabulary of its own; does not rule out meaning |
| 89 | Do text and paint go together by bifolium? (sealed prediction) | No visible link; only a strong one is ruled out |
| 90 | Does word form change between bifolia gradually or in jumps? (sealed prediction) | Not gradually; whether a few habits repeat is undecided |
| 91 | Does the ink change between bifolia, and does it go with the text? (sealed prediction) | The ink goes by bifolium; its link with the text is unresolved |

</details>

### Tests 92 to 101 · Making of the book, piecewise ciphers and word order

We looked for traces of how the book was made, tried to read the text piece by piece and measured the order it keeps.

![Folio 88r with the labels of six roots marked](img/pruebas/092_101_etiquetas_f88r.jpg)

*Folio 88r, pharmacy section. In blue, the labels next to the roots: we checked whether they were names of herbal plants, and they do not seem to be (test 101). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 10 tests</summary>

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

</details>

### Tests 102 to 113 · Can a text without a message imitate everything?

A scribe without a message was tested, feature by feature, and we looked for hints it could not give.

![Folio 103r with the last word of seven paragraphs marked](img/pruebas/102_113_finales_f103r.jpg)

*Folio 103r. In blue, the word that closes each paragraph. Across the book, and on average, it is longer and rarer than those in mid-line, as in a language (tests 108 and 109). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 12 tests</summary>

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

</details>

### Tests 114 to 123 · Other authors' ideas, endings, lists and stroke

The questions left by the previous batch were finished, and five ideas published by other authors were checked.

![Folio 22r with the words of the first lines of paragraphs that carry “p” or “f” marked](img/pruebas/114_123_pyf_f22r.jpg)

*Folio 22r, two paragraphs. In blue, the words with “p” or “f”, two tall looped glyphs that appear mostly in the first line: there are none in the other lines of these two paragraphs (test 119). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 10 tests</summary>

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

</details>

### Tests 124 to 128 · The scribe and the line, ciphers that respect the words, ink and syllables

The five questions left open by the previous batch.

![Folio 10r with the first and last word of five lines marked](img/pruebas/124_128_bordes_f10r.jpg)

*Folio 10r. In blue, the first and last word of each line. That is where words used once gather, which a scribe without a message can now imitate (test 124), and where the sign of a freshly loaded pen was looked for and not found (test 127). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 5 tests</summary>

| Test | Question | Verdict |
|:--:|:--|:--|
| 124 | Can the scribe without a message also do what happens in the line? (sealed prediction) | It obtains the two features it lacked, but still does not imitate the Voynich: 23.5 of 32 features and 4.8 of eight new ones |
| 125 | Is there a cipher that respects the words and gives the other oddities of the Voynich? (sealed prediction) | None of those tried: the best gets 11.8 of 32 features, and a scribe without a message, 25.1 |
| 126 | What changes between “k” and “p” in the first lines? (sealed prediction) | It is not a fixed change of letter or of group; in the second line “k” is already normal |
| 127 | Was the pen refilled at the beginning of the line? At full resolution (sealed prediction) | No refill is seen; a fall of two levels would almost always have been seen (one prediction fails) |
| 128 | Does the Voynich fit Hebrew or a syllable cipher, with a method that does read them? (sealed prediction) | No: the method reads 96% of the Hebrew control and 74% of the Italian one by syllables, and the Voynich stays far from their signal. Latin by syllables still cannot be tested |

</details>

### Tests 129 to 138 · First lines, filler, scribes, Latin by syllables, drawings and ink

The questions left open by the previous batch and those raised by their answers.

![Folio 39r with the words with “sh” in the first line of three paragraphs marked](img/pruebas/129_138_sh_f39r.jpg)

*Folio 39r, three paragraphs; a clear case, chosen as an example. In blue, words with “sh”, the glyph “ch” with a stroke above it, in the first line of each paragraph. Leaving out the first word and the words with tall glyphs, those three lines have seven with “sh” and one with “ch”; the others, five and nineteen (test 134). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 10 tests</summary>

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

</details>

### Tests 139 to 143 · To explain is to predict: the whole account in bits

A single model tries to guess each word on bifolia it has not seen, and what each thing we know saves is measured.

![Folio 103r with the words of one line boxed one by one](img/pruebas/139_143_orden_f103r.jpg)

*Folio 103r, stars section. In blue, the words of one line. This batch measures how much what is already written helps to guess each word: its place in the line helps; knowing which words come before does not (test 141). Beinecke MS 408, Yale University Library.*

<details>
<summary>See the 5 tests</summary>

| Test | Question | Verdict |
|:--:|:--|:--|
| 139 | Does the new measure tell a text with a message from one without? Controls only (sealed prediction) | Only if the message fills every word; with half or with 20% it does not see it, and the announced gate is not passed (one prediction fails) |
| 140 | What explains the writing of the Voynich: the place in the line, copying or altering? (sealed prediction) | The place in the line, more than in any control; copying and altering, very little (one prediction fails) |
| 141 | Does knowing which words come before help to guess the next one? (sealed prediction) | No: 0.000 bits per word in all three blocks, less than any language and than a message in every word (one prediction fails) |
| 142 | If “a” and “o”, “ch” and “sh”, “l” and “r”, “k” and “t” were the same glyph, would word order or a message appear? (sealed prediction) | No, neither one pair at a time nor together; the method does recover variants planted by us |
| 143 | Does a theory-free predictor see anything our model does not capture? (sealed prediction) | No: they do equally well, within 0.1 bits |

</details>

---

## The «deciphered» headlines have not survived review

Every few years a proposal reaches the press as the final solution. Specialists reject them for the same reason: they do not allow long passages to be read as coherent text, and the method does not give the same results when someone else applies it.

| Year | Author | What it claimed | Why it did not convince |
| :--: | :-- | :-- | :-- |
| 2014 | **Stephen Bax** | Partial reading of 14 signs and 10 proper names, such as plants and stars. | It only identified isolated words and did not allow sentences to be read. Bax died in 2017 without completing a translation. |
| 2016–18 | **Bradley Hauer and Greg Kondrak** | An algorithm concluded it was Hebrew with the letters of each word rearranged. | The “Hebrew” obtained did not form coherent sentences. Specialists in medieval manuscripts did not accept it. |
| 2017 | **Nicholas Gibbs** | Abbreviated Latin, copied from a treatise on women’s health. | Lisa Fagin Davis pointed out that his reading did not produce meaningful Latin. |
| 2019 | **Gerard Cheshire** | A “proto-Romance” language written in its own alphabet. | The community rejected it and the University of Bristol distanced itself from the work. |
| 2024 | **Eleonora Matarrese** | A German dialect of the Carnia region, in northern Italy. | No backing from specialists and no translation that can be verified. |

---

## Where research stands today

Recent work does not look for a translation in one go. It examines the physical object, measures the text more precisely and tests which 15th-century methods could have produced it.

### Invisible light on the parchment

**September 2024** · *Finding on the book’s history*

Lisa Fagin Davis publishes multispectral images of ten pages taken at Yale. Three erased columns appear on the first folio: two Latin alphabets and one of glyphs. Davis believes they were a 17th-century attempt at decipherment, perhaps by Marci.

### A medical reading

**2024** · *Interpretation of the images*

Keagan Brewer and Michelle Lewis propose in *Social History of Medicine* that the rosette diagrams deal with sex and conception. They link it to the physician Johannes Hartlieb’s advice to encipher «women’s secrets».

### A hand cipher that mimics its statistics

**2025** · *Peer reviewed*

Michael Greshko presents the Naibbe cipher in *Cryptologia*. It cuts a Latin or Italian text into one- and two-letter pieces and produces a text with features very close to Voynichese. It is a proof of concept and does not show that the author used that system.

### Constraints that generators do not imitate

**April 2026** · *Preprint, not peer reviewed*

Christophe Parisel describes in an arXiv preprint constraints of position and direction in the glyphs. Neither a Cardan grille nor a slot generator reproduces all four at once.

### A book bound out of order

**October 2026** · *Peer reviewed*

Lisa Fagin Davis and Colin Layfield (University of Malta) publish in *Digital Medievalist* that the manuscript was conceived as loose leaves and bound wrongly in the 15th century. They use palaeography and latent semantic analysis to compare pages.

---

## Artificial intelligence has not read it either

Since 2016, automatic language detectors, neural networks and, more recently, large language models such as ChatGPT and Claude have been applied to Voynichese. None has produced a verifiable translation. Their real contribution is different: testing at scale hypotheses that used to be argued by eye, and ruling out those that do not hold.

> A language model cannot “translate” a language with no parallel text at all. What it does do well is measure patterns, simulate how the text might have been written and check whether a hypothesis fits the data.

| Date | Who and with what | What they did | Conclusion | Status |
| :--: | :-- | :-- | :-- | :--: |
| 2016–18 | **Bradley Hauer and Greg Kondrak**. University of Alberta. Language detector trained on 380 languages and an anagram decoder. | The system pointed to Hebrew with the letters of each word scrambled. They ran the first line through Google Translate and got a meaningless sentence. | Neither Hebraists nor medievalists accepted it. The authors themselves say they did not decipher it. | Peer reviewed |
| Feb. 2025 | **Experiment on the Voynich Ninja forum**. Tiny GPT models (about 1.1 million parameters) trained on texts in Latin, English, Esperanto and Voynichese. | Compared what share of the two- and three-word sequences generated by each model appeared in its training text. | In the real languages many matched. In Voynichese, almost none. The author reads this as a lack of syntactic structure. | Informal |
| Jul. 2026 | **Nicolas Turenne (Sorbonne Université)**. ChatGPT to look up words and plant names, together with image search engines. | Compared 129 plant illustrations with medieval herbals and tried letter substitutions against several medieval languages. | Proposes that the book is a “pastiche” imitating the herbals of the time without linguistic content. It depends on ChatGPT answers that cannot be reproduced exactly. | Preprint |
| Oct. 2026 | **Matthew Schwartz (Harvard)**. BootLoops, a toolkit for doing science with Claude, Anthropic’s model. | Lists “Voynich readings” among its fields of application, alongside physics and mathematics problems. | According to press coverage, no proposed reading passed the tests. The paper does not detail those results and we have not been able to verify them. | Preprint |
| Oct. 2026 | **Xin Zhang and Victor S. Sheng (Texas Tech)**. Bayesian statistical simulation and cipher-solving algorithms, checked first on control texts. | Pitted programs that copy meaningless words against cipher programs and compared the output with 28 texts in 16 languages. | Statistics are not enough to choose between meaningless text and cipher. The programs that deciphered the control texts get nothing readable from the Voynich. A cipher with a codebook remains possible. | Preprint |
| Oct. 2026 | **LessWrong blog**. Recurrent neural network (GRU) trained by the author, compared with Latin and with random text. | Measured entropy, Zipf’s law and the weight of near-identical words appearing together. | Finds it more likely that the text has no meaning, while admitting this is not conclusive. | Informal |
| 2026 | **Websites and open repositories**. Undocumented “in-house” models and texts uploaded to repositories that do not review content. | Announce translations of up to 30% of the text or complete medical treatises. | They provide no code, data or identifiable team, and no specialist has backed them. | No evidence |

- **Peer reviewed**: published in a journal or conference.
- **Preprint**: published without external review.
- **Informal**: forum or blog.
- **No evidence**: claim without verifiable data.

The 2026 preprints cited here had not passed peer review in early December 2026.

---

## Sources

1. [Voynich manuscript](https://en.wikipedia.org/wiki/Voynich_manuscript), Wikipedia (provenance, sections and summary of proposals).
2. [Live Science: the manuscript may have been bound out of order](https://www.livescience.com/archaeology/undeciphered-voynich-manuscript-may-have-been-bound-out-of-order-study-finds) (Davis and Layfield, 2026).
3. [Archaeology Magazine, October 2026](https://archaeologymag.com/2026/10/voynich-manuscript-was-bound-in-the-wrong-order/).
4. [IFLScience on the Naibbe cipher](https://www.iflscience.com/is-this-how-the-voynich-manuscript-was-made-a-new-cipher-offers-fascinating-clues-81786) (Greshko, *Cryptologia*, 2025).
5. [Greshko, paper in *Cryptologia*](https://tandfonline.com/doi/full/10.1080/01611194.2025.2566408).
6. [Page & Provenance: research in 2026](https://www.pageandprovenance.com/blog/voynich-manuscript-latest-research-what-we-know-in-2026) (includes Parisel’s preprint).
7. [Medievalists.net: multispectral images](https://www.medievalists.net/2024/09/hidden-secrets-of-the-voynich-manuscript-revealed-through-cutting-edge-scans/) (September 2024).
8. [The Art Newspaper: an early decoding attempt](https://www.theartnewspaper.com/2024/09/25/voynich-manuscript-scans-reveal-early-decoding-attempt).
9. [Smithsonian: the Alberta AI and Hebrew](https://www.smithsonianmag.com/smart-news/artificial-intelligence-takes-crack-mysterious-voynich-manuscript-180967983/) (Hauer and Kondrak).
10. [Voynich Ninja: small GPT models trained on the text](https://www.voynich.ninja/archive/index.php/thread-4785.html) (February 2025).
11. [Turenne, preprint arXiv 2609.20835](https://arxiv.org/abs/2609.20835) (2026, use of ChatGPT).
12. [Zhang and Sheng, preprint arXiv 2610.34499](https://arxiv.org/abs/2610.34499) (October 2026).
13. [Schwartz, BootLoops, preprint arXiv 2610.02286](https://arxiv.org/abs/2610.02286) (October 2026).
14. [LessWrong: “Not deciphering the Voynich manuscript”](https://www.lesswrong.com/posts/Adxnsud5siZTRAaT3/not-deciphering-the-voynich-manuscript) (October 2026).
15. [Neural Grimoire: claims about AI and the Voynich, fact-checked](https://www.neuralgrimoire.com/did-ai-decode-the-voynich-manuscript/).
16. [The Conversation: Brewer and Lewis](https://theconversation.com/for-600-years-the-voynich-manuscript-has-remained-a-mystery-now-we-think-its-partly-about-sex-227157) (2024).

*Text of the infographic [`video/intro_en.html`](../video/intro_en.html), December 2026, with this repository's tests added. Page built with [`analisis/generar_intro.py`](../analisis/generar_intro.py).*
