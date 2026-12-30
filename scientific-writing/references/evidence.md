# Evidence behind the editing steps

Checked 30 December 2026. Many of these are preprints, and this skill was not tested in any of them. Unless marked, they were read as summaries of the paper made by a web tool, so read the original before citing one.

| Finding | Source | What the skill does |
|---|---|---|
| Models changed the meaning of student essays, even when asked only for grammar edits. They added adjectives and cut pronouns far more than people did | [How LLMs Distort Our Written Language](https://arxiv.org/abs/2603.18161), preprint, 2026 | Edits only affected passages, keeps "we", compares claims |
| A reviewer model missed a changed qualifier more often when the text around it was also rewritten. A checklist of commitments helped a lot, though not fully | [Same Change, Different Meaning](https://arxiv.org/abs/2611.37726), preprint, 2026; 80 passages | Compares each claim outside its paragraph, against a checklist |
| Recent GPT versions added unsupported caveats and withdrew claims when asked to check claims or prepare for review, but not when asked only to polish | [Defensive Writing in GPT Models](https://arxiv.org/abs/2610.11355), preprint, 2026; computer science papers | Separates polishing from checking, flags instead of rewriting |
| Summaries by ten models often claimed more than the study did, and asking for accuracy made this worse | [Peters and Chin-Yee](https://doi.org/10.1098/rsos.241776), Royal Society Open Science, 2025 (abstract and university news release read) | Checks tense, scope and population |
| Marker words, em dashes and longer words rose in preprint abstracts after 2022. "Delve" rose and then fell back. Hedging fell on arXiv but rose on medRxiv | [Accelerated Drift of Scientific Prose](https://arxiv.org/abs/2610.26008), preprint, 2026 | Treats word lists as dated and hedging as field-specific |
| Of many proposed signs of AI text, variety of vocabulary held up best across models and subjects | [El Attar et al.](https://arxiv.org/abs/2606.04177), preprint, 2026 (abstract read) | Compares vocabulary variety with the author's sample |
| Genre shaped style more than whether a person or a model wrote it | [Rallapalli et al.](https://aclanthology.org/2026.findings-emnlp.1375/), Findings of EMNLP 2026 (abstract read) | Follows the section and field first |
| Invented references in biomedical papers rose from about 1 paper in 2,828 in 2023 to 1 in 277 in early 2026 | Topaz et al., The Lancet, 2026, as reported in [this review](https://arxiv.org/abs/2607.22693) (original not read) | Verifies every reference |
| Five citation checkers all flagged genuine references and missed some bad ones | [Detecting Hallucinated and Suspicious Citations](https://arxiv.org/abs/2607.22693), preprint, 2026 | Confirms each flag by hand |
| Thirteen AI detectors wrongly flagged between 0% and 100% of human-written academic texts | [Park et al.](https://aclanthology.org/2026.emnlp-industry.109/), EMNLP 2026 Industry Track (abstract read) | Never uses or promises a detector score |

## Limits of the scripts

`compare_edit.py` matches words, not meaning. It was tried on 32 short examples written for this skill: it caught 20 of 22 planted changes, missing a changed population and a dropped adjective, and flagged 1 of 10 harmless edits. Real papers will be harder.

`voice_profile.py` describes style. It can't show who wrote a text.
