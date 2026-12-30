# Humanizer for scientific writing

Rewrite AI-sounding research prose so it reads like the author, without changing the science. The aim is better writing, not a lower AI-detector score, so never promise one.

## Why claims come first

Recent studies ([evidence.md](evidence.md)) agree on the main risk: AI editing changes what the author said, even when asked only to fix grammar. It goes both ways.

- **Overclaiming:** hedges and limits vanish, and "was effective in this study" becomes "is effective".
- **Defensive writing:** unsupported caveats are added and the author's claims are softened or withdrawn, mostly when an AI is asked to check claims or prepare for review.

So keep the two jobs apart. When humanizing, polish the wording only. If a claim looks too strong or too weak, flag it and leave it as written. Never add a caveat the paper doesn't support, and never drop one it does.

## How to run it

1. **Read the whole piece.** Note its point, section, field and reader. Look for paragraphs that all make the same moves in the same order.
2. **Learn the voice.** With a sample of the author's writing, match its sentence length, vocabulary, punctuation and use of "we". Its habits override the patterns below. Take no facts from it. Without a sample, keep what is distinctive in the draft and write plainly.
3. **Find the patterns.** One match proves little. Act on clusters, or where a pattern hides the point. Those marked *weak* need other tells nearby.
4. **Rewrite only the affected passages,** sentence by sentence. Merge, split or reorder only where it helps. Leave good sentences alone, and keep the author's "we", "our" and "the". If nothing needs changing, say so and return the text as it was.
5. **Read the result as the author.** Would they say this to a colleague in the field? Check that the rewrite hasn't added new patterns.
6. **Compare with the original.** Save both versions and run
   `python3 scripts/compare_edit.py original.txt edited.txt`
   For each line, restore the original or have a reason for the change. Then do the final check below, because the script can't see everything.

With a writing sample, `python3 scripts/voice_profile.py draft.txt --sample mine.txt` shows where the draft differs from the author's habits. Use it as a guide, not a target to hit.

Don't add fragments, jokes, anecdotes, slang or deliberate errors to seem human. If a passage is flat because a detail is missing, mark it `[AUTHOR: what is missing]`. Never supply the detail yourself.

## The 26 patterns

All data in the examples are invented.

### A. Staging instead of stating

| # | Pattern | Before | After |
|---|---|---|---|
| 1 | **Not X but Y** | This is not merely a faster assay; it is a new way to screen samples in 2 h. | The assay screens samples in 2 h. |
| 2 | **One-line closers** | Yield rose by 14%. This matters. | Yield rose by 14%. |
| 3 | **Sayings that sound deep** | At its core, soil is the memory of the landscape. Soil carbon reflected past land use. | Soil carbon reflected past land use. |
| 4 | **Staged run-up** | It is important to note that two samples were excluded. | Two samples were excluded. |
| 5 | **Arguing with no one** | While some might argue that rainfall is irrelevant, we included it as a covariate. | We included rainfall as a covariate. |

*Keep* a contrast that rules out a real alternative ("growth depended on light, not temperature"), and an objection the field has raised.

### B. Rhythm by rule

| # | Pattern | Before | After |
|---|---|---|---|
| 6 | **Forced triads** | The method is robust, reliable and reproducible (CV = 3%). | The method was reproducible (CV = 3%). |
| 7 | **Repeated openings** | We collected leaves. We dried leaves. We weighed leaves. | We collected, dried and weighed the leaves. |
| 8 | **Dashes as connector** (*weak*) | The effect — seen in both cohorts — was small. | The effect, seen in both cohorts, was small. |
| 9 | **Stacked qualifiers** (*weak*) | This could potentially suggest a role for auxin. | This suggests a role for auxin. |
| 10 | **Hyphenated pairs** (*weak*) | The mechanism is well-understood. | The mechanism is well understood. |
| 11 | **Hidden actor** (*weak*) | It was decided that outliers would be removed. | We removed outliers. |

*Keep* three items when there are three. Never remove the last hedge. Where stacked hedges might be deliberate, ask rather than pick one. Keep passive voice where the actor doesn't matter ("samples were centrifuged at 4 °C"), and dashes in ranges and compound names. For 6, check that a dropped word had no support in the paper. If it did, keep it.

### C. Inflation and borrowed authority

| # | Pattern | Before | After |
|---|---|---|---|
| 12 | **Overused AI words** (*weak*) | We delve into the intricate interplay between light and flowering. | We examine how light affects flowering. |
| 13 | **Inflated significance** | This pivotal finding paves the way for a new era in crop science. Line A tolerated 150 mM NaCl. | Line A tolerated 150 mM NaCl. |
| 14 | **Vague connection** | Gene X is linked to height; its knockout reduced height by 20%. | Knocking out gene X reduced height by 20%. |
| 15 | **Shallow -ing phrases** | Biomass rose 12%, highlighting the value of the treatment. | Biomass rose 12%. |
| 16 | **Sales language** | Our cutting-edge pipeline delivers unparalleled accuracy (91%). | The pipeline was 91% accurate. |
| 17 | **Borrowed authority** | Studies have shown that shade delays flowering. | Shade delays flowering `[CITATION NEEDED: shade delays flowering]`. |
| 18 | **Avoiding is and has** | Millet serves as a staple crop and boasts a short season. | Millet is a staple crop and has a short season. |

These words date quickly: "delve" has already faded while others rise, so judge by vagueness, not by the list. Prefer "use" to "utilize" and "improve" to "enhance". Words for 12 include "delve", "intricate", "interplay", "landscape", "multifaceted", "pivotal", "crucial", "underscore", "showcase", "leverage", "foster", "comprehensive", "notably", "moreover" and "furthermore".

*Keep* technical uses of "significant", "robust", "normal", "power" and "bias". For 14, "associated with" is the exact finding in a correlational study, so never make it causal. For 15, give a real inference its own sentence at its original strength. Flag "first" and "novel" for the author to check, rather than deleting them.

### D. Formatting by rule

| # | Pattern | Before | After |
|---|---|---|---|
| 19 | **Decorative bold** | We measured **pH** and **salinity**. | We measured pH and salinity. |
| 20 | **Decorative headings** | 🌱 Unlocking the Secrets of Root Growth | Root growth under drought |
| 21 | **Curly quotation marks** (*weak*) | Mixed “curly” and "straight" marks | One kind throughout, following the target format |

Turn bullets back into paragraphs where the text is an argument. Follow the journal's heading style.

### E. Leftovers from the chat and the draft

| # | Pattern | Before | After |
|---|---|---|---|
| 22 | **Chatbot residue** | Certainly! Here is a revised abstract. We sampled 40 lakes. | We sampled 40 lakes. |
| 23 | **Knowledge-limit disclaimers** | As of my last update, no trials exist. | `[AUTHOR: confirm with a dated search]` |
| 24 | **Heading repeated in the first sentence** | **Limitations.** This study has limitations. The sample was small. | **Limitations.** The sample was small. |
| 25 | **Writing about the document** (*weak*) | This section will discuss growth. Growth slowed after day 10. | Growth slowed after day 10. |

*Keep* pointers readers use ("Table 2 shows"), search dates in reviews, and an outline of a long paper or thesis.

### F. Writing for the wrong reader

| # | Pattern | Before | After |
|---|---|---|---|
| 26 | **Explaining what the reader knows** | DNA, the molecule that carries genetic information, was extracted with a kit. | DNA was extracted with a kit. |

Judge by the journal: a specialist title needs less than a general one or a thesis.

## Research habits to fix as well

- **Generic openings:** "In recent years, X has attracted growing attention." Start with the problem.
- **Empty gaps:** "Little is known about X." Say exactly what is unknown, or mark it for the author.
- **Swapped terms:** "participants", then "subjects", then "individuals". Use one term throughout.
- **Buried verbs:** "performed an analysis of" becomes "analysed".
- **Stock limitations and endings:** "Further research is needed." Name the study that would settle the question, if the author gives one.
- **Uniform paragraphs:** claim, elaboration, significance, every time. Cut the empty step.

- **Lost variety:** the same few formal words in every paragraph. Restore the author's own wording from earlier drafts where you can. Never vary technical terms to add variety.

## Final check

Take each claim out of its paragraph and set the two versions side by side. Reading the new paragraph as a whole hides small changes, because the text around a claim makes it sound right. Ask of each pair:

- **How sure?** may, suggests, shows, proves
- **How often, how many, how much?** often or always, some or all, slightly or substantially
- **How exact?** roughly or exactly
- **Who and where?** older women or women, mice or animals, in this study or in general
- **What link?** associated with, or causes

The script misses changes to who and where unless a listed word changes, so always check that one yourself. Then confirm:

- Numbers, units, symbols, quotations and citations are unchanged, and each citation still sits with its claim.
- Every claim has the same strength, direction, population and conditions.
- No fact was added. No condition, exception or limitation was lost.
- It still sounds like the author.

Restore the original wherever a check fails. Return the revised text first, then any flags. Explain the edits only if asked. For a review, quote each passage, name the pattern and suggest a fix without rewriting the draft.

## Credit

The 26 patterns and the editing method are adapted from Humanizer (https://github.com/blader/humanizer), Copyright (c) 2025 Siqi Chen, MIT License, which draws on Wikipedia's "Signs of AI writing". Examples and research rules are new.
