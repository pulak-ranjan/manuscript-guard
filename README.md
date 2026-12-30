# Manuscript Guard

An agent skill for writing and checking scientific papers. It asks which reference style you want at the start, then uses it throughout.

## What it does

- **Verifies references.** Compares each one with its Crossref or DataCite record, flags retractions, and separately checks whether the source supports your claim.
- **Checks results.** Recomputes p values, percentages, confidence intervals and means, and reruns the analysis if you supply the data.
- **Formats references.** Uses citation style files covering thousands of journals.
- **Humanizes.** Finds 26 AI-writing patterns, adapted for research prose, and matches your voice from a sample. Numbers, citations and hedges stay intact.
- **Protects your claims.** After every edit it lists changed numbers, citations, hedges, causes and limits.
- **Writes and edits.** Clear scientific prose, with no invented facts or citations.

It isn't built to bypass AI detectors. It can show that reported numbers are consistent or reproducible. It can't prove that a finding is true.

## Install

Copy the `scientific-writing` folder into your agent's skills folder. For Claude, zip that folder and upload it as a skill.

Formatting needs [pandoc](https://pandoc.org/installing.html) and:

```bash
pip install citeproc-py-styles
```

The other scripts need only Python 3.9 or newer.

## Try it

```text
Humanize my introduction. Here is a sample of my own writing.
Check the references and statistics in this paper.
Format these references for Plant Physiology.
Edit my discussion section and flag claims that need a citation.
```

## Use the scripts directly

```bash
cd scientific-writing
python3 scripts/verify_references.py refs.bib
python3 scripts/check_results.py scan paper.txt
python3 scripts/format_references.py refs.json --style vancouver
python3 scripts/compare_edit.py original.txt edited.txt
python3 scripts/voice_profile.py draft.txt --sample my-writing.txt
```

Looking up references needs access to `api.crossref.org` and `api.datacite.org`. Where scripts have no network, the agent can fetch the records with web tools instead.

## Test

```bash
python3 -m unittest discover tests
```

## Research behind it

The editing steps follow recent studies of machine writing, listed with their limits in [evidence.md](scientific-writing/references/evidence.md).

## Credit

The humanizer and parts of the writing guide are adapted from [Humanizer](https://github.com/blader/humanizer) by Siqi Chen. MIT licensed, see [LICENSE](LICENSE).
