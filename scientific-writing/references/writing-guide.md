# Writing guide

Accuracy outranks style. If an edit might change the science, don't make it. Flag it.

## Before you start

Read the whole piece. Work out the type, section, field and reader. The journal's guidelines win over this guide. With a writing sample, match its rhythm, vocabulary and use of "we", but take no facts from it. Keep the draft's US or UK spelling.

Copy exactly: numbers, units, equations, symbols, species, gene and chemical names, quotations, and LaTeX commands such as `\cite{}` and `\ref{}`. When you split or merge sentences, keep each citation with the claim it supports.

## By section

| Section | Aim for | Watch for |
|---|---|---|
| Title | The finding or question, with system or population | "Novel", causal wording for observational work |
| Abstract | Problem, gap, method, main result with numbers, conclusion | Long background, claims absent from the paper |
| Introduction | What is known, the specific gap, what this study does | "In recent years", lists of citations with no point |
| Methods | Enough detail to repeat the work, in the past tense | Cutting detail for style |
| Results | What was found, with estimate and uncertainty | Interpretation, repeating a table in prose |
| Discussion | Main finding, comparison with earlier work, explanation, limits | Speculation stated as fact, generic limitations |
| Conclusion | What the evidence supports | New claims, "paves the way" |
| Grant | The problem, why this approach, feasibility | Superlatives instead of preliminary data |
| Reviewer reply | A direct answer, then what changed and where | Flattery, claiming a change the author hasn't confirmed |

Follow the field where it differs, such as combined results and discussion.

## Then humanize

Run [humanizer.md](humanizer.md) on everything you draft or edit. It covers the 26 AI-writing patterns, matching the author's voice, and what to leave alone in research prose.

## Final check

Run `python3 scripts/compare_edit.py` on the original and the edit, then compare them claim by claim. Every number and citation is unchanged. Every claim has the same strength, direction and scope. Nothing was added and no condition was lost. Restore the original where a check fails.
